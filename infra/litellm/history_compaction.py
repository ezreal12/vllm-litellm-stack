"""LiteLLM pre-request history-compaction callback (R4).

Purpose
  Shrink the per-request input cost of the end-to-end JSON path by collapsing
  older conversation turns into one compact system note *before* the request
  is sent to the vLLM deployment.

Why this hook (and not a prompt hack)
  LiteLLM 1.113.0.dev1 exposes ``CustomLogger.async_pre_call_deployment_hook``
  which may return a modified ``kwargs`` dict; the caller then rebinds
  ``kwargs = modified_kwargs`` and sends it to the deployment. This module
  implements that hook. It only rewrites ``kwargs["messages"]``; it never
  touches the API key, the model, or the response contract.

Status in this workspace
  ACTIVE as of the single approved litellm restart (see
  ``.opencode/state/p1/r4/hook_feasibility.md`` §5). A future
  ``--force-recreate`` discards the container writable layer, so the module
  must be re-copied (or a compose mount added) before it.

Environment knobs (all optional)
  HISTORY_COMPACTION_ENABLED   "0" disables the hook (default "1")
  HISTORY_MAX_MESSAGES         verbatim non-system tail kept (default 16)
  HISTORY_SUMMARY_CHARS        max chars of the collapsed note (default 240)

Safety
  Any error returns ``None`` (no-op) so a request is never broken by this
  hook. It never changes ``response_format``; the response JSON contract is
  untouched. The first compaction emits one proof line:
  ``history_compaction: messages N -> M (est_tokens A -> B)``. Secrets are
  never read, logged, or returned here.
"""
from __future__ import annotations

import json
import logging
import os

try:  # import is only available inside the litellm runtime image
    from litellm.integrations.custom_logger import CustomLogger
except Exception:  # pragma: no cover - import-time guard for static lint
    class CustomLogger:  # type: ignore[no-redef]
        pass

_LOG = logging.getLogger("history_compaction")

def _flatten(content: object) -> str:
    """Coerce message content (str or multimodal list) into one flat string."""
    if isinstance(content, str):
        return " ".join(content.split())
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, dict):
                parts.append(str(item.get("text", "")))
            else:
                parts.append(str(item))
        return " ".join(" ".join(parts).split())
    if content is None:
        return ""
    return " ".join(str(content).split())


def _render_tool_calls(tool_calls: object) -> str:
    """Render assistant ``tool_calls`` as ``name(arguments)``.

    Assistant tool-call messages carry ``content=None`` and put the function
    name/arguments in ``tool_calls``. A summarizer that only reads ``content``
    therefore drops every tool call and its arguments. Keeping them rendered
    here preserves the provenance an agentic transcript depends on.
    """
    if not isinstance(tool_calls, list):
        return ""
    rendered = []
    for call in tool_calls:
        if not isinstance(call, dict):
            continue
        fn = call.get("function") if isinstance(call.get("function"), dict) else {}
        name = str(fn.get("name") or call.get("name") or "?")
        args = fn.get("arguments", call.get("arguments"))
        if isinstance(args, str):
            arg_text = " ".join(args.split())
        else:
            try:
                arg_text = json.dumps(args, ensure_ascii=False, sort_keys=True)
            except (TypeError, ValueError):
                arg_text = str(args)
        if len(arg_text) > 160:
            arg_text = arg_text[:157] + "..."
        rendered.append("%s(%s)" % (name, arg_text))
    return " ".join(rendered)


def _render_message(msg: dict) -> str:
    """One summary line for a message, including tool_calls provenance."""
    role = str(msg.get("role", "?"))
    text = _flatten(msg.get("content"))
    tool_calls = _render_tool_calls(msg.get("tool_calls"))
    if tool_calls:
        text = ("tool_call " + tool_calls + (" " + text if text else "")).strip()
    if not text:
        return ""
    return "%s: %s" % (role, text)


class HistoryCompactor(CustomLogger):
    """Collapse old turns into a single bounded ``[history-summary]`` note."""

    def __init__(self) -> None:
        try:
            self.max_messages = max(0, int(os.environ.get("HISTORY_MAX_MESSAGES", "16")))
        except ValueError:
            self.max_messages = 16
        try:
            self.summary_chars = max(0, int(os.environ.get("HISTORY_SUMMARY_CHARS", "240")))
        except ValueError:
            self.summary_chars = 240
        self.enabled = os.environ.get("HISTORY_COMPACTION_ENABLED", "1") != "0"
        self._logged = False

    async def async_pre_call_deployment_hook(self, kwargs, call_type):
        # Runs after a deployment is selected and before the request is sent.
        try:
            return self._compact(kwargs)
        except Exception:  # noqa: BLE001 - never break a request
            return None

    def _compact(self, kwargs):
        if not self.enabled or not isinstance(kwargs, dict):
            return None
        messages = kwargs.get("messages")
        if not isinstance(messages, list) or not messages:
            return None

        head = [m for m in messages if isinstance(m, dict) and m.get("role") == "system"]
        body = [m for m in messages if isinstance(m, dict) and m.get("role") != "system"]
        if len(body) <= self.max_messages:
            return None  # nothing older than the verbatim window

        old, recent = body[: -self.max_messages], body[-self.max_messages :]
        digest = self._summarize(old)
        summary = {"role": "system", "content": "[history-summary] " + digest}
        new_messages = head + [summary] + recent
        if not self._logged:
            before_tok = sum(len(_render_message(m)) for m in messages if isinstance(m, dict)) // 4
            after_tok = sum(len(_render_message(m)) for m in new_messages if isinstance(m, dict)) // 4
            _LOG.warning("history_compaction: messages %d -> %d (est_tokens %d -> %d)",
                         len(messages), len(new_messages), before_tok, after_tok)
            self._logged = True

        modified = dict(kwargs)
        modified["messages"] = new_messages
        return modified

    def _summarize(self, old) -> str:
        parts = []
        for msg in old:
            if not isinstance(msg, dict):
                continue
            rendered = _render_message(msg)
            if not rendered:
                continue
            parts.append(rendered[:180])
        joined = " | ".join(parts)
        budget = self.summary_chars
        if budget and len(joined) > budget:
            if budget <= 12:
                return joined[:budget]
            # Keep both ends so the earliest tool call (often the root of a
            # chain) is not silently truncated away by a tail-only slice.
            head = budget // 2
            tail = budget - head - 5  # 5 == len(" ... ")
            if tail <= 0:
                return joined[:budget]
            return joined[:head] + " ... " + joined[-tail:]
        return joined


# ``litellm_settings.callbacks`` resolves "module.instance_name" through
# initialize_callbacks_on_proxy -> get_instance_fn, so the module must expose a
# ready-to-use instance with this exact name.
history_compactor = HistoryCompactor()
