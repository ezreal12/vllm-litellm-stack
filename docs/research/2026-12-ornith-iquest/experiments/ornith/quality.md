# Ornith-1.0-9B quality / tool_calls — w2 (2026-12-04)

- Task `w2`, run `run_inst_af82cb368efc40538611_66`
- 요구: `tool_calls`(P4/P5)와 기본 품질 probe를 기록.
- **판정: BLOCKED / 미측정.** tool_calls도 품질 샘플도 실행하지 못했다. 아래는 "무엇이 확인됐고 무엇이 미확인인지"만 기록한다. 품질·도구 호출 성공을 주장하지 않는다.

---

## 1. 확인된 것 (서버 표면)

| 항목 | 값 | 근거 |
|---|---|---|
| `/v1/models` 응답 | `id=ornith-9b`, `root=/root/.cache/huggingface/Ornith-1.0-9B`, `max_model_len=20064` | `raw/vllm-20064-healthy.log:114` |
| 기동 인자에 parser 포함 | `'enable_auto_tool_choice': True, 'tool_call_parser': 'qwen3_xml', 'reasoning_parser': 'qwen3'` | `raw/vllm-20064-healthy.log:8` |
| 모델 계열 | `Qwen3_5ForConditionalGeneration`, `dtype=bfloat16` | `raw/model-config.json` |
| healthy 도달 | t=242s (20064/util 0.90 구성) | `raw/health-poll-ornith.log` |

해석:

- vLLM이 `qwen3_xml` tool parser와 `qwen3` reasoning parser 인자를 **받아들여 기동**했다. 그러나 이는 parser 등록이지, 실제 tool_call 생성/`finish_reason:"tool_calls"`/arguments JSON 유효성을 검증한 것이 아니다.
- `/v1/models`만 호출했고 `/v1/chat/completions`는 이 서버에서 한 번도 호출하지 않았다. 따라서 tool_calls 수는 "0으로 관측"이 아니라 **미확인**이다.

---

## 2. 미실행 항목

| probe | 기대 검사 | 상태 | 사유 |
|---|---|---|---|
| P4 tool_calls | `tool_calls >= 1` | **미측정** | 서버 교체/종료로 실행 전 중단 |
| P5 tool finish | `finish_reason == "tool_calls"` | **미측정** | 〃 |
| arguments JSON | `tool_calls[0].function.arguments` 파싱 | **미측정** | 〃 |
| 코드 생성 | `fib(n)` 반복 DP 함수 출력 | **미측정** | 〃 |
| JSON 지시 준수 | 키 `model`/`concurrency`만 출력 | **미측정** | 〃 |
| 추론(산술) | 5×1024 tok / 50 tok/s = 102.4s 설명 | **미측정** | 〃 |
| `/tokenize` | 15,360 토큰 보정 | **미측정** | smoke 모드도 실행 전 중단 |

### 왜 중단됐나

1. 요청 구성(32768/util 0.90)과 20480은 KV 검사에서 기동 거부 `raw/vllm-startup-fail.log:83`, `raw/vllm-startup-20480.log:83`.
2. 20064/util 0.90이 유일하게 healthy가 됐지만 `Maximum concurrency ... 1.00x` `raw/vllm-20064-healthy.log:60`라 5×15K 측정이 불가능한 상태였다.
3. 그 직후 부모 지시 #275가 `16384`/`--kv-cache-dtype fp8`/`0.95` 1회 시도를 지시했고, 이는 모델 로드 전 `util 0.95 > free 14.8 GiB`로 실패했다 `raw/vllm-startup-16384-fp8kv.log:57`. 지시는 "health 실패 시 더 낮추지 말고 BLOCKED"였으므로 20064로 되돌아가 probe를 실행하는 것도 하지 않았다.
4. 결과적으로 chat completion을 한 번도 보내지 못했다.

---

## 3. 다음 run에서 실행할 명령 (이번에는 미실행)

```bat
python .opencode\state\ornith-iquest-r2\w2\bench_ornith.py ^
  --outdir docs\research\2026-12-ornith-iquest\experiments\ornith\raw ^
  --mode tool
python .opencode\state\ornith-iquest-r2\w2\bench_ornith.py ^
  --outdir docs\research\2026-12-ornith-iquest\experiments\ornith\raw ^
  --mode quality
```

- `tool` 모드는 `read_file` 함수 1개를 주고 "Call the tool now" 프롬프트로 `tool_calls`, `finish_reason`, arguments JSON을 검사해 `raw/tool-probe.json`을 남긴다.
- `quality` 모드는 코드/JSON/추론 3개 probe를 `raw/quality-probes.json`에 남긴다.
- 두 파일 모두 **현재 존재하지 않는다**. 생성됐다고 쓰지 않는다.

---

## 4. 판정

- Ornith의 품질·tool_calls 적합성: **BLOCKED (미측정)**.
- tool parser 인자 수용은 확인했으나 conformance는 **미확인**.
- 이 문서에는 품질 점수, pass rate, tool_calls 성공률이 없다. 측정하지 않았기 때문이다.

## 5. 원자료

- `raw/vllm-20064-healthy.log:8,114` — parser 인자, `/v1/models`
- `raw/model-config.json` — 모델 config
- `raw/vllm-startup-fail.log:83`, `raw/vllm-startup-20480.log:83` — 기동 거부
- `raw/vllm-startup-16384-fp8kv.log:57` — 지시 #275 시도 실패
- `raw/health-poll-ornith.log` — healthy 시각
