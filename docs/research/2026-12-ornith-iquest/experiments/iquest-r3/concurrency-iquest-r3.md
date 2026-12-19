# IQuest-Coder-V1-14B-Instruct 5×15K 동시성 — r3 / w2 (2026-12-04, A안 직렬)

- Task `w2` (wave 2, profile write), run `run_inst_af82cb368efc40538611_67`; 선행 `w1`(Ornith r3) done·프로덕션 healthy 복구 후 실행.
- 요청: IQuest 5×15K D01을 **batch/util 튜닝**으로 재시도. `vllm/v0.19.1`, int4 compressed-tensors(9.7 GB), `--kv-cache-dtype fp8`, `--max-model-len 16384`, `--max-num-seqs 5`, `--max-num-batched-tokens 8192`(필요 시 16384 1회), `--gpu-memory-utilization 0.87`(free ≥1 GiB 목표), prefix caching, auto tool choice `qwen3_coder`, `127.0.0.1:18004`.
- A안: GPU에는 한 번에 vLLM 1개. 프로덕션 `local-llm-vllm`을 `docker stop`/`docker start`로만 내리고 올렸고, 프로덕션 compose/.env는 읽거나 수정하지 않았다. 임시 project `iquest-r3`만 사용. 자식 Run 없음.
- 표기: `[raw/...]`=이 디렉터리 `raw/`의 원자료, `[CMD]`=이 작업에서 실행한 명령 출력, `[URL]`=공식 문서, `계산`=산술, `미확인`=근거 없음.

**결론 먼저: 5×15K 5동시는 3회 모두 5/5로 완료됐다(용량 PASS). 그러나 TTFT p95 ≈ 57.8–58.1 s로 D01(≤25 s) FAIL, free min 170–188 MiB로 free ≥1 GiB FAIL. batched-tokens 16384 1회는 TTFT p95 207 s로 더 나빠졌다. 프로덕션은 healthy로 복구됐다.**

---

## 1. 실험 구성

| 항목 | 값 | 근거 |
|---|---|---|
| GPU | NVIDIA GeForce RTX 5060 Ti, 16,311 MiB | `[raw/00-preflight.txt]`, `[raw/41-prod-final-r3b.txt]` |
| 이미지 | `vllm/vllm-openai:v0.19.1` (ID `2622f38a0aa6`) | `[raw/00-preflight.txt]` (`docker images`), `[raw/10-compose-up-r3.log]` |
| 모델 | `xhxlb/IQuest-Coder-V1-14B-Instruct-int4`, compressed-tensors W4A16 group128, 디스크 9.7 GB | `[CMD] docker run ... du -sh /models/IQuest-Coder-V1-14B-Instruct-int4` → `9.7G`; `[URL] https://huggingface.co/xhxlb/IQuest-Coder-V1-14B-Instruct-int4` |
| base 모델 | `IQuestLab/IQuest-Coder-V1-14B-Instruct` | `[URL] https://huggingface.co/IQuestLab/IQuest-Coder-V1-14B-Instruct` |
| vLLM args | `--max-model-len 16384 --max-num-seqs 5 --max-num-batched-tokens 8192 --gpu-memory-utilization 0.87 --quantization compressed-tensors --kv-cache-dtype fp8 --enable-prefix-caching --enable-auto-tool-choice --tool-call-parser qwen3_coder` | `[raw/vllm-startup-r3.log]` `non-default args`; `[URL] https://docs.vllm.ai/en/latest/configuration/engine_args.html` |
| 포트 | `127.0.0.1:18004:8000` (localhost only, API key 없음) | `[raw/10-compose-up-r3.log]`, compose 원문 `.opencode/state/ornith-iquest-r3/w2/compose-exp-iquest-r3.yml` |
| attention backend | `FLASHINFER` | `[raw/vllm-startup-r3.log]` `Using FLASHINFER attention backend ...` |
| 기동 | healthy t=81 s, `/health=200` | `[raw/health-poll-r3.log]` |

> 4-bit 체크포인트는 커뮤니티 양자화(`xhxlb`)이며 공식 IQuestLab 배포가 아니다. 공식 4-bit 유무·정확도 보증은 **미확인**.

---

## 2. A안 전이 (프로덕션 stop → 실험 → 복구)

| 시각(KST) | 사건 | vLLM running | VRAM used/free (MiB) | 근거 |
|---|---|---|---:|---|
| 09:47:28 | BEFORE: 프로덕션 `local-llm-vllm` healthy, `/health=200` | 1(prod) | 15,136 / 915 | `[raw/00-preflight.txt]` |
| 09:50:19 | `docker stop local-llm-vllm` | 0 | 337 / 15,714 | `[raw/01-stop-prod.txt]` |
| 09:50:38 | `docker compose -p iquest-r3 ... up -d` | 1(exp) | – | `[raw/10-compose-up-r3.log]` |
| 09:52:02 | int4 healthy (t=81 s), KV 4.17 GiB / 78,048 tokens | 1(exp) | 13,963 / 2,088 (idle) | `[raw/health-poll-r3.log]`, `[raw/vllm-startup-r3.log]` |
| 09:54:57–10:01:27 | 5동시 ×3회 (15,3xx × 1,024) | 1(exp) | max 15,881 / min 170 | `[raw/perf-c5-r1..r3.json]` |
| 10:03:29 | 실험 teardown + `docker start local-llm-vllm` | 1(prod) | 302 / 15,749 | `[raw/30-teardown-restore.txt]` |
| 10:04:05 | 프로덕션 healthy(t=30 s), `/health=200` | 1(prod) | 15,109 / 942 | `[raw/prod-restore-health-r3.log]`, `[raw/31-prod-final.txt]` |
| 10:06:14 | (b16384 1회) 프로덕션 stop + 실험 up | 1(exp) | 301 / 15,750 | `[raw/b16384/00-cycle.txt]` |
| 10:07:47 | b16384 healthy(t=81 s), KV 2.67 GiB / 49,952 tokens | 1(exp) | – | `[raw/b16384/health-poll-b16384.log]`, `[raw/b16384/vllm-startup-b16384.log]` |
| 10:08:28–10:12:34 | b16384 5동시 1회 | 1(exp) | max 15,993 / min 58 | `[raw/b16384/perf-c5-r1.json]` |
| 10:13:07 | 실험 teardown + 프로덕션 `docker start` | 1(prod) | – | `[raw/b16384/40-teardown-restore.txt]` |
| 10:13:27 | 프로덕션 healthy(t=20 s), `/health=200` | 1(prod) | 15,094 / 957 | `[raw/prod-restore-health-r3b.log]`, `[raw/41-prod-final-r3b.txt]` |

- 실험 중 running vLLM은 항상 0 또는 1개였다. 두 cycle 모두 종료 후 프로덕션을 재기동했고 `healthy`/`/health=200`을 확인했다 `[raw/31-prod-final.txt]`, `[raw/41-prod-final-r3b.txt]`.
- 최종 상태: `local-llm-vllm | Up (healthy)`, `/health=200`, 15,094/957 MiB `[raw/41-prod-final-r3b.txt]`.

---

## 3. 기동·KV 용량 (batch 크기가 KV pool을 바꾼다)

| 구성 | Model loading | Available KV | GPU KV tokens | max concurrency | 근거 |
|---|---:|---:|---:|---:|---|
| batched **8192**, util 0.87, len 16384 | 8.1 GiB | **4.17 GiB** | **78,048** | **4.76x @16,384** | `[raw/vllm-startup-r3.log]` |
| batched **16384**, util 0.87, len 16384 | 8.1 GiB | 2.67 GiB | 49,952 | 3.05x @16,384 | `[raw/b16384/vllm-startup-b16384.log]` |

- 같은 util 0.87인데 batched 16384는 KV pool이 4.17 → 2.67 GiB로 줄었다. vLLM 로그가 CUDA graph memory profiling이 batch 크기에 따라 더 많은 메모리를 예약한다고 경고한다 `[raw/vllm-startup-r3.log]` (`VLLM_MEMORY_PROFILER_ESTIMATE_CUDAGRAPHS` 안내).
- 8192에서 5×(15,337+1,024)=81,805 토큰 > 78,048 토큰 → **4.8% 초과** `계산`. 그래서 매 rep preemption 1회가 발생했다(§5).
- 16384에서는 49,952 토큰 < 81,805 토큰이지만, 스케줄러가 동시 running을 3으로 제한하고 나머지를 waiting에 두어 preemption 없이 순차 처리했다(§6).

---

## 4. 5동시 ×3회 결과 (batched 8192, 정본)

프로파일: 프롬프트 15,306 토큰(`/tokenize` 기준) → 실제 `usage.prompt_tokens` **15,337**(rep1)·**15,335**(rep2/3), 출력 `max_tokens=1024`, temperature 0, 5요청 동시 시작.

| 지표 | rep1 | rep2 | rep3 | 근거 |
|---|---:|---:|---:|---|
| 성공 | **5/5** | **5/5** | **5/5** | `[raw/perf-c5-r1.json]` … |
| prompt tokens(usage) | 15,337 ×5 | 15,335 ×5 | 15,335 ×5 | 〃 |
| completion tokens | 1,024 ×5 (총 5,120) | 1,024×4 + 1,004 (총 5,100) | 1,024×4 + 957 (총 5,053) | 〃 (`finish=length` 4, `stop` 1) |
| TTFT p50 | 38,726.6 ms | 38,535.6 ms | 38,413.3 ms | 〃 |
| **TTFT p95** | **58,057.5 ms** | **57,829.4 ms** | **57,799.4 ms** | 〃 |
| TTFT min / max | 13,615.2 / 59,736.2 ms | 13,519.9 / 59,501.0 ms | 13,359.9 / 59,484.6 ms | 〃 |
| ITL p50 / p95 | 29.20 / 32.75 ms | 29.19 / 32.56 ms | 29.21 / 32.70 ms | 〃 |
| ITL max | 23,960.3 ms | 23,318.0 ms | 23,907.9 ms | 〃 (preempt 재계산 stall 1회) |
| 스트림당 tok/s p50 | 11.01 | 11.05 | 11.04 | 〃 (TTFT 포함) |
| 전체 tok/s (wall) | 46.80 | 46.95 | 46.97 | 〃 |
| wall | 109.40 s | 108.63 s | 107.58 s | 〃 |
| KV max | 0.9996 | 1.0000 | 1.0000 | `[raw/metrics-c5-r1..r3.json]` |
| waiting max / running max | 3 / 5 | 3 / 5 | 3 / 5 | 〃 |
| **preempt (누적)** | **1** | **2** (+1) | **3** (+1) | `[raw/metrics-c5-r1..r3.json]` `vllm:num_preemptions_total` |
| VRAM used max | 15,881 MiB | 15,863 MiB | 15,881 MiB | `[raw/nvidia-smi-c5-r1..r3.csv]` |
| **VRAM free min / 10 s 후** | **170 / 188 MiB** | **188 / 188 MiB** | **170 / 188 MiB** | 〃 |

정합성 `계산`: 5요청이 동시에 KV에 상주하려면 5×16,361=81,805 토큰이 필요하고 풀은 78,048 토큰이다. 초과분 3,757토큰(4.8%) 때문에 매 rep 정확히 preemption 1회가 발생했고, 로그도 `Running 5/Waiting 0` 뒤 `Running 4/Waiting 1`로 한 요청이 재큐잉되는 패턴을 보인다 `[raw/vllm-run-r3.log]`.

> 참고: 1차 시도(프롬프트 counted 15,352)는 chat template 오버헤드 9토큰 때문에 `15,361 + 1,024 = 16,385 > 16,384`로 **5/5 모두 HTTP 400**이었다. 0/5 사실은 `[raw/client.log]`의 09:53:15–09:54:04 줄에 남아 있으나, 400 오류 본문 JSON은 재측정이 `perf-c5-r1..r3.json`을 덮어써 보존되지 않았다(콘솔 관측). 이후 counted 15,306으로 낮춰 재측정했다. D01 15,360을 정확히 맞추려면 counted 약 15,329가 상한이며, 이번 측정은 그보다 23토큰(0.15%) 가볍다 — 즉 TTFT FAIL은 보수적이다(더 무거웠다면 더 나빴을 것).

---

## 5. D01 대조

D01 = 5동시, 프롬프트 p95 15,360, 출력 p95 1,024, TTFT p95 ≤25,000 ms (`docs/JOURNAL.md:384`).

| 항목 | 요구 | 측정(3회 범위) | 판정 |
|---|---:|---:|---|
| 동시성 | 5 | 5 (running max 5) | **PASS** |
| 프롬프트 p95 | 15,360 | 15,335–15,337 (-0.15%) | **PASS(근사)** — 16,384 한도+template 오버헤드 때문 |
| 출력 p95 | 1,024 | 1,024 (2개 스트림은 1,004/957에서 stop) | **PASS** |
| 성공률 | 5/5 | 15/15 (3회) | **PASS** |
| **TTFT p95** | ≤25,000 ms | **57,799–58,058 ms** | **FAIL (2.31–2.32×)** |
| **free** | ≥1 GiB | **170–188 MiB** | **FAIL** |
| preempt | (참고) | 1회/rep | 참고 |

---

## 6. 왜 TTFT가 25 s를 못 넘나 (관측 기반)

1. prefill 처리량은 `Avg prompt throughput: 1530.2–1530.3 tokens/s`로 고정돼 있다 `[raw/vllm-run-r3.log]`. 5×15,335 ≈ 76,675 토큰 / 1530 ≈ **50.1 s** `계산`가 prefill 하한이다. batched 8192로 올려도 이 처리량은 prior r2의 2048(1534 tok/s)과 사실상 같다 — 병목은 GPU prefill 연산이지 scheduler chunk 크기가 아니다.
2. 그 위에 KV 초과(4.8%)로 인한 preemption 1회/rep + 재계산이 더해져 p95가 **57.8 s**가 됐다. prior r2(util 0.90, batched 2048, KV 101,232, preempt 0)의 53.9 s보다 오히려 나쁘다.
3. util 0.87은 free ≥1 GiB를 노렸지만, 부하 중 free min은 170–188 MiB였다. idle free 2,088 MiB와 달리 부하 시 WDDM 데스크톱 공유·CUDA graph·activation이 겹쳐 1 GiB를 지키지 못했다.

즉 **batch/util 조합으로는 D01 TTFT를 달성할 수 없다.** 25 s를 위해서는 prefill 처리량을 약 2.3× 올리거나(더 강한 GPU/더 작은 모델), 5요청 prefill을 더 잘 병렬화하는 엔진/커널이 필요하다(미확인).

---

## 7. batched-tokens 16384 1회 시험

지시된 "필요 시 16384 1회"를 수행했다. 동일 util 0.87·len 16384에서 batched만 16384로 올렸다.

| 지표 | 값 | 근거 |
|---|---:|---|
| 성공 | 5/5 | `[raw/b16384/perf-c5-r1.json]` |
| TTFT p50 / p95 | 112,460.3 / **207,462.5 ms** | 〃 |
| TTFT min / max | 70,322.8 / 210,997.9 ms | 〃 |
| ITL p50 / p95 | 26.76 / 27.73 ms | 〃 |
| 전체 tok/s | 21.66 | 〃 |
| wall | 236.38 s | 〃 |
| KV max | 0.9805 | `[raw/b16384/metrics-c5-r1.json]` |
| running max / waiting max | **3 / 2** | 〃 |
| preempt (누적) | 0 | 〃 |
| VRAM free min / after | 58 / 73 MiB | `[raw/b16384/nvidia-smi-c5-r1.csv]` |

해석: batched 16384는 CUDA graph 예약 메모리를 늘려 KV pool을 49,952 토큰으로 줄였고, 스케줄러가 동시 running을 3으로 제한해 5요청이 2–3개씩 순차 prefill됐다. preempt는 0이지만 TTFT p95가 207 s로 악화됐다. **16384는 이 워크로드에 불리하다.**

---

## 8. 한계·미확인

1. **양자화 품질 미확인**: 커뮤니티 int4 체크포인트의 정확도 손실은 측정하지 않았다. §tool-quality-r3.md의 12개 프롬프트는 objective check만 통과했고 의미론적 품질·baseline 비교는 BLOCKED다.
2. **fast tokenizer 미확인**: slow tokenizer 경고가 있으며, fast tokenizer 사용 시 TTFT 변화는 미확인.
3. **반복 분산**: 8192는 3회, 16384는 1회. 데스크톱 VRAM 공유가 변하면 free/TTFT가 달라질 수 있다.
4. **D01 프롬프트 정확도**: 16,384 한도 때문에 15,360을 정확히 넣지 못하고 15,335–15,337을 사용했다(0.15% 가벼움). 25 s FAIL 판정에는 영향이 없다(보수적).
5. **API key**: 프로덕션/ litellm은 401이며 키를 읽지 않았다. baseline 비교는 이 이유로 BLOCKED다(`tool-quality-r3.md` §3).

---

## 9. 재현 명령

```bat
:: 1) 실험 compose (프로덕션 compose/.env 미수정)
docker stop local-llm-vllm
docker compose -p iquest-r3 -f .opencode\state\ornith-iquest-r3\w2\compose-exp-iquest-r3.yml up -d
python .opencode\state\ornith-iquest-r3\w2\poll_health.py iquest-r3-vllm 1200 raw\health-poll-r3.log http://127.0.0.1:18004/health

:: 2) 5동시 ×3회 (counted 15,306; actual usage 15,335-15,337)
set IQUEST_LONG=1
python .opencode\state\ornith-iquest-r3\w2\bench_iquest_r3.py --outdir raw --mode perf --concurrency 5 --reps 3 --target-tokens 15336 --max-tokens 1024

:: 3) tool/quality
python .opencode\state\ornith-iquest-r3\w2\bench_iquest_r3.py --outdir raw --mode tool5
python .opencode\state\ornith-iquest-r3\w2\bench_iquest_r3.py --outdir raw --mode quality

:: 4) teardown + 프로덕션 복구
docker compose -p iquest-r3 -f .opencode\state\ornith-iquest-r3\w2\compose-exp-iquest-r3.yml down
docker start local-llm-vllm
python .opencode\state\ornith-iquest-r3\w2\poll_health.py local-llm-vllm 240 raw\prod-restore-health-r3.log http://127.0.0.1:18000/health

:: 5) batched 16384 1회 (별도 compose)
docker compose -p iquest-r3 -f .opencode\state\ornith-iquest-r3\w2\compose-exp-iquest-r3-b16384.yml up -d
python .opencode\state\ornith-iquest-r3\w2\bench_iquest_r3.py --outdir raw\b16384 --mode perf --concurrency 5 --reps 1 --target-tokens 15336 --max-tokens 1024
docker compose -p iquest-r3 -f .opencode\state\ornith-iquest-r3\w2\compose-exp-iquest-r3-b16384.yml down
docker start local-llm-vllm
```

---

## 10. 원자료 인덱스

| 파일 | 내용 |
|---|---|
| `raw/00-preflight.txt` | 실험 전 프로덕션 healthy, docker ps, nvidia-smi, 이미지 |
| `raw/01-stop-prod.txt` | 프로덕션 stop 후 free 15,714 MiB |
| `raw/10-compose-up-r3.log` | experiment compose up |
| `raw/vllm-startup-r3.log` | args, FLASHINFER, model load 8.1 GiB, KV 4.17 GiB/78,048 tok/4.76x |
| `raw/health-poll-r3.log` | healthy t=81 s, `/health=200` |
| `raw/perf-c5-r1.json` … `r3.json` | 5동시 3회 TTFT/ITL/tok/s/KV/VRAM 원자료 |
| `raw/perf-summary.json` | 3회 summary |
| `raw/nvidia-smi-c5-r1..r3.csv` | 1 Hz VRAM/util/temp/power |
| `raw/metrics-c5-r1..r3.json` | `/metrics` 마지막 스크랩 (preempt 1/2/3) |
| `raw/vllm-run-r3.log` | prefill 1530 tok/s, Running/Waiting, KV 99.7%, preempt 패턴 |
| `raw/30-teardown-restore.txt`, `raw/prod-restore-health-r3.log`, `raw/31-prod-final.txt` | 1차 복구 healthy |
| `raw/b16384/vllm-startup-b16384.log` | batched 16384: KV 2.67 GiB/49,952 tok/3.05x |
| `raw/b16384/perf-c5-r1.json` | batched 16384 5동시 1회: TTFT p95 207,462 ms |
| `raw/b16384/40-teardown-restore.txt`, `raw/prod-restore-health-r3b.log`, `raw/41-prod-final-r3b.txt` | 2차(최종) 복구 healthy, `/health=200`, 15,094/957 MiB |
| `raw/32-baseline-access.txt` | baseline 접근 401 (키 열람 금지) |
