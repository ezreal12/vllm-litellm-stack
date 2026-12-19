# H — Stage 2 완료 보고 (ID4–ID10)

- run: `run_inst_af82cb368efc40538611_64`
- task: w7 · wave 9 · profile write
- 작성일: 2026-12-03
- 성격: **2단계 통합 보고**. 각 ID의 명령·원자료 경로·수치·판정·사유·채택 여부를 한 곳에 모은다.
- 판정 권한: PASS/FAIL/BLOCKED는 Verifier-Team-Member가 원자료를 직접 읽고 판정한다. 아래 ID4–ID7 판정은 `.opencode/state/verifier-team-stage2-r1/verify-05~08.md`의 독립 판정을 인용한다. ID8–ID10은 조건부 원자료(`data/stage2/conditional/`)를 이 통합 Task에서 다시 읽어 확인한 값이며, 정식 재판정은 Verifier-Team-Member 몫이다.
- 비밀값: `infra/.env`를 읽거나 출력하지 않았다. API 키 값은 이 문서에 없다. `coder3b_8k.json`의 `command`는 w5a에서 마스킹됐고(재스캔 `remaining_secret_patterns=0`), §5에 조치·권고로 기록했다(값 미기재).
- D01: `5동시, 프롬프트 p95 15,360 토큰, 출력 p95 1,024 토큰, TTFT p95 25초, 5개 모두 동시 생성.` — **변경 없음**.

## 0. 요약 (ID4–ID10)

| ID | 실험 | 수치 결과(핵심) | 판정 | 사유 | 채택 |
|---|---|---|---|---|---|
| 4 | APC 적중률·TTFT (공유 prefix 8k/12k/16k) | 16k cold→warm TTFT p95 **6,415.74 → 241.42 ms (−96.24%)**; warm hits **163,040**; hit ratio **0.9976** | **PASS** | 3조건 충족: hits 증가, warm p95 ≤ 20,000 ms, 개선 ≥ 7% | **유지**(APC 기본 on, 변경 없음) |
| 5 | compaction on/off (16 vs 8) | ON8 입력 토큰 **−39.2%**(fixture 559→340); tool_calls **18/18**; 품질 **10/10 ×3** | **PASS** (ON8) | 계획 규칙이 on16 또는 on8 허용; on8이 4기준 충족. on16은 −5.6%로 10% 미달(공개) | **부분**: tool_calls 수정 코드 채택, 기본 N=**16 유지**, 8은 파일럿 후보 |
| 6 | 5×15k · util 0.70 | 성공 **15/15**; free **3,480 MiB**; KV peak **73.59%**; TTFT p95 **28,698.31 vs 28,666.25 ms**(+0.11%) | **FAIL** (D01 미달) / G3 상대조건 PASS | TTFT p95 28,698 ms > D01 **25,000 ms**. util 0.70은 TTFT를 개선하지 않음 | **미채택**(util 0.90 원복) |
| 7 | 3B/4B 모델 평가 | Coder **3,005 ms / 1.93x / tool_calls 0**; Qwen3 **4,436 ms / 1.31x / 1**; Phi **3,542 ms / 1.64x / 1** (7B cold 5,796 ms) | **PASS** (G4 스크리닝) | boot 3/3, tool_calls 2/3, min TTFT 2,990.76 ≤ 4,636.81 ms. 단 Coder는 tool_calls 0·비상업, Qwen/Phi는 5×15k 동시 적재 실패 | **미채택**(모델 교체 범위 밖) |
| 8 | FP8/NVFP4 커널 스모크 (sm_120) | fp8 KV 부팅, **Triton backend on V1**, health 200, 프롬프트 **3/3 유효** | **PASS** (스모크) | fp8 KV 경로가 실제로 부팅·추론됨. 정확도·TTFT 이득은 미측정 | **미채택**(D03 fp8 KV 기각 유지) |
| 9 | KV 오프로드 | `--kv-offloading-size`·`OffloadingConnector` **없음** | **BLOCKED** | v0.11.0에 "플래그만 켜는" 네이티브 KV 오프로드 경로 부재 | **미채택** |
| 10 | TP=2 / GPU 2장 | GPU **1장**(RTX 5060 Ti) | **BLOCKED** | 두 번째 GPU 부재로 TP=2 기동 불가. 구매·5×32k 결정은 범위 밖 | **미채택** |

요약: **PASS 4 (ID4·5·7·8), FAIL 1 (ID6), BLOCKED 2 (ID9·10), 미판정 0**. ID7은 후보 스크리닝 PASS이며 모델 교체 채택은 아니다.

## 1. ID별 상세

### ID4 — APC 적중률·TTFT

- **명령(요지)**: `python infra\scripts\measure_5stream_v3.py --streams 5 --prompt-tokens {8192,12288,16384} --repeats 3 --cold-reset --out ...` (정확한 3줄은 실행 매니페스트 §ID4)
- **원자료**: `docs/research/2026-12-bottleneck/data/stage2/apc/apc_8192.json`, `apc_12288.json`, `apc_16384.json` (+ `endpoint-probe.json`)
- **수치**:

| 사이즈 | cold TTFT p95 | warm TTFT p95 | 개선 | warm hits Δ | hit ratio | KV peak | 성공 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 8k (8,153 tok) | 2,927.70 ms | 185.44 ms | −93.67% | 81,760 | 0.9962 | 0.0557 | 15/15 |
| 12k (12,221 tok) | 4,559.17 ms | 253.49 ms | −94.44% | 122,400 | 0.9971 | 0.0803 | 15/15 |
| **16k (16,289 tok)** | **6,415.74 ms** | **241.42 ms** | **−96.24%** | **163,040** | **0.9976** | **0.1042** | **15/15** |

- **판정**: **PASS** (G1, `verify-05.md`). 근거: (a) 16k warm p95 241.42 ≤ 20,000 ms, (b) warm hits 163,040 > cold 65,232, (c) 개선 96.24% ≥ 7%. 8k/12k도 같은 방향.
- **사유/한계**: cold 행 hit ratio ~0.798은 5개 동시 스트림 중 1개가 prefill을 끝내면 나머지 4개가 재사용하기 때문이다(4/5). 기존 21.3–21.4 s 베이스라인과 `localhost` 21.3 s 스톨이 겹칠 수 있어 cross-run 비교는 하지 않고 **런 내부 cold→warm**과 절대 20,000 ms로만 판정했다.
- **채택**: APC는 엔진 기본 on. **변경 없음**(`applied_flags.changed_engine_flags=[]`). 서버 원복 확인: `docker compose ps` vllm healthy, `phase2_check.py` 10/10 exit 0.

### ID5 — compaction on/off (16 vs 8)

- **명령(요지)**: 3설정 각각 `run_matrix.py --setting {off,on16,on8} --repeats 3 --out ...` + compose override + `docker cp` + `docker start`; 원복 후 `phase2_check.py`.
- **원자료**: `data/stage2/compaction/matrix_off.json`, `matrix_on16.json`, `matrix_on8.json`, `summary.json`, `unit_toolcall_preserve*.json`, `canary_before_fix.json`, `canary_after_fix.json`
- **수치(prompt_tokens, OFF→ON8)**:

| 축 | OFF | ON·16 | ON·8 | OFF→8 |
|---|---:|---:|---:|---:|
| fixture 22msg | 559 | 528 (−5.6%) | **340 (−39.2%)** | −39.2% |
| toolcall 6 | 809.0 | 778.0 (−3.8%) | **590.0 (−27.1%)** | −27.1% |
| multiturn 4 | 598.2 | 463.2 (−22.6%) | **275.2 (−54.0%)** | −54.0% |

- **품질/tool_calls**: 3설정 모두 툴콜 **6/6 ×3 = 18/18**, 멀티턴 **4/4 ×3**, 측정가능 품질 **10/10 ×3**. fixture canary 수정 후 **3/3**. 단위 테스트 수정 후 PASS(16·8), 수정 전 FAIL.
- **TTFT p95(all)**: fixture 825.75→614.68 ms, toolcall 280.6→194.72 ms, multiturn 231.58→126.23 ms (OFF→ON8). warm p95는 42.93–65.33 ms로 설정 간 노이즈.
- **판정**: **PASS (ON8)** (G2, `verify-06.md`). 계획 규칙이 `on(16 또는 8)`을 허용하므로 ON8이 4기준(토큰 ≥10% 절감, tool_calls 100% 보존, 품질 −1 이내, TTFT +5% 이내)을 충족한다. **공개**: ON16 단독은 fixture −5.6%·toolcall −3.8%로 10% 미달.
- **사유/한계**: needle 3문항은 33,192 input tokens > `max_model_len 32768` → 전 설정 HTTP 400 **BLOCKED/미측정**(측정가능 10문항에서 제외, 양쪽 동일). 긴 프롬프트 TTFT 이득과 30+ 메시지 장기 세션은 **미측정**.
- **채택**: **부분 채택.** 발견된 tool_calls 손실 결함을 `infra/litellm/history_compaction.py`에서 수정(`_render_tool_calls`/head+tail 절단)해 운영 모듈로 배포했다(module sha `db5835…3af`). **운영 기본값은 N=16 유지**, 8은 파일럿 후보. 원복 확인: compose 3서비스 정상, phase2 10/10 exit 0.

### ID6 — 5×15k · util 0.70

- **명령(요지)**: util 0.70/0.90 override로 vLLM 재생성 후 `run_direct_vllm.py --streams 5 --prompt-tokens 15360 --repeats 3 ...` (APC-off 양팔), free 샘플, base compose 원복.
- **원자료**: `data/stage2/util070/util070_15k_apcoff.json`, `util070_apcoff_free10s.json`, `util090_baseline_15k_apcoff.json`, `util090_apcoff_free10s.json`, `experiment_summary.json`
- **수치**:

| 항목 | util 0.70 | util 0.90 |
|---|---:|---:|
| 5×15,360×3 성공 | **15/15** | 15/15 |
| TTFT p95 (worst) | **28,698.31 ms** | **28,666.25 ms** |
| ITL p95 (worst) | 782.25 ms | 767.31 ms |
| tok/s 합계 | 23.96–27.27 | 25.60–26.47 |
| KV peak | **73.59%** | 47.03% |
| KV 풀 | 105,232 tokens | 164,880 tokens |
| free (부하 10초 후) | **3,480 MiB** | 176 MiB |
| queue p95 | 30.0 s (버킷 상한) | 30.0 s |

- **판정**: **FAIL (D01)** — TTFT p95 28,698 ms > D01 25,000 ms. 상대조건 G3(success 5/5·free ≥1,024·TTFT 0.90 대비 +5% 이내)는 **PASS**(`verify-07.md`, +0.11%).
- **사유**: util 0.70은 free/KV headroom을 3,480 MiB로 확보하지만 TTFT는 util과 무관하게 `max-num-batched-tokens=2048` chunked prefill 직렬화가 지배해 28.6 s에 수렴한다. D01 25 s는 util 조정으로 해결되지 않는다. `free 3,697 MiB` 기존 주장은 3,480 MiB로 근사 재현(−5.9%).
- **채택**: **미채택.** 운영 기본 `GPU_MEM_UTIL=0.90`으로 원복. compose healthy + phase2 10/10 exit 0. 5×32k·출력 1,024 토큰 조건은 **미측정**.

### ID7 — 3B/4B 모델 평가

- **명령(요지)**: 후보별 별도 컨테이너 + `run_direct_vllm.py --streams 1 --prompt-tokens 15360 --repeats 5 ...` + native tool probe + 5×15k + free + 원복.
- **원자료**: `data/stage2/models/{coder3b,qwen3-4b,phi4mini}/` (`*_15k.json`, `boot_facts.json`, `tool_calls_probe.json`, `experiment_summary.json`, `free_after_5x15k.json`), baseline `coder3b/baseline7b_15k.json`
- **수치**:

| 후보 | 15k cold p95 | 7B 대비 | native tool_calls | 라이선스 | 5×15k KV 산술 | boot | 부하 후 free |
|---|---:|---:|---:|---|---:|---:|---:|
| Coder-3B | **2,990.76 ms** (run0 p50 3,005.22) | 1.93x | **0** | Qwen Research(비상업) | 8.42 / 14.34 GiB (적재 가능) | 164.6 s | 338 MiB |
| Qwen3-4B | **4,436.12 ms** | 1.31x | **1** | Apache-2.0 | 18.07 / 14.34 GiB (초과) | 253.9 s | 376 MiB |
| Phi-4-mini | **3,541.76 ms** | 1.64x | **1** | MIT | 16.512 / 14.336 GiB (초과) | 220.3 s | 368 MiB |
| 7B baseline | 5,796.01 ms | 1.00x | — | Apache-2.0 | 8.75 GiB(5×32k) | — | — |

- **판정**: **PASS (G4 스크리닝)** (`verify-08.md`): boot 3/3, tool_calls 2/3, min cold TTFT 2,990.76 ≤ 7B×0.80 = 4,636.81 ms. 후보별로는 Coder-3B가 tool_calls 0·비상업으로 **FAIL**, Qwen3/Phi는 스크리닝 기준 PASS이나 5×15k 동시 적재 FAIL.
- **사유/한계**: `max-num-seqs=1`이라 5×15k는 직렬화(5/5 완료)됐고 seqs=5 동시 TTFT는 **미측정**. Coder-3B는 APC-off, Qwen/Phi는 APC-on으로 콜드끼리 비교. tool_calls는 1회 프로브(auto/required).
- **채택**: **미채택.** 모델 교체는 이번 작업 결정 범위 밖(D06 보류). 기동한 임시 컨테이너는 제거하고 메인 7B 스택을 원복(healthy, phase2 10/10).

### ID8 — FP8/NVFP4 커널 스모크 (sm_120)

- **명령**: `docker compose -p condstage2 --env-file infra/.env -f .../compose-fp8kv.yml up -d` → 3 prompts → `compose down` → 본 스택 원복. (키 미설정 probe)
- **원자료**: `data/stage2/conditional/{id8_applied_args.json,id8_boot_log_excerpt.txt,id8_outputs.json,id8_phase2_check_restore.log}`
- **수치/관측**: `--kv-cache-dtype fp8` 부팅 성공, `Using fp8 data type to store kv cache`, **Triton backend on V1 engine**, health 200(66.28 s), engine init 49.66 s, KV 8.81 GiB/329,760 tokens, TP=1. 프롬프트 3개 모두 HTTP 200·비어 있지 않은 유효 출력(`OK`, `4`, `Red`).
- **판정**: **PASS (스모크)**. 정확도·TTFT/ITL 이득은 **미측정**(클라이언트 왕복 latency만).
- **채택**: **미채택.** fp8 KV는 D03에서 품질 24/30→8/30으로 기각 유지. 운영 compose 변경 없음.

### ID9 — KV 오프로드

- **명령**: `docker run --rm=true --gpus all vllm/vllm-openai:v0.11.0 --help` + `rg -i "offload|kv-cache-dtype|kv-transfer"`
- **원자료**: `data/stage2/conditional/id9_help_kv_offload.txt`, `id9_vllm_help.txt`
- **수치**: `--kv-cache-dtype`, `--cpu-offload-gb`(가중치), `--kv-transfer-config`(커넥터)만 존재. `--kv-offloading-size`·`OffloadingConnector`·`kv-offloading` **없음**.
- **판정**: **BLOCKED** — 네이티브 KV 오프로드 플래그 부재. 기동·TTFT는 **미측정**.
- **채택**: **미채택.**

### ID10 — TP=2 / GPU 2장

- **명령**: `nvidia-smi -L`, `nvidia-smi topo -m`
- **원자료**: `data/stage2/conditional/id10_nvidia_smi_L.txt`, `id10_nvidia_smi_topo_m.txt`
- **수치**: GPU **1장** — `GPU 0: NVIDIA GeForce RTX 5060 Ti`. topo에 두 번째 GPU 없음.
- **판정**: **BLOCKED** — 물리 GPU 1장으로 `--tensor-parallel-size 2` 기동 불가. TP=2 성능 **미측정**.
- **채택**: **미채택.** GPU 구매·5×32k 기본 약속은 결정하지 않는다.

## 2. D01 불변 확인

D01 5개 값은 이번 작업에서 바꾸지 않았다. 근거: `docs/JOURNAL.md:19`와 `docs/JOURNAL.md:254`의 문장이 그대로다.

```
D01: 5동시, 프롬프트 p95 15,360 토큰, 출력 p95 1,024 토큰, TTFT p95 25초, 5개 모두 동시 생성.
```

- ID6이 D01 TTFT p95 25초를 **미달**했다는 사실은 기록하되, 목표값 자체는 변경하지 않는다.
- 프롬프트 p95 관측 16,204.5 토큰(all_projects)과의 차이도 기존 기록 그대로다.

## 3. 운영 변경 상태

- **model / GPU_MEM_UTIL / KV dtype / slots / batch: 변경 없음.** model `Qwen/Qwen2.5-7B-Instruct-AWQ`, util **0.90**, KV **bf16(auto)**, `--max-num-seqs 5`, `--max-num-batched-tokens 2048`.
- ID6의 util 0.70, ID7의 후보 모델, ID8의 fp8 KV는 모두 **임시 실험 후 원복**했다. 최종 `docker compose ps`: vllm healthy, litellm Up, prometheus Up. `phase2_check.py` 10/10 exit 0.
- ID5의 compaction **코드 수정**은 운영 모듈에 반영됐다(툴콜 보존). **기본 N=16·240자는 그대로**이며, 이는 설정 기본값 변경이 아니라 결함 수정이다.
- 따라서 **measured config 변경 없음 → `infra/README.md`는 수정하지 않는다(no production change).** 근거: `git diff --stat -- infra`는 `infra/litellm/history_compaction.py` 1건(코드 수정)뿐이고 compose/.env/model/util/KV/slots/batch 변경은 0건이다.

## 4. 미측정 (숫자를 만들지 않는다)

- ID4: 기존 21.3–21.4 s 베이스라인의 harness가 `localhost`였는지 **미확인**.
- ID5: 긴 프롬프트 TTFT 이득, 30+ 메시지 장기 세션 품질, needle 3문항(400 BLOCKED) **미측정**.
- ID6: 출력 p95 1,024 토큰 조건, APC-on disjoint 15k **미측정**.
- ID7: seqs=5 동시 TTFT/KV peak, tool_calls 반복 성공률 **미측정**.
- ID8: fp8 vs bf16 정확도·TTFT/ITL **미측정**.
- ID9: KV 오프로드 TTFT/처리량 **미측정**(경로 부재).
- ID10: TP=2 기동·5×32k 적재·TTFT/큐 **미측정**(GPU 1장).

## 5. 보안 조치 (값 미기재)

- `data/stage2/models/coder3b/coder3b_8k.json`의 `command` 필드는 **w5a에서 마스킹됐다**. `--api-key` 값은 `***`로 치환됐고, w5a 재스캔 결과 `remaining_secret_patterns=0`이다. 이 문서·매니페스트는 그 값을 재출력하지 않는다.
- 권고(유지): (a) 노출 이력이 있는 키는 **회전(rotate)**한다, (b) vLLM 0.11.0 `non-default args` 로그의 `--api-key` 평문 출력을 차단한다(로그 접근 제한/마스킹). 원자료 마스킹은 w5a에서 완료됐다.

## 6. 판정 출처·산출물

- ID4–ID7 판정: `.opencode/state/verifier-team-stage2-r1/verify-05.md`(G1), `verify-06.md`(G2), `verify-07.md`(G3), `verify-08.md`(G4).
- ID8–ID10 원자료: `docs/research/2026-12-bottleneck/data/stage2/conditional/`.
- 실행 매니페스트: `docs/research/2026-12-bottleneck/H-stage2-execution-manifest.md`.
- 커버리지 매트릭스: `docs/research/2026-12-bottleneck/H-stage2-coverage-matrix.md`.
- 일지: `docs/JOURNAL.md` §9.
