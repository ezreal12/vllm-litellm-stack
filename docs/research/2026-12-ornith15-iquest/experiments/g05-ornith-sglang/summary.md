# G05 — SGLang v0.5.9 + Ornith-1.5-9B (**BLOCKED: 이미지 pull 불가**)

- run: `run_inst_af82cb368efc40538611_68`, task `w3` (wave 3), 측정일 2026-12-07 KST
- 상태: **BLOCKED — 측정 0/3 reps**. 필수 이미지 부재(`lmsysorg/sglang:v0.5.9` / `vllm/vllm-openai:v0.20.2`). 수치를 합성하지 않았다.
- A안: 실험 컨테이너 기동 0회. 프로덕션 stop은 이미지 pull 재시도(#290)에서 1회, 복구 완료(vLLM 1개, healthy, `/health` 200).

## 계획 config (미실행)

| 항목 | 값 |
|---|---|
| 엔진 | `lmsysorg/sglang:v0.5.9` (요구 >=0.5.9) |
| 모델 | `ornith-ai/Ornith-1.5-9B` (BF16, `Qwen3_5ForConditionalGeneration`) |
| context | 16384 |
| mem-fraction-static | **0.90 primary**, 0.85 대조 |
| parser | `--tool-call-parser qwen3_coder`, `--reasoning-parser qwen3` |
| 포트 | 18013 |
| 부하 | 5동시 × 15,306 counted × 1,024 out, **shared 3 reps primary + unique 3 reps 가능 시** (지시 #288) |
| config snapshot | `raw/compose-exp-090.yml`, `raw/compose-exp-085.yml` |

## RadixAttention 비교 계획

- primary: shared prefix 3 reps (prefix cache hit로 prefill 절감) — ITL/TTFT/전체 tok/s 확인.
- secondary: unique prefix 3 reps (매 요청 prefix 상이 → 캐시 무효) — shared 대비 TTFT/prefill 차이를 RadixAttention 효과로 귀속.
- 두 모드 모두 동일 ctx/부하/시간창에서 실행해 엔진 내 비교가 되도록 한다.
- SGLang은 vLLM `/tokenize`·`/metrics` 스키마가 달라 harness의 `--vllm-base-url` 경로를 SGLang에 맞춰야 한다(실행 전 확인 항목).


## 시도 원문 (verbatim)

```
A0 docker manifest inspect vllm/vllm-openai:v0.20.2  -> exit 0
A0 docker manifest inspect lmsysorg/sglang:v0.5.9     -> exit 0
A1 docker pull vllm/vllm-openai:v0.20.2
   error getting credentials - err: exit status 1, out: `A specified logon session does not exist. It may already have been terminated.`
A2 docker pull lmsysorg/sglang:v0.5.9                 -> 동일 오류
A3 docker pull hello-world                            -> 동일 오류
A4 docker-credential-desktop list                    -> 동일 오류
A5 DOCKER_CONFIG=<scope>/dockerconfig {"auths":{}} + docker --config ... pull hello-world -> 동일 오류
A6 config {"auths":{},"credsStore":""} + docker --config ... pull hello-world -> 동일 오류
A7 docker --context default pull hello-world          -> 동일 오류
A8 docker stop local-llm-vllm -> docker desktop restart -> docker start local-llm-vllm
   (healthy 5s, /health 200) -> docker pull vllm/vllm-openai:v0.20.2 -> 동일 오류
```

## 원인

- `%USERPROFILE%\.docker\config.json` 의 `"credsStore": "desktop"` → 이 비대화형 세션에서 `docker-credential-desktop` 이 Windows Credential Manager 에 접근하지 못해 pull 이 registry 요청 전에 중단된다. A3(hello-world)와 A4가 특정 이미지/레지스트리 문제가 아님을 보여준다.
- 디스크 여유 502,471,430,144 B(약 468 GiB), manifest inspect 200 → 디스크·네트워크·이미지 존재 문제 아님.
- 수정에 필요한 사용자 전역 파일(`~/.docker/config.json` 의 credsStore 제거)과 대화형 재로그인은 w3 write_scope 밖이므로 직접 수정하지 않았다.



## 프로덕션 복구 상태 (A안 종료 확인)

| 항목 | 값 |
|---|---|
| `local-llm-vllm` | Up (healthy), `vllm/vllm-openai:v0.11.0` |
| `/health` (127.0.0.1:18000) | 200 |
| vLLM 컨테이너 수 | 1 (≤1 충족, 동시 2개 0회) |
| GPU used / free / total | 15,435 / 616 / 16,311 MiB |
| 실험 컨테이너 기동 횟수 | 0 |

- A안: pull 재시도 절차에서 프로덕션 stop 1회 → Docker Desktop 재기동 → 즉시 start, healthy 5s, `/health`=200. litellm/prometheus/omb/caddy 도 재기동 후 Up 확인.
- 원자료: `.opencode/state/ornith15-iquest/logs/w3-post-recovery-ps.txt`, `w3-post-recovery-health.txt`, `w3-post-recovery-nvidia-smi.csv`, `pre-restart-ps.txt`



## D01 표 (측정 불가)

| check | 기준 | 결과 | 판정 |
|---|---|---:|---|
| concurrency | ≥5 | N/A | NOT MEASURED |
| prompt_tokens | ≥14,592 | N/A | NOT MEASURED |
| output_tokens p95 | ≥972 | N/A | NOT MEASURED |
| success | ≥0.999 | N/A | NOT MEASURED |
| ttft p95 | ≤25,000 ms | N/A | NOT MEASURED |
| free_mib | ≥1,024 | N/A | NOT MEASURED |

**overall = BLOCKED** (이미지 부재로 측정 0회. 수치를 합성하지 않았다.)



## 다음 단계 (이미지 확보 후)

1. 대화형 로그온 세션에서 `docker pull vllm/vllm-openai:v0.20.2` / `docker pull lmsysorg/sglang:v0.5.9` 1회 실행(또는 `docker login` 후 재시도).
2. 다른 PC에서 `docker save` → 이 PC에서 `docker load` 로 반입.
3. 소유자 승인 후 `~/.docker/config.json` 의 `"credsStore": "desktop"` 제거(또는 Desktop 재로그인) — write_scope 밖이라 w3에서 수행하지 않음.
4. 이미지 확보 후에도 bring-up gate 필요: SGLang 의 `qwen3_5`(Ornith) / `iquestcoder`(IQuest) 아키텍처 지원, bnb / compressed-tensors 로딩, `--tool-call-parser qwen3_coder` 이름 확인. 실패 시 해당 G를 `blocked(OOM/unsupported)`로 별도 기록.


## 특이 리스크

- SGLang v0.5.9의 `qwen3_5` 아키텍처 지원 **미확인**(preflight R3).
- SGLang에서 bitsandbytes on-the-fly 양자화 로딩 경로 미확인(지원 시에도 속도 손실 가능).
- `--tool-call-parser qwen3_coder` / `--reasoning-parser qwen3` 플래그명은 v0.5.9에서 실측 확인 필요.


## 산출물

- `raw/pull-attempt.log` — 시도 원문(A0~A8)
- `raw/compose-exp*.yml` — 계획 config snapshot (미실행 명시)
- `metrics/blocked.json` — 상태·시도·복구·D01 요약(JSON)
- `metrics/nvidia-smi.csv` — 복구 시점 GPU 스냅샷(측정 중 샘플 아님)
- `summary.md` — 본 문서
- 공통: `.opencode/state/ornith15-iquest/logs/`

