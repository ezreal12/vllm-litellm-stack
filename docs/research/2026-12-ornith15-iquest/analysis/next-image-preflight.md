# next-image-preflight: G05~G08 이미지·GPU·디스크 사전 확인

- 작성: 2026-12-09, [task w1] wave 1, run `run_inst_af82cb368efc40538611_86`
- 성격: 읽기 전용 확인만 했다. `docker pull/run/stop/start/compose`·모델 다운로드·추론·git 조작 없음.
- 실행한 확인: `docker ps`, `docker images`, `nvidia-smi --query-gpu=name,memory.total,memory.used,memory.free --format=csv`, `powershell Get-PSDrive C`.
- 비밀 값: 이번 확인에서 다루지 않음(출력 없음).

## 1. 대상 이미지

| 이미지 | 로컬 존재(YES/NO) | 태그 | 크기 | 근거 |
|---|---|---|---|---|
| `vllm/vllm-openai:v0.19.1` | YES | v0.19.1 | 32.4GB | `docker images` 출력: `vllm/vllm-openai:v0.19.1 2622f38a0aa6 32.4GB` |
| `vllm/vllm-openai:v0.20.2` | NO | 없음 | 없음 | `docker images` 목록에 v0.20.2 없음(vLLM은 v0.19.1·v0.11.0만 존재) |
| `lmsysorg/sglang:v0.5.9` | NO | 없음 | 없음 | `docker images` 목록에 `lmsysorg/sglang` 없음(SGLang 로컬 태그 0개) |

3개 중 로컬 존재는 1개(vLLM v0.19.1)이고, SGLang v0.5.9와 vLLM v0.20.2는 없다.

## 2. GPU

`nvidia-smi` (query: name, memory.total, memory.used, memory.free):

- NVIDIA GeForce RTX 5060 Ti — total 16,311 MiB, **used 15,379 MiB, free 672 MiB**.

## 3. 디스크

`powershell Get-PSDrive C`:

- C: — **free 464.4 GB** (used 1,397.6 GB).

## 4. vLLM 실행 컨테이너

`docker ps` 기준 vLLM 컨테이너는 **1개**: `local-llm-vllm` (`vllm/vllm-openai:v0.11.0`, Up 2 hours (healthy)).
그 외 실행 중(참고): `local-llm-litellm`, `local-llm-prometheus`, `omb`, `caddy` — 총 5개.

## 5. G05~G08 재개 판정

1. **G05·G06 (SGLang v0.5.9): 재개 불가** — `lmsysorg/sglang:v0.5.9` 로컬 없음.
2. **G07·G08 (vLLM v0.19.1 vs v0.20.2): 재개 불가** — `vllm/vllm-openai:v0.20.2` 로컬 없음(v0.19.1 arm만 존재).
3. **공통: 재개 불가** — 이미지 3개 중 1개만 확보 상태이고 이번 task는 pull 금지이므로, 이미지 확보(`docker save`→`docker load` 등) 전까지 G05~G08 모두 재개할 수 없다. 현재 GPU free 672 MiB도 측정 여유가 없다.
