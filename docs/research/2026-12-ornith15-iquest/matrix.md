# matrix — G01~G13 config / rep / 중단 조건

- task **w1b**, run `run_inst_af82cb368efc40538611_68`, 2026-12-07 KST
- 공통: 5동시(5×15K), counted **15,306**, `max_tokens=1024`, `temperature=0`, prefix cache on, localhost 전용, `infra/*` 불변.
- 예산: 16,311 MiB. util 0.90 = 14.33 GiB, 0.87 = 13.86 GiB, 0.80 = 12.74 GiB `계산`.
- KV(5×15,306) `계산`: Ornith 32 KiB/token → bf16 2.34 / fp8 1.17 GiB, IQuest 112 KiB/token → bf16 8.17 / fp8 4.09 GiB.

## 1. G01~G13

| G | 모델 | 엔진 이미지 | ctx | seqs | batched | util | KV | 옵션 | 포트 | rep | 예상 |
|---|---|---|---|---:|---:|---:|---|---|---|---:|---|
| G01 | Ornith-1.5-9B-NVFP4 (8.24 GiB) | vllm v0.20.2 | 16384 | 5 | 8192 | 0.90 | fp8 | `qwen3_xml` | 18011 | **3** | 로드 시 KV 1.17 GiB, TTFT 28s급 |
| G02 | 동일 NVFP4 | v0.20.2 | 16384 | 5 | 8192 | **0.80** | fp8 | 동일 | 18011 | **3** | free 개선, TTFT 악화 가능 |
| G03 | 동일 NVFP4 | v0.20.2 | **32768** | 5 | 8192 | 0.90 | fp8 | 동일 | 18011 | 1 | fp8 KV 2.34 GiB, 예산 내 |
| G04 | 동일 NVFP4 | **v0.19.1** | 16384 | 5 | 8192 | 0.90 | fp8 | 동일 | 18011 | 1 | modelopt 미지원이면 BLOCKED |
| G05 | Ornith-1.5-9B BF16 (18.00 GiB) | v0.20.2 | 16384 | 5 | 8192 | 0.90 | fp8 | 동일 | 18011 | 1 | **OOM 예상** |
| G06 | IQuest-14B-int4 (9.69 GiB) | v0.20.2 | 16384 | 5 | 8192 | 0.87 | fp8 | `qwen3_coder`, auto-tool | 18012 | **3** | 로드 8–9 GiB, TTFT 57.8s급 |
| G07 | 동일 int4 | v0.20.2 | 16384 | 5 | **4096** | 0.87 | fp8 | 동일 | 18012 | **3** | preempt 감소 |
| G08 | IQuest-14B BF16 (26.91 GiB) | v0.20.2 | 16384 | 5 | 8192 | 0.87 | fp8 | 동일 | 18012 | 1 | **OOM 예상** |
| G09 | 동일 int4 | v0.19.1 | 16384 | 5 | 8192 | 0.87 | fp8 | 동일 | 18012 | 1 | r3 재현(회귀) |
| G10 | Ornith NVFP4 | sglang v0.5.9 | 16384 | 5 | — | 0.90 | auto | 기본 | 18013 | 1 | 미지원 시 BLOCKED |
| G11 | IQuest int4 | sglang v0.5.9 | 16384 | 5 | — | 0.87 | auto | 기본 | 18013 | 1 | 미지원 시 BLOCKED |
| G12 | Ornith NVFP4 + DFlash draft (2.41 GiB) | v0.20.2 | 16384 | 5 | 8192 | 0.90 | fp8 | speculative | 18011 | 1 | API 미확인 시 BLOCKED |
| G13 | Ornith GGUF Q4_K_M (5.38 GiB) | v0.20.2 | 16384 | 5 | 8192 | 0.90 | fp8 | GGUF loader | 18011 | 1 | 미지원 시 BLOCKED |

rep 합계: 3×4 + 1×9 = **21 measurement runs**.

1 rep 허용 사유: G03(상한 탐색), G04/G10/G11(엔진 지원 스모크), G05/G08(OOM 배제), G09(r3 회귀 대조), G12/G13(자산 탐색).

## 2. 중단 조건

| # | 조건 | 탐지 | 조치 |
|---|---|---|---|
| S1 | CUDA OOM / 기동 실패 | 로그 `OutOfMemoryError`, 프로세스 exit | down→start, G `blocked(OOM)` |
| S2 | HTTP 400 (context) | 응답 400 + `maximum context length` | counted 15,200으로 1회 재시도, 재발 시 중단 |
| S3 | 품질 실패 | tool_calls 없음/JSON 파싱 실패/coding 12문항 중 <10 | 그 config 탈락, rep 추가 금지 |
| S4 | 5동시 성공 <5/5 | rep success < 5 | 그 rep 폐기, 2 rep 연속이면 G `failed` |
| S5 | vLLM 2개 (A안 위반) | `docker ps` count > 1 | 전체 중단, 실험 정리 |
| S6 | free 0 MiB / 드라이버 오류 | nvidia-smi CSV 0 또는 오류 | 즉시 down→start |
| S7 | 프로덕션 복구 실패 | healthy 5분 초과 | 복구 최우선, 실패면 `blocked` 보고 |

free < 1 GiB는 중단이 아니라 **D01 FAIL** 조건이다. OOM/HTTP 400은 재시도 1회까지만, 품질 실패는 재시도 없이 탈락.
