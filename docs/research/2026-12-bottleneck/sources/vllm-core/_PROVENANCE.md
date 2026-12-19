# Provenance / 주의

- repo: `vllm-project/vllm`
- tag: `v0.11.0`
- commit: `b8b302cde434df8c9289a2b465406b47ebab1c2d` (2025-10-10T18:15:45Z)
- fetch일: 2026-12-02
- 수집 방식: GitHub API(commit/tree) + raw.githubusercontent.com. 정적 스냅샷이며 실행하지 않음.

## 부분 스냅샷

- `vllm/utils/__init__.py` 는 **헤드(1–90줄)만** 저장되어 있다(webfetch truncation). 88–90줄의 `DEFAULT_MAX_NUM_BATCHED_TOKENS=2048`, `POOLING_MODEL_MAX_NUM_BATCHED_TOKENS=32768`, `MULTIMODAL_MODEL_MAX_NUM_BATCHED_TOKENS=5120` 는 verbatim이며 grep으로 줄번호 검증했다.
- 그 외 파일은 해당 SHA raw 원문 전체다.

## 누락(404)

- `vllm/v1/core/interfaces.py`, `vllm/config/vllm.py` 는 v0.11.0 tree에 없어 받지 못했다(경로 오판).

## main 대비

- main 브랜치는 조회하지 않았다. main과의 delta는 미확인이다.
