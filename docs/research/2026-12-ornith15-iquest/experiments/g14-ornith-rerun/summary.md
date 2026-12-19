# g14-ornith-rerun 3-rep 집계 요약 (b4096 / util 0.85)

- 집계: `s4-compose.py` 를 `python -c` + `exec(compile(...))` 로 실행 (BENCH 경로만 실제 `local_llm\.opencode\state\ornith15-iquest\bench_5x15k_fix.py` 로 치환; 원본 스크립트·rep JSON 수정 없음).
- 산출물: `metrics/g14-ornith-b4096-u085-r3.json` (runs[] = rep0·rep1·rep2 3개, aggregate = 하네스 자체 `aggregate()`).
- 모델: `ornith-ai/Ornith-1.5-9B` bnb NF4, 5동시, shared 15,340, max_tokens 1,024.
- 참고: 각 rep 는 개별 `--reps 1` 호출이었으므로 r3.json 의 `rep`/`source_label` 필드는 3개 run 모두 `0` 으로 기록된다. runs[] 순서는 `source_jsons` 순서(rep0, rep1, rep2)와 같고 cache_state 는 cold/warm/warm 이다.

## 3-rep 표

| rep | cache | success | output p95 | ttft p95 (ms) | free MiB | D01 strict | D01 harness |
|---|---|---|---|---|---|---|---|
| r0 (rep0) | cold | 5/5 (1.000) | 969.0 | 1,532.3 | 2,157 | FAIL | FAIL |
| r1 (rep1) | warm | 5/5 (1.000) | 633.6 | 1,638.3 | 2,175 | FAIL | FAIL |
| r2 (rep2) | warm | 5/5 (1.000) | 1,023.0 | 1,611.0 | 2,175 | PASS | PASS |

- strict 기준(`s4-compose.py`): 동시성 ≥5 · prompt p50 ≥14,592 · output p95 ≥972 · success ≥0.999 · TTFT p95 ≤25,000 ms · free ≥1,024 MiB.
- harness 기준(`bench_5x15k_fix.py` d01): output p95 ≥ 1,024×0.95(=972.8), 나머지는 strict 와 동일.

### Aggregate

- `aggregate.d01_all_reps_pass` = **false**
- `d01_all_reps_pass_strict` = **false**

추가 aggregate(r3.json): reps 3, streams/success 15/15, success_rate 1.0, ttft p95 1,532.3~1,638.3 ms, vram_free_min 2,157 MiB, preempt 0, waiting peak 0.

## 실패 축 (rep별)

- **r0 (cold)**: output p95 969.0 < 972 (strict FAIL, harness FAIL). finish_reason `{stop:4, length:1}`. 나머지 축(prompt·success·ttft·free)은 PASS.
- **r1 (warm)**: output p95 633.6 < 972 (strict FAIL, harness FAIL). finish_reason `{stop:5}` — 5개 스트림 모두 stop 으로 조기 종료. 나머지 축은 PASS.
- **r2 (warm)**: 실패 축 없음 (모든 축 PASS). finish_reason `{stop:3, length:2}`.
- 공통: free(2,157~2,175 MiB), TTFT p95, success(15/15)는 3 rep 모두 D01 기준을 만족한다. FAIL 원인은 output 축에 한정된다.

## s4-compose.py 실행 출력 (보존)

```text
wrote C:\Users\<user>\Desktop\work\<workspace>\docs\research\2026-12-ornith15-iquest\experiments\g14-ornith-rerun\metrics\g14-ornith-b4096-u085-r3.json
aggregate.d01_all_reps_pass = False
d01_all_reps_pass_strict   = False
0 cold prompt=15340.0 out95=969.0 succ=1.000 ttft95=1532.3 free=2157.0 strict=False harness=False finish={'stop': 4, 'length': 1}
0 warm prompt=15340.0 out95=633.6 succ=1.000 ttft95=1638.3 free=2175.0 strict=False harness=False finish={'stop': 5}
0 warm prompt=15340.0 out95=1023.0 succ=1.000 ttft95=1611.0 free=2175.0 strict=True harness=True finish={'stop': 3, 'length': 2}
```
