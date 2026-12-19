# 수치 클레임 인벤토리

생성 도구: `infra/scripts/extract_claims.py` (표준 라이브러리만 사용)
대상: 38개 문서
추출 방식: 각 줄의 `숫자+단위` 패턴. 단위 집합 = ms, s, 초, 토큰, tok/s, GiB, GB, MiB, %, x, 배, 분, 시간.
provenance 추정: 줄의 근거 표현과 파일 성격으로 `실측`/`계산`/`인용` 을 추정하고 근거가 약하면 `불명`.

## 요약

- 총 수치 클레임: 5386
- 총 단정 후보 문장: 1371
- 대상 파일 수: 38

## 파일별 클레임

### docs/JOURNAL.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| 프로젝트 일지 | 16 | GB | 미상 | docs/JOURNAL.md:1 | 실측 |
| RTX Ti | 16 | GB | 미상 | docs/JOURNAL.md:14 | 실측 |
| 성능은 디코드가 빠르고(ITL | 27 | ms | 24k×5에 TTFT 21.5초 | docs/JOURNAL.md:17 | 실측 |
| 27ms) prefill이 느리며(24k×5에 TTFT | 21.5 | 초 | 24k×5에 TTFT 21.5초 | docs/JOURNAL.md:17 | 실측 |
| TTFT 21.5초), 그래서 스트림당 | 10 | tok/s | 24k×5에 TTFT 21.5초 | docs/JOURNAL.md:17 | 실측 |
| 미상 | 16 | GB | 미상 | docs/JOURNAL.md:26 | 실측 |
| TTFT p95 | 2000 | ms | 프롬프트 40K 이하, 캐시 적중 | docs/JOURNAL.md:31 | 실측 |
| ITL p95 | 60 | ms | 미상 | docs/JOURNAL.md:32 | 실측 |
| VRAM 예산 | 14.65 | GiB | 미상 | docs/JOURNAL.md:35 | 실측 |
| 툴콜 스키마 유효율 | 99.9 | % | 미상 | docs/JOURNAL.md:36 | 실측 |
| MTTR p95 | 90 | s | 미상 | docs/JOURNAL.md:37 | 실측 |
| VRAM | 16311 | MiB | 실사용 free 15,004 MiB | docs/JOURNAL.md:54 | 실측 |
| MiB (실사용 free | 15004 | MiB | 실사용 free 15,004 MiB | docs/JOURNAL.md:54 | 실측 |
| `NVIDIA GeForce RTX Ti | 16311 | MiB | 미상 | docs/JOURNAL.md:116 | 실측 |
| 실측 | 15739 | MiB | 미상 | docs/JOURNAL.md:127 | 실측 |
| PASS Ti | 16311 | MiB | 미상 | docs/JOURNAL.md:135 | 실측 |
| PASS | 15800 | MiB | 미상 | docs/JOURNAL.md:142 | 실측 |
| 가중치 | 5.2036 | GiB | 미상 | docs/JOURNAL.md:150 | 실측 |
| KV 캐시 | 8.81 | GiB | 미상 | docs/JOURNAL.md:151 | 실측 |
| 동시성 | 5.03 | x | 32768 | docs/JOURNAL.md:152 | 실측 |
| 미상 | 163840 | 토큰 | 0.6% | docs/JOURNAL.md:157 | 실측 |
| 필요하고 KV가 164,880이므로 여유는 | 1040 | 토큰 | 0.6% | docs/JOURNAL.md:157 | 실측 |
| KV가 164,880이므로 여유는 **1,040토큰( | 0.6 | % | 0.6% | docs/JOURNAL.md:157 | 실측 |
| k | 27.3 | s | 미상 | docs/JOURNAL.md:164 | 실측 |
| s | 27.5 | ms | 미상 | docs/JOURNAL.md:164 | 실측 |
| k | 21.4 | s | 미상 | docs/JOURNAL.md:165 | 실측 |
| s | 19.8 | ms | 미상 | docs/JOURNAL.md:165 | 실측 |
| k | 21.3 | s | 미상 | docs/JOURNAL.md:166 | 실측 |
| s | 16.3 | ms | 미상 | docs/JOURNAL.md:166 | 실측 |
| 동일 요청 3회 연속 | 21416 | ms | 미상 | docs/JOURNAL.md:170 | 실측 |
| 요청 3회 연속 ms | 90 | ms | 미상 | docs/JOURNAL.md:170 | 실측 |
| 3회 연속 ms ms | 114 | ms | 미상 | docs/JOURNAL.md:170 | 실측 |
| 그 사이 GPU는 사용률 | 9 | % | 미상 | docs/JOURNAL.md:171 | 실측 |
| 바로 | 21426 | ms | 미상 | docs/JOURNAL.md:177 | 실측 |
| 미상 | 5 | 초 | 미상 | docs/JOURNAL.md:178 | 실측 |
| 초 | 126 | ms | 미상 | docs/JOURNAL.md:178 | 실측 |
| 미상 | 35 | 초 | 미상 | docs/JOURNAL.md:179 | 실측 |
| 초 | 253 | ms | 미상 | docs/JOURNAL.md:179 | 실측 |
| 미상 | 125 | 초 | 미상 | docs/JOURNAL.md:180 | 실측 |
| 초 | 21259 | ms | 미상 | docs/JOURNAL.md:180 | 실측 |
| 임계값은 | 35 | 초 | 미상 | docs/JOURNAL.md:182 | 실측 |
| 임계값은 **35초와 | 90 | 초 | 미상 | docs/JOURNAL.md:182 | 실측 |
| 미상 | 21590 | ms | 콜드 스타트 포함 | docs/JOURNAL.md:188 | 실측 |
| 미상 | 739 | ms | 미상 | docs/JOURNAL.md:189 | 실측 |
| 미상 | 3048 | ms | 미상 | docs/JOURNAL.md:190 | 실측 |
| 미상 | 6354 | ms | 미상 | docs/JOURNAL.md:191 | 실측 |
| 기울기 약 | 0.4 | ms | 미상 | docs/JOURNAL.md:193 | 실측 |
| 약 ms/토큰 **prefill 약 | 2760 | tok/s | 미상 | docs/JOURNAL.md:193 | 실측 |
| 처음에는 5스트림 24k의 TTFT | 21.5 | 초 | 미상 | docs/JOURNAL.md:197 | 실측 |
| 실험 후 정정: 그 | 21.5 | 초 | 미상 | docs/JOURNAL.md:198 | 실측 |
| 첫 요청에만 붙는 별개의 | 21 | 초 | 미상 | docs/JOURNAL.md:199 | 실측 |
| python infra\scripts\warmup.py | 45 | 초 | 미상 | docs/JOURNAL.md:207 | 실측 |
| 검증: `--once`가 | 21343 | ms | 미상 | docs/JOURNAL.md:211 | 실측 |
| 흡수하고, 직후 다른 요청은 | 739 | ms | 미상 | docs/JOURNAL.md:211 | 실측 |
| 미상 | 49582 | ms | 미상 | docs/JOURNAL.md:219 | 실측 |
| ms | 21438 | ms | 미상 | docs/JOURNAL.md:219 | 실측 |
| ms | 4.88 | x | 미상 | docs/JOURNAL.md:219 | 실측 |
| 미상 | 49533 | ms | 미상 | docs/JOURNAL.md:220 | 실측 |
| ms | 21422 | ms | 미상 | docs/JOURNAL.md:220 | 실측 |
| ms | 5.03 | x | 미상 | docs/JOURNAL.md:220 | 실측 |
| KV가 159,792로 줄어 동시성이 | 4.88 | x | 미상 | docs/JOURNAL.md:223 | 실측 |
| 미상 | 15628 | MiB | 미상 | docs/JOURNAL.md:258 | 실측 |
| 미상 | 15749 | MiB | 미상 | docs/JOURNAL.md:259 | 실측 |
| 미상 | 15859 | MiB | 미상 | docs/JOURNAL.md:260 | 실측 |
| MiB 한도 | 15800 | 초 | 미상 | docs/JOURNAL.md:260 | 실측 |
| 제거. 3회 연속 측정에서 | 15707 | MiB | 50 ms | docs/JOURNAL.md:268 | 실측 |
| MiB**로 고정. ITL p95 | 28.9 | ms | 50 ms | docs/JOURNAL.md:268 | 실측 |
| ITL p95 ms로 기준( | 50 | ms | 50 ms | docs/JOURNAL.md:268 | 실측 |
| P10 한도 | 16000 | MiB | 미상 | docs/JOURNAL.md:269 | 실측 |
| 총량 관측 피크 여유 | 311 | MiB | 미상 | docs/JOURNAL.md:269 | 실측 |
| 낮추는 선택지는 배제했다 KV가 | 163840 | 토큰 | 미상 | docs/JOURNAL.md:272 | 실측 |
| `phase2_check` PASS `warmup.py --once` | 21593 | ms | V5 | docs/JOURNAL.md:279 | 실측 |
| Ti | 16311 | MiB | 미상 | docs/JOURNAL.md:287 | 실측 |
| 복구 | 59 | 초 | 미상 | docs/JOURNAL.md:294 | 실측 |
| 스트림당 | 10 | tok/s | 미상 | docs/JOURNAL.md:295 | 실측 |
| ITL p95 | 50 | ms | 미상 | docs/JOURNAL.md:296 | 실측 |
| 성공률 | 100 | % | 미상 | docs/JOURNAL.md:297 | 실측 |
| 결과적으로 ITL은 연구 예측( | 56.1 | ms | 25~28 ms | docs/JOURNAL.md:328 | 실측 |
| 연구 예측(56.1 ms)보다 좋게(25 | 28 | ms | 25~28 ms | docs/JOURNAL.md:328 | 실측 |
| 이유였던 K5 VRAM 여유 | 3.34 | GiB | 여유 452~683 MiB | docs/JOURNAL.md:329 | 실측 |
| GiB는 우리 구성에 없다(여유 | 683 | MiB | 여유 452~683 MiB | docs/JOURNAL.md:329 | 실측 |
| duty cycle | 41 | % | 동시 | docs/JOURNAL.md:336 | 실측 |
| E[동시]=1.57, 5개 동시 확률 | 0.31 | % | 동시 | docs/JOURNAL.md:336 | 실측 |
| 스트림 | 76.1 | 분 | 미상 | docs/JOURNAL.md:337 | 실측 |
| 스트림 76.1분 1스트림 직렬 | 76 | 분 | 미상 | docs/JOURNAL.md:337 | 실측 |
| 같은 7~9B에서 토큰당 KV | 4.2 | 배 | 미상 | docs/JOURNAL.md:338 | 계산 |
| 툴명 환각 | 19.5 | % | 미상 | docs/JOURNAL.md:339 | 실측 |
| 툴명 환각 | 38.3 | % | 미상 | docs/JOURNAL.md:339 | 실측 |
| spotlighting | 41.65 | % | 미상 | docs/JOURNAL.md:341 | 실측 |
| spotlighting 결정론 계층 | 0.02 | % | 미상 | docs/JOURNAL.md:341 | 실측 |
| 하루 3M 토큰에서 | 48.1 | % | 미상 | docs/JOURNAL.md:342 | 실측 |
| 여유 | 452 | MiB | 미상 | docs/JOURNAL.md:348 | 실측 |
| 스트림이 처리량 | 5 | 배 | 미상 | docs/JOURNAL.md:349 | 실측 |
| 스트림 vs 5스트림 합산 | 5.8 | 배 | 미상 | docs/JOURNAL.md:349 | 실측 |
| ITL | 50 | ms | 미상 | docs/JOURNAL.md:350 | 실측 |
| 미상 | 28 | ms | 미상 | docs/JOURNAL.md:350 | 실측 |
| [LiteLLM 모델명 매핑, 타임아웃 | 300 | s | LiteLLM :14000 → 4000 | docs/JOURNAL.md:362 | 실측 |
| [RTX Ti | 16 | GB | RTX 5060 Ti 16GB | docs/JOURNAL.md:368 | 실측 |
| 미상 | 15 | 초 | 미상 | docs/JOURNAL.md:375 | 실측 |
| 총량 | 16311 | MiB | 미상 | docs/JOURNAL.md:381 | 실측 |
| 약 | 14680 | MiB | 0.90 | docs/JOURNAL.md:382 | 실측 |
| 가중치 | 5204 | MiB | 미상 | docs/JOURNAL.md:383 | 실측 |
| KV | 8810 | MiB | 164,880 토큰 | docs/JOURNAL.md:384 | 실측 |
| MiB | 164880 | 토큰 | 164,880 토큰 | docs/JOURNAL.md:384 | 실측 |
| 실측 피크 | 15707 | MiB | enforce-eager 후 고정 | docs/JOURNAL.md:386 | 실측 |
| 판정 한도 | 16000 | MiB | 미상 | docs/JOURNAL.md:387 | 실측 |
| G01 미달 | 5.36 | tok/s | c | docs/JOURNAL.md:395 | 실측 |
| VRAM 여유 | 452 | MiB | 미상 | docs/JOURNAL.md:396 | 실측 |
| 콜드 스타트 | 21 | 초 | P8 | docs/JOURNAL.md:398 | 실측 |
| 구분해야 한다.** 콜드 스타트 | 21 | 초 | 미상 | docs/JOURNAL.md:414 | 실측 |
| 스타트 21초와 24k prefill | 21.5 | 초 | 미상 | docs/JOURNAL.md:414 | 실측 |
| F-2)과 우리 측정이 갈렸다( | 5.8 | 배 | 5.8배 관측 | docs/JOURNAL.md:416 | 실측 |

### docs/research/16gb-agents/INDEX.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| INDEX | 16 | GB | 미상 | docs/research/16gb-agents/INDEX.md:1 | 불명 |
| B02:M2 | 16 | GB | measured/w02/nvidia-smi.txt: 15,004 MiB | docs/research/16gb-agents/INDEX.md:21 | 실측 |
| B02-capacity.md §M2 (measured/w02/nvidia-smi.txt | 15004 | MiB | measured/w02/nvidia-smi.txt: 15,004 MiB | docs/research/16gb-agents/INDEX.md:21 | 실측 |
| TFLOPS 미측정으로 64k 소요가 | 87 | s | 미상 | docs/research/16gb-agents/INDEX.md:23 | 실측 |
| B02-capacity.md §M5 | 30 | 분 | U1 | docs/research/16gb-agents/INDEX.md:24 | 실측 |
| B03-training.md §T1 (T4 | 14.741 | GB | T4 14.741 GB / P100 15.888 GB 실측 인용 | docs/research/16gb-agents/INDEX.md:25 | 실측 |
| §T1 (T4 GB P100 | 15.888 | GB | T4 14.741 GB / P100 15.888 GB 실측 인용 | docs/research/16gb-agents/INDEX.md:25 | 실측 |
| 서빙 수치가 전부 A100 | 80 | GB | U1 | docs/research/16gb-agents/INDEX.md:26 | 불명 |
| B03-training.md §T3 (JSON | 94.5 | % | JSON 45.0→78.5→94.5% | docs/research/16gb-agents/INDEX.md:27 | 불명 |
| B03-training.md §T6 (8B/9B | 90 | % | 8B/9B 90%+ 회복, 길이 −53% | docs/research/16gb-agents/INDEX.md:30 | 불명 |
| §T6 (8B/9B 회복, 길이 | 53 | % | 8B/9B 90%+ 회복, 길이 −53% | docs/research/16gb-agents/INDEX.md:30 | 불명 |
| B03-training.md §T8 (912→352자 | 61.4 | % | 912→352자 = 61.4% | docs/research/16gb-agents/INDEX.md:32 | 불명 |
| 이슈 트래커 실사용 증거( | 16 | GB | 16GB·Windows | docs/research/16gb-agents/INDEX.md:44 | 불명 |
| §E5 Ollama/LM Studio/MLC 의 | 16 | GB | 16GB·Windows | docs/research/16gb-agents/INDEX.md:44 | 불명 |
| §N2 (priority·RECOMPUTE 재계산 비용 | 62.7 | % | priority·RECOMPUTE 재계산 비용 62.7% | docs/research/16gb-agents/INDEX.md:47 | 계산 |
| B06-fork.md §N3 (조각화 | 5.3 | MiB | 조각화 5.3 MiB, OOM 회피 4단계 | docs/research/16gb-agents/INDEX.md:48 | 불명 |
| B06-fork.md §N8 | 46.2 | tok/s | 46.2 tok/s vs 16.1 | docs/research/16gb-agents/INDEX.md:53 | 불명 |
| B06-fork.md §N9 (어댑터 | 36 | MiB | 어댑터 36.0 MiB, 4개 = KV 1.6% | docs/research/16gb-agents/INDEX.md:54 | 불명 |
| (어댑터 MiB, 4개 KV | 1.6 | % | 어댑터 36.0 MiB, 4개 = KV 1.6% | docs/research/16gb-agents/INDEX.md:54 | 불명 |
| B06-fork.md §N10 (스키마 유효율 | 100 | % | 스키마 유효율 100%, TPOT +0.1 ms | docs/research/16gb-agents/INDEX.md:55 | 불명 |
| §N10 (스키마 유효율 TPOT | 0.1 | ms | 스키마 유효율 100%, TPOT +0.1 ms | docs/research/16gb-agents/INDEX.md:55 | 불명 |
| B07-offload.md §O2 증폭 | 93.1 | ms | 6.7× 증폭, 27→93.1 ms | docs/research/16gb-agents/INDEX.md:59 | 불명 |
| B08-policy.md §S1 가중치 | 4700 | MiB | U2 | docs/research/16gb-agents/INDEX.md:62 | 불명 |
| B08-policy.md §S3 프리필 처리량 | 1500 | tok/s | U1 | docs/research/16gb-agents/INDEX.md:64 | 불명 |
| B09-agent-opt.md §A1 (OpenCode | 15 | % | OpenCode 15% 버퍼, 128k→102k | docs/research/16gb-agents/INDEX.md:67 | 불명 |
| B09-agent-opt.md §A2 token | 92.75 | % | 6,900→500 token = 92.75% | docs/research/16gb-agents/INDEX.md:68 | 불명 |
| B09-agent-opt.md §A5 1단계 해결률 | 70 | % | M-3 | docs/research/16gb-agents/INDEX.md:71 | 불명 |
| B09-agent-opt.md §A6 (히트 적중률 | 90 | % | 히트 876/124, 적중률 90% 미만 한계 | docs/research/16gb-agents/INDEX.md:72 | 불명 |
| B09-agent-opt.md §A7 (500/200자, 20,000자 | 99 | % | 500/200자, 20,000자 → 99.0% 절감 | docs/research/16gb-agents/INDEX.md:73 | 불명 |
| B09-agent-opt.md §A8 | 100 | % | 100% vs 40% 미만 | docs/research/16gb-agents/INDEX.md:74 | 불명 |
| B09-agent-opt.md §A8 vs | 40 | % | 100% vs 40% 미만 | docs/research/16gb-agents/INDEX.md:74 | 불명 |
| B10-eval.md §V2 (TTFT | 71.54 | ms | TTFT 71.54 ms, 382.89 tok/s 예시 | docs/research/16gb-agents/INDEX.md:76 | 실측 |
| B10-eval.md §V2 (TTFT ms | 382.89 | tok/s | TTFT 71.54 ms, 382.89 tok/s 예시 | docs/research/16gb-agents/INDEX.md:76 | 실측 |
| B10-eval.md §V3 (pass^8 | 25 | % | pass^8 < 25%, 300 인스턴스 | docs/research/16gb-agents/INDEX.md:77 | 실측 |
| B10-eval.md §V6 (ΔTTFT | 15 | % | ΔTTFT +15% / Δpass^3 −5%p | docs/research/16gb-agents/INDEX.md:80 | 불명 |
| B10-eval.md §V6 (ΔTTFT Δpass^3 | 5 | % | ΔTTFT +15% / Δpass^3 −5%p | docs/research/16gb-agents/INDEX.md:80 | 불명 |
| 스타트가 타 GPU 측정(U1) | 16 | GB | U3 | docs/research/16gb-agents/INDEX.md:82 | 실측 |
| B12-security.md §L2 (ASR | 41.65 | % | ASR 47.69→41.65% vs 0.02% | docs/research/16gb-agents/INDEX.md:86 | 불명 |
| B12-security.md §L2 (ASR vs | 0.02 | % | ASR 47.69→41.65% vs 0.02% | docs/research/16gb-agents/INDEX.md:86 | 불명 |
| B13-alternatives.md §X1 실측 M3 | 15.92 | GiB | 15.92 GiB = 1.27 초과 | docs/research/16gb-agents/INDEX.md:89 | 실측 |
| §X1 실측 M3 GiB | 1.27 | 초 | 15.92 GiB = 1.27 초과 | docs/research/16gb-agents/INDEX.md:89 | 실측 |
| 하드웨어 상향(24/ | 48 | GB | 24/48GB | docs/research/16gb-agents/INDEX.md:91 | 불명 |
| 실패 사례( | 16 | GB | 라우팅 40 s → WebSocket 끊김 | docs/research/16gb-agents/INDEX.md:93 | 불명 |
| B13-alternatives.md §X5 (라우팅 | 40 | s | 라우팅 40 s → WebSocket 끊김 | docs/research/16gb-agents/INDEX.md:93 | 불명 |
| 기준은 중앙 227.6K 로 | 2.28 | 배 | 미상 | docs/research/16gb-agents/INDEX.md:108 | 인용 |
| duty cycle | 41.2 | % | 동시 | docs/research/16gb-agents/INDEX.md:109 | 불명 |
| E[동시]=1.57, 5개 동시 확률 | 0.31 | % | 동시 | docs/research/16gb-agents/INDEX.md:109 | 불명 |
| 스키마 실패 | 0.18 | % | 미상 | docs/research/16gb-agents/INDEX.md:110 | 불명 |
| 스트림 | 76.1 | 분 | V1 | docs/research/16gb-agents/INDEX.md:111 | 실측 |
| 스트림 76.1분 1스트림 직렬 | 76 | 분 | V1 | docs/research/16gb-agents/INDEX.md:111 | 실측 |
| ITL | 50 | ms | 16K | docs/research/16gb-agents/INDEX.md:112 | 실측 |
| 스트림 | 58.4 | ms | 16K | docs/research/16gb-agents/INDEX.md:112 | 실측 |
| 7~9B 급에서 토큰당 KV | 4.2 | 배 | 31,104 vs 131,072 B | docs/research/16gb-agents/INDEX.md:113 | 계산 |
| 배치 달성률 | 16.2 | % | 미상 | docs/research/16gb-agents/INDEX.md:114 | 계산 |
| B02:M3 calc/kv-budget.md | 15.3 | GiB | 미상 | docs/research/16gb-agents/INDEX.md:116 | 계산 |
| GiB | 14.65 | GiB | 미상 | docs/research/16gb-agents/INDEX.md:116 | 계산 |
| 희소화로 | 16 | GB | 0.74~0.89× | docs/research/16gb-agents/INDEX.md:117 | 불명 |
| B QLoRA 가 | 16 | GB | 미상 | docs/research/16gb-agents/INDEX.md:120 | 실측 |
| 산식 | 13.54 | GB | 미상 | docs/research/16gb-agents/INDEX.md:120 | 실측 |
| GB, 실기 피크는 산식의 | 1.5 | 배 | 미상 | docs/research/16gb-agents/INDEX.md:120 | 실측 |
| 근거가 전부 A100 | 80 | GB | U1 | docs/research/16gb-agents/INDEX.md:121 | 실측 |
| 근거가 전부 A100-80GB. | 16 | GB | U1 | docs/research/16gb-agents/INDEX.md:121 | 실측 |
| ±7.5pp 동등이나 툴명 환각 | 38.3 | % | 미상 | docs/research/16gb-agents/INDEX.md:122 | 불명 |
| H21 | 16 | GB | 미상 | docs/research/16gb-agents/INDEX.md:128 | 불명 |
| rank16 | 144 | MiB | 미상 | docs/research/16gb-agents/INDEX.md:131 | 계산 |
| rank16 MiB KV 예산 | 1.6 | % | 미상 | docs/research/16gb-agents/INDEX.md:131 | 계산 |
| MiB KV 예산 토큰당 | 2 | ms | 미상 | docs/research/16gb-agents/INDEX.md:131 | 계산 |
| H25 | 16 | GB | 미상 | docs/research/16gb-agents/INDEX.md:132 | 불명 |
| warm TTFT | 93.1 | ms | 미상 | docs/research/16gb-agents/INDEX.md:133 | 계산 |
| 기동 시 KV 추정 | 4.2 | GiB | 미상 | docs/research/16gb-agents/INDEX.md:135 | 계산 |
| 모델·프로바이더 혼합 차이(Claude Code | 99.5 | % | Claude Code 99.5% vs Zed 59.0% | docs/research/16gb-agents/INDEX.md:140 | 불명 |
| 차이(Claude Code vs Zed | 59 | % | Claude Code 99.5% vs Zed 59.0% | docs/research/16gb-agents/INDEX.md:140 | 불명 |
| 최고 적중률 | 90 | % | 미상 | docs/research/16gb-agents/INDEX.md:142 | 불명 |
| 평균 | 48.2 | % | retail | docs/research/16gb-agents/INDEX.md:144 | 불명 |
| 평균 48.2%인데 pass^8 | 25 | % | retail | docs/research/16gb-agents/INDEX.md:144 | 불명 |
| flips | 13.62 | % | −11.44% | docs/research/16gb-agents/INDEX.md:145 | 불명 |
| flips MATH | 11.44 | % | −11.44% | docs/research/16gb-agents/INDEX.md:145 | 불명 |
| spotlighting | 41.65 | % | 미상 | docs/research/16gb-agents/INDEX.md:151 | 불명 |
| spotlighting 가드레일 | 65 | % | 미상 | docs/research/16gb-agents/INDEX.md:151 | 불명 |
| spotlighting 가드레일 결정론 계층 | 0.02 | % | 미상 | docs/research/16gb-agents/INDEX.md:151 | 불명 |
| spotlighting 가드레일 결정론 계층 | 0 | % | 미상 | docs/research/16gb-agents/INDEX.md:151 | 불명 |
| 없이 GSM8K 4모델 상주는 | 15.92 | GiB | 미상 | docs/research/16gb-agents/INDEX.md:154 | 실측 |
| M 토큰/일에서 로컬이 | 48.1 | % | 미상 | docs/research/16gb-agents/INDEX.md:155 | 불명 |
| 비쌈. 손익분기 1,700만/일 또는 | 36 | % | 미상 | docs/research/16gb-agents/INDEX.md:155 | 불명 |
| B13:S9, B13:S11, B13:S21 | 48 | GB | 미상 | docs/research/16gb-agents/INDEX.md:156 | 불명 |
| GB 차액 | 18.6 | 시간 | 미상 | docs/research/16gb-agents/INDEX.md:156 | 불명 |
| bf16 8B 검색 | 2.3 | GB | 미상 | docs/research/16gb-agents/INDEX.md:157 | 불명 |
| bf16 8B 검색 GB | 19 | GB | 미상 | docs/research/16gb-agents/INDEX.md:157 | 불명 |
| GB. 4bit 8B 면 | 6.98 | GiB | 미상 | docs/research/16gb-agents/INDEX.md:157 | 불명 |
| B Q4_K_M 가중치 크기 | 5.3 | GiB | Qwen3-8B | docs/research/16gb-agents/INDEX.md:167 | 실측 |
| GiB(B02 §M1) | 4.58 | GiB | Qwen3-8B | docs/research/16gb-agents/INDEX.md:167 | 실측 |
| GiB(B02 §M1) GiB(B04 §Q1) | 4794.9 | MiB | Qwen3-8B | docs/research/16gb-agents/INDEX.md:167 | 실측 |
| GiB(B04 §Q1) MiB(B06 calc | 4700 | MiB | Qwen3-8B | docs/research/16gb-agents/INDEX.md:167 | 실측 |
| 모델(Qwen3-8B)의 실측 파일 크기 | 4.6825 | GiB | Qwen3-8B | docs/research/16gb-agents/INDEX.md:167 | 실측 |
| B 디코드 상한 | 78.7 | tok/s | B01, 16K | docs/research/16gb-agents/INDEX.md:169 | 실측 |
| tok/s 이론·69.4 실측(B02) 이론(B06) | 34.3 | tok/s | B01, 16K | docs/research/16gb-agents/INDEX.md:169 | 실측 |
| B02 | 5.6906 | GB | B01, 16K | docs/research/16gb-agents/INDEX.md:169 | 실측 |
| B02 GB 가중치 | 448 | GB | B01, 16K | docs/research/16gb-agents/INDEX.md:169 | 실측 |
| GB 가중치 GB/s, B06 | 5.0278 | GB | B01, 16K | docs/research/16gb-agents/INDEX.md:169 | 실측 |
| 가중치 GB/s, B06 GB | 448 | GB | B01, 16K | docs/research/16gb-agents/INDEX.md:169 | 실측 |
| GB/s, B01 RTX Ti | 288 | GB | B01, 16K | docs/research/16gb-agents/INDEX.md:169 | 실측 |
| B02 처리량 포화 실측(16→32 | 6 | % | K3 | docs/research/16gb-agents/INDEX.md:170 | 실측 |
| ITL 합격선 | 50 | ms | F-4 | docs/research/16gb-agents/INDEX.md:171 | 인용 |
| ms(B01 §W3 인용) | 60 | ms | F-4 | docs/research/16gb-agents/INDEX.md:171 | 인용 |
| 인용) ms(B01 균형안·B10 C2) | 50 | ms | F-4 | docs/research/16gb-agents/INDEX.md:171 | 인용 |
| ms 공개 대화형 통용치 | 60 | ms | F-4 | docs/research/16gb-agents/INDEX.md:171 | 인용 |
| ms 이 카드 2스트림 | 58.4 | ms | F-4 | docs/research/16gb-agents/INDEX.md:171 | 인용 |
| 카드 2스트림 ms 수용값 | 16 | GB | F-4 | docs/research/16gb-agents/INDEX.md:171 | 인용 |
| GB 에서 | 50 | ms | F-4 | docs/research/16gb-agents/INDEX.md:171 | 인용 |
| 물리적으로 불가. B14 는 | 60 | ms | F-4 | docs/research/16gb-agents/INDEX.md:171 | 인용 |
| TTFT 합격선 | 500 | ms | 40K 이하, B01 | docs/research/16gb-agents/INDEX.md:172 | 불명 |
| ms(프롬프트 tok) | 800 | ms | 40K 이하, B01 | docs/research/16gb-agents/INDEX.md:172 | 불명 |
| ms(512 tok, B10 C1) | 2000 | ms | 40K 이하, B01 | docs/research/16gb-agents/INDEX.md:172 | 불명 |
| 지표를 조건 없이 비교하면 | 4 | 배 | 40K 이하, B01 | docs/research/16gb-agents/INDEX.md:172 | 불명 |
| B05 가중치에 Windows 네이티브 | 30 | % | vLLM | docs/research/16gb-agents/INDEX.md:173 | 불명 |
| prefix cache 적중률 | 96.3 | % | B09 M-1 | docs/research/16gb-agents/INDEX.md:174 | 실측 |
| append 토큰 비율 유도) | 91.9 | % | B09 M-1 | docs/research/16gb-agents/INDEX.md:174 | 실측 |
| append 토큰 비율 유도) | 89 | % | B09 M-1 | docs/research/16gb-agents/INDEX.md:174 | 실측 |
| 단일 스트림 디코드 실측 | 69.4 | tok/s | Llama-3.1-8B Q4_K_M 4.58 GiB | docs/research/16gb-agents/INDEX.md:175 | 실측 |
| B02 RTX Ti | 16 | GB | Llama-3.1-8B Q4_K_M 4.58 GiB | docs/research/16gb-agents/INDEX.md:175 | 실측 |
| llama.cpp 공식 벤치 표의 | 128 | 토큰 | Llama-3.1-8B Q4_K_M 4.58 GiB | docs/research/16gb-agents/INDEX.md:175 | 실측 |
| 128토큰 생성 구간(Llama-3.1-8B Q4_K_M | 4.58 | GiB | Llama-3.1-8B Q4_K_M 4.58 GiB | docs/research/16gb-agents/INDEX.md:175 | 실측 |
| 배치 은 공통이므로 | 3.6 | % | Llama-3.1-8B Q4_K_M 4.58 GiB | docs/research/16gb-agents/INDEX.md:175 | 실측 |
| 포함 범위에서 온다. 짧은 | 128 | 토큰 | Llama-3.1-8B Q4_K_M 4.58 GiB | docs/research/16gb-agents/INDEX.md:175 | 실측 |
| Qwen3-8B Q4 가중치 크기 | 5120 | MiB | 반올림 가정 vs 파일 실측, 6.8% | docs/research/16gb-agents/INDEX.md:176 | 실측 |
| MiB(B05 실측 `weights | 5120 | MiB | 반올림 가정 vs 파일 실측, 6.8% | docs/research/16gb-agents/INDEX.md:176 | 실측 |
| MiB(B05 실측 `weights=5120MiB`) | 4794.9 | MiB | 반올림 가정 vs 파일 실측, 6.8% | docs/research/16gb-agents/INDEX.md:176 | 실측 |
| B05 | 5 | GiB | 반올림 가정 vs 파일 실측, 6.8% | docs/research/16gb-agents/INDEX.md:176 | 실측 |
| 가정 vs 파일 실측 | 6.8 | % | 반올림 가정 vs 파일 실측, 6.8% | docs/research/16gb-agents/INDEX.md:176 | 실측 |
| Q4 KV 풀(8K 컨텍스트) | 9354 | MiB | 36층 Qwen3 | docs/research/16gb-agents/INDEX.md:177 | 실측 |
| §S1 B14 §D1-B 동시성) | 9185.1 | MiB | 36층 Qwen3 | docs/research/16gb-agents/INDEX.md:177 | 실측 |
| calc/concurrency.md B14 §D1-B 비용) | 168.9 | MiB | 36층 Qwen3 | docs/research/16gb-agents/INDEX.md:177 | 실측 |
| MiB | 1.8 | % | 36층 Qwen3 | docs/research/16gb-agents/INDEX.md:177 | 실측 |
| B08 은 가중치 | 4700 | MiB | 36층 Qwen3 | docs/research/16gb-agents/INDEX.md:177 | 실측 |
| 은 가중치 MiB context/graph | 950 | MiB | 36층 Qwen3 | docs/research/16gb-agents/INDEX.md:177 | 실측 |
| 은 실측 파일 B( | 4794.9 | MiB | 36층 Qwen3 | docs/research/16gb-agents/INDEX.md:177 | 실측 |
| 파일 B(4,794.9 MiB) G | 1024 | MiB | 36층 Qwen3 | docs/research/16gb-agents/INDEX.md:177 | 실측 |
| B Q4 prefill 처리량 | 3982 | tok/s | 2,048 / 8,192 / 65,536 | docs/research/16gb-agents/INDEX.md:178 | 실측 |
| RTX Ti prompt 열) | 1500 | tok/s | 2,048 / 8,192 / 65,536 | docs/research/16gb-agents/INDEX.md:178 | 실측 |
| tok/s(B08 §S3 보수 가정) | 2260 | tok/s | 2,048 / 8,192 / 65,536 | docs/research/16gb-agents/INDEX.md:178 | 실측 |
| tok/s(B02 §M4 의 64k | 87 | s | 2,048 / 8,192 / 65,536 | docs/research/16gb-agents/INDEX.md:178 | 실측 |
| vs | 2.65 | 배 | 2,048 / 8,192 / 65,536 | docs/research/16gb-agents/INDEX.md:178 | 실측 |
| vs 2.65배, vs | 5.3 | 배 | 2,048 / 8,192 / 65,536 | docs/research/16gb-agents/INDEX.md:178 | 실측 |
| B/14B Q4 가중치 크기 | 4.7 | GiB | B02 | docs/research/16gb-agents/INDEX.md:179 | 불명 |
| GiB | 9 | GiB | B02 | docs/research/16gb-agents/INDEX.md:179 | 불명 |
| D·E, Qwen2.5-7B 7.61B·14B 14.7B) | 3.667 | GiB | B02 | docs/research/16gb-agents/INDEX.md:179 | 불명 |
| Qwen2.5-7B 7.61B·14B 14.7B) GiB | 7.334 | GiB | B02 | docs/research/16gb-agents/INDEX.md:179 | 불명 |
| B | 28.2 | % | B02 | docs/research/16gb-agents/INDEX.md:179 | 불명 |
| B 14B | 22.7 | % | B02 | docs/research/16gb-agents/INDEX.md:179 | 불명 |
| 범위와 실효 bpw 차이다. | 16 | GB | B02 | docs/research/16gb-agents/INDEX.md:179 | 불명 |
| 스트림 스트림당 ITL | 145.8 | ms | 집계 이득 2.6배 가정 | docs/research/16gb-agents/INDEX.md:180 | 실측 |
| 실측 F, agg gain | 56.1 | ms | 집계 이득 2.6배 가정 | docs/research/16gb-agents/INDEX.md:180 | 실측 |
| ms(B14 §D1-A, calc 총 | 89.1 | tok/s | 집계 이득 2.6배 가정 | docs/research/16gb-agents/INDEX.md:180 | 실측 |
| §D1-A, calc 총 tok/s | 2.6 | 배 | 집계 이득 2.6배 가정 | docs/research/16gb-agents/INDEX.md:180 | 실측 |
| B01 은 16K 실측 | 34.3 | tok/s | 집계 이득 2.6배 가정 | docs/research/16gb-agents/INDEX.md:180 | 실측 |
| 없이 5로 나눠 스트림당 | 6.86 | tok/s | 집계 이득 2.6배 가정 | docs/research/16gb-agents/INDEX.md:180 | 실측 |
| 봤고, B14 는 가중치 | 5.0278 | GB | 집계 이득 2.6배 가정 | docs/research/16gb-agents/INDEX.md:180 | 실측 |
| 는 가중치 GB 와 | 448 | GB | 집계 이득 2.6배 가정 | docs/research/16gb-agents/INDEX.md:180 | 실측 |
| 로 구한 이론 천장 | 89.1 | tok/s | 집계 이득 2.6배 가정 | docs/research/16gb-agents/INDEX.md:180 | 실측 |
| tok/s 를 5로 나눠 | 17.8 | tok/s | 집계 이득 2.6배 가정 | docs/research/16gb-agents/INDEX.md:180 | 실측 |
| tok/s 로 봤다(집계 이득 | 2.6 | 배 | 집계 이득 2.6배 가정 | docs/research/16gb-agents/INDEX.md:180 | 실측 |
| 가정). 실측 집계 이득이 | 1.8 | 배 | 집계 이득 2.6배 가정 | docs/research/16gb-agents/INDEX.md:180 | 실측 |
| 도 U2 에서 달성률 | 75 | % | 집계 이득 2.6배 가정 | docs/research/16gb-agents/INDEX.md:180 | 실측 |
| U2 에서 달성률 55~75%면 | 102 | ms | 집계 이득 2.6배 가정 | docs/research/16gb-agents/INDEX.md:180 | 실측 |
| B05 는 Windows 네이티브 | 30 | % | B14 가 높음 | docs/research/16gb-agents/INDEX.md:181 | 계산 |
| B05 는 Windows 네이티브 | 16 | GB | B14 가 높음 | docs/research/16gb-agents/INDEX.md:181 | 계산 |
| Windows 네이티브 30%·16GB 적합성 | 30 | % | B14 가 높음 | docs/research/16gb-agents/INDEX.md:181 | 계산 |
| 네이티브 30%·16GB 적합성 30%·기능 | 20 | % | B14 가 높음 | docs/research/16gb-agents/INDEX.md:181 | 계산 |
| 30%·16GB 적합성 30%·기능 20%·운영 | 10 | % | B14 가 높음 | docs/research/16gb-agents/INDEX.md:181 | 계산 |
| 적합성 30%·기능 20%·운영 10%·포크 | 10 | % | B14 가 높음 | docs/research/16gb-agents/INDEX.md:181 | 계산 |
| 프롬프트 prefix 캐시 적중률 | 92 | % | 16 vs 1 token | docs/research/16gb-agents/INDEX.md:182 | 인용 |
| %(B02 §M4, S08) | 74.1 | % | 16 vs 1 token | docs/research/16gb-agents/INDEX.md:182 | 인용 |
| §N4, SGLang Vicuna-33B 운영) | 96.3 | % | 16 vs 1 token | docs/research/16gb-agents/INDEX.md:182 | 인용 |
| 미상 | 22 | % | 16 vs 1 token | docs/research/16gb-agents/INDEX.md:182 | 인용 |
| B02 는 두 런타임의 | 8192 | 토큰 | 16 vs 1 token | docs/research/16gb-agents/INDEX.md:182 | 인용 |
| C17 | 16 | GB | B02 §M2 WDDM 권고 | docs/research/16gb-agents/INDEX.md:183 | 계산 |
| GB 카드 VRAM 예산 | 14.65 | GiB | B02 §M2 WDDM 권고 | docs/research/16gb-agents/INDEX.md:183 | 계산 |
| §M2, B14 §D2 K5) | 14 | GiB | B02 §M2 WDDM 권고 | docs/research/16gb-agents/INDEX.md:183 | 계산 |
| 미상 | 1.15 | GiB | B02 §M2 WDDM 권고 | docs/research/16gb-agents/INDEX.md:183 | 계산 |
| GiB | 14.65 | GiB | B02 §M2 WDDM 권고 | docs/research/16gb-agents/INDEX.md:183 | 계산 |
| GiB 는 `memory.free` | 15004 | MiB | B02 §M2 WDDM 권고 | docs/research/16gb-agents/INDEX.md:183 | 계산 |
| 는 `memory.free` MiB 전량이고 | 14 | GiB | B02 §M2 WDDM 권고 | docs/research/16gb-agents/INDEX.md:183 | 계산 |
| 페이징으로 떨어지는 것을 피하려 | 1.5 | GiB | B02 §M2 WDDM 권고 | docs/research/16gb-agents/INDEX.md:183 | 계산 |
| Qwen3-30B-A3B Q4 가중치/상주량 | 17.28 | GiB | 전량 VRAM vs 부분 오프로드 | docs/research/16gb-agents/INDEX.md:184 | 계산 |
| GiB(B04 §U4, Q4_K_M 파일) | 14.1 | GB | 전량 VRAM vs 부분 오프로드 | docs/research/16gb-agents/INDEX.md:184 | 계산 |
| §U4, Q4_K_M 파일) GB | 13.13 | GiB | 전량 VRAM vs 부분 오프로드 | docs/research/16gb-agents/INDEX.md:184 | 계산 |
| 오프로드 후 VRAM 점유) | 4.15 | GiB | 전량 VRAM vs 부분 오프로드 | docs/research/16gb-agents/INDEX.md:184 | 계산 |
| 다르며, B14 는 이 | 13.13 | GiB | 전량 VRAM vs 부분 오프로드 | docs/research/16gb-agents/INDEX.md:184 | 계산 |
| GiB 에 5스트림 KV | 3.75 | GiB | 전량 VRAM vs 부분 오프로드 | docs/research/16gb-agents/INDEX.md:184 | 계산 |
| KV GiB 를 더해 | 16.88 | GiB | 전량 VRAM vs 부분 오프로드 | docs/research/16gb-agents/INDEX.md:184 | 계산 |

### docs/research/16gb-agents/B01-workload.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| B01. 워크로드 정의 | 16 | GB | 미상 | docs/research/16gb-agents/B01-workload.md:1 | 불명 |
| 이 문서는 | 16 | GB | 미상 | docs/research/16gb-agents/B01-workload.md:5 | 실측 |
| 기준이면 중앙값 tok으로 상한의 | 2.28 | 배 | per-user-turn | docs/research/16gb-agents/B01-workload.md:11 | 인용 |
| 세션 1개의 duty cycle은 | 41.2 | % | S7 | docs/research/16gb-agents/B01-workload.md:12 | 실측 |
| 5개가 모두 겹칠 확률은 | 0.31 | % | S7 | docs/research/16gb-agents/B01-workload.md:12 | 실측 |
| 붕괴한다.** 디코드가 대역폭 병목이므로 | 34.3 | tok/s | S4 | docs/research/16gb-agents/B01-workload.md:13 | 실측 |
| tok/s를 5로 나누면 스트림당 | 6.86 | tok/s | S4 | docs/research/16gb-agents/B01-workload.md:13 | 실측 |
| 나누면 스트림당 tok/s ITL | 145.8 | ms | S4 | docs/research/16gb-agents/B01-workload.md:13 | 실측 |
| 대화형 합격선 p95 ITL | 50 | ms | S4 | docs/research/16gb-agents/B01-workload.md:13 | 실측 |
| 합격선 p95 ITL ms의 | 2.9 | 배 | S4 | docs/research/16gb-agents/B01-workload.md:13 | 실측 |
| 미상 | 16 | GB | 76.9 ms | docs/research/16gb-agents/B01-workload.md:14 | 실측 |
| GB 카드에서 ITL p95 | 50 | ms | 76.9 ms | docs/research/16gb-agents/B01-workload.md:14 | 실측 |
| 약 42.1K 토큰이다.** 32K에서 | 25.5 | tok/s | 76.9 ms | docs/research/16gb-agents/B01-workload.md:14 | 실측 |
| 42.1K 토큰이다.** 32K에서 tok/s( | 39.2 | ms | 76.9 ms | docs/research/16gb-agents/B01-workload.md:14 | 실측 |
| 32K에서 tok/s(39.2 ms), 64K에서 | 13 | tok/s | 76.9 ms | docs/research/16gb-agents/B01-workload.md:14 | 실측 |
| tok/s(39.2 ms), 64K에서 tok/s( | 76.9 | ms | 76.9 ms | docs/research/16gb-agents/B01-workload.md:14 | 실측 |
| 검사 실패는 1,698건당 1~3건(0.06 | 0.18 | % | 품질 지표 | docs/research/16gb-agents/B01-workload.md:15 | 불명 |
| [S9]. 툴콜 지표는 `schema_valid | 99.9 | % | 품질 지표 | docs/research/16gb-agents/B01-workload.md:15 | 불명 |
| 가용성 합격선은 MTTR로 표현한다.** | 99.9 | % | 99.8507%, 예산 초과 | docs/research/16gb-agents/B01-workload.md:16 | 실측 |
| MTTR로 표현한다.** 월 예산은 | 43.2 | 분 | 99.8507%, 예산 초과 | docs/research/16gb-agents/B01-workload.md:16 | 실측 |
| 월 예산은 43.2분이고, 재시작 | 59 | s | 99.8507%, 예산 초과 | docs/research/16gb-agents/B01-workload.md:16 | 실측 |
| 예산은 43.2분이고, 재시작 s면 | 8.85 | 분 | 99.8507%, 예산 초과 | docs/research/16gb-agents/B01-workload.md:16 | 실측 |
| 43.2분이고, 재시작 s면 8.85분/월(가용성 | 99.9795 | % | 99.8507%, 예산 초과 | docs/research/16gb-agents/B01-workload.md:16 | 실측 |
| 재시작 s면 8.85분/월(가용성 콜드부팅 | 430 | s | 99.8507%, 예산 초과 | docs/research/16gb-agents/B01-workload.md:16 | 실측 |
| s면 8.85분/월(가용성 콜드부팅 s면 | 64.5 | 분 | 99.8507%, 예산 초과 | docs/research/16gb-agents/B01-workload.md:16 | 실측 |
| 8.85분/월(가용성 콜드부팅 s면 64.50분/월( | 99.8507 | % | 99.8507%, 예산 초과 | docs/research/16gb-agents/B01-workload.md:16 | 실측 |
| H. 합격선: **MTTR p95 | 90 | s | 99.8507%, 예산 초과 | docs/research/16gb-agents/B01-workload.md:16 | 실측 |
| 프로덕션 호출의 중앙 출력은 | 250 | 토큰 | completion | docs/research/16gb-agents/B01-workload.md:28 | 불명 |
| 턴 지연은 | 6.3 | 배 | s | docs/research/16gb-agents/B01-workload.md:31 | 불명 |
| 중앙 | 63.4 | s | s | docs/research/16gb-agents/B01-workload.md:31 | 불명 |
| 중앙 s p90 | 392.1 | s | s | docs/research/16gb-agents/B01-workload.md:31 | 불명 |
| 연속 요청 간격 중앙값은 | 20.8 | 초 | 미상 | docs/research/16gb-agents/B01-workload.md:32 | 불명 |
| 요청 간격 중앙값은 20.8초다 | 20.8 | s | 미상 | docs/research/16gb-agents/B01-workload.md:32 | 불명 |
| median interval is only | 20.8 | s | 미상 | docs/research/16gb-agents/B01-workload.md:32 | 불명 |
| is only s and | 90 | % | 미상 | docs/research/16gb-agents/B01-workload.md:32 | 불명 |
| of intervals are below | 120.6 | s | 미상 | docs/research/16gb-agents/B01-workload.md:32 | 불명 |
| 요청의 | 80.6 | % | 미상 | docs/research/16gb-agents/B01-workload.md:33 | 불명 |
| 요청의 80.6%가 프롬프트의 | 90 | % | 미상 | docs/research/16gb-agents/B01-workload.md:33 | 불명 |
| 80.6%가 프롬프트의 이상을 재사용한다 | 80.6 | % | 미상 | docs/research/16gb-agents/B01-workload.md:33 | 불명 |
| 미상 | 80.6 | % | 미상 | docs/research/16gb-agents/B01-workload.md:33 | 불명 |
| requests reuse at least | 90 | % | 미상 | docs/research/16gb-agents/B01-workload.md:33 | 불명 |
| 시 append 토큰은 전체의 | 3.7 | % | ISL_new | docs/research/16gb-agents/B01-workload.md:34 | 불명 |
| 통용 수치는 TTFT p95 | 500 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:38 | 불명 |
| p95 ms, ITL p95 | 50 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:38 | 불명 |
| ms, ITL p95 ms다 | 500 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:38 | 불명 |
| ms | 50 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:38 | 불명 |
| "p95 TTFT | 500 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:38 | 불명 |
| prompt tokens" "p95 ITL | 50 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:38 | 불명 |
| 지표가 아니라 goodput으로 판정한다 | 97 | % | 미상 | docs/research/16gb-agents/B01-workload.md:39 | 불명 |
| 미상 | 97 | % | 미상 | docs/research/16gb-agents/B01-workload.md:39 | 불명 |
| 채팅용 P99 목표는 TTFT | 300 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:40 | 불명 |
| 목표는 TTFT ms, ITL | 50 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:40 | 불명 |
| TTFT ms, ITL ms다 | 300 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:40 | 불명 |
| ms | 50 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:40 | 불명 |
| "Interactive chat | 300 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:40 | 불명 |
| ms | 50 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:40 | 불명 |
| 체감 임계는 TTFT | 200 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:41 | 불명 |
| 임계는 TTFT ms 우수 | 500 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:41 | 불명 |
| ms 우수 ms 허용이다 | 200 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:41 | 불명 |
| ms | 500 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:41 | 불명 |
| "TTFT of | 200 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:41 | 불명 |
| is excellent TTFT of | 500 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:41 | 불명 |
| 미상 | 16 | GB | @16K | docs/research/16gb-agents/B01-workload.md:42 | 불명 |
| 8B Q4 단일 스트림은 | 34.3 | tok/s | @16K | docs/research/16gb-agents/B01-workload.md:42 | 불명 |
| Q4 단일 스트림은 tok/s(@16K)다 | 34.3 | tok/s | @16K | docs/research/16gb-agents/B01-workload.md:42 | 불명 |
| 카드의 프롬프트 처리량은 약 | 3982 | tok/s | 미상 | docs/research/16gb-agents/B01-workload.md:43 | 불명 |
| 프롬프트 처리량은 약 tok/s다 | 3982 | tok/s | 미상 | docs/research/16gb-agents/B01-workload.md:43 | 불명 |
| "RTX Ti | 16 | GB | 미상 | docs/research/16gb-agents/B01-workload.md:43 | 불명 |
| "RTX Ti 16GB | 16 | GB | 미상 | docs/research/16gb-agents/B01-workload.md:43 | 불명 |
| GB | 288 | GB | 미상 | docs/research/16gb-agents/B01-workload.md:43 | 불명 |
| 미상 | 0.18 | % | 0.06~0.18% | docs/research/16gb-agents/B01-workload.md:44 | 불명 |
| BFCL AST 통과율은 약 | 70 | % | 69.81% | docs/research/16gb-agents/B01-workload.md:46 | 불명 |
| AST 통과율은 약 70%다 | 69.81 | % | 69.81% | docs/research/16gb-agents/B01-workload.md:46 | 불명 |
| "AST accepted | 69.81 | % | 69.81% | docs/research/16gb-agents/B01-workload.md:46 | 불명 |
| 미상 | 8 | % | 미상 | docs/research/16gb-agents/B01-workload.md:47 | 불명 |
| 에이전트의 SWE-bench Verified 해결률은 | 97 | % | high | docs/research/16gb-agents/B01-workload.md:48 | 실측 |
| SWE-bench Verified 해결률은 76~97%다 | 76.8 | % | high | docs/research/16gb-agents/B01-workload.md:48 | 실측 |
| 미상 | 97 | % | high | docs/research/16gb-agents/B01-workload.md:48 | 실측 |
| mini-SWE-agent | 76.8 | % | high | docs/research/16gb-agents/B01-workload.md:48 | 실측 |
| on SWE-bench Verified with | 97 | % | high | docs/research/16gb-agents/B01-workload.md:48 | 실측 |
| vLLM 재시작은 | 59 | s | range 58–60 s | docs/research/16gb-agents/B01-workload.md:49 | 불명 |
| vLLM 재시작은 s, 콜드부팅은 | 400 | s | range 58–60 s | docs/research/16gb-agents/B01-workload.md:49 | 불명 |
| 재시작은 s, 콜드부팅은 s다 | 59 | s | range 58–60 s | docs/research/16gb-agents/B01-workload.md:49 | 불명 |
| s | 400 | s | range 58–60 s | docs/research/16gb-agents/B01-workload.md:49 | 불명 |
| answered its health check | 59 | s | range 58–60 s | docs/research/16gb-agents/B01-workload.md:49 | 불명 |
| at the median (range | 60 | s | range 58–60 s | docs/research/16gb-agents/B01-workload.md:49 | 불명 |
| the fresh pod took | 400 | s | range 58–60 s | docs/research/16gb-agents/B01-workload.md:49 | 불명 |
| 미상 | 20 | 분 | 미상 | docs/research/16gb-agents/B01-workload.md:50 | 불명 |
| 분 재시작 1회가 | 99.9 | % | 미상 | docs/research/16gb-agents/B01-workload.md:50 | 불명 |
| 재시작 1회가 월 예산의 | 46 | % | 미상 | docs/research/16gb-agents/B01-workload.md:50 | 불명 |
| 월 예산의 46%를 쓴다 | 43.2 | 분 | 미상 | docs/research/16gb-agents/B01-workload.md:50 | 불명 |
| 분 중 | 46 | % | 미상 | docs/research/16gb-agents/B01-workload.md:50 | 불명 |
| that takes minutes uses | 46 | % | 미상 | docs/research/16gb-agents/B01-workload.md:50 | 불명 |
| 섞으면 이후 모든 산정이 | 2 | 배 | 미상 | docs/research/16gb-agents/B01-workload.md:54 | 불명 |
| 메모리는 입력 토큰이 지배한다.** | 16 | GB | Opus | docs/research/16gb-agents/B01-workload.md:65 | 인용 |
| 있는 스텝의 비율은 Claude | 85.9 | % | 평균 | docs/research/16gb-agents/B01-workload.md:67 | 불명 |
| 스텝의 비율은 Claude Codex | 86.7 | % | 평균 | docs/research/16gb-agents/B01-workload.md:67 | 불명 |
| vs 보고값 tok 오차 | 0.66 | % | 20,237 + 2,635×33 = 107,192 tok, 상한 추정 | docs/research/16gb-agents/B01-workload.md:78 | 실측 |
| 이내(0.74×, 0.96×)이므로 "30k~100k"가 **호출의 | 99 | % | 실측 B | docs/research/16gb-agents/B01-workload.md:88 | 실측 |
| tok으로 상한을 넘고 p99는 | 1.72 | 배 | 실측 B | docs/research/16gb-agents/B01-workload.md:88 | 실측 |
| 미상 | 16 | GB | 124,769 tok | docs/research/16gb-agents/B01-workload.md:90 | 불명 |
| Opus 등급 p90(124,769 tok)은 | 16 | GB | 124,769 tok | docs/research/16gb-agents/B01-workload.md:90 | 불명 |
| 연속 요청 간격 중앙값이 | 20.8 | s | 실측 D | docs/research/16gb-agents/B01-workload.md:102 | 실측 |
| 서비스 시간은 TTFT 디코드로 | 8.6 | s | 실측 D | docs/research/16gb-agents/B01-workload.md:102 | 실측 |
| (실측 D). 즉 **간격의 | 70 | % | 실측 D | docs/research/16gb-agents/B01-workload.md:102 | 실측 |
| 방향이다 턴 중앙 지연 | 63.4 | s | 실측 D | docs/research/16gb-agents/B01-workload.md:102 | 실측 |
| K | 0 | % | 미상 | docs/research/16gb-agents/B01-workload.md:108 | 불명 |
| 미상 | 34.3 | tok/s | 미상 | docs/research/16gb-agents/B01-workload.md:108 | 불명 |
| tok/s | 4115 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:108 | 불명 |
| ms | 6.15 | s | 미상 | docs/research/16gb-agents/B01-workload.md:108 | 불명 |
| s | 10.27 | s | 미상 | docs/research/16gb-agents/B01-workload.md:108 | 불명 |
| s | 49.4 | % | 미상 | docs/research/16gb-agents/B01-workload.md:108 | 불명 |
| K | 96.3 | % | 미상 | docs/research/16gb-agents/B01-workload.md:109 | 불명 |
| 미상 | 34.3 | tok/s | 미상 | docs/research/16gb-agents/B01-workload.md:109 | 불명 |
| tok/s | 152 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:109 | 불명 |
| ms | 6.15 | s | 미상 | docs/research/16gb-agents/B01-workload.md:109 | 불명 |
| s | 6.3 | s | 미상 | docs/research/16gb-agents/B01-workload.md:109 | 불명 |
| 미상 | 30.3 | % | 미상 | docs/research/16gb-agents/B01-workload.md:109 | 불명 |
| K | 0 | % | 미상 | docs/research/16gb-agents/B01-workload.md:110 | 불명 |
| 미상 | 25.5 | tok/s | 미상 | docs/research/16gb-agents/B01-workload.md:110 | 불명 |
| tok/s | 8229 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:110 | 불명 |
| ms | 8.27 | s | 미상 | docs/research/16gb-agents/B01-workload.md:110 | 불명 |
| s | 16.5 | s | 미상 | docs/research/16gb-agents/B01-workload.md:110 | 불명 |
| s | 79.3 | % | 미상 | docs/research/16gb-agents/B01-workload.md:110 | 불명 |
| K | 96.3 | % | 미상 | docs/research/16gb-agents/B01-workload.md:111 | 불명 |
| 미상 | 25.5 | tok/s | 미상 | docs/research/16gb-agents/B01-workload.md:111 | 불명 |
| tok/s | 304 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:111 | 불명 |
| ms | 8.27 | s | 미상 | docs/research/16gb-agents/B01-workload.md:111 | 불명 |
| s | 8.58 | s | 미상 | docs/research/16gb-agents/B01-workload.md:111 | 불명 |
| 미상 | 41.2 | % | 미상 | docs/research/16gb-agents/B01-workload.md:111 | 불명 |
| prefix cache 적중률 | 96.3 | % | 1,303/35,182 | docs/research/16gb-agents/B01-workload.md:113 | 실측 |
| 왔다 [S2]. Vesta는 요청의 | 80.6 | % | 1,303/35,182 | docs/research/16gb-agents/B01-workload.md:113 | 실측 |
| Vesta는 요청의 80.6%가 프롬프트의 | 90 | % | 1,303/35,182 | docs/research/16gb-agents/B01-workload.md:113 | 실측 |
| 이상을 재사용한다고 보고하므로 [S6] | 96.3 | % | 1,303/35,182 | docs/research/16gb-agents/B01-workload.md:113 | 실측 |
| 미상 | 31.5 | % | 16K, 캐시 적중 | docs/research/16gb-agents/B01-workload.md:119 | 불명 |
| 미상 | 0.31 | % | 16K, 캐시 적중 | docs/research/16gb-agents/B01-workload.md:119 | 불명 |
| 미상 | 18.35 | % | 16K, 캐시 적중 | docs/research/16gb-agents/B01-workload.md:119 | 불명 |
| 미상 | 72 | % | 캐시 미적중 근사 | docs/research/16gb-agents/B01-workload.md:120 | 불명 |
| 미상 | 19.35 | % | 캐시 미적중 근사 | docs/research/16gb-agents/B01-workload.md:120 | 불명 |
| 미상 | 86.24 | % | 캐시 미적중 근사 | docs/research/16gb-agents/B01-workload.md:120 | 불명 |
| 세션 내 간격은 중앙 | 20.8 | s | CV=1 고정 | docs/research/16gb-agents/B01-workload.md:122 | 실측 |
| 간격은 중앙 s, p90 | 120.6 | s | CV=1 고정 | docs/research/16gb-agents/B01-workload.md:122 | 실측 |
| s, p90 s, p99 | 594.1 | s | CV=1 고정 | docs/research/16gb-agents/B01-workload.md:122 | 실측 |
| p99 s로 [S6] 꼬리가 | 28.6 | 배 | CV=1 고정 | docs/research/16gb-agents/B01-workload.md:122 | 실측 |
| 적합했을 때 형상모수와 변동계수가 | 20 | 분 | CV=1 고정 | docs/research/16gb-agents/B01-workload.md:122 | 실측 |
| 미상 | 16 | GB | 실측 F | docs/research/16gb-agents/B01-workload.md:124 | 실측 |
| 두고(실측 E의 E[K]=1.57에 여유 | 27 | % | 실측 F | docs/research/16gb-agents/B01-workload.md:124 | 실측 |
| 강제로 동시 디코드하면 스트림당 | 6.86 | tok/s | 실측 F | docs/research/16gb-agents/B01-workload.md:124 | 실측 |
| 동시 디코드하면 스트림당 tok/s(ITL | 145.8 | ms | 실측 F | docs/research/16gb-agents/B01-workload.md:124 | 실측 |
| ms)로 떨어져 대화형 합격선을 | 2.9 | 배 | 실측 F | docs/research/16gb-agents/B01-workload.md:124 | 실측 |
| 공개 합격선을 그대로 인용**하고 | 16 | GB | 미상 | docs/research/16gb-agents/B01-workload.md:128 | 인용 |
| 출처ID | 16 | GB | 미상 | docs/research/16gb-agents/B01-workload.md:130 | 인용 |
| TTFT p95 | 500 | ms | 프롬프트 ≤2,000 tok 구간 | docs/research/16gb-agents/B01-workload.md:132 | 불명 |
| TTFT p99 | 300 | ms | 입력이 2,000 tok 초과 | docs/research/16gb-agents/B01-workload.md:133 | 불명 |
| ITL p95 | 50 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:134 | 불명 |
| ITL p99 | 120 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:135 | 불명 |
| goodput | 97 | % | TTFT·ITL 동시 충족 | docs/research/16gb-agents/B01-workload.md:136 | 불명 |
| `새 기준:` | 99.9 | % | 미상 | docs/research/16gb-agents/B01-workload.md:137 | 불명 |
| 태스크 성공률 | 76.8 | % | Opus 5 | docs/research/16gb-agents/B01-workload.md:138 | 실측 |
| %(Claude Opus) | 97 | % | Opus 5 | docs/research/16gb-agents/B01-workload.md:138 | 실측 |
| `새 기준:` p95 | 90 | s | SLO만 존재 | docs/research/16gb-agents/B01-workload.md:139 | 불명 |
| `새 기준:` TTFT p95 | 2000 | ms | 실측 D | docs/research/16gb-agents/B01-workload.md:141 | 실측 |
| 40K 컨텍스트에서 prefix 적중률 | 96.3 | % | 실측 D | docs/research/16gb-agents/B01-workload.md:141 | 실측 |
| 96.3%면 신규 prefill은 tok이고 | 3982 | tok/s | 실측 D | docs/research/16gb-agents/B01-workload.md:141 | 실측 |
| 신규 prefill은 tok이고 tok/s로 | 372 | ms | 실측 D | docs/research/16gb-agents/B01-workload.md:141 | 실측 |
| 첫 샘플 지연을 더해 | 2000 | ms | 실측 D | docs/research/16gb-agents/B01-workload.md:141 | 실측 |
| 스트림·캐시 적중 시 실측치는 | 304 | ms | 실측 D | docs/research/16gb-agents/B01-workload.md:141 | 실측 |
| 시 실측치는 ms(32K)이므로 여유는 | 6.6 | 배 | 실측 D | docs/research/16gb-agents/B01-workload.md:141 | 실측 |
| `새 기준:` ITL p95 | 50 | ms | 실측 G | docs/research/16gb-agents/B01-workload.md:143 | 실측 |
| 42.1K tok.** 근거: 32K에서 | 25.5 | tok/s | 실측 G | docs/research/16gb-agents/B01-workload.md:143 | 실측 |
| tok.** 근거: 32K에서 tok/s | 39.2 | ms | 실측 G | docs/research/16gb-agents/B01-workload.md:143 | 실측 |
| tok/s ms로 통과, 64K에서 | 13 | tok/s | 실측 G | docs/research/16gb-agents/B01-workload.md:143 | 실측 |
| ms로 통과, 64K에서 tok/s | 76.9 | ms | 실측 G | docs/research/16gb-agents/B01-workload.md:143 | 실측 |
| 64K에서 tok/s ms로 실패. | 50 | ms | 실측 G | docs/research/16gb-agents/B01-workload.md:143 | 실측 |
| ms로 실패. ms 경계( | 20 | tok/s | 실측 G | docs/research/16gb-agents/B01-workload.md:143 | 실측 |
| `새 기준:` 스트림당 | 10 | tok/s | 실측 F | docs/research/16gb-agents/B01-workload.md:145 | 실측 |
| tok/s.** 근거: 단어/토큰 기준 | 10 | tok/s | 실측 F | docs/research/16gb-agents/B01-workload.md:145 | 실측 |
| 단어/분으로, 성인 묵독(200~300 단어/분)의 | 1.5 | 배 | 실측 F | docs/research/16gb-agents/B01-workload.md:145 | 실측 |
| 환산표 참조]. 단일 스트림 | 34.3 | tok/s | 실측 F | docs/research/16gb-agents/B01-workload.md:145 | 실측 |
| 참조]. 단일 스트림 tok/s는 | 3.4 | 배 | 실측 F | docs/research/16gb-agents/B01-workload.md:145 | 실측 |
| 3.4배 여유, 5스트림 분할 | 6.86 | tok/s | 실측 F | docs/research/16gb-agents/B01-workload.md:145 | 실측 |
| 기준:` 툴콜 스키마 유효율 | 99.9 | % | 8% | docs/research/16gb-agents/B01-workload.md:147 | 불명 |
| vLLM에서 25건 중 2건( | 8 | % | 8% | docs/research/16gb-agents/B01-workload.md:147 | 불명 |
| 2건(8%)이 실패했고 [S15], 켜면 | 100 | % | 8% | docs/research/16gb-agents/B01-workload.md:147 | 불명 |
| [S15]. 스키마 검사만으로는 실패율이 | 0.18 | % | 8% | docs/research/16gb-agents/B01-workload.md:147 | 불명 |
| 실패율이 0.06~0.18%까지 내려가므로 [S9] | 99.9 | % | 8% | docs/research/16gb-agents/B01-workload.md:147 | 불명 |
| 성공률 8B Q4 등급은 | 40 | % | S9 | docs/research/16gb-agents/B01-workload.md:149 | 실측 |
| 상위 모델은 SWE-bench Verified | 97 | % | S9 | docs/research/16gb-agents/B01-workload.md:149 | 실측 |
| 툴콜 정확도는 실사용 요청에서 | 72.1 | % | S9 | docs/research/16gb-agents/B01-workload.md:149 | 실측 |
| 실사용 요청에서 66.7~72.1%로 벤치마크형 | 96 | % | S9 | docs/research/16gb-agents/B01-workload.md:149 | 실측 |
| 요청에서 66.7~72.1%로 벤치마크형 94~96%보다 | 39 | % | S9 | docs/research/16gb-agents/B01-workload.md:149 | 실측 |
| 성공률은 툴콜 정확도의 누적이므로 | 40 | % | S9 | docs/research/16gb-agents/B01-workload.md:149 | 실측 |
| `새 기준:` MTTR p95 | 90 | s | 실측 H | docs/research/16gb-agents/B01-workload.md:151 | 실측 |
| p95 s.** 근거: 재시작 | 59 | s | 실측 H | docs/research/16gb-agents/B01-workload.md:151 | 실측 |
| 재시작 s(즉시 감지) 가용성 | 99.9795 | % | 실측 H | docs/research/16gb-agents/B01-workload.md:151 | 실측 |
| 재시작 s(즉시 감지) 가용성 | 89 | s | 실측 H | docs/research/16gb-agents/B01-workload.md:151 | 실측 |
| 가용성 s(k8s 기본 probe | 30 | s | 실측 H | docs/research/16gb-agents/B01-workload.md:151 | 실측 |
| 기본 probe, s 추가) | 99.9691 | % | 실측 H | docs/research/16gb-agents/B01-workload.md:151 | 실측 |
| 기본 probe, s 추가) | 430 | s | 실측 H | docs/research/16gb-agents/B01-workload.md:151 | 실측 |
| probe, s 추가) s(콜드부팅) | 99.8507 | % | 실측 H | docs/research/16gb-agents/B01-workload.md:151 | 실측 |
| s 추가) s(콜드부팅) 99.8507%로 | 99.9 | % | 실측 H | docs/research/16gb-agents/B01-workload.md:151 | 실측 |
| 추가) s(콜드부팅) 99.8507%로 예산( | 43.2 | 분 | 실측 H | docs/research/16gb-agents/B01-workload.md:151 | 실측 |
| 초과한다 [S5][S11] (실측 H). | 90 | s | 실측 H | docs/research/16gb-agents/B01-workload.md:151 | 실측 |
| S1·S2·S3·S6·S7·S8·S9·S16 (코딩 에이전트 워크로드· | 16 | GB | 코딩 에이전트 워크로드·16GB 실측·에이전트 도착 과정 | docs/research/16gb-agents/B01-workload.md:176 | 실측 |
| 스트림당 디코드율 | 6.86 | tok/s | ITL 2.9× 위반 | docs/research/16gb-agents/B01-workload.md:186 | 실측 |
| tok/s (실측 F), ITL | 145.8 | ms | ITL 2.9× 위반 | docs/research/16gb-agents/B01-workload.md:186 | 실측 |
| ms 로 ITL p95 | 50 | ms | ITL 2.9× 위반 | docs/research/16gb-agents/B01-workload.md:186 | 실측 |
| 불가, 5태스크 순수 디코드 | 76.1 | 분 | ITL 2.9× 위반 | docs/research/16gb-agents/B01-workload.md:186 | 실측 |
| 스트림당 디코드율 | 34.3 | tok/s | 꼬리 지연 76분 | docs/research/16gb-agents/B01-workload.md:187 | 불명 |
| 디코드율 tok/s [S7], ITL | 29.2 | ms | 꼬리 지연 76분 | docs/research/16gb-agents/B01-workload.md:187 | 불명 |
| ms 로 ITL p95 | 50 | ms | 꼬리 지연 76분 | docs/research/16gb-agents/B01-workload.md:187 | 불명 |
| 충족, 5태스크 순수 디코드 | 15.2 | 분 | 꼬리 지연 76분 | docs/research/16gb-agents/B01-workload.md:187 | 불명 |
| 큐 대기 p95 | 15.2 | 분 | 꼬리 지연 76분 | docs/research/16gb-agents/B01-workload.md:187 | 불명 |
| 큐 대기 p95 4×15.2분 | 60.8 | 분 | 꼬리 지연 76분 | docs/research/16gb-agents/B01-workload.md:187 | 불명 |
| 순서 최악 (마지막 태스크 | 76 | 분 | 꼬리 지연 76분 | docs/research/16gb-agents/B01-workload.md:187 | 불명 |
| 기각 (꼬리 지연 | 76 | 분 | 꼬리 지연 76분 | docs/research/16gb-agents/B01-workload.md:187 | 불명 |
| 스트림당 디코드율 | 17.2 | tok/s | 마지막 45분 | docs/research/16gb-agents/B01-workload.md:188 | 불명 |
| 스트림당 디코드율 tok/s | 2 | 분 | 마지막 45분 | docs/research/16gb-agents/B01-workload.md:188 | 불명 |
| 디코드율 tok/s (2분할), ITL | 58.3 | ms | 마지막 45분 | docs/research/16gb-agents/B01-workload.md:188 | 불명 |
| ms, 5태스크 순수 디코드 | 38.1 | 분 | 마지막 45분 | docs/research/16gb-agents/B01-workload.md:188 | 불명 |
| 완료 순서 중간 (마지막 | 45 | 분 | 마지막 45분 | docs/research/16gb-agents/B01-workload.md:188 | 불명 |
| ITL p95 | 50 | ms | 마지막 45분 | docs/research/16gb-agents/B01-workload.md:188 | 불명 |
| 미달, 큐 대기 p95 | 7.6 | 분 | 마지막 45분 | docs/research/16gb-agents/B01-workload.md:188 | 불명 |
| 큐 대기 p95 3×7.6분 | 22.8 | 분 | 마지막 45분 | docs/research/16gb-agents/B01-workload.md:188 | 불명 |
| 5스트림 강제 시 ITL | 145.8 | ms | 50 ms | docs/research/16gb-agents/B01-workload.md:190 | 실측 |
| ITL ms로 대화형 합격선( | 50 | ms | 50 ms | docs/research/16gb-agents/B01-workload.md:190 | 실측 |
| ms)을 위반하지만 [S4], 2스트림이면 | 58.3 | ms | 50 ms | docs/research/16gb-agents/B01-workload.md:190 | 실측 |
| 2스트림이면 ms로 근접한다. 남는 | 8.3 | ms | 50 ms | docs/research/16gb-agents/B01-workload.md:190 | 실측 |
| 컨텍스트를 32K로 낮춰 확보한다( | 39.2 | ms | 50 ms | docs/research/16gb-agents/B01-workload.md:190 | 실측 |
| 32K로 낮춰 확보한다(39.2 ms | 2 | 분 | 50 ms | docs/research/16gb-agents/B01-workload.md:190 | 실측 |
| 낮춰 확보한다(39.2 ms 2분할 | 78.4 | ms | 50 ms | docs/research/16gb-agents/B01-workload.md:190 | 실측 |
| 16K 이하**가 실제 조합이다 | 29.2 | ms | 50 ms | docs/research/16gb-agents/B01-workload.md:190 | 실측 |
| 이하**가 실제 조합이다: ms | 58.4 | ms | 50 ms | docs/research/16gb-agents/B01-workload.md:190 | 실측 |
| 실제 조합이다: ms ms도 | 50 | ms | 50 ms | docs/research/16gb-agents/B01-workload.md:190 | 실측 |
| 초과이므로 **동시 2는 ITL | 50 | ms | 50 ms | docs/research/16gb-agents/B01-workload.md:190 | 실측 |
| p95 | 50 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:192 | 불명 |
| 스트림 @16K | 29.2 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:194 | 불명 |
| 스트림 @16K | 58.4 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:195 | 불명 |
| 미달 | 8.4 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:195 | 불명 |
| 스트림 @32K | 39.2 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:196 | 불명 |
| 여유 | 10.8 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:196 | 불명 |
| 스트림 @32K | 78.4 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:197 | 불명 |
| 미달 | 28.4 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:197 | 불명 |
| 따라서 **ITL | 50 | ms | 실측 F의 agg gain 1.4 → 9.6 tok/s, 104.1 ms — 여전히 미달 | docs/research/16gb-agents/B01-workload.md:199 | 실측 |
| 1개**이고, 2개를 허용하려면 ITL을 | 60 | ms | 실측 F의 agg gain 1.4 → 9.6 tok/s, 104.1 ms — 여전히 미달 | docs/research/16gb-agents/B01-workload.md:199 | 실측 |
| 이상(실측 F의 agg gain | 9.6 | tok/s | 실측 F의 agg gain 1.4 → 9.6 tok/s, 104.1 ms — 여전히 미달 | docs/research/16gb-agents/B01-workload.md:199 | 실측 |
| F의 agg gain tok/s | 104.1 | ms | 실측 F의 agg gain 1.4 → 9.6 tok/s, 104.1 ms — 여전히 미달 | docs/research/16gb-agents/B01-workload.md:199 | 실측 |
| 엄격 (대화형) | 2000 | ms | 대화형 | docs/research/16gb-agents/B01-workload.md:205 | 불명 |
| ms | 50 | ms | 대화형 | docs/research/16gb-agents/B01-workload.md:205 | 불명 |
| 미상 | 76 | 분 | 대화형 | docs/research/16gb-agents/B01-workload.md:205 | 불명 |
| 미상 | 2000 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:206 | 불명 |
| 미상 | 60 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:206 | 불명 |
| 미상 | 45 | 분 | 미상 | docs/research/16gb-agents/B01-workload.md:206 | 불명 |
| 완화 (배치형) | 5000 | ms | F의 agg gain 상한 1.8× | docs/research/16gb-agents/B01-workload.md:207 | 불명 |
| ms | 150 | ms | F의 agg gain 상한 1.8× | docs/research/16gb-agents/B01-workload.md:207 | 불명 |
| 미상 | 76 | 분 | F의 agg gain 상한 1.8× | docs/research/16gb-agents/B01-workload.md:207 | 불명 |
| 동시 5로도 총 시간이 | 76 | 분 | 실측 F, agg gain 1.0~1.8× | docs/research/16gb-agents/B01-workload.md:209 | 실측 |
| 프롬프트는 tok으로 100k 상한의 | 2.28 | 배 | S1 | docs/research/16gb-agents/B01-workload.md:216 | 인용 |
| 상한의 2.28배, p90은 tok으로 | 15 | 배 | S1 | docs/research/16gb-agents/B01-workload.md:216 | 인용 |
| 성립하고, 사용자 턴·요청 단위에서는 | 15 | 배 | S1 | docs/research/16gb-agents/B01-workload.md:216 | 인용 |
| 반증 자료: duty cycle | 41.2 | % | 실측 E | docs/research/16gb-agents/B01-workload.md:219 | 실측 |
| 동시에 디코드 중일 확률은 | 0.31 | % | 실측 E | docs/research/16gb-agents/B01-workload.md:219 | 실측 |
| 0.31%다(실측 E). 간격 중앙값 | 20.8 | s | 실측 E | docs/research/16gb-agents/B01-workload.md:219 | 실측 |
| s 중 서비스 시간이 | 8.6 | s | 실측 E | docs/research/16gb-agents/B01-workload.md:219 | 실측 |
| 1,698건당 스키마 실패가 1~3건(0.06 | 0.18 | % | 99.9% | docs/research/16gb-agents/B01-workload.md:222 | 불명 |
| 1~3건(0.06~0.18%)이고, 가드레일을 켜도 정확도가 | 85.9 | % | 99.9% | docs/research/16gb-agents/B01-workload.md:222 | 불명 |
| 1~3건(0.06~0.18%)이고, 가드레일을 켜도 정확도가 | 85.9 | % | 99.9% | docs/research/16gb-agents/B01-workload.md:222 | 불명 |
| 디코딩을 켜면 스키마 정확도가 | 92 | % | 99.9% | docs/research/16gb-agents/B01-workload.md:222 | 불명 |
| 디코딩을 켜면 스키마 정확도가 | 100 | % | 99.9% | docs/research/16gb-agents/B01-workload.md:222 | 불명 |
| 따라서 JSON 유효율은 게이트( | 99.9 | % | 99.9% | docs/research/16gb-agents/B01-workload.md:222 | 불명 |
| 반증 자료: 디코드가 | 288 | GB | 실측 I | docs/research/16gb-agents/B01-workload.md:225 | 실측 |
| 늘려도 총 tok/s 증가는 | 1.8 | 배 | 실측 I | docs/research/16gb-agents/B01-workload.md:225 | 실측 |
| [S7] 실측 F. 5스트림으로 | 76.1 | 분 | 실측 I | docs/research/16gb-agents/B01-workload.md:225 | 실측 |
| 5스트림으로 76.1분, 1스트림 직렬로 | 15.2 | 분 | 실측 I | docs/research/16gb-agents/B01-workload.md:225 | 실측 |
| 76.1분, 1스트림 직렬로 15.2분×5 | 76 | 분 | 실측 I | docs/research/16gb-agents/B01-workload.md:225 | 실측 |
| [S2]; 세션 내 간격 | 20.8 | s | 완전한 1줄, 말줄임 없음 | docs/research/16gb-agents/B01-workload.md:233 | 인용 |
| 간격 s [S6]; 디코드율 | 13 | tok/s | 완전한 1줄, 말줄임 없음 | docs/research/16gb-agents/B01-workload.md:233 | 인용 |
| 디코드율 tok/s @4K/16K/32K/64K, prefill | 3982 | tok/s | 완전한 1줄, 말줄임 없음 | docs/research/16gb-agents/B01-workload.md:233 | 인용 |
| prefill tok/s [S7]; 재시작 | 430 | s | 완전한 1줄, 말줄임 없음 | docs/research/16gb-agents/B01-workload.md:233 | 인용 |
| tok (%.1fk)'%(format(T0+20*INC,','),(T0+20*INC)/1000.0,format(T0+33*INC,','),(T0+33*INC)/1000.0)); print('cum check | 33 | x | 25.5,n*O/25.5/60,n*O/25.5/60*5 | docs/research/16gb-agents/B01-workload.md:236 | 불명 |
| pct'%(format(33*35182,','),(33*35182-1153341)/(33*35182)*100)); print('[B] band'); [print('% | 10 | s | 25.5,n*O/25.5/60,n*O/25.5/60*5 | docs/research/16gb-agents/B01-workload.md:236 | 불명 |
| R]; b=(math.log(13.0)-math.log(25.5))/(math.log(65536)-math.log(32768)); X=math.exp(math.log(32768)+(math.log(20.0)-math.log(25.5))/b); print('need | 20 | tok/s | 25.5,n*O/25.5/60,n*O/25.5/60*5 | docs/research/16gb-agents/B01-workload.md:236 | 불명 |
| cum check | 33 | x | 미상 | docs/research/16gb-agents/B01-workload.md:245 | 불명 |
| copilot user-turn p50=227,600 | 2.28 | x | 15.0x100k | docs/research/16gb-agents/B01-workload.md:250 | 불명 |
| user-turn p50=227,600 (2.28x100k) p90=1,500,000 | 15 | x | 15.0x100k | docs/research/16gb-agents/B01-workload.md:250 | 불명 |
| cached= pct rate=34.3 TTFT | 4115 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:256 | 불명 |
| pct rate=34.3 TTFT=4,115ms decode | 6.15 | s | 미상 | docs/research/16gb-agents/B01-workload.md:256 | 불명 |
| rate=34.3 TTFT=4,115ms decode=6.15s service | 10.27 | s | 미상 | docs/research/16gb-agents/B01-workload.md:256 | 불명 |
| cached= pct rate=34.3 TTFT | 152 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:257 | 불명 |
| pct rate=34.3 TTFT=152ms decode | 6.15 | s | 미상 | docs/research/16gb-agents/B01-workload.md:257 | 불명 |
| rate=34.3 TTFT=152ms decode=6.15s service | 6.3 | s | 미상 | docs/research/16gb-agents/B01-workload.md:257 | 불명 |
| cached= pct rate=25.5 TTFT | 8229 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:258 | 불명 |
| pct rate=25.5 TTFT=8,229ms decode | 8.27 | s | 미상 | docs/research/16gb-agents/B01-workload.md:258 | 불명 |
| rate=25.5 TTFT=8,229ms decode=8.27s service | 16.5 | s | 미상 | docs/research/16gb-agents/B01-workload.md:258 | 불명 |
| cached= pct rate=25.5 TTFT | 304 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:259 | 불명 |
| pct rate=25.5 TTFT=304ms decode | 8.27 | s | 미상 | docs/research/16gb-agents/B01-workload.md:259 | 불명 |
| rate=25.5 TTFT=304ms decode=8.27s service | 8.58 | s | 미상 | docs/research/16gb-agents/B01-workload.md:259 | 불명 |
| agg gain | 1 | x | 미상 | docs/research/16gb-agents/B01-workload.md:264 | 불명 |
| agg gain 1.0x total | 34.3 | tok/s | 미상 | docs/research/16gb-agents/B01-workload.md:264 | 불명 |
| 1.0x total tok/s per-stream | 6.86 | tok/s | 미상 | docs/research/16gb-agents/B01-workload.md:264 | 불명 |
| tok/s per-stream tok/s ITL | 145.8 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:264 | 불명 |
| agg gain | 1.4 | x | 미상 | docs/research/16gb-agents/B01-workload.md:265 | 불명 |
| agg gain 1.4x total | 48 | tok/s | 미상 | docs/research/16gb-agents/B01-workload.md:265 | 불명 |
| 1.4x total tok/s per-stream | 9.6 | tok/s | 미상 | docs/research/16gb-agents/B01-workload.md:265 | 불명 |
| tok/s per-stream tok/s ITL | 104.1 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:265 | 불명 |
| agg gain | 1.8 | x | 미상 | docs/research/16gb-agents/B01-workload.md:266 | 불명 |
| agg gain 1.8x total | 61.7 | tok/s | 미상 | docs/research/16gb-agents/B01-workload.md:266 | 불명 |
| 1.8x total tok/s per-stream | 12.35 | tok/s | 미상 | docs/research/16gb-agents/B01-workload.md:266 | 불명 |
| tok/s per-stream tok/s ITL | 81 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:266 | 불명 |
| K | 45.8 | tok/s | 미상 | docs/research/16gb-agents/B01-workload.md:268 | 불명 |
| K: tok/s ITL | 21.8 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:268 | 불명 |
| K | 34.3 | tok/s | 미상 | docs/research/16gb-agents/B01-workload.md:269 | 불명 |
| K: tok/s ITL | 29.2 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:269 | 불명 |
| K | 25.5 | tok/s | 미상 | docs/research/16gb-agents/B01-workload.md:270 | 불명 |
| K: tok/s ITL | 39.2 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:270 | 불명 |
| K | 13 | tok/s | 미상 | docs/research/16gb-agents/B01-workload.md:271 | 불명 |
| K: tok/s ITL | 76.9 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:271 | 불명 |
| need | 20 | tok/s | 13.0 | docs/research/16gb-agents/B01-workload.md:272 | 불명 |
| mttr | 59 | s | 미상 | docs/research/16gb-agents/B01-workload.md:274 | 불명 |
| mttr | 89 | s | 미상 | docs/research/16gb-agents/B01-workload.md:275 | 불명 |
| mttr | 430 | s | 미상 | docs/research/16gb-agents/B01-workload.md:276 | 불명 |
| decode 16K | 34.3 | tok/s | 5-way | docs/research/16gb-agents/B01-workload.md:281 | 불명 |
| decode 32K | 25.5 | tok/s | 5-way | docs/research/16gb-agents/B01-workload.md:282 | 불명 |
| 보고값 tok 대비 오차 | 0.66 | % | 상한 추정 | docs/research/16gb-agents/B01-workload.md:285 | 계산 |
| cycle (W2).** 캐시 적중 | 96.3 | % | W2 | docs/research/16gb-agents/B01-workload.md:291 | 불명 |
| 캐시 적중 96.3%에서 16K | 30.3 | % | W2 | docs/research/16gb-agents/B01-workload.md:291 | 불명 |
| 적중 96.3%에서 16K 30.3%·32K | 41.2 | % | W2 | docs/research/16gb-agents/B01-workload.md:291 | 불명 |
| 96.3%에서 16K 30.3%·32K 미적중에서는 | 49.4 | % | W2 | docs/research/16gb-agents/B01-workload.md:291 | 불명 |
| 96.3%에서 16K 30.3%·32K 미적중에서는 | 79.3 | % | W2 | docs/research/16gb-agents/B01-workload.md:291 | 불명 |
| 49.4%·79.3%다. TTFT는 32K 미적중 | 8229 | ms | W2 | docs/research/16gb-agents/B01-workload.md:291 | 불명 |
| TTFT는 32K 미적중 ms에서 | 2000 | ms | W2 | docs/research/16gb-agents/B01-workload.md:291 | 불명 |
| 미적중 ms에서 ms 기준의 | 4.1 | 배 | W2 | docs/research/16gb-agents/B01-workload.md:291 | 불명 |
| 스트림 분포 (W2).** duty | 31.5 | % | 3+ | docs/research/16gb-agents/B01-workload.md:293 | 불명 |
| duty 31.5%에서 E[K]=1.57/5, P(5) | 0.31 | % | 3+ | docs/research/16gb-agents/B01-workload.md:293 | 불명 |
| 31.5%에서 E[K]=1.57/5, P(5)=0.31%, P(3+) | 18.35 | % | 3+ | docs/research/16gb-agents/B01-workload.md:293 | 불명 |
| E[K]=1.57/5, P(5)=0.31%, P(3+)=18.35%. duty | 72 | % | 3+ | docs/research/16gb-agents/B01-workload.md:293 | 불명 |
| duty 72.0%에서는 E[K]=3.60/5, P(5) | 19.35 | % | 3+ | docs/research/16gb-agents/B01-workload.md:293 | 불명 |
| 72.0%에서는 E[K]=3.60/5, P(5)=19.35%, P(3+) | 86.24 | % | 3+ | docs/research/16gb-agents/B01-workload.md:293 | 불명 |
| agg gain 1.0×면 스트림당 | 6.86 | tok/s | 81.0 ms | docs/research/16gb-agents/B01-workload.md:295 | 불명 |
| gain 1.0×면 스트림당 tok/s(ITL | 145.8 | ms | 81.0 ms | docs/research/16gb-agents/B01-workload.md:295 | 불명 |
| 스트림당 tok/s(ITL ms), 1.4×면 | 9.6 | tok/s | 81.0 ms | docs/research/16gb-agents/B01-workload.md:295 | 불명 |
| tok/s(ITL ms), 1.4×면 tok/s( | 104.1 | ms | 81.0 ms | docs/research/16gb-agents/B01-workload.md:295 | 불명 |
| 1.4×면 tok/s(104.1 ms), 1.8×면 | 12.35 | tok/s | 81.0 ms | docs/research/16gb-agents/B01-workload.md:295 | 불명 |
| tok/s(104.1 ms), 1.8×면 tok/s( | 81 | ms | 81.0 ms | docs/research/16gb-agents/B01-workload.md:295 | 불명 |
| ms)다. 1.8×에서도 ITL p95 | 50 | ms | 81.0 ms | docs/research/16gb-agents/B01-workload.md:295 | 불명 |
| G. ITL 하한과 | 50 | ms | 초기 기재치 41.1K는 재계산 결과 42.1K로 정정 | docs/research/16gb-agents/B01-workload.md:297 | 실측 |
| 4K 16K 32K 64K | 76.9 | ms | 초기 기재치 41.1K는 재계산 결과 42.1K로 정정 | docs/research/16gb-agents/B01-workload.md:297 | 실측 |
| 16K 32K 64K ms. | 20 | tok/s | 초기 기재치 41.1K는 재계산 결과 42.1K로 정정 | docs/research/16gb-agents/B01-workload.md:297 | 실측 |
| vs MTTR (W3).** 재시작 | 59 | s | 64.50분 | docs/research/16gb-agents/B01-workload.md:299 | 불명 |
| MTTR (W3).** 재시작 s | 99.9795 | % | 64.50분 | docs/research/16gb-agents/B01-workload.md:299 | 불명 |
| (W3).** 재시작 s 99.9795%(월 | 8.85 | 분 | 64.50분 | docs/research/16gb-agents/B01-workload.md:299 | 불명 |
| 재시작 s 99.9795%(월 8.85분) | 89 | s | 64.50분 | docs/research/16gb-agents/B01-workload.md:299 | 불명 |
| s 99.9795%(월 8.85분), s | 99.9691 | % | 64.50분 | docs/research/16gb-agents/B01-workload.md:299 | 불명 |
| s 99.9795%(월 8.85분), s | 13.35 | 분 | 64.50분 | docs/research/16gb-agents/B01-workload.md:299 | 불명 |
| 8.85분), s 99.9691%(13.35분), 콜드부팅 | 430 | s | 64.50분 | docs/research/16gb-agents/B01-workload.md:299 | 불명 |
| s 99.9691%(13.35분), 콜드부팅 s | 99.8507 | % | 64.50분 | docs/research/16gb-agents/B01-workload.md:299 | 불명 |
| s 99.9691%(13.35분), 콜드부팅 s | 64.5 | 분 | 64.50분 | docs/research/16gb-agents/B01-workload.md:299 | 불명 |
| 99.9691%(13.35분), 콜드부팅 s 99.8507%(64.50분). | 99.9 | % | 64.50분 | docs/research/16gb-agents/B01-workload.md:299 | 불명 |
| 콜드부팅 s 99.8507%(64.50분). 예산 | 43.2 | 분 | 64.50분 | docs/research/16gb-agents/B01-workload.md:299 | 불명 |
| tok. 순수 디코드는 16K에서 | 15.2 | 분 | 5분할 | docs/research/16gb-agents/B01-workload.md:301 | 불명 |
| 순수 디코드는 16K에서 15.2분(1스트림)· | 76.1 | 분 | 5분할 | docs/research/16gb-agents/B01-workload.md:301 | 불명 |
| 순수 디코드는 16K에서 15.2분(1스트림)·76.1분( | 5 | 분 | 5분할 | docs/research/16gb-agents/B01-workload.md:301 | 불명 |
| 디코드는 16K에서 15.2분(1스트림)·76.1분(5분할), 32K에서 | 20.5 | 분 | 5분할 | docs/research/16gb-agents/B01-workload.md:301 | 불명 |
| 16K에서 15.2분(1스트림)·76.1분(5분할), 32K에서 20.5분· | 102.4 | 분 | 5분할 | docs/research/16gb-agents/B01-workload.md:301 | 불명 |
| 모델의 누적 입력 오차가 | 0.66 | % | 미상 | docs/research/16gb-agents/B01-workload.md:304 | 불명 |
| 캐시 미적중 시 TTFT가 | 8229 | ms | 적중 시 304 ms | docs/research/16gb-agents/B01-workload.md:305 | 불명 |
| TTFT가 ms로, `새 기준` | 2000 | ms | 적중 시 304 ms | docs/research/16gb-agents/B01-workload.md:305 | 불명 |
| ms로, `새 기준` ms의 | 4.1 | 배 | 적중 시 304 ms | docs/research/16gb-agents/B01-workload.md:305 | 불명 |
| 적중이 합격선의 전제조건**이다(적중 시 | 304 | ms | 적중 시 304 ms | docs/research/16gb-agents/B01-workload.md:305 | 불명 |
| 5스트림의 총 완료 시간( | 76.1 | 분 | 15.2분×5=76.0분 | docs/research/16gb-agents/B01-workload.md:306 | 불명 |
| 완료 시간(76.1분)이 1스트림 직렬( | 15.2 | 분 | 15.2분×5=76.0분 | docs/research/16gb-agents/B01-workload.md:306 | 불명 |
| 완료 시간(76.1분)이 1스트림 직렬(15.2분×5 | 76 | 분 | 15.2분×5=76.0분 | docs/research/16gb-agents/B01-workload.md:306 | 불명 |
| U1. ITL | 50 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:312 | 불명 |
| 이유: 16K에서도 | 2 | 분 | 실측 F·G | docs/research/16gb-agents/B01-workload.md:313 | 실측 |
| 이유: 16K에서도 2분할 시 | 58.4 | ms | 실측 F·G | docs/research/16gb-agents/B01-workload.md:313 | 실측 |
| 16K에서도 2분할 시 ms로 | 8.4 | ms | 실측 F·G | docs/research/16gb-agents/B01-workload.md:313 | 실측 |
| 배치 효율 1.4×를 가정해도 | 104.1 | ms | 실측 F·G | docs/research/16gb-agents/B01-workload.md:313 | 실측 |
| 차단요인 | 16 | GB | S7 | docs/research/16gb-agents/B01-workload.md:314 | 실측 |
| 차단요인: 16GB/ | 288 | GB | S7 | docs/research/16gb-agents/B01-workload.md:314 | 실측 |
| 얻는다. 그 값이 이상이면 | 50 | ms | 34.3×1.72/2 = 29.5 tok/s = 33.9 ms | docs/research/16gb-agents/B01-workload.md:315 | 실측 |
| 값이 이상이면 ms가 유지된다(34.3×1.72/2 | 29.5 | tok/s | 34.3×1.72/2 = 29.5 tok/s = 33.9 ms | docs/research/16gb-agents/B01-workload.md:315 | 실측 |
| 이상이면 ms가 유지된다(34.3×1.72/2 tok/s | 33.9 | ms | 34.3×1.72/2 = 29.5 tok/s = 33.9 ms | docs/research/16gb-agents/B01-workload.md:315 | 실측 |
| 공개 수치는 프론티어 모델(76.8 | 97 | % | 실사용 요청 | docs/research/16gb-agents/B01-workload.md:318 | 실측 |
| 8B Q4의 툴콜 정확도는 | 72.1 | % | 실사용 요청 | docs/research/16gb-agents/B01-workload.md:318 | 실측 |
| per-call(35,182 tok)과 per-user-turn(227,600 tok)이 | 6.5 | 배 | harness·모델·태스크 | docs/research/16gb-agents/B01-workload.md:323 | 계산 |
| 스텝, Copilot은 turn당 호출로 | 2 | 배 | S3 | docs/research/16gb-agents/B01-workload.md:324 | 불명 |
| U4. | 16 | GB | 미상 | docs/research/16gb-agents/B01-workload.md:327 | 계산 |
| 40K 컨텍스트 동시 2스트림이 | 16 | GB | 미상 | docs/research/16gb-agents/B01-workload.md:328 | 불명 |
| U5. MTTR | 90 | s | 미상 | docs/research/16gb-agents/B01-workload.md:332 | 불명 |
| gain 이면 동시 ITL | 50 | ms | agg gain | docs/research/16gb-agents/B01-workload.md:343 | 실측 |
| 동시 40K가 | 16 | GB | 미상 | docs/research/16gb-agents/B01-workload.md:344 | 불명 |
| 동시 40K가 16GB의 | 90 | % | 미상 | docs/research/16gb-agents/B01-workload.md:344 | 불명 |
| 적중률 | 90 | % | 미상 | docs/research/16gb-agents/B01-workload.md:345 | 실측 |
| 이면 `새 기준` TTFT | 2000 | ms | 미상 | docs/research/16gb-agents/B01-workload.md:345 | 실측 |
| 미상 | 40 | % | 미상 | docs/research/16gb-agents/B01-workload.md:346 | 불명 |
| 스키마 실패 | 0.1 | % | 미상 | docs/research/16gb-agents/B01-workload.md:347 | 불명 |
| 실패 이면서 의미 오류 | 30 | % | 미상 | docs/research/16gb-agents/B01-workload.md:347 | 불명 |
| 위 V1~V5 조건에서 | 30 | 분 | S4 | docs/research/16gb-agents/B01-workload.md:350 | 불명 |
| goodput | 97 | % | S4 | docs/research/16gb-agents/B01-workload.md:350 | 불명 |

### docs/research/16gb-agents/B02-capacity.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| B02. 용량의 물리 | 16 | GB | 미상 | docs/research/16gb-agents/B02-capacity.md:1 | 불명 |
| NVIDIA GeForce RTX Ti | 16 | GB | GB206, compute capability 12.0 | docs/research/16gb-agents/B02-capacity.md:3 | 실측 |
| 한 줄 결론 | 16 | GB | DeepSeek 계열 | docs/research/16gb-agents/B02-capacity.md:5 | 불명 |
| GQA 모델로는 KV 캐시만 | 20 | GiB | DeepSeek 계열 | docs/research/16gb-agents/B02-capacity.md:5 | 불명 |
| 에이전트 32k 를 단일 | 16 | GB | 미상 | docs/research/16gb-agents/B02-capacity.md:11 | 실측 |
| 성립하지 않는다.** KV 만 | 20 | GiB | 미상 | docs/research/16gb-agents/B02-capacity.md:11 | 실측 |
| 않는다.** KV 만 GiB | 30 | GiB | 미상 | docs/research/16gb-agents/B02-capacity.md:11 | 실측 |
| GiB 로, 실측 가용량 | 14.65 | GiB | 미상 | docs/research/16gb-agents/B02-capacity.md:11 | 실측 |
| 가용량 GiB 를 각각 | 5.35 | GiB | 미상 | docs/research/16gb-agents/B02-capacity.md:11 | 실측 |
| GiB 를 각각 GiB | 15.35 | GiB | 미상 | docs/research/16gb-agents/B02-capacity.md:11 | 실측 |
| 는 배치 1에서 대역폭의 | 88.2 | % | 미상 | docs/research/16gb-agents/B02-capacity.md:12 | 불명 |
| 더 줘도 단일 스트림은 | 12 | % | 미상 | docs/research/16gb-agents/B02-capacity.md:12 | 불명 |
| 선형으로 늘어 32k→128k 에서 | 4 | 배 | 미상 | docs/research/16gb-agents/B02-capacity.md:12 | 불명 |
| Llama-3.1-8B 5×32k 는 bf16 | 20 | GiB | MLA | docs/research/16gb-agents/B02-capacity.md:13 | 불명 |
| 는 bf16 GiB q4 | 5 | GiB | MLA | docs/research/16gb-agents/B02-capacity.md:13 | 불명 |
| 에서 Mistral-7B(SWA)는 bf16 로도 | 2.5 | GiB | MLA | docs/research/16gb-agents/B02-capacity.md:13 | 불명 |
| bf16 로도 GiB, DeepSeek-V2-Lite(MLA)는 | 4.746 | GiB | MLA | docs/research/16gb-agents/B02-capacity.md:13 | 불명 |
| KV 구조를 바꾸는 쪽이 | 8 | 배 | MLA | docs/research/16gb-agents/B02-capacity.md:13 | 불명 |
| 않는다.** 실측에서 스트림은 처리량이 | 6 | % | 1,623→2,077 ms | docs/research/16gb-agents/B02-capacity.md:14 | 실측 |
| 않는다.** 실측에서 스트림은 처리량이 | 407.1 | tok/s | 1,623→2,077 ms | docs/research/16gb-agents/B02-capacity.md:14 | 실측 |
| 늘어나는 대신 TTFT 가 | 28 | % | 1,623→2,077 ms | docs/research/16gb-agents/B02-capacity.md:14 | 실측 |
| 늘어나는 대신 TTFT 가 | 2077 | ms | 1,623→2,077 ms | docs/research/16gb-agents/B02-capacity.md:14 | 실측 |
| TTFT 가 ms) 나빠진다. | 16 | GB | 1,623→2,077 ms | docs/research/16gb-agents/B02-capacity.md:14 | 실측 |
| 하드웨어 열 스로틀 플래그가 | 30 | 분 | 미상 | docs/research/16gb-agents/B02-capacity.md:15 | 실측 |
| RTX Ti | 16 | GB | 미상 | docs/research/16gb-agents/B02-capacity.md:27 | 불명 |
| 16GB 의 메모리 대역폭 | 448 | GB | 미상 | docs/research/16gb-agents/B02-capacity.md:27 | 불명 |
| "Memory Bandwidth | 448 | GB | 미상 | docs/research/16gb-agents/B02-capacity.md:27 | 불명 |
| FLOP/B, H100 ridge 보다 | 4.6 | 배 | 미상 | docs/research/16gb-agents/B02-capacity.md:32 | 불명 |
| 스트림에서 | 6 | % | 미상 | docs/research/16gb-agents/B02-capacity.md:33 | 불명 |
| t/s | 34 | % | 미상 | docs/research/16gb-agents/B02-capacity.md:33 | 불명 |
| t/s | 6 | % | 미상 | docs/research/16gb-agents/B02-capacity.md:33 | 불명 |
| llama.cpp Q4_K_M 가중치 | 5.3 | GiB | 미상 | docs/research/16gb-agents/B02-capacity.md:36 | 불명 |
| llama.cpp Q4_K_M 가중치 GiB | 5.6906 | GB | 미상 | docs/research/16gb-agents/B02-capacity.md:36 | 불명 |
| 미상 | 448 | GB | 미상 | docs/research/16gb-agents/B02-capacity.md:39 | 불명 |
| GB/s | 5.6906 | GB | 미상 | docs/research/16gb-agents/B02-capacity.md:39 | 불명 |
| GB/s GB | 78.7 | tok/s | 미상 | docs/research/16gb-agents/B02-capacity.md:39 | 불명 |
| 실측 | 69.4 | tok/s | S03 | docs/research/16gb-agents/B02-capacity.md:42 | 실측 |
| 실측 tok/s(S03) **이론 상한의 | 88.2 | % | S03 | docs/research/16gb-agents/B02-capacity.md:42 | 실측 |
| 쓰고 있다. 여기서 대역폭을 | 2 | 배 | S03 | docs/research/16gb-agents/B02-capacity.md:42 | 실측 |
| 대역폭을 2배로 늘려도 최대 | 78.7 | tok/s | S03 | docs/research/16gb-agents/B02-capacity.md:42 | 실측 |
| 이론 상한 | 448 | GB | 배치 32 | docs/research/16gb-agents/B02-capacity.md:48 | 불명 |
| 이론 상한 GB/s | 5.6906 | GB | 배치 32 | docs/research/16gb-agents/B02-capacity.md:48 | 불명 |
| 이론 상한 GB/s GB) | 2518 | tok/s | 배치 32 | docs/research/16gb-agents/B02-capacity.md:48 | 불명 |
| 실측 | 407.1 | tok/s | S03 | docs/research/16gb-agents/B02-capacity.md:49 | 실측 |
| 달성률 | 16.2 | % | 미상 | docs/research/16gb-agents/B02-capacity.md:50 | 불명 |
| 배치 의 | 88.2 | % | 미상 | docs/research/16gb-agents/B02-capacity.md:53 | 불명 |
| 의 가 배치 에서 | 16.2 | % | 미상 | docs/research/16gb-agents/B02-capacity.md:53 | 불명 |
| 미상 | 16 | GB | S01 의 비교 열 | docs/research/16gb-agents/B02-capacity.md:55 | 불명 |
| 급 카드의 대역폭 위치.** | 448 | GB | S01 의 비교 열 | docs/research/16gb-agents/B02-capacity.md:55 | 불명 |
| 위치.** GB/s 는 RTX | 272 | GB | S01 의 비교 열 | docs/research/16gb-agents/B02-capacity.md:55 | 불명 |
| GB/s 는 RTX GB/s)의 | 1.65 | 배 | S01 의 비교 열 | docs/research/16gb-agents/B02-capacity.md:55 | 불명 |
| RTX GB/s)의 1.65배, RTX | 1008 | GB | S01 의 비교 열 | docs/research/16gb-agents/B02-capacity.md:55 | 불명 |
| GB/s)의 1.65배, RTX GB/s)의 | 0.44 | 배 | S01 의 비교 열 | docs/research/16gb-agents/B02-capacity.md:55 | 불명 |
| M2. | 16 | GB | 미상 | docs/research/16gb-agents/B02-capacity.md:57 | 불명 |
| 의 실제 가용량 명목의 | 91.6 | % | 미상 | docs/research/16gb-agents/B02-capacity.md:57 | 불명 |
| 명목 | 16 | GB | 미상 | docs/research/16gb-agents/B02-capacity.md:59 | 불명 |
| 명목 GB 는 실제로 | 16311 | MiB | 미상 | docs/research/16gb-agents/B02-capacity.md:59 | 불명 |
| 보고되는 총 VRAM | 16311 | MiB | 미상 | docs/research/16gb-agents/B02-capacity.md:63 | 불명 |
| "NVIDIA GeForce RTX Ti | 16311 | MiB | 미상 | docs/research/16gb-agents/B02-capacity.md:63 | 불명 |
| GeForce RTX Ti, MiB | 1047 | MiB | 미상 | docs/research/16gb-agents/B02-capacity.md:63 | 불명 |
| RTX Ti, MiB, MiB | 15004 | MiB | 미상 | docs/research/16gb-agents/B02-capacity.md:63 | 불명 |
| 드라이버 예약분 | 261 | MiB | 미상 | docs/research/16gb-agents/B02-capacity.md:64 | 불명 |
| "Reserved | 261 | MiB | 미상 | docs/research/16gb-agents/B02-capacity.md:64 | 불명 |
| 유휴 상태 점유 | 1047 | MiB | 미상 | docs/research/16gb-agents/B02-capacity.md:65 | 불명 |
| "Used | 1047 | MiB | 미상 | docs/research/16gb-agents/B02-capacity.md:65 | 불명 |
| 실제 가용 | 15004 | MiB | 미상 | docs/research/16gb-agents/B02-capacity.md:66 | 불명 |
| MiB | 14.65 | GiB | 미상 | docs/research/16gb-agents/B02-capacity.md:66 | 불명 |
| "Free | 15004 | MiB | 미상 | docs/research/16gb-agents/B02-capacity.md:66 | 불명 |
| 명목 | 16 | GB | 미상 | docs/research/16gb-agents/B02-capacity.md:67 | 불명 |
| 16GB 대비 가용 비율 | 91.6 | % | 미상 | docs/research/16gb-agents/B02-capacity.md:67 | 불명 |
| W, W | 7 | % | 미상 | docs/research/16gb-agents/B02-capacity.md:70 | 불명 |
| 핵심 관찰 | 1047 | MiB | 미상 | docs/research/16gb-agents/B02-capacity.md:74 | 불명 |
| 메모리를 잡고 있다(S18). 즉 | 1047 | MiB | S18 | docs/research/16gb-agents/B02-capacity.md:75 | 불명 |
| 산정의 함정.** `total used | 15264 | MiB | 미상 | docs/research/16gb-agents/B02-capacity.md:77 | 불명 |
| MiB` 인데 `memory.free` 는 | 15004 | MiB | 미상 | docs/research/16gb-agents/B02-capacity.md:77 | 불명 |
| 는 MiB 다. 차이 | 260 | MiB | 미상 | docs/research/16gb-agents/B02-capacity.md:77 | 불명 |
| MiB 는 예약 블록 | 261 | MiB | 미상 | docs/research/16gb-agents/B02-capacity.md:77 | 불명 |
| `total used` 를 쓰면 | 260 | MiB | 미상 | docs/research/16gb-agents/B02-capacity.md:77 | 불명 |
| 가 한 자릿수로 떨어지므로 | 15004 | MiB | S18 | docs/research/16gb-agents/B02-capacity.md:79 | 불명 |
| 를 다 쓰지 말고 | 1.5 | GiB | S18 | docs/research/16gb-agents/B02-capacity.md:79 | 불명 |
| 것이 안전하다. 실사용 예산은 | 14 | GiB | S18 | docs/research/16gb-agents/B02-capacity.md:79 | 불명 |
| 비용 곡선 모델 구조가 | 4 | 배 | 미상 | docs/research/16gb-agents/B02-capacity.md:81 | 불명 |
| window | 4096 | 토큰 | 미상 | docs/research/16gb-agents/B02-capacity.md:91 | 불명 |
| k 시퀀스에서 | 8 | 배 | 미상 | docs/research/16gb-agents/B02-capacity.md:92 | 불명 |
| cache memory usage by | 8 | x | 미상 | docs/research/16gb-agents/B02-capacity.md:92 | 불명 |
| 원소 | 56.9 | 배 | 동일 아키텍처 내 | docs/research/16gb-agents/B02-capacity.md:94 | 불명 |
| MLA 가 GQA-8 대비 | 3.56 | 배 | 미상 | docs/research/16gb-agents/B02-capacity.md:95 | 불명 |
| 가용 | 14.65 | GiB | 4.746 | docs/research/16gb-agents/B02-capacity.md:109 | 불명 |
| 얹으면 Qwen2.5-7B 는 잔여 | 1.2 | GiB | 4.746 | docs/research/16gb-agents/B02-capacity.md:109 | 불명 |
| GiB, DeepSeek-V2-Lite 는 잔여 | 0.4 | GiB | 4.746 | docs/research/16gb-agents/B02-capacity.md:109 | 불명 |
| 아슬아슬하다. **Mistral-7B SWA 만이 | 7.45 | GiB | 4.746 | docs/research/16gb-agents/B02-capacity.md:109 | 불명 |
| 절감** (Llama-3.1-8B, 5×64k): bf16 | 40 | GiB | -75.0% | docs/research/16gb-agents/B02-capacity.md:111 | 불명 |
| 5×64k): bf16 GiB fp8 | 20 | GiB | -75.0% | docs/research/16gb-agents/B02-capacity.md:111 | 불명 |
| bf16 GiB fp8 GiB( | 50 | % | -75.0% | docs/research/16gb-agents/B02-capacity.md:111 | 불명 |
| GiB fp8 GiB(-50.0%) q4 | 10 | GiB | -75.0% | docs/research/16gb-agents/B02-capacity.md:111 | 불명 |
| fp8 GiB(-50.0%) q4 GiB( | 75 | % | -75.0% | docs/research/16gb-agents/B02-capacity.md:111 | 불명 |
| 수십 초, prefix 재사용은 | 6.5 | 배 | 미상 | docs/research/16gb-agents/B02-capacity.md:113 | 불명 |
| 공유 prefix 에서 TTFT | 6.5 | 배 | 미상 | docs/research/16gb-agents/B02-capacity.md:117 | 불명 |
| 미상 | 53 | ms | 미상 | docs/research/16gb-agents/B02-capacity.md:117 | 불명 |
| 미상 | 8192 | 토큰 | 미상 | docs/research/16gb-agents/B02-capacity.md:118 | 불명 |
| 토큰에서 | 92 | % | 미상 | docs/research/16gb-agents/B02-capacity.md:118 | 불명 |
| "Both runtimes cache | 65 | % | 미상 | docs/research/16gb-agents/B02-capacity.md:118 | 불명 |
| "Both runtimes cache | 78 | % | 미상 | docs/research/16gb-agents/B02-capacity.md:118 | 불명 |
| "Both runtimes cache | 87 | % | 미상 | docs/research/16gb-agents/B02-capacity.md:118 | 불명 |
| "Both runtimes cache and | 92 | % | 미상 | docs/research/16gb-agents/B02-capacity.md:118 | 불명 |
| 공유 prefix 에서 TTFT | 13.4 | 배 | 미상 | docs/research/16gb-agents/B02-capacity.md:120 | 불명 |
| 에서 TTFT 13.4배 개선 | 375 | ms | 미상 | docs/research/16gb-agents/B02-capacity.md:120 | 불명 |
| ms vs | 13353 | ms | 미상 | docs/research/16gb-agents/B02-capacity.md:120 | 불명 |
| 미상 | 375 | ms | 미상 | docs/research/16gb-agents/B02-capacity.md:120 | 불명 |
| ms | 13353 | ms | 미상 | docs/research/16gb-agents/B02-capacity.md:120 | 불명 |
| 미상 | 1024 | 토큰 | 미상 | docs/research/16gb-agents/B02-capacity.md:121 | 불명 |
| 토큰에서 약 | 3 | 배 | 미상 | docs/research/16gb-agents/B02-capacity.md:121 | 불명 |
| 토큰에서 약 3배 | 396 | ms | 미상 | docs/research/16gb-agents/B02-capacity.md:121 | 불명 |
| ms vs | 1213 | ms | 미상 | docs/research/16gb-agents/B02-capacity.md:121 | 불명 |
| 캐시는 | 16 | 토큰 | 미상 | docs/research/16gb-agents/B02-capacity.md:122 | 불명 |
| 블록 | 16 | 토큰 | 미상 | docs/research/16gb-agents/B02-capacity.md:122 | 불명 |
| attention 비중 | 68.1 | % | 미상 | docs/research/16gb-agents/B02-capacity.md:132 | 불명 |
| 이 전체 FLOPs 의 | 68.1 | % | 미상 | docs/research/16gb-agents/B02-capacity.md:135 | 불명 |
| 8k 대비 FLOPs 비율은 | 19.82 | 배 | 미상 | docs/research/16gb-agents/B02-capacity.md:135 | 불명 |
| 비율은 19.82배인데 토큰 수는 | 8 | 배 | 미상 | docs/research/16gb-agents/B02-capacity.md:135 | 불명 |
| PFLOP TFLOPS(실효) | 87 | s | 실효 | docs/research/16gb-agents/B02-capacity.md:140 | 불명 |
| PFLOP TFLOPS(실효) | 43.5 | s | 실효 | docs/research/16gb-agents/B02-capacity.md:141 | 불명 |
| PFLOP TFLOPS(실효) | 29 | s | 실효 | docs/research/16gb-agents/B02-capacity.md:142 | 불명 |
| 를 로컬에서 측정하지 못했으므로 | 87 | 초 | 미상 | docs/research/16gb-agents/B02-capacity.md:145 | 실측 |
| 재사용 끔 TTFT 가 | 345.1 | ms | 미상 | docs/research/16gb-agents/B02-capacity.md:145 | 실측 |
| FP16 dense TFLOPS 의 | 48.8 | % | 미상 | docs/research/16gb-agents/B02-capacity.md:145 | 실측 |
| 매번 새로 prefill 하면 | 87 | 초 | S16 | docs/research/16gb-agents/B02-capacity.md:147 | 인용 |
| 미상 | 30 | 분 | 미상 | docs/research/16gb-agents/B02-capacity.md:153 | 불명 |
| °C, W | 100 | % | 미상 | docs/research/16gb-agents/B02-capacity.md:153 | 불명 |
| at roughly W and | 100 | % | 미상 | docs/research/16gb-agents/B02-capacity.md:153 | 불명 |
| 미상 | 20 | 초 | 미상 | docs/research/16gb-agents/B02-capacity.md:155 | 실측 |
| 폴링은 °C 를 놓친다 | 20 | 초 | 미상 | docs/research/16gb-agents/B02-capacity.md:155 | 실측 |
| 반대 관측 | 2 | 시간 | 미상 | docs/research/16gb-agents/B02-capacity.md:158 | 실측 |
| 미상 | 30 | 분 | 미상 | docs/research/16gb-agents/B02-capacity.md:166 | 인용 |
| 에이전트 32k 를 | 16 | GB | 미상 | docs/research/16gb-agents/B02-capacity.md:198 | 불명 |
| 기준으로 비교한다. 가용 예산 | 14.65 | GiB | 미상 | docs/research/16gb-agents/B02-capacity.md:198 | 불명 |
| KV | 20 | GiB | 미상 | docs/research/16gb-agents/B02-capacity.md:202 | 불명 |
| KV GiB 가중치 | 5.3 | GiB | 미상 | docs/research/16gb-agents/B02-capacity.md:202 | 불명 |
| KV GiB 가중치 GiB | 25.3 | GiB | 미상 | docs/research/16gb-agents/B02-capacity.md:202 | 불명 |
| GiB GiB 로 예산 | 14.65 | GiB | 미상 | docs/research/16gb-agents/B02-capacity.md:202 | 불명 |
| 로 예산 GiB 대비 | 10.65 | 초 | 미상 | docs/research/16gb-agents/B02-capacity.md:202 | 불명 |
| KV fp8 로 | 10 | GiB | 근접 | docs/research/16gb-agents/B02-capacity.md:203 | 불명 |
| KV | 10 | GiB | 근접 | docs/research/16gb-agents/B02-capacity.md:203 | 불명 |
| KV GiB 가중치 | 5.3 | GiB | 근접 | docs/research/16gb-agents/B02-capacity.md:203 | 불명 |
| KV GiB 가중치 GiB | 15.3 | GiB | 근접 | docs/research/16gb-agents/B02-capacity.md:203 | 불명 |
| 가중치 GiB GiB 로 | 0.65 | 초 | 근접 | docs/research/16gb-agents/B02-capacity.md:203 | 불명 |
| KV q4 로 합계 | 10.3 | GiB | 예산 대비 -4.35 여유 | docs/research/16gb-agents/B02-capacity.md:204 | 불명 |
| 대비 여유), decode 대역폭 | 25 | % | 예산 대비 -4.35 여유 | docs/research/16gb-agents/B02-capacity.md:204 | 불명 |
| KV | 8.75 | GiB | -1.20 여유 | docs/research/16gb-agents/B02-capacity.md:205 | 불명 |
| KV GiB 가중치 | 4.7 | GiB | -1.20 여유 | docs/research/16gb-agents/B02-capacity.md:205 | 불명 |
| KV GiB 가중치 GiB | 13.45 | GiB | -1.20 여유 | docs/research/16gb-agents/B02-capacity.md:205 | 불명 |
| 대역폭 동일, KV 읽기 | 43.75 | % | -1.20 여유 | docs/research/16gb-agents/B02-capacity.md:205 | 불명 |
| KV | 30 | GiB | 미상 | docs/research/16gb-agents/B02-capacity.md:206 | 불명 |
| KV GiB 가중치 | 9 | GiB | 미상 | docs/research/16gb-agents/B02-capacity.md:206 | 불명 |
| KV GiB 가중치 GiB | 39 | GiB | 미상 | docs/research/16gb-agents/B02-capacity.md:206 | 불명 |
| 가중치 GiB GiB 로 | 24.35 | 초 | 미상 | docs/research/16gb-agents/B02-capacity.md:206 | 불명 |
| KV | 2.5 | GiB | -7.45 여유, 최대 | docs/research/16gb-agents/B02-capacity.md:207 | 불명 |
| KV GiB 가중치 | 4.7 | GiB | -7.45 여유, 최대 | docs/research/16gb-agents/B02-capacity.md:207 | 불명 |
| KV GiB 가중치 GiB | 7.2 | GiB | -7.45 여유, 최대 | docs/research/16gb-agents/B02-capacity.md:207 | 불명 |
| KV | 4.746 | GiB | -0.40 여유 | docs/research/16gb-agents/B02-capacity.md:208 | 불명 |
| KV GiB 가중치 | 9.5 | GiB | -0.40 여유 | docs/research/16gb-agents/B02-capacity.md:208 | 불명 |
| KV GiB 가중치 GiB | 14.25 | GiB | -0.40 여유 | docs/research/16gb-agents/B02-capacity.md:208 | 불명 |
| KV | 12 | GiB | Llama-3.1-8B | docs/research/16gb-agents/B02-capacity.md:209 | 불명 |
| KV GiB 가중치 | 5.3 | GiB | Llama-3.1-8B | docs/research/16gb-agents/B02-capacity.md:209 | 불명 |
| KV GiB 가중치 GiB | 17.3 | GiB | Llama-3.1-8B | docs/research/16gb-agents/B02-capacity.md:209 | 불명 |
| 가중치 GiB GiB 로 | 2.65 | 초 | Llama-3.1-8B | docs/research/16gb-agents/B02-capacity.md:209 | 불명 |
| KV | 5 | GiB | -4.35 여유 | docs/research/16gb-agents/B02-capacity.md:210 | 불명 |
| KV GiB 가중치 | 5.3 | GiB | -4.35 여유 | docs/research/16gb-agents/B02-capacity.md:210 | 불명 |
| KV GiB 가중치 GiB | 10.3 | GiB | -4.35 여유 | docs/research/16gb-agents/B02-capacity.md:210 | 불명 |
| 선행 조건**이다. 산술 절감률 | 75 | % | q4 KV | docs/research/16gb-agents/B02-capacity.md:214 | 불명 |
| 급에서 토큰당 KV 가 | 4.2 | 배 | 미상 | docs/research/16gb-agents/B02-capacity.md:224 | 불명 |
| B (상한 | 512 | MiB | 상한 512 MiB | docs/research/16gb-agents/B02-capacity.md:232 | 불명 |
| Qwen2.5-7B(57,344 B)와 Mistral-7B(131,072 B)가 | 2.29 | 배 | 131,072 B | docs/research/16gb-agents/B02-capacity.md:234 | 불명 |
| 가 8.03B Llama-3.1-8B 보다 | 4.21 | 배 | 131,072 B | docs/research/16gb-agents/B02-capacity.md:234 | 불명 |
| 에서 배치 의 달성률이 | 16.2 | % | S06 | docs/research/16gb-agents/B02-capacity.md:237 | 계산 |
| 미상 | 15004 | MiB | 미상 | docs/research/16gb-agents/B02-capacity.md:248 | 실측 |
| Total Reserved Used Free | 15004 | MiB | 미상 | docs/research/16gb-agents/B02-capacity.md:250 | 실측 |
| x8(유휴 다운클럭), W, °C | 7 | % | 유휴 다운클럭 | docs/research/16gb-agents/B02-capacity.md:253 | 실측 |
| 명목 | 16 | GB | 미상 | docs/research/16gb-agents/B02-capacity.md:261 | 불명 |
| 16GB 의 실제 가용은 | 15004 | MiB | 미상 | docs/research/16gb-agents/B02-capacity.md:261 | 불명 |
| 실제 가용은 MiB 명목의 | 91.6 | % | 미상 | docs/research/16gb-agents/B02-capacity.md:261 | 불명 |
| 상시 점유 | 1047 | MiB | 미상 | docs/research/16gb-agents/B02-capacity.md:262 | 불명 |
| MiB 는 드라이버 예약 | 261 | MiB | 미상 | docs/research/16gb-agents/B02-capacity.md:262 | 불명 |
| 전력 W 상한 W | 9.4 | % | 미상 | docs/research/16gb-agents/B02-capacity.md:264 | 불명 |
| U1. | 30 | 분 | M5 의 핵심 수치 | docs/research/16gb-agents/B02-capacity.md:270 | 불명 |
| 뒤, Q4_K_M 8B 모델로 | 30 | 분 | 500 ms 간격, 33,390 샘플 | docs/research/16gb-agents/B02-capacity.md:273 | 실측 |
| 모델로 30분 연속 생성하며 | 30 | 초 | 500 ms 간격, 33,390 샘플 | docs/research/16gb-agents/B02-capacity.md:273 | 실측 |
| 간격으로 tok/s·온도·클럭을 기록하고 첫 | 5 | 분 | 500 ms 간격, 33,390 샘플 | docs/research/16gb-agents/B02-capacity.md:273 | 실측 |
| 5분 평균 대비 마지막 | 5 | 분 | 500 ms 간격, 33,390 샘플 | docs/research/16gb-agents/B02-capacity.md:273 | 실측 |
| S03 저자의 원본 원격측정( | 500 | ms | 500 ms 간격, 33,390 샘플 | docs/research/16gb-agents/B02-capacity.md:273 | 실측 |
| 이유: 계산 의 | 87 | 초 | 스파시티 포함 마케팅 값 | docs/research/16gb-agents/B02-capacity.md:276 | 실측 |
| 에서 텐서 크기 대비 | 20 | % | 미상 | docs/research/16gb-agents/B02-capacity.md:281 | 실측 |
| `nvidia-smi` 의 `memory.used` 를 | 1 | 초 | 미상 | docs/research/16gb-agents/B02-capacity.md:283 | 실측 |
| `nvidia-smi --query-gpu=temperature.gpu,clocks_throttle_reasons.active --format=csv` 를 | 500 | ms | 미상 | docs/research/16gb-agents/B02-capacity.md:288 | 불명 |
| C 의 산술 절감( | 75 | % | -75.0% | docs/research/16gb-agents/B02-capacity.md:291 | 불명 |
| 건, `memory.used` 가 계산치 | 20 | % | U1 | docs/research/16gb-agents/B02-capacity.md:301 | 계산 |
| 미상 | 30 | 분 | U1 | docs/research/16gb-agents/B02-capacity.md:302 | 불명 |
| 분 유지율 (U1) | 30 | 분 | U1 | docs/research/16gb-agents/B02-capacity.md:302 | 불명 |
| 분 연속 생성 | 30 | 초 | U1 | docs/research/16gb-agents/B02-capacity.md:302 | 불명 |
| 마지막 | 5 | 분 | U1 | docs/research/16gb-agents/B02-capacity.md:302 | 불명 |
| 마지막 5분 첫 | 5 | 분 | U1 | docs/research/16gb-agents/B02-capacity.md:302 | 불명 |
| 모델 예측 대비 오차 | 15 | % | U2 | docs/research/16gb-agents/B02-capacity.md:303 | 실측 |
| `memory.used` | 1 | 초 | U3 | docs/research/16gb-agents/B02-capacity.md:304 | 계산 |
| 오버헤드율 산출, 재현 편차 | 5 | % | U3 | docs/research/16gb-agents/B02-capacity.md:304 | 계산 |
| `clocks_throttle_reasons.active` | 500 | ms | U4 | docs/research/16gb-agents/B02-capacity.md:305 | 불명 |
| 도구 호출 정확도 하락 | 2 | % | U5 | docs/research/16gb-agents/B02-capacity.md:306 | 불명 |

### docs/research/16gb-agents/B03-training.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| B03. 모델 가공 (3부) | 16 | GB | 3부 | docs/research/16gb-agents/B03-training.md:1 | 불명 |
| 조사 범위 | 16 | GB | T1~T8 | docs/research/16gb-agents/B03-training.md:3 | 불명 |
| 미상 | 16 | GB | T5, T7 | docs/research/16gb-agents/B03-training.md:8 | 불명 |
| 측정으로 단일 중첩 스키마에서 | 61.4 | % | 20개 실무 스키마, 15,342토큰 절약 | docs/research/16gb-agents/B03-training.md:10 | 실측 |
| 스키마에서 절감(912→352자)**, 문헌 평균 | 56.9 | % | 20개 실무 스키마, 15,342토큰 절약 | docs/research/16gb-agents/B03-training.md:10 | 실측 |
| 평균 56.9%(20개 실무 스키마 | 15342 | 토큰 | 20개 실무 스키마, 15,342토큰 절약 | docs/research/16gb-agents/B03-training.md:10 | 실측 |
| 급에서 전문 파인튜닝 성능의 | 90 | % | 정확도 유지 | docs/research/16gb-agents/B03-training.md:11 | 불명 |
| 부수 효과로 출력 길이 | 53 | % | 정확도 유지 | docs/research/16gb-agents/B03-training.md:11 | 불명 |
| 1개를 만든다.** 7B 는 | 16 | GB | S10 | docs/research/16gb-agents/B03-training.md:12 | 실측 |
| 는 16GB 에서 피크 | 15.888 | GB | S10 | docs/research/16gb-agents/B03-training.md:12 | 실측 |
| SFT 로 JSON 유효율 | 94.5 | % | S10 | docs/research/16gb-agents/B03-training.md:12 | 실측 |
| [S10]. 14B 는 산식 | 13.54 | GB | S10 | docs/research/16gb-agents/B03-training.md:12 | 실측 |
| 서빙 측정이 전부 **A100 | 80 | GB | 역할별 LoRA 5개 | docs/research/16gb-agents/B03-training.md:13 | 실측 |
| 전부 **A100-80GB** 환경이다 [S7][S8]. | 16 | GB | 역할별 LoRA 5개 | docs/research/16gb-agents/B03-training.md:13 | 실측 |
| 6B 토큰 epoch 이 | 550 | tok/s | 본인 산수 | docs/research/16gb-agents/B03-training.md:16 | 불명 |
| epoch 이 tok/s 에서 | 3030 | 시간 | 본인 산수 | docs/research/16gb-agents/B03-training.md:16 | 불명 |
| LoRA), 나머지는 축약과 병합으로" | 16 | GB | 7B 툴콜 LoRA | docs/research/16gb-agents/B03-training.md:18 | 불명 |
| 파인튜닝 가능성 7B/14B 를 | 16 | GB | 미상 | docs/research/16gb-agents/B03-training.md:22 | 불명 |
| 메모리 분해(7B, batch=1, LoRA | 0.2 | % | activation | docs/research/16gb-agents/B03-training.md:26 | 인용 |
| 체크포인팅 on Tesla P100 | 16 | GB | 7.24B | docs/research/16gb-agents/B03-training.md:28 | 실측 |
| on Tesla P100-16GB 피크 | 15.888 | GB | 7.24B | docs/research/16gb-agents/B03-training.md:28 | 실측 |
| 피크 GB**, Tesla T4 | 16 | GB | 7.24B | docs/research/16gb-agents/B03-training.md:28 | 실측 |
| GB**, Tesla T4-16GB 피크 | 14.741 | GB | 7.24B | docs/research/16gb-agents/B03-training.md:28 | 실측 |
| T4-16GB 피크 GB** [S3]. | 16 | GB | 7.24B | docs/research/16gb-agents/B03-training.md:28 | 실측 |
| [S3]. 16GB 카드에서 여유가 | 1.3 | GB | 7.24B | docs/research/16gb-agents/B03-training.md:28 | 실측 |
| bytes/param**, 학습 가능 비율 | 0.29 | % | Adam | docs/research/16gb-agents/B03-training.md:30 | 실측 |
| 학습 가능 비율 약 | 4.5 | GB | Adam | docs/research/16gb-agents/B03-training.md:30 | 실측 |
| 은닉 상태가 seq 512에서 | 7 | GB | Adam | docs/research/16gb-agents/B03-training.md:30 | 실측 |
| 512에서 7GB, seq 1024에서 | 10 | GB | Adam | docs/research/16gb-agents/B03-training.md:30 | 실측 |
| 1024에서 10GB 추가 [S4]. | 16 | GB | Adam | docs/research/16gb-agents/B03-training.md:30 | 실측 |
| seq 1024/batch 가 약 | 10 | GB | Adam | docs/research/16gb-agents/B03-training.md:30 | 실측 |
| 14B(Qwen2.5) QLoRA r=16/batch1 에서 | 10 | GB | 타이트 | docs/research/16gb-agents/B03-training.md:32 | 불명 |
| 에서 GB**, r=32/batch2 에서 | 14 | GB | 타이트 | docs/research/16gb-agents/B03-training.md:32 | 불명 |
| 에서 GB**, 최소 GPU | 16 | GB | 타이트 | docs/research/16gb-agents/B03-training.md:32 | 불명 |
| 표 기준 32B 는 | 22 | GB | 타이트 | docs/research/16gb-agents/B03-training.md:32 | 불명 |
| 32B 는 GB 로 | 16 | GB | 타이트 | docs/research/16gb-agents/B03-training.md:32 | 불명 |
| epoch 를 T4/P100 급에서 | 5 | 시간 | 2개 세션 분할 | docs/research/16gb-agents/B03-training.md:35 | 불명 |
| 를 T4/P100 급에서 **5시간 | 47 | 분 | 2개 세션 분할 | docs/research/16gb-agents/B03-training.md:35 | 불명 |
| T4/P100 급에서 **5시간 47분 | 5 | 시간 | 2개 세션 분할 | docs/research/16gb-agents/B03-training.md:35 | 불명 |
| 급에서 **5시간 47분 5시간 | 26 | 분 | 2개 세션 분할 | docs/research/16gb-agents/B03-training.md:35 | 불명 |
| 5시간 26분**, 총 약 | 11.2 | 시간 | 2개 세션 분할 | docs/research/16gb-agents/B03-training.md:35 | 불명 |
| 임대: A100 | 40 | GB | 미상 | docs/research/16gb-agents/B03-training.md:36 | 불명 |
| 임대: A100 40GB/ | 80 | GB | 미상 | docs/research/16gb-agents/B03-training.md:36 | 불명 |
| 같은 7B epoch 이 | 16 | GB | 미상 | docs/research/16gb-agents/B03-training.md:36 | 불명 |
| epoch 이 16GB 카드에서 | 5.5 | 시간 | 미상 | docs/research/16gb-agents/B03-training.md:36 | 불명 |
| 으로 옮기면 벽시계는 줄지만 | 16 | GB | 미상 | docs/research/16gb-agents/B03-training.md:36 | 불명 |
| 는 사전학습 모델 대비 | 1 | % | 0.60% | docs/research/16gb-agents/B03-training.md:42 | 실측 |
| 베이스에서 학습 파라미터 **41,943,040개( | 0.6 | % | 0.60% | docs/research/16gb-agents/B03-training.md:42 | 실측 |
| 어댑터 합계 약 MB | 16 | GB | 0.60% | docs/research/16gb-agents/B03-training.md:42 | 실측 |
| 서빙 처리량(단일 A100 | 80 | GB | 단일 A100-80GB, LoRA rank 16, 요청 1000건 | docs/research/16gb-agents/B03-training.md:44 | 불명 |
| LoRA 다수 혼재에서도 7B | 1044 | tok/s | S7 | docs/research/16gb-agents/B03-training.md:45 | 불명 |
| 혼재에서도 7B tok/s**, 13B | 693 | tok/s | S7 | docs/research/16gb-agents/B03-training.md:45 | 불명 |
| 혼재 시 vLLM 대비 | 12 | 배 | S7 | docs/research/16gb-agents/B03-training.md:45 | 불명 |
| **12배** 처리량, 토큰당 지연 | 2 | ms | S7 | docs/research/16gb-agents/B03-training.md:45 | 불명 |
| 위 수치는 전부 **A100 | 80 | GB | 어댑터 100MB 로드 비용이 작기 때문 | docs/research/16gb-agents/B03-training.md:49 | 실측 |
| **A100-80GB 데이터센터 GPU** 측정이다. | 16 | GB | 어댑터 100MB 로드 비용이 작기 때문 | docs/research/16gb-agents/B03-training.md:49 | 실측 |
| LLaMA-3.2-3B 는 스키마 준수 | 28.51 | % | 스키마 보상 강화학습 | docs/research/16gb-agents/B03-training.md:55 | 실측 |
| 는 스키마 준수 SFT | 56.48 | % | 스키마 보상 강화학습 | docs/research/16gb-agents/B03-training.md:55 | 실측 |
| SFT SRL(스키마 보상 강화학습) | 72.5 | % | 스키마 보상 강화학습 | docs/research/16gb-agents/B03-training.md:55 | 실측 |
| 보상 강화학습) LLaMA-3.1-8B 는 | 36.45 | % | 스키마 보상 강화학습 | docs/research/16gb-agents/B03-training.md:55 | 실측 |
| 강화학습) LLaMA-3.1-8B 는 SFT | 60.59 | % | 스키마 보상 강화학습 | docs/research/16gb-agents/B03-training.md:55 | 실측 |
| LLaMA-3.1-8B 는 SFT SRL | 79.67 | % | 스키마 보상 강화학습 | docs/research/16gb-agents/B03-training.md:55 | 실측 |
| SFT SRL GPT-4o 기준선 | 61.06 | % | 스키마 보상 강화학습 | docs/research/16gb-agents/B03-training.md:55 | 실측 |
| 도메인 JSON 유효율: zero-shot | 45 | % | 7지표 | docs/research/16gb-agents/B03-training.md:56 | 불명 |
| JSON 유효율: zero-shot SFT | 78.5 | % | 7지표 | docs/research/16gb-agents/B03-training.md:56 | 불명 |
| 유효율: zero-shot SFT RL-Struct | 94.5 | % | 7지표 | docs/research/16gb-agents/B03-training.md:56 | 불명 |
| SFT RL-Struct 구조 정확도는 | 25.5 | % | 7지표 | docs/research/16gb-agents/B03-training.md:56 | 불명 |
| SFT RL-Struct 구조 정확도는 | 70.1 | % | 7지표 | docs/research/16gb-agents/B03-training.md:56 | 불명 |
| SFT RL-Struct 구조 정확도는 | 91.2 | % | 7지표 | docs/research/16gb-agents/B03-training.md:56 | 불명 |
| 실측(200예시, in-sample): JSON 유효율 | 78.5 | % | Cohen's h=-0.04, 잡음 범위 | docs/research/16gb-agents/B03-training.md:57 | 실측 |
| 실측(200예시, in-sample): JSON 유효율 | 98 | % | Cohen's h=-0.04, 잡음 범위 | docs/research/16gb-agents/B03-training.md:57 | 실측 |
| 유효율 툴 이름 정확도 | 65 | % | Cohen's h=-0.04, 잡음 범위 | docs/research/16gb-agents/B03-training.md:57 | 실측 |
| 유효율 툴 이름 정확도 | 92.5 | % | Cohen's h=-0.04, 잡음 범위 | docs/research/16gb-agents/B03-training.md:57 | 실측 |
| 정확도 인자 exact match | 42 | % | Cohen's h=-0.04, 잡음 범위 | docs/research/16gb-agents/B03-training.md:57 | 실측 |
| 정확도 인자 exact match | 84 | % | Cohen's h=-0.04, 잡음 범위 | docs/research/16gb-agents/B03-training.md:57 | 실측 |
| exact match GSM8K 는 | 52 | % | Cohen's h=-0.04, 잡음 범위 | docs/research/16gb-agents/B03-training.md:57 | 실측 |
| exact match GSM8K 는 | 50 | % | Cohen's h=-0.04, 잡음 범위 | docs/research/16gb-agents/B03-training.md:57 | 실측 |
| v3 학습 데이터: JSONSchemaBench | 80.2 | % | 가장 어려움 | docs/research/16gb-agents/B03-training.md:58 | 실측 |
| v3 학습 데이터: JSONSchemaBench | 86.9 | % | 가장 어려움 | docs/research/16gb-agents/B03-training.md:58 | 실측 |
| 학습 데이터: JSONSchemaBench StructEval-Text | 64.5 | % | 가장 어려움 | docs/research/16gb-agents/B03-training.md:58 | 실측 |
| 학습 데이터: JSONSchemaBench StructEval-Text | 72.1 | % | 가장 어려움 | docs/research/16gb-agents/B03-training.md:58 | 실측 |
| SFT 모델의 GSM8K 가 | 95.91 | % | LLaMA-3.1-8B | docs/research/16gb-agents/B03-training.md:65 | 실측 |
| SFT 모델의 GSM8K 가 | 89.46 | % | LLaMA-3.1-8B | docs/research/16gb-agents/B03-training.md:65 | 실측 |
| 가 89.46%(LLaMA-3.1-8B), MATH500 이 | 85.6 | % | LLaMA-3.1-8B | docs/research/16gb-agents/B03-training.md:65 | 실측 |
| 가 89.46%(LLaMA-3.1-8B), MATH500 이 | 63.8 | % | LLaMA-3.1-8B | docs/research/16gb-agents/B03-training.md:65 | 실측 |
| 속도는 "생각보다 훨씬 작다". | 16 | GB | 미상 | docs/research/16gb-agents/B03-training.md:83 | 불명 |
| Wanda 단순 크기 기준 | 50 | % | WikiText 퍼플렉서티, 낮을수록 좋음 | docs/research/16gb-agents/B03-training.md:85 | 불명 |
| [S16]. 즉 는 "공짜 | 50 | % | WikiText 퍼플렉서티, 낮을수록 좋음 | docs/research/16gb-agents/B03-training.md:85 | 불명 |
| batch=1 에서 GEMM 이 | 1.63 | 배 | q/k/v/o 3.49 ms → 2.14 ms | docs/research/16gb-agents/B03-training.md:87 | 실측 |
| 에서 GEMM 이 **1.54~1.63배**(q/k/v/o | 3.49 | ms | q/k/v/o 3.49 ms → 2.14 ms | docs/research/16gb-agents/B03-training.md:87 | 실측 |
| GEMM 이 **1.54~1.63배**(q/k/v/o ms | 2.14 | ms | q/k/v/o 3.49 ms → 2.14 ms | docs/research/16gb-agents/B03-training.md:87 | 실측 |
| 그러나 LLaMA-7B **엔드투엔드 지연은 | 312 | ms | q/k/v/o 3.49 ms → 2.14 ms | docs/research/16gb-agents/B03-training.md:87 | 실측 |
| LLaMA-7B **엔드투엔드 지연은 ms | 251 | ms | q/k/v/o 3.49 ms → 2.14 ms | docs/research/16gb-agents/B03-training.md:87 | 실측 |
| **엔드투엔드 지연은 ms ms | 1.24 | 배 | q/k/v/o 3.49 ms → 2.14 ms | docs/research/16gb-agents/B03-training.md:87 | 실측 |
| 보고한다 [S16]. 이론 상한이 | 2 | 배 | q/k/v/o 3.49 ms → 2.14 ms | docs/research/16gb-agents/B03-training.md:87 | 실측 |
| 이론 상한이 2.0배인데 실제는 | 1.24 | 배 | q/k/v/o 3.49 ms → 2.14 ms | docs/research/16gb-agents/B03-training.md:87 | 실측 |
| 도달했을 때"만 나온다(FP8 바닥에서 | 1.65 | 배 | FP8 바닥에서 1.33~1.65배 | docs/research/16gb-agents/B03-training.md:89 | 인용 |
| 보고했고, 메인테이너는 지원 GPU | 90 | % | S18 | docs/research/16gb-agents/B03-training.md:91 | 실측 |
| 미상 | 16 | GB | 4bit | docs/research/16gb-agents/B03-training.md:93 | 불명 |
| 판정**: 7B FP16 은 | 14 | GB | 4bit | docs/research/16gb-agents/B03-training.md:93 | 불명 |
| 빠듯하고, 는 bits/weight(FP16 기준 | 56.25 | % | 4bit | docs/research/16gb-agents/B03-training.md:93 | 불명 |
| B급에서는 병합이 파인튜닝 성능의 | 94 | % | 미상 | docs/research/16gb-agents/B03-training.md:97 | 불명 |
| 파인튜닝 성능의 를 회복한다. | 16 | GB | 미상 | docs/research/16gb-agents/B03-training.md:97 | 불명 |
| 모델에서는 최고 방법도 약 | 80 | % | S19 | docs/research/16gb-agents/B03-training.md:101 | 불명 |
| 약 회복, 8B/9B 사전학습에서는 | 90 | % | S19 | docs/research/16gb-agents/B03-training.md:101 | 불명 |
| FT 에서 검증셋 없이 | 72.4 | % | Task Arithmetic 60.4% 대비 **+6.6 pp** | docs/research/16gb-agents/B03-training.md:105 | 인용 |
| 검증셋 없이 **72.4%**(Task Arithmetic | 60.4 | % | Task Arithmetic 60.4% 대비 **+6.6 pp** | docs/research/16gb-agents/B03-training.md:105 | 인용 |
| 대비 pp**), 검증셋 있으면 | 73.6 | % | Task Arithmetic 60.4% 대비 **+6.6 pp** | docs/research/16gb-agents/B03-training.md:105 | 인용 |
| 평균 응답 길이 기준 | 100 | % | 미상 | docs/research/16gb-agents/B03-training.md:108 | 불명 |
| TIES: 정확도 길이 | 53 | % | S21 | docs/research/16gb-agents/B03-training.md:109 | 불명 |
| Task Arithmetic: 정확도 길이 | 48.7 | % | S21 | docs/research/16gb-agents/B03-training.md:109 | 불명 |
| Arithmetic: 정확도 길이 DARE | 30.6 | % | S21 | docs/research/16gb-agents/B03-training.md:109 | 불명 |
| 정확도를 유지**할 수 있다. | 16 | GB | 미상 | docs/research/16gb-agents/B03-training.md:110 | 불명 |
| 미상 | 16 | GB | 미상 | docs/research/16gb-agents/B03-training.md:116 | 불명 |
| GitHub)를 최종 데이터의 **약 | 2 | % | Wikipedia, StackExchange, GitHub | docs/research/16gb-agents/B03-training.md:118 | 불명 |
| 권장하지 않는다" [S22]. 이는 | 16 | GB | S22 | docs/research/16gb-agents/B03-training.md:120 | 인용 |
| 와 동등**하다 [S24]. 이것이 | 16 | GB | S24 | docs/research/16gb-agents/B03-training.md:126 | 불명 |
| 미상 | 16 | GB | 수억 토큰 | docs/research/16gb-agents/B03-training.md:130 | 실측 |
| 7B LoRA CPT 를 | 16 | GB | 수억 토큰 | docs/research/16gb-agents/B03-training.md:130 | 실측 |
| 초당 토큰 처리량이 대략 | 600 | tok/s | 수억 토큰 | docs/research/16gb-agents/B03-training.md:130 | 실측 |
| 처리량이 대략 tok/s 수준( | 12 | GB | 수억 토큰 | docs/research/16gb-agents/B03-training.md:130 | 실측 |
| epoch 는 이론상 약 | 3300 | 시간 | 수억 토큰 | docs/research/16gb-agents/B03-training.md:130 | 실측 |
| 약 시간(약 4개월)이다. 즉 | 16 | GB | 수억 토큰 | docs/research/16gb-agents/B03-training.md:130 | 실측 |
| 여기가 | 16 | GB | 미상 | docs/research/16gb-agents/B03-training.md:134 | 불명 |
| 다. 학습 비용 절감 | 70 | % | 미상 | docs/research/16gb-agents/B03-training.md:134 | 불명 |
| Schema 가 **매 호출마다 | 15000 | 토큰 | S26 | docs/research/16gb-agents/B03-training.md:136 | 불명 |
| 스키마 기준: MINIMAL(설명 ≤200자) | 14 | % | +질의별 top-K 8 | docs/research/16gb-agents/B03-training.md:139 | 불명 |
| 중첩 설명 제거 깊이 | 14 | % | +질의별 top-K 8 | docs/research/16gb-agents/B03-training.md:139 | 불명 |
| 제거 깊이 SEMANTIC(+질의별 top-K | 90 | % | +질의별 top-K 8 | docs/research/16gb-agents/B03-training.md:139 | 불명 |
| 실제 API 스키마(Stripe/Salesforce/HubSpot/Slack/OpenAI/Anthropic): 평균 | 56.9 | % | HubSpot 단일 최고 73.2% | docs/research/16gb-agents/B03-training.md:140 | 불명 |
| API 스키마(Stripe/Salesforce/HubSpot/Slack/OpenAI/Anthropic): 평균 절감 | 15342 | 토큰 | HubSpot 단일 최고 73.2% | docs/research/16gb-agents/B03-training.md:140 | 불명 |
| 절약. 기업 API 군 | 67.4 | % | HubSpot 단일 최고 73.2% | docs/research/16gb-agents/B03-training.md:140 | 불명 |
| 군 **67.4%**(HubSpot 단일 최고 | 73.2 | % | HubSpot 단일 최고 73.2% | docs/research/16gb-agents/B03-training.md:140 | 불명 |
| 단일 최고 복잡 API | 61.7 | % | HubSpot 단일 최고 73.2% | docs/research/16gb-agents/B03-training.md:140 | 불명 |
| 최고 복잡 API 중간 | 13.1 | % | HubSpot 단일 최고 73.2% | docs/research/16gb-agents/B03-training.md:140 | 불명 |
| 복잡 API 중간 단순 | 0 | % | HubSpot 단일 최고 73.2% | docs/research/16gb-agents/B03-training.md:140 | 불명 |
| 파이프라인으로 툴 스키마 토큰 | 57 | % | S28 | docs/research/16gb-agents/B03-training.md:141 | 불명 |
| 아니다. T1~T7 과 직교하며 | 16 | GB | 미상 | docs/research/16gb-agents/B03-training.md:147 | 불명 |
| B QLoRA 는 | 16 | GB | 미상 | docs/research/16gb-agents/B03-training.md:152 | 불명 |
| B QLoRA 실측 피크가 | 16 | GB | 미상 | docs/research/16gb-agents/B03-training.md:153 | 실측 |
| P100 | 15.888 | GB | 미상 | docs/research/16gb-agents/B03-training.md:153 | 실측 |
| P100 GB T4 | 14.741 | GB | 미상 | docs/research/16gb-agents/B03-training.md:153 | 실측 |
| phases stayed within the | 16 | GB | 미상 | docs/research/16gb-agents/B03-training.md:153 | 실측 |
| the GB budget—P100 peak | 15.888 | GB | 미상 | docs/research/16gb-agents/B03-training.md:153 | 실측 |
| peak GB, T4 peak | 14.741 | GB | 미상 | docs/research/16gb-agents/B03-training.md:153 | 실측 |
| bytes/trainable param | 0.29 | % | 미상 | docs/research/16gb-agents/B03-training.md:154 | 불명 |
| bytes/trainable param, 약 | 4.5 | GB | 미상 | docs/research/16gb-agents/B03-training.md:154 | 불명 |
| param, 약 GB 활성 | 10 | GB | 미상 | docs/research/16gb-agents/B03-training.md:154 | 불명 |
| r=16/batch1 | 10 | GB | Qwen 2.5 | docs/research/16gb-agents/B03-training.md:155 | 불명 |
| r=16/batch1 GB, r=32/batch2 | 14 | GB | Qwen 2.5 | docs/research/16gb-agents/B03-training.md:155 | 불명 |
| 미상 | 10 | GB | Qwen 2.5 | docs/research/16gb-agents/B03-training.md:155 | 불명 |
| 미상 | 13 | GB | Qwen 2.5 | docs/research/16gb-agents/B03-training.md:155 | 불명 |
| GB | 14 | GB | Qwen 2.5 | docs/research/16gb-agents/B03-training.md:155 | 불명 |
| LoRA 어댑터 오버헤드는 | 1 | % | 미상 | docs/research/16gb-agents/B03-training.md:156 | 불명 |
| 저장/메모리 오버헤드 | 1 | % | 미상 | docs/research/16gb-agents/B03-training.md:156 | 불명 |
| finetuned model only adds | 1 | % | 미상 | docs/research/16gb-agents/B03-training.md:156 | 불명 |
| B | 1044 | tok/s | 미상 | docs/research/16gb-agents/B03-training.md:157 | 불명 |
| B tok/s, 13B | 693 | tok/s | 미상 | docs/research/16gb-agents/B03-training.md:157 | 불명 |
| B tok/s, 13B tok/s | 2 | ms | 미상 | docs/research/16gb-agents/B03-training.md:157 | 불명 |
| "Punica achieves | 1044 | tok/s | 미상 | docs/research/16gb-agents/B03-training.md:157 | 불명 |
| "Punica achieves tok/s and | 693 | tok/s | 미상 | docs/research/16gb-agents/B03-training.md:157 | 불명 |
| B | 60.59 | % | 미상 | docs/research/16gb-agents/B03-training.md:159 | 불명 |
| B: GSM8K | 89.46 | % | 미상 | docs/research/16gb-agents/B03-training.md:159 | 불명 |
| B: GSM8K MATH500 | 63.8 | % | 미상 | docs/research/16gb-agents/B03-training.md:159 | 불명 |
| JSON | 98 | % | 인샘플 | docs/research/16gb-agents/B03-training.md:161 | 실측 |
| JSON tool-name | 92.5 | % | 인샘플 | docs/research/16gb-agents/B03-training.md:161 | 실측 |
| JSON tool-name args | 84 | % | 인샘플 | docs/research/16gb-agents/B03-training.md:161 | 실측 |
| "JSON validity | 78.5 | % | 인샘플 | docs/research/16gb-agents/B03-training.md:161 | 실측 |
| 미상 | 98 | % | 인샘플 | docs/research/16gb-agents/B03-training.md:161 | 실측 |
| JSONSchemaBench | 86.9 | % | 미상 | docs/research/16gb-agents/B03-training.md:162 | 실측 |
| JSONSchemaBench StructEval | 72.1 | % | 미상 | docs/research/16gb-agents/B03-training.md:162 | 실측 |
| "improved JSONSchemaBench accuracy from | 80.2 | % | 미상 | docs/research/16gb-agents/B03-training.md:162 | 실측 |
| JSONSchemaBench accuracy from to | 86.9 | % | 미상 | docs/research/16gb-agents/B03-training.md:162 | 실측 |
| B 지연 | 312 | ms | 미상 | docs/research/16gb-agents/B03-training.md:167 | 불명 |
| B 지연 ms→ | 251 | ms | 미상 | docs/research/16gb-agents/B03-training.md:167 | 불명 |
| of LLaMA-7B goes from | 312 | ms | 미상 | docs/research/16gb-agents/B03-training.md:167 | 불명 |
| goes from ms to | 251 | ms | 미상 | docs/research/16gb-agents/B03-training.md:167 | 불명 |
| B 급 병합은 | 90 | % | 전체 평균 | docs/research/16gb-agents/B03-training.md:170 | 불명 |
| methods consistently recover over | 90 | % | 전체 평균 | docs/research/16gb-agents/B03-training.md:170 | 불명 |
| ViT-B/32 | 72.4 | % | +6.6 pp | docs/research/16gb-agents/B03-training.md:171 | 불명 |
| ViT-B/32 vs TA | 60.4 | % | +6.6 pp | docs/research/16gb-agents/B03-training.md:171 | 불명 |
| "Ties-Merging improves by | 6.6 | % | +6.6 pp | docs/research/16gb-agents/B03-training.md:171 | 불명 |
| TIES 정확도 길이 | 53 | % | 미상 | docs/research/16gb-agents/B03-training.md:172 | 불명 |
| 미상 | 53 | % | 미상 | docs/research/16gb-agents/B03-training.md:172 | 불명 |
| 토큰(합계 94B), 일반 데이터 | 2 | % | 합계 94B | docs/research/16gb-agents/B03-training.md:174 | 불명 |
| "constituting about | 2 | % | 합계 94B | docs/research/16gb-agents/B03-training.md:174 | 불명 |
| 툴 20~50개 | 15000 | 토큰 | 미상 | docs/research/16gb-agents/B03-training.md:177 | 불명 |
| 정적 축약으로 평균 | 56.9 | % | 15,342 tokens saved | docs/research/16gb-agents/B03-training.md:178 | 불명 |
| 개 실무 스키마 | 15342 | 토큰 | 15,342 tokens saved | docs/research/16gb-agents/B03-training.md:178 | 불명 |
| 미상 | 56.9 | % | 15,342 tokens saved | docs/research/16gb-agents/B03-training.md:178 | 불명 |
| 결정적 축약 파이프라인 | 57 | % | 미상 | docs/research/16gb-agents/B03-training.md:179 | 불명 |
| "cuts tool-schema tokens | 57 | % | 미상 | docs/research/16gb-agents/B03-training.md:179 | 불명 |
| 개 경로를 | 16 | GB | 미상 | docs/research/16gb-agents/B03-training.md:217 | 불명 |
| T1 QLoRA (7B) | 16 | GB | 피크 14.7~15.9 GB | docs/research/16gb-agents/B03-training.md:221 | 불명 |
| GB 실행 가능 (피크 | 15.9 | GB | 피크 14.7~15.9 GB | docs/research/16gb-agents/B03-training.md:221 | 불명 |
| 표상 | 14 | GB | 13.5 GB 이론치, OOM 위험 | docs/research/16gb-agents/B03-training.md:222 | 불명 |
| 데이터 T1 과 동일 | 16 | GB | 13.5 GB 이론치, OOM 위험 | docs/research/16gb-agents/B03-training.md:222 | 불명 |
| GB 실행 경계 | 13.5 | GB | 13.5 GB 이론치, OOM 위험 | docs/research/16gb-agents/B03-training.md:222 | 불명 |
| 학습 시간 T1 의 | 3 | 배 | 13.5 GB 이론치, OOM 위험 | docs/research/16gb-agents/B03-training.md:222 | 불명 |
| T2 역할별 LoRA 5개 | 16 | GB | 어댑터 100 MB×5 | docs/research/16gb-agents/B03-training.md:223 | 불명 |
| 다중 LoRA | 2 | ms | 어댑터 100 MB×5 | docs/research/16gb-agents/B03-training.md:223 | 불명 |
| T3 툴콜 SFT | 16 | GB | T1 부수 | docs/research/16gb-agents/B03-training.md:224 | 불명 |
| 가능 (T1 부수), JSON | 94.5 | % | T1 부수 | docs/research/16gb-agents/B03-training.md:224 | 불명 |
| B 에서 | 90 | % | TIES/TA | docs/research/16gb-agents/B03-training.md:227 | 불명 |
| 길이 | 53 | % | TIES/TA | docs/research/16gb-agents/B03-training.md:227 | 불명 |
| T8 스키마 축약 | 56.9 | % | S27 | docs/research/16gb-agents/B03-training.md:229 | 불명 |
| 반증 희소화로 | 16 | GB | 미상 | docs/research/16gb-agents/B03-training.md:235 | 불명 |
| 통설은 는 텐서코어에서 수학 | 2 | 배 | A6000, LLaMA-7B | docs/research/16gb-agents/B03-training.md:236 | 실측 |
| 다르지 않다"고 보고한다 [S18]. | 16 | GB | A6000, LLaMA-7B | docs/research/16gb-agents/B03-training.md:236 | 실측 |
| SFT 후 스키마 준수가 | 36.45 | % | S9 | docs/research/16gb-agents/B03-training.md:242 | 실측 |
| SFT 후 스키마 준수가 | 60.59 | % | S9 | docs/research/16gb-agents/B03-training.md:242 | 실측 |
| 오르는 동안 **GSM8K 는 | 95.91 | % | S9 | docs/research/16gb-agents/B03-training.md:242 | 실측 |
| 오르는 동안 **GSM8K 는 | 89.46 | % | S9 | docs/research/16gb-agents/B03-training.md:242 | 실측 |
| **GSM8K 는 MATH500 은 | 85.6 | % | S9 | docs/research/16gb-agents/B03-training.md:242 | 실측 |
| **GSM8K 는 MATH500 은 | 63.8 | % | S9 | docs/research/16gb-agents/B03-training.md:242 | 실측 |
| byte/param, 학습 가능 비율 | 0.6 | % | S3 의 41,943,040/7.24B | docs/research/16gb-agents/B03-training.md:256 | 불명 |
| B seq=1024 weights | 3.5 | GB | 미상 | docs/research/16gb-agents/B03-training.md:261 | 불명 |
| B seq=1024 weights=3.50GB optgrad | 0.59 | GB | 미상 | docs/research/16gb-agents/B03-training.md:261 | 불명 |
| seq=1024 weights=3.50GB optgrad=0.59GB act | 2.68 | GB | 미상 | docs/research/16gb-agents/B03-training.md:261 | 불명 |
| weights=3.50GB optgrad=0.59GB act=2.68GB TOTAL | 6.77 | GB | 미상 | docs/research/16gb-agents/B03-training.md:261 | 불명 |
| B seq=2048 weights | 3.5 | GB | 미상 | docs/research/16gb-agents/B03-training.md:262 | 불명 |
| B seq=2048 weights=3.50GB optgrad | 0.59 | GB | 미상 | docs/research/16gb-agents/B03-training.md:262 | 불명 |
| seq=2048 weights=3.50GB optgrad=0.59GB act | 5.37 | GB | 미상 | docs/research/16gb-agents/B03-training.md:262 | 불명 |
| weights=3.50GB optgrad=0.59GB act=5.37GB TOTAL | 9.46 | GB | 미상 | docs/research/16gb-agents/B03-training.md:262 | 불명 |
| B seq=4096 weights | 3.5 | GB | 미상 | docs/research/16gb-agents/B03-training.md:263 | 불명 |
| B seq=4096 weights=3.50GB optgrad | 0.59 | GB | 미상 | docs/research/16gb-agents/B03-training.md:263 | 불명 |
| seq=4096 weights=3.50GB optgrad=0.59GB act | 10.74 | GB | 미상 | docs/research/16gb-agents/B03-training.md:263 | 불명 |
| weights=3.50GB optgrad=0.59GB act=10.74GB TOTAL | 14.83 | GB | 미상 | docs/research/16gb-agents/B03-training.md:263 | 불명 |
| B seq=1024 weights | 4 | GB | 미상 | docs/research/16gb-agents/B03-training.md:264 | 불명 |
| B seq=1024 weights=4.00GB optgrad | 0.67 | GB | 미상 | docs/research/16gb-agents/B03-training.md:264 | 불명 |
| seq=1024 weights=4.00GB optgrad=0.67GB act | 2.68 | GB | 미상 | docs/research/16gb-agents/B03-training.md:264 | 불명 |
| weights=4.00GB optgrad=0.67GB act=2.68GB TOTAL | 7.36 | GB | 미상 | docs/research/16gb-agents/B03-training.md:264 | 불명 |
| B seq=2048 weights | 4 | GB | 미상 | docs/research/16gb-agents/B03-training.md:265 | 불명 |
| B seq=2048 weights=4.00GB optgrad | 0.67 | GB | 미상 | docs/research/16gb-agents/B03-training.md:265 | 불명 |
| seq=2048 weights=4.00GB optgrad=0.67GB act | 5.37 | GB | 미상 | docs/research/16gb-agents/B03-training.md:265 | 불명 |
| weights=4.00GB optgrad=0.67GB act=5.37GB TOTAL | 10.04 | GB | 미상 | docs/research/16gb-agents/B03-training.md:265 | 불명 |
| B seq=4096 weights | 4 | GB | 미상 | docs/research/16gb-agents/B03-training.md:266 | 불명 |
| B seq=4096 weights=4.00GB optgrad | 0.67 | GB | 미상 | docs/research/16gb-agents/B03-training.md:266 | 불명 |
| seq=4096 weights=4.00GB optgrad=0.67GB act | 10.74 | GB | 미상 | docs/research/16gb-agents/B03-training.md:266 | 불명 |
| weights=4.00GB optgrad=0.67GB act=10.74GB TOTAL | 15.41 | GB | 미상 | docs/research/16gb-agents/B03-training.md:266 | 불명 |
| B seq=1024 weights | 7 | GB | 미상 | docs/research/16gb-agents/B03-training.md:267 | 불명 |
| B seq=1024 weights=7.00GB optgrad | 1.18 | GB | 미상 | docs/research/16gb-agents/B03-training.md:267 | 불명 |
| seq=1024 weights=7.00GB optgrad=1.18GB act | 2.68 | GB | 미상 | docs/research/16gb-agents/B03-training.md:267 | 불명 |
| weights=7.00GB optgrad=1.18GB act=2.68GB TOTAL | 10.86 | GB | 미상 | docs/research/16gb-agents/B03-training.md:267 | 불명 |
| B seq=2048 weights | 7 | GB | 미상 | docs/research/16gb-agents/B03-training.md:268 | 불명 |
| B seq=2048 weights=7.00GB optgrad | 1.18 | GB | 미상 | docs/research/16gb-agents/B03-training.md:268 | 불명 |
| seq=2048 weights=7.00GB optgrad=1.18GB act | 5.37 | GB | 미상 | docs/research/16gb-agents/B03-training.md:268 | 불명 |
| weights=7.00GB optgrad=1.18GB act=5.37GB TOTAL | 13.54 | GB | 미상 | docs/research/16gb-agents/B03-training.md:268 | 불명 |
| B seq=4096 weights | 7 | GB | 미상 | docs/research/16gb-agents/B03-training.md:269 | 불명 |
| B seq=4096 weights=7.00GB optgrad | 1.18 | GB | 미상 | docs/research/16gb-agents/B03-training.md:269 | 불명 |
| seq=4096 weights=7.00GB optgrad=1.18GB act | 10.74 | GB | 미상 | docs/research/16gb-agents/B03-training.md:269 | 불명 |
| weights=7.00GB optgrad=1.18GB act=10.74GB TOTAL | 18.91 | GB | 미상 | docs/research/16gb-agents/B03-training.md:269 | 불명 |
| 문헌 실측(7B/seq2048 에서 피크 | 15.888 | GB | 18.91 GB | docs/research/16gb-agents/B03-training.md:272 | 실측 |
| 피크 GB [S3])은 모델값 | 9.46 | GB | 18.91 GB | docs/research/16gb-agents/B03-training.md:272 | 실측 |
| 모델값 GB 의 **약 | 1.68 | 배 | 18.91 GB | docs/research/16gb-agents/B03-training.md:272 | 실측 |
| 분포에서 온다. 따라서 **모델값이 | 14 | GB | 18.91 GB | docs/research/16gb-agents/B03-training.md:272 | 실측 |
| **모델값이 GB 를 넘으면 | 16 | GB | 18.91 GB | docs/research/16gb-agents/B03-training.md:272 | 실측 |
| 보는 것이 안전**하다. 14B/seq4096( | 18.91 | GB | 18.91 GB | docs/research/16gb-agents/B03-training.md:272 | 실측 |
| 해석: **단일 툴에서 | 61.4 | % | 깊이 깊을수록 절감률 상승 | docs/research/16gb-agents/B03-training.md:295 | 불명 |
| 절감**(912→352 chars). 이는 문헌의 | 70 | % | 깊이 깊을수록 절감률 상승 | docs/research/16gb-agents/B03-training.md:295 | 불명 |
| 단순 평면 스키마만 있으면 | 14 | % | 깊이 깊을수록 절감률 상승 | docs/research/16gb-agents/B03-training.md:295 | 불명 |
| python -c "[print('%gB tokens | 550 | tok/s | 0.5,1,6,24,94 | docs/research/16gb-agents/B03-training.md:302 | 불명 |
| B tokens | 550 | tok/s | 미상 | docs/research/16gb-agents/B03-training.md:308 | 불명 |
| B tokens | 550 | tok/s | 미상 | docs/research/16gb-agents/B03-training.md:309 | 불명 |
| B tokens | 550 | tok/s | 미상 | docs/research/16gb-agents/B03-training.md:310 | 불명 |
| B tokens | 550 | tok/s | 미상 | docs/research/16gb-agents/B03-training.md:311 | 불명 |
| B tokens | 550 | tok/s | 미상 | docs/research/16gb-agents/B03-training.md:312 | 불명 |
| 입력 조건: 초당 | 550 | 토큰 | 94B | docs/research/16gb-agents/B03-training.md:315 | 실측 |
| 입력 조건: 초당 토큰은 | 12 | GB | 94B | docs/research/16gb-agents/B03-training.md:315 | 실측 |
| 12GB 카드 실측 범위(500 | 600 | tok/s | 94B | docs/research/16gb-agents/B03-training.md:315 | 실측 |
| **6B 토큰 epoch 126.3일**이므로 | 16 | GB | 94B | docs/research/16gb-agents/B03-training.md:315 | 실측 |
| 출력 12행 중 3행( | 56.9 | % | 56.9%·14.0% 대표 행 | docs/research/16gb-agents/B03-training.md:325 | 불명 |
| 출력 12행 중 3행(56.9%· | 14 | % | 56.9%·14.0% 대표 행 | docs/research/16gb-agents/B03-training.md:325 | 불명 |
| base=10000 tok/call red | 56.9 | % | 미상 | docs/research/16gb-agents/B03-training.md:328 | 불명 |
| base=15000 tok/call red | 56.9 | % | 미상 | docs/research/16gb-agents/B03-training.md:329 | 불명 |
| base=10000 tok/call red | 14 | % | 미상 | docs/research/16gb-agents/B03-training.md:330 | 불명 |
| 툴 20~50개, 30턴 세션에서 | 56.9 | % | 미상 | docs/research/16gb-agents/B03-training.md:333 | 불명 |
| 축약은 **17만~26만 토큰**을 아낀다. | 16 | GB | 미상 | docs/research/16gb-agents/B03-training.md:333 | 불명 |
| U1. | 16 | GB | 미상 | docs/research/16gb-agents/B03-training.md:337 | 불명 |
| 문헌 수치(Punica | 1044 | tok/s | Punica 1044 tok/s, S-LoRA 8.05 req/s | docs/research/16gb-agents/B03-training.md:338 | 실측 |
| S-LoRA req/s)는 전부 **A100 | 80 | GB | Punica 1044 tok/s, S-LoRA 8.05 req/s | docs/research/16gb-agents/B03-training.md:338 | 실측 |
| 전부 **A100-80GB** 측정이다 [S7][S8]. | 16 | GB | Punica 1044 tok/s, S-LoRA 8.05 req/s | docs/research/16gb-agents/B03-training.md:338 | 실측 |
| 차단요인 | 16 | GB | 4bit 3.5GB | docs/research/16gb-agents/B03-training.md:340 | 불명 |
| 단일 카드에서 베이스 7B(4bit | 3.5 | GB | 4bit 3.5GB | docs/research/16gb-agents/B03-training.md:340 | 불명 |
| JSON 유효율 | 98 | % | 200예시를 개발·평가에 중복 사용 | docs/research/16gb-agents/B03-training.md:344 | 실측 |
| 차단요인 | 17.8 | % | S11 | docs/research/16gb-agents/B03-training.md:346 | 불명 |
| 미상 | 61.4 | % | S27 | docs/research/16gb-agents/B03-training.md:350 | 계산 |
| 차단요인 | 16 | GB | 미상 | docs/research/16gb-agents/B03-training.md:352 | 실측 |
| U5. 14B QLoRA 의 | 16 | GB | 미상 | docs/research/16gb-agents/B03-training.md:361 | 불명 |
| 표는 14B r=16/batch1 을 | 10 | GB | S3 | docs/research/16gb-agents/B03-training.md:362 | 불명 |
| 을 8.5~10GB, r=32/batch2 를 | 14 | GB | S3 | docs/research/16gb-agents/B03-training.md:362 | 불명 |
| 본인 산식은 seq2048 에서 | 13.54 | GB | S3 | docs/research/16gb-agents/B03-training.md:362 | 불명 |
| 다. 실기 피크는 산식의 | 1.5 | 배 | S3 | docs/research/16gb-agents/B03-training.md:362 | 불명 |
| 있으므로 [S3] 14B 는 | 16 | GB | S3 | docs/research/16gb-agents/B03-training.md:362 | 불명 |
| 차단요인: 14B seq2048 | 16 | GB | 미상 | docs/research/16gb-agents/B03-training.md:364 | 실측 |
| `nvidia-smi` peak 를 기록한다(1회 | 30 | 분 | 1회 30분 내 | docs/research/16gb-agents/B03-training.md:365 | 불명 |
| 하락 pp 이내, 토큰 | 40 | % | 미상 | docs/research/16gb-agents/B03-training.md:369 | 실측 |
| 피크 기록. 합격선: 피크 | 15 | GB | 미상 | docs/research/16gb-agents/B03-training.md:370 | 불명 |
| 병합 모델이 평균 정확도 | 95 | % | b | docs/research/16gb-agents/B03-training.md:372 | 실측 |
| tool-name accuracy 측정. 합격선 | 85 | % | 미상 | docs/research/16gb-agents/B03-training.md:373 | 실측 |

### docs/research/16gb-agents/B04-quantization.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| B04. 양자화 | 16 | GB | 미상 | docs/research/16gb-agents/B04-quantization.md:1 | 불명 |
| 조사일 대상: 단일 | 16 | GB | 미상 | docs/research/16gb-agents/B04-quantization.md:3 | 불명 |
| 로 내린다.** 7B Q4_K_M( | 3.667 | GiB | 계산: calc/quant-bytes.md §4 | docs/research/16gb-agents/B04-quantization.md:8 | 계산 |
| GiB) BF16 64k KV( | 8 | GiB | 계산: calc/quant-bytes.md §4 | docs/research/16gb-agents/B04-quantization.md:8 | 계산 |
| BF16 64k KV(8.00 GiB) | 11.67 | GiB | 계산: calc/quant-bytes.md §4 | docs/research/16gb-agents/B04-quantization.md:8 | 계산 |
| KV(8.00 GiB) GiB 로 | 14 | GiB | 계산: calc/quant-bytes.md §4 | docs/research/16gb-agents/B04-quantization.md:8 | 계산 |
| 들어오지만, 같은 조건에서 Q8_0( | 6.927 | GiB | 계산: calc/quant-bytes.md §4 | docs/research/16gb-agents/B04-quantization.md:8 | 계산 |
| 같은 조건에서 Q8_0(6.927 GiB)은 | 14.93 | GiB | 계산: calc/quant-bytes.md §4 | docs/research/16gb-agents/B04-quantization.md:8 | 계산 |
| Q8_0(6.927 GiB)은 GiB 로 | 0.93 | GiB | 계산: calc/quant-bytes.md §4 | docs/research/16gb-agents/B04-quantization.md:8 | 계산 |
| 초과한다. 14B 는 Q4_K_M( | 7.334 | GiB | 계산: calc/quant-bytes.md §4 | docs/research/16gb-agents/B04-quantization.md:8 | 계산 |
| GiB) BF16 64k KV( | 10 | GiB | 계산: calc/quant-bytes.md §4 | docs/research/16gb-agents/B04-quantization.md:8 | 계산 |
| BF16 64k KV(10.00 GiB) | 17.33 | GiB | 계산: calc/quant-bytes.md §4 | docs/research/16gb-agents/B04-quantization.md:8 | 계산 |
| 로 불가능하고, FP8 KV( | 5 | GiB | 계산: calc/quant-bytes.md §4 | docs/research/16gb-agents/B04-quantization.md:8 | 계산 |
| FP8 KV(5.00 GiB)로 내려야 | 12.33 | GiB | 계산: calc/quant-bytes.md §4 | docs/research/16gb-agents/B04-quantization.md:8 | 계산 |
| 움직이지 않지만, 툴명 환각률은 | 19.5 | % | S15 | docs/research/16gb-agents/B04-quantization.md:9 | 불명 |
| 움직이지 않지만, 툴명 환각률은 | 38.3 | % | S15 | docs/research/16gb-agents/B04-quantization.md:9 | 불명 |
| 19.5%→38.3%(+18.8pp), 실패 이벤트량은 649→1,646건( | 2.5 | 배 | S15 | docs/research/16gb-agents/B04-quantization.md:9 | 불명 |
| 중심으로 고정한다.** 툴콜 비중 | 17 | % | S12 | docs/research/16gb-agents/B04-quantization.md:10 | 불명 |
| 중심으로 고정한다.** 툴콜 비중 | 58 | % | S12 | docs/research/16gb-agents/B04-quantization.md:10 | 불명 |
| B-MoE 급은 | 16 | GB | S25, 계산 §4 | docs/research/16gb-agents/B04-quantization.md:11 | 계산 |
| Q4_K_M 공개 파일이 B | 17.28 | GiB | S25, 계산 §4 | docs/research/16gb-agents/B04-quantization.md:11 | 계산 |
| B GiB 로, 가중치만으로 | 14 | GiB | S25, 계산 §4 | docs/research/16gb-agents/B04-quantization.md:11 | 계산 |
| 로, 가중치만으로 GiB 를 | 3.28 | GiB | S25, 계산 §4 | docs/research/16gb-agents/B04-quantization.md:11 | 계산 |
| 를 GiB 초과한다(S25, 계산 | 16 | GB | S25, 계산 §4 | docs/research/16gb-agents/B04-quantization.md:11 | 계산 |
| Llama-3.1-8B Q4_K_M 실측: bpw | 4.58 | GiB | @128토큰 | docs/research/16gb-agents/B04-quantization.md:24 | 실측 |
| bpw, GiB, 생성 t/s(@ | 128 | 토큰 | @128토큰 | docs/research/16gb-agents/B04-quantization.md:24 | 실측 |
| bpw | 4.58 | GiB | @128토큰 | docs/research/16gb-agents/B04-quantization.md:24 | 실측 |
| 같은 모델 Q8_0: bpw | 7.95 | GiB | 미상 | docs/research/16gb-agents/B04-quantization.md:25 | 불명 |
| t/s Q4_K_M 대비 용량 | 1.74 | 배 | 미상 | docs/research/16gb-agents/B04-quantization.md:25 | 불명 |
| 대비 용량 1.74배, 생성속도 | 0.71 | 배 | 미상 | docs/research/16gb-agents/B04-quantization.md:25 | 불명 |
| bpw | 7.95 | GiB | 미상 | docs/research/16gb-agents/B04-quantization.md:25 | 불명 |
| 는 Q4_K_M 보다 작고( | 4.17 | GiB | 77.51 vs 71.93 t/s | docs/research/16gb-agents/B04-quantization.md:26 | 불명 |
| 보다 작고(4.17 GiB vs | 4.58 | GiB | 77.51 vs 71.93 t/s | docs/research/16gb-agents/B04-quantization.md:26 | 불명 |
| 생성도 빠르다(77.51 vs t/s) | 4.17 | GiB | 77.51 vs 71.93 t/s | docs/research/16gb-agents/B04-quantization.md:26 | 불명 |
| 동일(4.34897 vs 4.33326)하면서 생성은 | 1.85 | 배 | 56.90 vs 30.83 t/s | docs/research/16gb-agents/B04-quantization.md:27 | 불명 |
| AD-Q4_K_M 은 | 17.1 | GB | 미상 | docs/research/16gb-agents/B04-quantization.md:29 | 불명 |
| GB 에서 top-1 일치 | 95.59 | % | 미상 | docs/research/16gb-agents/B04-quantization.md:29 | 불명 |
| top-1 일치 AD-IQ1_M 은 | 8.5 | GB | 미상 | docs/research/16gb-agents/B04-quantization.md:29 | 불명 |
| AD-IQ1_M 은 GB 에서 | 76.34 | % | 미상 | docs/research/16gb-agents/B04-quantization.md:29 | 불명 |
| AD-IQ1_M 은 GB 에서 | 95.59 | % | 미상 | docs/research/16gb-agents/B04-quantization.md:29 | 불명 |
| 미상 | 17.1 | GB | 미상 | docs/research/16gb-agents/B04-quantization.md:29 | 불명 |
| @17.1GB | 76.34 | % | 미상 | docs/research/16gb-agents/B04-quantization.md:29 | 불명 |
| @17.1GB | 8.5 | GB | 미상 | docs/research/16gb-agents/B04-quantization.md:29 | 불명 |
| "AD-Q4_K_M reaches | 95.59 | % | 미상 | docs/research/16gb-agents/B04-quantization.md:29 | 불명 |
| reaches top-1 agreement at | 17.1 | GB | 미상 | docs/research/16gb-agents/B04-quantization.md:29 | 불명 |
| at GB; AD-IQ1_M reaches | 76.34 | % | 미상 | docs/research/16gb-agents/B04-quantization.md:29 | 불명 |
| GB; AD-IQ1_M reaches at | 8.5 | GB | 미상 | docs/research/16gb-agents/B04-quantization.md:29 | 불명 |
| GGUF Q5_K_M 이 원본에 | 30 | % | 미상 | docs/research/16gb-agents/B04-quantization.md:30 | 불명 |
| 가까웠고, ExLlamaV3 프롬프트 처리는 | 2 | 배 | 미상 | docs/research/16gb-agents/B04-quantization.md:30 | 불명 |
| 처리는 2배 이상 빨랐다 | 30 | % | 미상 | docs/research/16gb-agents/B04-quantization.md:30 | 불명 |
| 미상 | 2 | 배 | 미상 | docs/research/16gb-agents/B04-quantization.md:30 | 불명 |
| Q5_K_M build stayed about | 30 | % | 미상 | docs/research/16gb-agents/B04-quantization.md:30 | 불명 |
| 에서 BF16 대비 처리량 | 26.7 | % | +26.7% | docs/research/16gb-agents/B04-quantization.md:33 | 불명 |
| BF16 대비 처리량 vs | 13305.38 | tok/s | +26.7% | docs/research/16gb-agents/B04-quantization.md:33 | 불명 |
| vs tok/s, ShareGPT 프롬프트) | 26.7 | % | +26.7% | docs/research/16gb-agents/B04-quantization.md:33 | 불명 |
| 미상 | 16452.52 | tok/s | +26.7% | docs/research/16gb-agents/B04-quantization.md:33 | 불명 |
| 미상 | 26.7 | % | +26.7% | docs/research/16gb-agents/B04-quantization.md:33 | 불명 |
| 정리 | 16 | GB | calc §4 | docs/research/16gb-agents/B04-quantization.md:36 | 계산 |
| 8bpw 라 7B 에서 | 6.519 | GiB | calc §4 | docs/research/16gb-agents/B04-quantization.md:36 | 계산 |
| 에서 GiB 를 차지해 | 16 | GB | calc §4 | docs/research/16gb-agents/B04-quantization.md:36 | 계산 |
| 16GB 에서 KV 여유를 | 7.48 | GiB | calc §4 | docs/research/16gb-agents/B04-quantization.md:36 | 계산 |
| 툴콜 캘리브레이션 비중을 | 17 | % | 동일 모델·동일 5.0 BPW | docs/research/16gb-agents/B04-quantization.md:45 | 불명 |
| 툴콜 캘리브레이션 비중을 | 58 | % | 동일 모델·동일 5.0 BPW | docs/research/16gb-agents/B04-quantization.md:45 | 불명 |
| a calibration mix with | 58 | % | 동일 모델·동일 5.0 BPW | docs/research/16gb-agents/B04-quantization.md:45 | 불명 |
| 4비트는 툴콜 트리거 실패가 | 72.8 | % | catastrophic | docs/research/16gb-agents/B04-quantization.md:47 | 불명 |
| 72.8%까지 오르고, BF16 은 | 16.5 | % | catastrophic | docs/research/16gb-agents/B04-quantization.md:47 | 불명 |
| 오르고, BF16 은 16.5%다 | 72.8 | % | catastrophic | docs/research/16gb-agents/B04-quantization.md:47 | 불명 |
| vs | 16.5 | % | catastrophic | docs/research/16gb-agents/B04-quantization.md:47 | 불명 |
| "Naive 4-bit | 72.8 | % | catastrophic | docs/research/16gb-agents/B04-quantization.md:47 | 불명 |
| way (catastrophic) Vanilla BF16 | 16.5 | % | catastrophic | docs/research/16gb-agents/B04-quantization.md:47 | 불명 |
| KV 크기: Llama-3.1-8B BF16 | 8 | GiB | 미상 | docs/research/16gb-agents/B04-quantization.md:56 | 계산 |
| Llama-3.1-8B BF16 GiB FP8 | 4 | GiB | 미상 | docs/research/16gb-agents/B04-quantization.md:56 | 계산 |
| GiB FP8 GiB INT4 | 2 | GiB | 미상 | docs/research/16gb-agents/B04-quantization.md:56 | 계산 |
| INT4 GiB, Qwen3-8B BF16 | 9 | GiB | 미상 | docs/research/16gb-agents/B04-quantization.md:56 | 계산 |
| BF16 GiB, Qwen3-30B-A3B BF16 | 6 | GiB | 미상 | docs/research/16gb-agents/B04-quantization.md:56 | 계산 |
| 미상 | 2 | GiB | 미상 | docs/research/16gb-agents/B04-quantization.md:56 | 계산 |
| 에서 128k needle-in-a-haystack 정확도가 | 91 | % | BF16 baseline | docs/research/16gb-agents/B04-quantization.md:58 | 불명 |
| 에서 128k needle-in-a-haystack 정확도가 | 13 | % | BF16 baseline | docs/research/16gb-agents/B04-quantization.md:58 | 불명 |
| 2단 누산 수정 후 | 89 | % | BF16 baseline | docs/research/16gb-agents/B04-quantization.md:58 | 불명 |
| 누산 수정 후 회복 | 91 | % | BF16 baseline | docs/research/16gb-agents/B04-quantization.md:58 | 불명 |
| 미상 | 13 | % | BF16 baseline | docs/research/16gb-agents/B04-quantization.md:58 | 불명 |
| 미상 | 89 | % | BF16 baseline | docs/research/16gb-agents/B04-quantization.md:58 | 불명 |
| "FP8 accuracy dropped from | 91 | % | BF16 baseline | docs/research/16gb-agents/B04-quantization.md:58 | 불명 |
| (BF16 baseline) to just | 13 | % | BF16 baseline | docs/research/16gb-agents/B04-quantization.md:58 | 불명 |
| FP8 accuracy back to | 89 | % | BF16 baseline | docs/research/16gb-agents/B04-quantization.md:58 | 불명 |
| 는 MRCR AUC@128k 의 | 98 | % | 미상 | docs/research/16gb-agents/B04-quantization.md:59 | 불명 |
| 미상 | 98 | % | 미상 | docs/research/16gb-agents/B04-quantization.md:59 | 불명 |
| and attention quantization recovers | 98 | % | 미상 | docs/research/16gb-agents/B04-quantization.md:59 | 불명 |
| MoE(Qwen3-30B-A3B) 256k 에서는 | 98 | % | Qwen3-30B-A3B | docs/research/16gb-agents/B04-quantization.md:60 | 불명 |
| 모델 가중치가 BF16 이면 | 94 | % | Qwen3-30B-A3B | docs/research/16gb-agents/B04-quantization.md:60 | 불명 |
| BF16 이면 FP8 이면 | 98 | % | Qwen3-30B-A3B | docs/research/16gb-agents/B04-quantization.md:60 | 불명 |
| 미상 | 98 | % | Qwen3-30B-A3B | docs/research/16gb-agents/B04-quantization.md:60 | 불명 |
| "AUC recovery is about | 94 | % | Qwen3-30B-A3B | docs/research/16gb-agents/B04-quantization.md:60 | 불명 |
| BF16-model setting and about | 98 | % | Qwen3-30B-A3B | docs/research/16gb-agents/B04-quantization.md:60 | 불명 |
| 코드 동시 정확): BF16 | 88 | % | BF16 | docs/research/16gb-agents/B04-quantization.md:62 | 불명 |
| 동시 정확): BF16 fp8 | 82 | % | BF16 | docs/research/16gb-agents/B04-quantization.md:62 | 불명 |
| 정확): BF16 fp8 fp8_per_token_head | 88 | % | BF16 | docs/research/16gb-agents/B04-quantization.md:62 | 불명 |
| BF16 fp8 fp8_per_token_head int8_per_token_head | 90 | % | BF16 | docs/research/16gb-agents/B04-quantization.md:62 | 불명 |
| fp8 fp8_per_token_head int8_per_token_head int4_per_token_head | 80 | % | BF16 | docs/research/16gb-agents/B04-quantization.md:62 | 불명 |
| 미상 | 80 | % | BF16 | docs/research/16gb-agents/B04-quantization.md:62 | 불명 |
| `auto` (BF16) | 88 | % | BF16 | docs/research/16gb-agents/B04-quantization.md:62 | 불명 |
| `fp8` | 82 | % | BF16 | docs/research/16gb-agents/B04-quantization.md:62 | 불명 |
| `int8_per_token_head` | 90 | % | BF16 | docs/research/16gb-agents/B04-quantization.md:62 | 불명 |
| 잃고 1개를 얻음, p=0.012) | 70 | % | p = 0.012 | docs/research/16gb-agents/B04-quantization.md:63 | 불명 |
| vs | 88 | % | p = 0.012 | docs/research/16gb-agents/B04-quantization.md:63 | 불명 |
| 용량: FP8 은 토큰 | 1.96 | 배 | BF16 대비, 67~68 GiB 캐시 풀 기준 | docs/research/16gb-agents/B04-quantization.md:65 | 불명 |
| 1.96배, INT4 per-token-head 는 | 3.7 | 배 | BF16 대비, 67~68 GiB 캐시 풀 기준 | docs/research/16gb-agents/B04-quantization.md:65 | 불명 |
| 는 3.7배를 담는다(BF16 대비 | 68 | GiB | BF16 대비, 67~68 GiB 캐시 풀 기준 | docs/research/16gb-agents/B04-quantization.md:65 | 불명 |
| 256k 검색 AUC 가 | 45.8 | % | −2.7pp | docs/research/16gb-agents/B04-quantization.md:66 | 불명 |
| 256k 검색 AUC 가 | 43.1 | % | −2.7pp | docs/research/16gb-agents/B04-quantization.md:66 | 불명 |
| 30B MoE dropped from | 45.8 | % | −2.7pp | docs/research/16gb-agents/B04-quantization.md:66 | 불명 |
| MoE dropped from to | 43.1 | % | −2.7pp | docs/research/16gb-agents/B04-quantization.md:66 | 불명 |
| KV 는 7B 기준 | 8 | GiB | → 미해결 | docs/research/16gb-agents/B04-quantization.md:69 | 실측 |
| 7B 기준 GiB 로 | 14 | GiB | → 미해결 | docs/research/16gb-agents/B04-quantization.md:69 | 실측 |
| GiB 로 GiB 예산의 | 57 | % | → 미해결 | docs/research/16gb-agents/B04-quantization.md:69 | 실측 |
| 먹는다(calc FP8 로 내리면 | 4 | GiB | → 미해결 | docs/research/16gb-agents/B04-quantization.md:69 | 실측 |
| 없음, p≥0.13)과 128k AUC(97 | 98 | % | → 미해결 | docs/research/16gb-agents/B04-quantization.md:69 | 실측 |
| e-4 vs 5.1e-6 (약 | 27 | 배 | c_proj | docs/research/16gb-agents/B04-quantization.md:79 | 불명 |
| 미상 | 16 | GB | S20 | docs/research/16gb-agents/B04-quantization.md:83 | 불명 |
| 같은 실행에서 툴명 환각률은 | 19.5 | % | 649→1,646 | docs/research/16gb-agents/B04-quantization.md:90 | 불명 |
| 같은 실행에서 툴명 환각률은 | 38.3 | % | 649→1,646 | docs/research/16gb-agents/B04-quantization.md:90 | 불명 |
| 환각률은 19.5%→38.3%(+18.8pp, CI [14.0,23.6])로 | 2 | 배 | 649→1,646 | docs/research/16gb-agents/B04-quantization.md:90 | 불명 |
| [14.0,23.6])로 2.0배, 이벤트량은 649→1,646건으로 | 2.5 | 배 | 649→1,646 | docs/research/16gb-agents/B04-quantization.md:90 | 불명 |
| dense hallucination rate from | 19.5 | % | 649→1,646 | docs/research/16gb-agents/B04-quantization.md:90 | 불명 |
| hallucination rate from to | 38.3 | % | 649→1,646 | docs/research/16gb-agents/B04-quantization.md:90 | 불명 |
| 동일하다 순위상관 신규 이벤트 | 0.18 | % | rank correlation ≥0.94, 0.18% novel events | docs/research/16gb-agents/B04-quantization.md:92 | 불명 |
| 미상 | 0.18 | % | rank correlation ≥0.94, 0.18% novel events | docs/research/16gb-agents/B04-quantization.md:92 | 불명 |
| every precision (rank correlation | 0.18 | % | rank correlation ≥0.94, 0.18% novel events | docs/research/16gb-agents/B04-quantization.md:92 | 불명 |
| 미상 | 5 | x | −0.233, T2 병렬호출+T3 ToolACE | docs/research/16gb-agents/B04-quantization.md:96 | 불명 |
| ShareGPT 프롬프트, vLLM AWQ | 5653.4 | tok/s | +43.1% | docs/research/16gb-agents/B04-quantization.md:107 | 불명 |
| tok/s 로 BF16 대비 | 46.1 | % | +43.1% | docs/research/16gb-agents/B04-quantization.md:107 | 불명 |
| BF16 대비 AWQ Marlin | 43.1 | % | +43.1% | docs/research/16gb-agents/B04-quantization.md:107 | 불명 |
| vs | 3869.3 | tok/s | +43.1% | docs/research/16gb-agents/B04-quantization.md:107 | 불명 |
| 미상 | 46.1 | % | +43.1% | docs/research/16gb-agents/B04-quantization.md:107 | 불명 |
| 미상 | 43.1 | % | +43.1% | docs/research/16gb-agents/B04-quantization.md:107 | 불명 |
| H100 에서는 Int4-W4A16 | 13605.46 | tok/s | +26.7% | docs/research/16gb-agents/B04-quantization.md:108 | 불명 |
| 근소하게 앞서고, FP8 Static | 26.7 | % | +26.7% | docs/research/16gb-agents/B04-quantization.md:108 | 불명 |
| 미상 | 26.7 | % | +26.7% | docs/research/16gb-agents/B04-quantization.md:108 | 불명 |
| req/s 구간 geomean 입력 | 29 | % | 미상 | docs/research/16gb-agents/B04-quantization.md:110 | 불명 |
| 구간 geomean 입력 +29%·출력 | 32 | % | 미상 | docs/research/16gb-agents/B04-quantization.md:110 | 불명 |
| batch | 29 | % | 미상 | docs/research/16gb-agents/B04-quantization.md:110 | 불명 |
| batch | 32 | % | 미상 | docs/research/16gb-agents/B04-quantization.md:110 | 불명 |
| FP16 geomean speedup of | 29 | % | 미상 | docs/research/16gb-agents/B04-quantization.md:110 | 불명 |
| input token throughput and | 32 | % | 미상 | docs/research/16gb-agents/B04-quantization.md:110 | 불명 |
| A10 에서 요청까지 거의 | 4 | 배 | 미상 | docs/research/16gb-agents/B04-quantization.md:111 | 실측 |
| 거의 4배였지만 요청에서 약 | 1.5 | 배 | 미상 | docs/research/16gb-agents/B04-quantization.md:111 | 실측 |
| close to the full | 4 | x | 미상 | docs/research/16gb-agents/B04-quantization.md:111 | 실측 |
| requests, falling to about | 1.5 | x | 미상 | docs/research/16gb-agents/B04-quantization.md:111 | 실측 |
| Llama-3.1-8B 1요청 디코드): BF16 | 15 | GB | H100, Llama-3.1-8B 1요청 디코드 | docs/research/16gb-agents/B04-quantization.md:112 | 불명 |
| 1요청 디코드): BF16 GB/step· | 4.5 | ms | H100, Llama-3.1-8B 1요청 디코드 | docs/research/16gb-agents/B04-quantization.md:112 | 불명 |
| 디코드): BF16 GB/step·4.5 ms | 220 | tok/s | H100, Llama-3.1-8B 1요청 디코드 | docs/research/16gb-agents/B04-quantization.md:112 | 불명 |
| GB/step·4.5 ms tok/s, FP8 | 8 | GB | H100, Llama-3.1-8B 1요청 디코드 | docs/research/16gb-agents/B04-quantization.md:112 | 불명 |
| ms tok/s, FP8 GB· | 2.4 | ms | H100, Llama-3.1-8B 1요청 디코드 | docs/research/16gb-agents/B04-quantization.md:112 | 불명 |
| tok/s, FP8 GB·2.4 ms | 420 | tok/s | H100, Llama-3.1-8B 1요청 디코드 | docs/research/16gb-agents/B04-quantization.md:112 | 불명 |
| GB·2.4 ms tok/s, int4 | 4.7 | GB | H100, Llama-3.1-8B 1요청 디코드 | docs/research/16gb-agents/B04-quantization.md:112 | 불명 |
| ms tok/s, int4 GB· | 1.4 | ms | H100, Llama-3.1-8B 1요청 디코드 | docs/research/16gb-agents/B04-quantization.md:112 | 불명 |
| tok/s, int4 GB·1.4 ms | 720 | tok/s | H100, Llama-3.1-8B 1요청 디코드 | docs/research/16gb-agents/B04-quantization.md:112 | 불명 |
| 미상 | 720 | tok/s | H100, Llama-3.1-8B 1요청 디코드 | docs/research/16gb-agents/B04-quantization.md:112 | 불명 |
| int4 이 역전된다: 요청에서 | 3.9 | ms | int4 는 90 요청 부근부터 16비트 연산 대기 | docs/research/16gb-agents/B04-quantization.md:113 | 불명 |
| 요청에서 ms vs FP8 | 2.4 | ms | int4 는 90 요청 부근부터 16비트 연산 대기 | docs/research/16gb-agents/B04-quantization.md:113 | 불명 |
| 부근부터 16비트 연산 대기) | 3.9 | ms | int4 는 90 요청 부근부터 16비트 연산 대기 | docs/research/16gb-agents/B04-quantization.md:113 | 불명 |
| ms vs | 2.4 | ms | int4 는 90 요청 부근부터 16비트 연산 대기 | docs/research/16gb-agents/B04-quantization.md:113 | 불명 |
| requests it takes about | 3.9 | ms | int4 는 90 요청 부근부터 16비트 연산 대기 | docs/research/16gb-agents/B04-quantization.md:113 | 불명 |
| about ms against FP8's | 2.4 | ms | int4 는 90 요청 부근부터 16비트 연산 대기 | docs/research/16gb-agents/B04-quantization.md:113 | 불명 |
| llama.cpp 실측(Llama-3.1-8B | 128 | 토큰 | 1.41배 | docs/research/16gb-agents/B04-quantization.md:114 | 실측 |
| Q4_K_M t/s Q8_0 t/s | 1.41 | 배 | 1.41배 | docs/research/16gb-agents/B04-quantization.md:114 | 실측 |
| 4비트 이득이 최대(720 vs | 220 | tok/s | S07 | docs/research/16gb-agents/B04-quantization.md:116 | 불명 |
| Machete 급 커널이 필요하다(S07). | 16 | GB | S07 | docs/research/16gb-agents/B04-quantization.md:116 | 불명 |
| 197개 레이어 민감도가 중앙값 | 3 | % | median relative difference about 3%, max 45% | docs/research/16gb-agents/B04-quantization.md:123 | 불명 |
| 레이어 민감도가 중앙값 3%·최대 | 45 | % | median relative difference about 3%, max 45% | docs/research/16gb-agents/B04-quantization.md:123 | 불명 |
| 민감도가 중앙값 3%·최대 흔들린다 | 3 | % | median relative difference about 3%, max 45% | docs/research/16gb-agents/B04-quantization.md:123 | 불명 |
| 미상 | 45 | % | median relative difference about 3%, max 45% | docs/research/16gb-agents/B04-quantization.md:123 | 불명 |
| (median relative difference about | 3 | % | median relative difference about 3%, max 45% | docs/research/16gb-agents/B04-quantization.md:123 | 불명 |
| relative difference about max | 45 | % | median relative difference about 3%, max 45% | docs/research/16gb-agents/B04-quantization.md:123 | 불명 |
| bpw Q4_K_M 실효 bpw/ | 4.58 | GiB | Llama-3.1-8B | docs/research/16gb-agents/B04-quantization.md:173 | 불명 |
| 로 Q8_0 대비 생성 | 1.41 | 배 | Llama-3.1-8B | docs/research/16gb-agents/B04-quantization.md:173 | 불명 |
| 대비 생성 1.41배, t/s | 128 | 토큰 | Llama-3.1-8B | docs/research/16gb-agents/B04-quantization.md:173 | 불명 |
| (7B Q4+64k BF16 KV | 11.67 | GiB | Llama-3.1-8B | docs/research/16gb-agents/B04-quantization.md:173 | 불명 |
| 14B Q4+64k FP8 KV | 12.33 | GiB | Llama-3.1-8B | docs/research/16gb-agents/B04-quantization.md:173 | 불명 |
| 대표 bpw IQ4_XS 는 | 4.17 | GiB | 4.17 GiB | docs/research/16gb-agents/B04-quantization.md:174 | 불명 |
| 작고 PPL 대등, t/s | 128 | 토큰 | 4.17 GiB | docs/research/16gb-agents/B04-quantization.md:174 | 불명 |
| 필수, IQ1_M 은 top-1 | 76.34 | % | 4.17 GiB | docs/research/16gb-agents/B04-quantization.md:174 | 불명 |
| IQ4_XS 만 권장( | 4.17 | GiB | 4.17 GiB | docs/research/16gb-agents/B04-quantization.md:174 | 불명 |
| 사용해 과적합 위험 낮음 | 5653.4 | tok/s | 2025-05 | docs/research/16gb-agents/B04-quantization.md:175 | 불명 |
| 과적합 위험 낮음, tok/s( | 46.1 | % | 2025-05 | docs/research/16gb-agents/B04-quantization.md:175 | 불명 |
| 사실상 동일 체크포인트, GPTQ-Marlin | 5025.8 | tok/s | +29.9% | docs/research/16gb-agents/B04-quantization.md:176 | 불명 |
| 동일 체크포인트, GPTQ-Marlin tok/s( | 29.9 | % | +29.9% | docs/research/16gb-agents/B04-quantization.md:176 | 불명 |
| Marlin/Machete 커널이 있어야 실효 | 16 | GB | +29.9% | docs/research/16gb-agents/B04-quantization.md:176 | 불명 |
| 로 llama.cpp t/s 의 | 1.85 | 배 | 예: 3.7 | docs/research/16gb-agents/B04-quantization.md:177 | 불명 |
| k KV 예산이 없어져 | 16 | GB | 예: 3.7 | docs/research/16gb-agents/B04-quantization.md:177 | 불명 |
| 속도 최상이나 | 16 | GB | 예: 3.7 | docs/research/16gb-agents/B04-quantization.md:177 | 불명 |
| KV+attention 은 128k AUC | 98 | % | +26.7% vs BF16 | docs/research/16gb-agents/B04-quantization.md:178 | 불명 |
| 128k AUC 회복, H100 | 16452.5 | tok/s | +26.7% vs BF16 | docs/research/16gb-agents/B04-quantization.md:178 | 불명 |
| AUC 회복, H100 tok/s( | 26.7 | % | +26.7% vs BF16 | docs/research/16gb-agents/B04-quantization.md:178 | 불명 |
| 텐서코어 필요, 14B 는 | 13.039 | GiB | +26.7% vs BF16 | docs/research/16gb-agents/B04-quantization.md:178 | 불명 |
| B | 6.519 | GiB | +26.7% vs BF16 | docs/research/16gb-agents/B04-quantization.md:178 | 불명 |
| GiB 로 KV 여유 | 7.48 | GiB | +26.7% vs BF16 | docs/research/16gb-agents/B04-quantization.md:178 | 불명 |
| bpw 기준선, 전 런타임 | 3869.3 | tok/s | H100 | docs/research/16gb-agents/B04-quantization.md:179 | 불명 |
| 기준선, 전 런타임, tok/s(4090)· | 13305.4 | tok/s | H100 | docs/research/16gb-agents/B04-quantization.md:179 | 불명 |
| B | 13.039 | GiB | H100 | docs/research/16gb-agents/B04-quantization.md:179 | 불명 |
| 선택 규칙: 단일 | 16 | GB | 13.35 GiB, 여유 0.65 GiB | docs/research/16gb-agents/B04-quantization.md:181 | 불명 |
| 우선·7B **Q6_K Q8 KV**( | 13.35 | GiB | 13.35 GiB, 여유 0.65 GiB | docs/research/16gb-agents/B04-quantization.md:181 | 불명 |
| Q8 KV**(13.35 GiB, 여유 | 0.65 | GiB | 13.35 GiB, 여유 0.65 GiB | docs/research/16gb-agents/B04-quantization.md:181 | 불명 |
| 같은 실행에서 툴명 환각률이 | 19.5 | % | S15 | docs/research/16gb-agents/B04-quantization.md:187 | 실측 |
| 같은 실행에서 툴명 환각률이 | 38.3 | % | S15 | docs/research/16gb-agents/B04-quantization.md:187 | 실측 |
| 19.5%→38.3%(+18.8pp), 실패 이벤트량이 649→1,646건( | 2.5 | 배 | S15 | docs/research/16gb-agents/B04-quantization.md:187 | 실측 |
| 종료가 456건 중 5→46건( | 9 | 배 | S15 | docs/research/16gb-agents/B04-quantization.md:187 | 실측 |
| 답하고 툴을 부르지 않음)가 | 72.8 | % | S14 | docs/research/16gb-agents/B04-quantization.md:189 | 불명 |
| 72.8%까지 오르고 BF16 은 | 16.5 | % | S14 | docs/research/16gb-agents/B04-quantization.md:189 | 불명 |
| 채널이며, QAT 로 강화하면 | 7.8 | % | S14 | docs/research/16gb-agents/B04-quantization.md:189 | 불명 |
| 태스크에서는 Q4_K_M 이 0.572→0.338(−0.233)로 | 5 | 배 | S16 | docs/research/16gb-agents/B04-quantization.md:193 | 불명 |
| 실패를 증폭하는 것이다(순위상관 신규 | 0.18 | % | b | docs/research/16gb-agents/B04-quantization.md:195 | 불명 |
| e9 params, bpw | 3.938 | GB | 미상 | docs/research/16gb-agents/B04-quantization.md:203 | 계산 |
| GB | 3.667 | GiB | 미상 | docs/research/16gb-agents/B04-quantization.md:203 | 계산 |
| 십진 GB 및 | 3 | GiB | 미상 | docs/research/16gb-agents/B04-quantization.md:203 | 계산 |
| e9 params, bpw | 7.875 | GB | 미상 | docs/research/16gb-agents/B04-quantization.md:204 | 계산 |
| GB | 7.334 | GiB | 미상 | docs/research/16gb-agents/B04-quantization.md:204 | 계산 |
| e9 params, bpw | 17.156 | GB | 미상 | docs/research/16gb-agents/B04-quantization.md:205 | 계산 |
| GB | 15.978 | GiB | 미상 | docs/research/16gb-agents/B04-quantization.md:205 | 계산 |
| GB GiB | 14 | GiB | 미상 | docs/research/16gb-agents/B04-quantization.md:205 | 계산 |
| GiB 대비 | 1.98 | GiB | 미상 | docs/research/16gb-agents/B04-quantization.md:205 | 계산 |
| 층·8 KV헤드·128 dim·2 B | 65536 | 토큰 | 미상 | docs/research/16gb-agents/B04-quantization.md:206 | 계산 |
| B/token | 8 | GiB | 미상 | docs/research/16gb-agents/B04-quantization.md:206 | 계산 |
| B/token | 4 | GiB | 미상 | docs/research/16gb-agents/B04-quantization.md:207 | 계산 |
| B/token | 6 | GiB | S26 | docs/research/16gb-agents/B04-quantization.md:208 | 계산 |
| 미상 | 8 | GiB | 미상 | docs/research/16gb-agents/B04-quantization.md:209 | 계산 |
| GiB | 15.4375 | GiB | 미상 | docs/research/16gb-agents/B04-quantization.md:209 | 계산 |
| GiB, 잔여 | 1.4375 | GiB | 미상 | docs/research/16gb-agents/B04-quantization.md:209 | 계산 |
| GiB, 잔여 GiB | 16 | GB | 미상 | docs/research/16gb-agents/B04-quantization.md:209 | 계산 |
| GB 카드 가용 | 14 | GiB | 미상 | docs/research/16gb-agents/B04-quantization.md:209 | 계산 |
| 미상 | 4 | GiB | 미상 | docs/research/16gb-agents/B04-quantization.md:210 | 계산 |
| GiB | 7.667 | GiB | 미상 | docs/research/16gb-agents/B04-quantization.md:210 | 계산 |
| GiB, 잔여 | 6.333 | GiB | 미상 | docs/research/16gb-agents/B04-quantization.md:210 | 계산 |
| bpw | 17.28 | GiB | 파일크기 S25 | docs/research/16gb-agents/B04-quantization.md:211 | 계산 |
| 공칭 | 17.156 | GB | +8.2% | docs/research/16gb-agents/B04-quantization.md:212 | 실측 |
| 공칭 GB vs 실측 | 18.557 | GB | +8.2% | docs/research/16gb-agents/B04-quantization.md:212 | 실측 |
| GB vs 실측 GB | 1.4 | GB | +8.2% | docs/research/16gb-agents/B04-quantization.md:212 | 실측 |
| GB | 8.2 | % | +8.2% | docs/research/16gb-agents/B04-quantization.md:212 | 실측 |
| U3. | 16 | GB | BF16/FP8 | docs/research/16gb-agents/B04-quantization.md:224 | 실측 |
| 부재. 해소방법: RTX Ti | 16 | GB | BF16/FP8 | docs/research/16gb-agents/B04-quantization.md:224 | 실측 |
| U4. 30B-MoE 를 | 16 | GB | S25 | docs/research/16gb-agents/B04-quantization.md:226 | 실측 |
| 속도가 미측정이다.** 이유: Q4_K_M | 17.28 | GiB | S25 | docs/research/16gb-agents/B04-quantization.md:226 | 실측 |
| 미측정이다.** 이유: Q4_K_M GiB(S25)를 | 14 | GiB | S25 | docs/research/16gb-agents/B04-quantization.md:226 | 실측 |
| GiB(S25)를 GiB 에 넣으려면 | 3.28 | GiB | S25 | docs/research/16gb-agents/B04-quantization.md:226 | 실측 |
| SVR 하락이 | 95 | % | 미상 | docs/research/16gb-agents/B04-quantization.md:233 | 불명 |
| 에서 일반텍스트 vs 툴콜 | 58 | % | S14 | docs/research/16gb-agents/B04-quantization.md:235 | 불명 |
| Machete 계열이 FP16 대비 | 0.95 | 배 | 미상 | docs/research/16gb-agents/B04-quantization.md:237 | 불명 |
| calc 예측(11.67 | 7.67 | GiB | 11.67 / 13.35 / 7.67 GiB | docs/research/16gb-agents/B04-quantization.md:238 | 실측 |
| calc 예측(11.67 GiB)과 | 0.5 | GiB | 11.67 / 13.35 / 7.67 GiB | docs/research/16gb-agents/B04-quantization.md:238 | 실측 |

### docs/research/16gb-agents/B05-engines.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| B05 서빙 엔진 | 16 | GB | 16GB 단일 소비자 GPU · Windows | docs/research/16gb-agents/B05-engines.md:1 | 불명 |
| 작성일 조사 범위: 단일 | 16 | GB | 미상 | docs/research/16gb-agents/B05-engines.md:3 | 불명 |
| 릴리스 태그 고정 운용.** | 16 | GB | 미해결 U6, 다음 검증 V1 | docs/research/16gb-agents/B05-engines.md:7 | 실측 |
| expert-parallel CPU offload 로 | 16 | GB | 미해결 U2 | docs/research/16gb-agents/B05-engines.md:8 | 인용 |
| 공식 릴리스에 포함한다(S8). 단 | 16 | GB | 미해결 U2 | docs/research/16gb-agents/B05-engines.md:8 | 인용 |
| Windows 네이티브 휠이 없다(E2). | 16 | GB | E2 | docs/research/16gb-agents/B05-engines.md:9 | 불명 |
| consumer GPU, up to | 30 | x | opt-in | docs/research/16gb-agents/B05-engines.md:27 | 불명 |
| 미상 | 16 | GB | 4.89 GiB | docs/research/16gb-agents/B05-engines.md:44 | 계산 |
| KV | 5.62 | GiB | 4.89 GiB | docs/research/16gb-agents/B05-engines.md:44 | 계산 |
| KV GiB 필요 | 4.89 | GiB | 4.89 GiB | docs/research/16gb-agents/B05-engines.md:44 | 계산 |
| GiB 가용, 추정 최대 | 35600 | 토큰 | 4.89 GiB | docs/research/16gb-agents/B05-engines.md:44 | 계산 |
| 미상 | 5.62 | GiB | 4.89 GiB | docs/research/16gb-agents/B05-engines.md:44 | 계산 |
| available KV cache memory | 4.89 | GiB | 4.89 GiB | docs/research/16gb-agents/B05-engines.md:44 | 계산 |
| 미상 | 16 | GB | np=4, c=262144 | docs/research/16gb-agents/B05-engines.md:45 | 불명 |
| SIGFPE, 우회 후 | 31 | tok/s | 미상 | docs/research/16gb-agents/B05-engines.md:46 | 불명 |
| 누적, 평균 주기 **1주 | 21 | 시간 | S52 | docs/research/16gb-agents/B05-engines.md:70 | 불명 |
| `NVIDIA GeForce RTX Ti | 16311 | MiB | 미상 | docs/research/16gb-agents/B05-engines.md:98 | 불명 |
| Ti, MiB, 즉 "단일 | 16 | GB | 미상 | docs/research/16gb-agents/B05-engines.md:98 | 불명 |
| `NVIDIA GeForce RTX Ti | 16311 | MiB | WSL 버전 2 | docs/research/16gb-agents/B05-engines.md:99 | 불명 |
| Windows 네이티브가 된다는 사실과 | 16 | GB | 미상 | docs/research/16gb-agents/B05-engines.md:107 | 실측 |
| (논리 배치 `-b` 기본 | 2048 | 토큰 | `--grammar` GBNF, `-j/--json-schema` | docs/research/16gb-agents/B05-engines.md:117 | 불명 |
| 호환성 표의 `SD LoRA | 16 | GB | S19 | docs/research/16gb-agents/B05-engines.md:126 | 인용 |
| 미상 | 16 | GB | 사유는 미해결 절 | docs/research/16gb-agents/B05-engines.md:131 | 인용 |
| 하이브리드 SSM | 16 | GB | DeepSeek | docs/research/16gb-agents/B05-engines.md:133 | 인용 |
| consumer GPU, up to | 30 | x | 하이브리드 SWA 모델의 retraction 제어 코드 존재 | docs/research/16gb-agents/B05-engines.md:136 | 인용 |
| retraction 제어 코드 존재) | 16 | GB | 하이브리드 SWA 모델의 retraction 제어 코드 존재 | docs/research/16gb-agents/B05-engines.md:136 | 인용 |
| NVFP4/MXFP4 는 Blackwell 전용 | 16 | GB | DeepSeek-V4/Kimi K3/GLM-5 지원, NVFP4 | docs/research/16gb-agents/B05-engines.md:138 | 불명 |
| EXL3 2~8bit 캐시 양자화로 | 16 | GB | `CacheLayer_MLA_fp16`, `CacheLayer_MLA_quant` | docs/research/16gb-agents/B05-engines.md:139 | 불명 |
| 미상 | 16 | GB | 미상 | docs/research/16gb-agents/B05-engines.md:140 | 불명 |
| MoE 가 | 16 | GB | S23, S32 | docs/research/16gb-agents/B05-engines.md:144 | 실측 |
| 해법이다.** dense 27B Q4(모델 | 6.5 | GB | S23, S32 | docs/research/16gb-agents/B05-engines.md:144 | 실측 |
| 27B Q4(모델 6.5GB KV | 8.7 | GB | S23, S32 | docs/research/16gb-agents/B05-engines.md:144 | 실측 |
| 이 빠듯해지지만(llama.cpp 실측: model | 6539.67 | MiB | S23, S32 | docs/research/16gb-agents/B05-engines.md:144 | 실측 |
| 실측: model MiB, KV | 8704 | MiB | S23, S32 | docs/research/16gb-agents/B05-engines.md:144 | 실측 |
| MiB, KV MiB, compute | 198 | MiB | S23, S32 | docs/research/16gb-agents/B05-engines.md:144 | 실측 |
| 의 "Paged Experts" 는 | 16 | GB | E2 | docs/research/16gb-agents/B05-engines.md:145 | 인용 |
| consumer GPU, up to | 30 | x | E2 | docs/research/16gb-agents/B05-engines.md:145 | 인용 |
| 이슈 트래커 실사용 증거 | 16 | GB | 미상 | docs/research/16gb-agents/B05-engines.md:149 | 불명 |
| 와 같은 하드웨어(RTX Ti | 16 | GB | 16GB | docs/research/16gb-agents/B05-engines.md:151 | 불명 |
| 또는 같은 VRAM 대역( | 16 | GB | 16GB | docs/research/16gb-agents/B05-engines.md:151 | 불명 |
| RTX Ti | 16 | GB | 단일 요청도 18.1 t/s | docs/research/16gb-agents/B05-engines.md:155 | 불명 |
| sm_120, CUDA 27B Q4(PQ2_0 | 7.2 | GB | 단일 요청도 18.1 t/s | docs/research/16gb-agents/B05-engines.md:155 | 불명 |
| t/s**(단일 요청도 t/s). KV | 8704 | MiB | 단일 요청도 18.1 t/s | docs/research/16gb-agents/B05-engines.md:155 | 불명 |
| t/s). KV MiB vs | 8160 | MiB | 단일 요청도 18.1 t/s | docs/research/16gb-agents/B05-engines.md:155 | 불명 |
| MiB vs MiB, model | 6539.67 | MiB | 단일 요청도 18.1 t/s | docs/research/16gb-agents/B05-engines.md:155 | 불명 |
| MiB, model MiB, compute | 198 | MiB | 단일 요청도 18.1 t/s | docs/research/16gb-agents/B05-engines.md:155 | 불명 |
| RTX A5000 Laptop | 16384 | MiB | SIGABRT | docs/research/16gb-agents/B05-engines.md:156 | 불명 |
| Laptop MiB**, sm_86, CUDA | 19.5 | GiB | SIGABRT | docs/research/16gb-agents/B05-engines.md:156 | 불명 |
| GiB MoE ctx `--n-cpu-moe | 16026 | MiB | SIGABRT | docs/research/16gb-agents/B05-engines.md:156 | 불명 |
| Ti | 16 | GB | 공유 메모리 사용 | docs/research/16gb-agents/B05-engines.md:157 | 불명 |
| 같은 인자에서 구빌드 t/s | 15.9 | GB | 공유 메모리 사용 | docs/research/16gb-agents/B05-engines.md:157 | 불명 |
| t/s 15.9GB**, 신빌드 t/s | 18 | GB | 공유 메모리 사용 | docs/research/16gb-agents/B05-engines.md:157 | 불명 |
| 사용) 빌드 간 VRAM | 2 | GB | 공유 메모리 사용 | docs/research/16gb-agents/B05-engines.md:157 | 불명 |
| Windows, RX | 16 | GB | 미상 | docs/research/16gb-agents/B05-engines.md:158 | 불명 |
| allocation` 크래시. 같은 설정이 | 24 | GB | 미상 | docs/research/16gb-agents/B05-engines.md:158 | 불명 |
| 미상 | 16 | GB | 미상 | docs/research/16gb-agents/B05-engines.md:159 | 계산 |
| max seq len 에 | 5.62 | GiB | 미상 | docs/research/16gb-agents/B05-engines.md:159 | 계산 |
| GiB KV 필요**, 가용 | 4.89 | GiB | 미상 | docs/research/16gb-agents/B05-engines.md:159 | 계산 |
| RTX Ti | 16 | GB | 미상 | docs/research/16gb-agents/B05-engines.md:160 | 불명 |
| 답변: "Llama3 at fp16 | 16 | GB | 미상 | docs/research/16gb-agents/B05-engines.md:160 | 불명 |
| multicast 없음. 우회 후 | 31 | tok/s | SIGFPE | docs/research/16gb-agents/B05-engines.md:161 | 불명 |
| 후 tok/s 단일 스트림 | 67 | tok/s | SIGFPE | docs/research/16gb-agents/B05-engines.md:161 | 불명 |
| 미상 | 16 | GB | 미해결 절 | docs/research/16gb-agents/B05-engines.md:164 | 불명 |
| 미상 | 16 | GB | S36, S32 | docs/research/16gb-agents/B05-engines.md:168 | 불명 |
| 증가 구간**이다. vLLM 은 | 5.62 | GiB | S36, S32 | docs/research/16gb-agents/B05-engines.md:168 | 불명 |
| 은 GiB 요구 vs | 4.89 | GiB | S36, S32 | docs/research/16gb-agents/B05-engines.md:168 | 불명 |
| 거부했고, llama.cpp 은 KV | 8704 | MiB | S36, S32 | docs/research/16gb-agents/B05-engines.md:168 | 불명 |
| 대신 공유 메모리로 흘려보내 | 10 | 배 | S32 댓글, S33 | docs/research/16gb-agents/B05-engines.md:169 | 불명 |
| 네이티브에서 1차 자료로 확인된 | 16 | GB | S38 | docs/research/16gb-agents/B05-engines.md:170 | 불명 |
| 포크 진입점 지도( | 16 | GB | 16GB·Windows 목표 기준 | docs/research/16gb-agents/B05-engines.md:182 | 불명 |
| [목표 | 16 | GB | 목표: 16GB 단일 GPU, Windows 네이티브, 에이전트 멀티턴 | docs/research/16gb-agents/B05-engines.md:185 | 불명 |
| KV 메모리 정책이 | 16 | GB | S45, S47, S31 | docs/research/16gb-agents/B05-engines.md:206 | 불명 |
| KV 를 이중 할당해 | 16 | GB | S31 | docs/research/16gb-agents/B05-engines.md:207 | 불명 |
| 수치를 이 보고서의 목표( | 16 | GB | 16GB·단일 GPU·Windows 네이티브 우선 | docs/research/16gb-agents/B05-engines.md:275 | 인용 |
| Windows 네이티브 착수성 | 30 | % | 미상 | docs/research/16gb-agents/B05-engines.md:277 | 불명 |
| 미상 | 16 | GB | E4·E5 | docs/research/16gb-agents/B05-engines.md:278 | 인용 |
| GB 적합성 | 30 | % | E4·E5 | docs/research/16gb-agents/B05-engines.md:278 | 인용 |
| GB 적합성 모델+KV 를 | 16 | GB | E4·E5 | docs/research/16gb-agents/B05-engines.md:278 | 인용 |
| 기능 충실도 | 20 | % | 미상 | docs/research/16gb-agents/B05-engines.md:279 | 계산 |
| 운영 편의 | 10 | % | 미상 | docs/research/16gb-agents/B05-engines.md:280 | 불명 |
| 포크 비용 | 10 | % | 단일 저장소 여부 | docs/research/16gb-agents/B05-engines.md:281 | 불명 |
| 기능 점수 RTX Ti | 16 | GB | S34 | docs/research/16gb-agents/B05-engines.md:285 | 불명 |
| 에서 c=262144·np=1 t/s**, model | 6539.67 | MiB | S34 | docs/research/16gb-agents/B05-engines.md:285 | 불명 |
| t/s**, model MiB KV | 8704 | MiB | S34 | docs/research/16gb-agents/B05-engines.md:285 | 불명 |
| 기능 점수 | 16 | GB | S12 | docs/research/16gb-agents/B05-engines.md:290 | 불명 |
| 기본 설정 시 KV | 5.62 | GiB | S12 | docs/research/16gb-agents/B05-engines.md:290 | 불명 |
| 시 KV GiB 필요 | 4.89 | GiB | S12 | docs/research/16gb-agents/B05-engines.md:290 | 불명 |
| 유지되는지 확인하려면 "Windows 네이티브 | 30 | % | 나머지 가중치를 비례 축소할 때 | docs/research/16gb-agents/B05-engines.md:305 | 불명 |
| 유지되는지 확인하려면 "Windows 네이티브 | 10 | % | 나머지 가중치를 비례 축소할 때 | docs/research/16gb-agents/B05-engines.md:305 | 불명 |
| 확인하려면 "Windows 네이티브 기능 | 20 | % | 나머지 가중치를 비례 축소할 때 | docs/research/16gb-agents/B05-engines.md:305 | 불명 |
| 확인하려면 "Windows 네이티브 기능 | 40 | % | 나머지 가중치를 비례 축소할 때 | docs/research/16gb-agents/B05-engines.md:305 | 불명 |
| w 이므로, 기능 가중치를 | 63 | % | 나머지 가중치를 비례 축소할 때 | docs/research/16gb-agents/B05-engines.md:305 | 불명 |
| 상태이기 때문이다(S14, S15). 대신 | 16 | GB | S9 | docs/research/16gb-agents/B05-engines.md:307 | 불명 |
| 성립한다.** 같은 RTX Ti | 16 | GB | S34 | docs/research/16gb-agents/B05-engines.md:313 | 불명 |
| 인자에서 빌드만 바꿨더니 t/s | 15.9 | GB | S34 | docs/research/16gb-agents/B05-engines.md:313 | 불명 |
| 바꿨더니 t/s 15.9GB t/s | 18 | GB | S34 | docs/research/16gb-agents/B05-engines.md:313 | 불명 |
| 미상 | 16 | GB | 40960 | docs/research/16gb-agents/B05-engines.md:314 | 불명 |
| 설정에서는 4B 모델조차 KV | 5.62 | GiB | 40960 | docs/research/16gb-agents/B05-engines.md:314 | 불명 |
| NVIDIA GeForce RTX Ti | 16311 | MiB | 미상 | docs/research/16gb-agents/B05-engines.md:328 | 불명 |
| GeForce RTX Ti, MiB | 1047 | MiB | 미상 | docs/research/16gb-agents/B05-engines.md:328 | 불명 |
| RTX Ti, MiB, MiB | 15004 | MiB | 미상 | docs/research/16gb-agents/B05-engines.md:328 | 불명 |
| 총 VRAM | 16311 | MiB | 92.0% | docs/research/16gb-agents/B05-engines.md:331 | 불명 |
| MiB**, 유휴 시 사용 | 1047 | MiB | 92.0% | docs/research/16gb-agents/B05-engines.md:331 | 불명 |
| 유휴 시 사용 MiB( | 6.4 | % | 92.0% | docs/research/16gb-agents/B05-engines.md:331 | 불명 |
| 시 사용 MiB(6.4%)**, 가용 | 15004 | MiB | 92.0% | docs/research/16gb-agents/B05-engines.md:331 | 불명 |
| 사용 MiB(6.4%)**, 가용 MiB( | 92 | % | 92.0% | docs/research/16gb-agents/B05-engines.md:331 | 불명 |
| NVIDIA GeForce RTX Ti | 16311 | MiB | 미상 | docs/research/16gb-agents/B05-engines.md:344 | 불명 |
| 내부에서 동일 GPU 가 | 16311 | MiB | S12, S16 | docs/research/16gb-agents/B05-engines.md:347 | 불명 |
| 올리면 호스트 데스크톱 사용량 | 1047 | MiB | 합산 16311 MiB 한도 | docs/research/16gb-agents/B05-engines.md:348 | 불명 |
| MiB 도 같이 깎인다(합산 | 16311 | MiB | 합산 16311 MiB 한도 | docs/research/16gb-agents/B05-engines.md:348 | 불명 |
| qwen3-4b/8b kvKiB=144.0/tok 8k | 1152 | MiB | 미상 | docs/research/16gb-agents/B05-engines.md:376 | 불명 |
| qwen3-4b/8b kvKiB=144.0/tok 8k=1152.0MiB 32k | 4608 | MiB | 미상 | docs/research/16gb-agents/B05-engines.md:376 | 불명 |
| kvKiB=144.0/tok 8k=1152.0MiB 32k=4608.0MiB 64k | 9216 | MiB | 미상 | docs/research/16gb-agents/B05-engines.md:376 | 불명 |
| llama3-8b kvKiB=128.0/tok 8k | 1024 | MiB | 미상 | docs/research/16gb-agents/B05-engines.md:377 | 불명 |
| llama3-8b kvKiB=128.0/tok 8k=1024.0MiB 32k | 4096 | MiB | 미상 | docs/research/16gb-agents/B05-engines.md:377 | 불명 |
| kvKiB=128.0/tok 8k=1024.0MiB 32k=4096.0MiB 64k | 8192 | MiB | 미상 | docs/research/16gb-agents/B05-engines.md:377 | 불명 |
| qwen3-32b kvKiB=256.0/tok 8k | 2048 | MiB | 미상 | docs/research/16gb-agents/B05-engines.md:378 | 불명 |
| qwen3-32b kvKiB=256.0/tok 8k=2048.0MiB 32k | 8192 | MiB | 미상 | docs/research/16gb-agents/B05-engines.md:378 | 불명 |
| kvKiB=256.0/tok 8k=2048.0MiB 32k=8192.0MiB 64k | 16384 | MiB | 미상 | docs/research/16gb-agents/B05-engines.md:378 | 불명 |
| gemma-gqa4 kvKiB=168.0/tok 8k | 1344 | MiB | 미상 | docs/research/16gb-agents/B05-engines.md:379 | 불명 |
| gemma-gqa4 kvKiB=168.0/tok 8k=1344.0MiB 32k | 5376 | MiB | 미상 | docs/research/16gb-agents/B05-engines.md:379 | 불명 |
| kvKiB=168.0/tok 8k=1344.0MiB 32k=5376.0MiB 64k | 10752 | MiB | 미상 | docs/research/16gb-agents/B05-engines.md:379 | 불명 |
| 해석(이 PC 의 가용 | 15004 | MiB | 이 PC 의 가용 15004 MiB 기준 | docs/research/16gb-agents/B05-engines.md:382 | 불명 |
| 모델은 KiB/token** 32K 컨텍스트만으로 | 4608 | MiB | 14.0 GiB | docs/research/16gb-agents/B05-engines.md:384 | 불명 |
| 컨텍스트만으로 MiB**, 64K 는 | 9216 | MiB | 14.0 GiB | docs/research/16gb-agents/B05-engines.md:384 | 불명 |
| 64K 는 MiB**. 가중치 | 5120 | MiB | 14.0 GiB | docs/research/16gb-agents/B05-engines.md:384 | 불명 |
| 를 더하면 64K 에서 | 14336 | MiB | 14.0 GiB | docs/research/16gb-agents/B05-engines.md:384 | 불명 |
| 더하면 64K 에서 MiB( | 14 | GiB | 14.0 GiB | docs/research/16gb-agents/B05-engines.md:384 | 불명 |
| MiB(14.0 GiB)** 로, 총량 | 16311 | MiB | 14.0 GiB | docs/research/16gb-agents/B05-engines.md:384 | 불명 |
| 로, 총량 MiB 의 | 87.9 | % | 14.0 GiB | docs/research/16gb-agents/B05-engines.md:384 | 불명 |
| 층/8KV헤드(32B급)는 KiB/token** 32K 에서 | 8192 | MiB | 16311 MiB | docs/research/16gb-agents/B05-engines.md:385 | 불명 |
| 에서 MiB**, 64K 에서 | 16384 | MiB | 16311 MiB | docs/research/16gb-agents/B05-engines.md:385 | 불명 |
| MiB** 로 이론상 총량( | 16311 | MiB | 16311 MiB | docs/research/16gb-agents/B05-engines.md:385 | 불명 |
| MiB)을 넘어선다. 즉 32B급은 | 16 | GB | 16311 MiB | docs/research/16gb-agents/B05-engines.md:385 | 불명 |
| KiB/token** 으로, 8헤드/128차원보다 토큰당 | 16.7 | % | 4 KV헤드/256차원 | docs/research/16gb-agents/B05-engines.md:386 | 불명 |
| 측정 | 16 | GB | 미상 | docs/research/16gb-agents/B05-engines.md:388 | 실측 |
| B-Q4KM weights | 5120 | MiB | 미상 | docs/research/16gb-agents/B05-engines.md:392 | 불명 |
| B-Q4KM weights=5120MiB headroom | 9884 | MiB | 미상 | docs/research/16gb-agents/B05-engines.md:392 | 불명 |
| B-Q4 weights | 6656 | MiB | 미상 | docs/research/16gb-agents/B05-engines.md:393 | 불명 |
| B-Q4 weights=6656MiB headroom | 8348 | MiB | 미상 | docs/research/16gb-agents/B05-engines.md:393 | 불명 |
| B Q4( | 5 | GiB | 5 GiB | docs/research/16gb-agents/B05-engines.md:396 | 불명 |
| GiB) KV KiB/token 남은 | 9884 | MiB | 5 GiB | docs/research/16gb-agents/B05-engines.md:396 | 불명 |
| KiB/token 남은 MiB** 로 | 70286 | 토큰 | 5 GiB | docs/research/16gb-agents/B05-engines.md:396 | 불명 |
| B Q4( | 6.5 | GiB | 6.5 GiB | docs/research/16gb-agents/B05-engines.md:397 | 불명 |
| B Q4(6.5 GiB) 남은 | 8348 | MiB | 6.5 GiB | docs/research/16gb-agents/B05-engines.md:397 | 불명 |
| GiB) 남은 MiB** 로 | 59363 | 토큰 | 6.5 GiB | docs/research/16gb-agents/B05-engines.md:397 | 불명 |
| 27B Q4 가 model | 6539.67 | MiB | S32 | docs/research/16gb-agents/B05-engines.md:398 | 불명 |
| 가 model MiB KV | 8704 | MiB | S32 | docs/research/16gb-agents/B05-engines.md:398 | 불명 |
| MiB KV MiB compute | 198 | MiB | S32 | docs/research/16gb-agents/B05-engines.md:398 | 불명 |
| 무너졌으므로(S32), 실효 한도는 이론치의 | 80 | % | S32 | docs/research/16gb-agents/B05-engines.md:398 | 불명 |
| KiB/token, formula KiB, delta | 0.089 | % | 미상 | docs/research/16gb-agents/B05-engines.md:404 | 불명 |
| 별도 사용자가 보고한 | 16 | GB | 40960 토큰에 5.62 GiB, S36 | docs/research/16gb-agents/B05-engines.md:407 | 실측 |
| RTX 의 Qwen3-4B 수치( | 40960 | 토큰 | 40960 토큰에 5.62 GiB, S36 | docs/research/16gb-agents/B05-engines.md:407 | 실측 |
| 의 Qwen3-4B 수치(40960 토큰에 | 5.62 | GiB | 40960 토큰에 5.62 GiB, S36 | docs/research/16gb-agents/B05-engines.md:407 | 실측 |
| 값 KiB/token** 과 차이 | 0.089 | % | 40960 토큰에 5.62 GiB, S36 | docs/research/16gb-agents/B05-engines.md:407 | 실측 |
| 이 일치가 의미하는 것 | 16 | GB | 미상 | docs/research/16gb-agents/B05-engines.md:408 | 불명 |
| all nvidia/cuda:13.0-base nvidia-smi` 로 | 16311 | MiB | WSL2 백엔드 | docs/research/16gb-agents/B05-engines.md:427 | 불명 |
| U2. ExLlamaV3 의 | 16 | GB | 미상 | docs/research/16gb-agents/B05-engines.md:429 | 불명 |
| 로 Windows 휠·기능은 확인했지만(S8) | 16 | GB | S8 | docs/research/16gb-agents/B05-engines.md:430 | 인용 |
| 측정 의 이론 상한 | 59363 | 토큰 | Q4 상당 | docs/research/16gb-agents/B05-engines.md:432 | 실측 |
| U4. SGLang 의 | 16 | GB | 미상 | docs/research/16gb-agents/B05-engines.md:439 | 불명 |
| 2×RTX `--tp-size 사례이고(S38), 단일 | 16 | GB | S38 | docs/research/16gb-agents/B05-engines.md:440 | 불명 |
| U5. TensorRT-LLM 의 | 16 | GB | 미상 | docs/research/16gb-agents/B05-engines.md:444 | 불명 |
| Rubin 프리뷰를 전면에 내세우지만(S5) | 16 | GB | S5 | docs/research/16gb-agents/B05-engines.md:445 | 불명 |
| 측정, 중앙값을 측정 의 | 59363 | 토큰 | 미상 | docs/research/16gb-agents/B05-engines.md:452 | 실측 |
| 에서 t/s 이상, VRAM | 15004 | MiB | 미상 | docs/research/16gb-agents/B05-engines.md:470 | 불명 |
| 측정 의 8K 값 | 1152 | MiB | 미상 | docs/research/16gb-agents/B05-engines.md:471 | 실측 |
| 8K 값 MiB** 의 | 110 | % | 미상 | docs/research/16gb-agents/B05-engines.md:471 | 실측 |
| 처리량이 t/s 처럼 | 10 | 배 | S32 재현 | docs/research/16gb-agents/B05-engines.md:472 | 인용 |
| K 에서 V1 의 | 80 | % | 미상 | docs/research/16gb-agents/B05-engines.md:473 | 불명 |
| --gpus all nvidia/cuda:13.0-base nvidia-smi` | 16311 | MiB | 미상 | docs/research/16gb-agents/B05-engines.md:475 | 불명 |
| 생존 여부를, V3 은 | 16 | GB | KV × 동시성 | docs/research/16gb-agents/B05-engines.md:477 | 불명 |
| 이 합격하고 V4 가 | 80 | % | 그 경우 측정 7 의 0.089% 일치도 우연일 수 있으므로 vLLM 실제 로그로 대체한다 | docs/research/16gb-agents/B05-engines.md:479 | 실측 |
| V2 가 KV 로그에서 | 1152 | MiB | 그 경우 측정 7 의 0.089% 일치도 우연일 수 있으므로 vLLM 실제 로그로 대체한다 | docs/research/16gb-agents/B05-engines.md:479 | 실측 |
| KV 로그에서 MiB 대비 | 20 | % | 그 경우 측정 7 의 0.089% 일치도 우연일 수 있으므로 vLLM 실제 로그로 대체한다 | docs/research/16gb-agents/B05-engines.md:479 | 실측 |
| 재검토한다(그 경우 측정 의 | 0.089 | % | 그 경우 측정 7 의 0.089% 일치도 우연일 수 있으므로 vLLM 실제 로그로 대체한다 | docs/research/16gb-agents/B05-engines.md:479 | 실측 |

### docs/research/16gb-agents/B06-fork.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| 대상 하드웨어: RTX Ti | 16 | GB | MoE | docs/research/16gb-agents/B06-fork.md:3 | 불명 |
| 이 문서는 | 16 | GB | 미상 | docs/research/16gb-agents/B06-fork.md:6 | 인용 |
| 수 있는 이득이 아니며 | 16 | GB | 반증 참조 | docs/research/16gb-agents/B06-fork.md:24 | 불명 |
| 기본값 on, 손실 | 1 | % | 미상 | docs/research/16gb-agents/B06-fork.md:53 | 불명 |
| caching causes less than | 1 | % | 미상 | docs/research/16gb-agents/B06-fork.md:53 | 불명 |
| cache hit rate is | 0 | % | 미상 | docs/research/16gb-agents/B06-fork.md:53 | 불명 |
| 5스트림 예산 token 의 | 62.7 | % | calc §6 | docs/research/16gb-agents/B06-fork.md:67 | 계산 |
| 예산을 굶기지 않게 막는다(S7). | 16 | GB | S7 | docs/research/16gb-agents/B06-fork.md:69 | 불명 |
| 기본값 | 16 | GB | 미상 | docs/research/16gb-agents/B06-fork.md:85 | 불명 |
| 상한 `block_size token/시퀀스 token | 2.11 | MiB | Qwen3-8B BF16 | docs/research/16gb-agents/B06-fork.md:87 | 불명 |
| 조건부 fp8: 슬롯 | 2 | 배 | 미상 | docs/research/16gb-agents/B06-fork.md:90 | 계산 |
| 못 담으면 기동을 거부한다(S25). | 16 | GB | 예: 16,384 | docs/research/16gb-agents/B06-fork.md:92 | 불명 |
| BF16 KV 로 KiB | 5.63 | GiB | 예: 16,384 | docs/research/16gb-agents/B06-fork.md:92 | 불명 |
| 이다. 스트림 token token | 5.3 | MiB | S25 | docs/research/16gb-agents/B06-fork.md:94 | 불명 |
| 손해** 블록 테이블 항목이 | 2 | 배 | S25 | docs/research/16gb-agents/B06-fork.md:94 | 불명 |
| fp8 KV (슬롯 | 2 | 배 | 슬롯 2배, 정확도 비용 | docs/research/16gb-agents/B06-fork.md:98 | 불명 |
| Arena 실트래픽 1개월에서 LLaVA-NeXT-34B | 52.4 | % | S6 | docs/research/16gb-agents/B06-fork.md:127 | 인용 |
| 실트래픽 1개월에서 LLaVA-NeXT-34B Vicuna-33B | 74.1 | % | S6 | docs/research/16gb-agents/B06-fork.md:127 | 인용 |
| 감소를 보고한다. 벤치마크 11종에서는 | 99 | % | S6 | docs/research/16gb-agents/B06-fork.md:127 | 인용 |
| token 이면 적중률 하한은 | 18.8 | % | = 1,536/8,192 | docs/research/16gb-agents/B06-fork.md:129 | 불명 |
| token 이므로 적중률 손실은 | 0.2 | % | = 1,536/8,192 | docs/research/16gb-agents/B06-fork.md:129 | 불명 |
| 수 있다(S1). 단일 사용자 | 16 | GB | 미해결 | docs/research/16gb-agents/B06-fork.md:133 | 실측 |
| SGLang 운영 적중률 Vicuna-33B | 74.1 | % | 미상 | docs/research/16gb-agents/B06-fork.md:139 | 불명 |
| 적중률 Vicuna-33B TTFT 개선 | 74.1 | % | 미상 | docs/research/16gb-agents/B06-fork.md:139 | 불명 |
| 미상 | 74.1 | % | 미상 | docs/research/16gb-agents/B06-fork.md:139 | 불명 |
| GPU 2대 이상을 전제하므로 | 16 | GB | 아래 반증 절 | docs/research/16gb-agents/B06-fork.md:148 | 불명 |
| 근거 분리는 자원을 | 2 | 배 | S20 | docs/research/16gb-agents/B06-fork.md:150 | 불명 |
| 미상 | 16 | GB | S4 | docs/research/16gb-agents/B06-fork.md:156 | 불명 |
| draft 모델 EAGLE류 n-gram | 16 | GB | 미상 | docs/research/16gb-agents/B06-fork.md:165 | 불명 |
| 약 | 16 | MiB | ~16 MB | docs/research/16gb-agents/B06-fork.md:173 | 불명 |
| EAGLE EAGLE-3 | 10 | % | 모델·KV 대비 | docs/research/16gb-agents/B06-fork.md:174 | 불명 |
| 약 | 1 | GiB | peak 10,766 → 9,730 MiB | docs/research/16gb-agents/B06-fork.md:176 | 불명 |
| 약 GiB 절약 (peak | 9730 | MiB | peak 10,766 → 9,730 MiB | docs/research/16gb-agents/B06-fork.md:176 | 불명 |
| 미상 | 16 | GB | calc §1~2 의 식 | docs/research/16gb-agents/B06-fork.md:178 | 계산 |
| 5스트림 예산에 대입**: draft | 1 | GiB | calc §1~2 의 식 | docs/research/16gb-agents/B06-fork.md:178 | 계산 |
| 는 곧 KV 풀 | 1 | GiB | calc §1~2 의 식 | docs/research/16gb-agents/B06-fork.md:178 | 계산 |
| 5스트림 예산 token 중 | 54 | % | calc §1~2 의 식 | docs/research/16gb-agents/B06-fork.md:178 | 계산 |
| 내주는 셈이다. 반면 `ngram-mod` | 16 | MiB | calc §1~2 의 식 | docs/research/16gb-agents/B06-fork.md:178 | 계산 |
| 이득 (RTX Ti | 16 | GB | 미상 | docs/research/16gb-agents/B06-fork.md:180 | 실측 |
| 손익분기 수용률은 k=5 에서 | 39.6 | % | S11 | docs/research/16gb-agents/B06-fork.md:190 | 인용 |
| k=5 에서 k=10 에서 | 32.8 | % | S11 | docs/research/16gb-agents/B06-fork.md:190 | 인용 |
| 스트림 상시 구간에서는 `ngram-mod`( | 16 | MiB | 16 MiB, 손실 위험 거의 0 | docs/research/16gb-agents/B06-fork.md:195 | 불명 |
| 모델은 5스트림에서 KV 예산을 | 54 | % | 미상 | docs/research/16gb-agents/B06-fork.md:196 | 불명 |
| 메모리 오버헤드는 n-gram EAGLE | 10 | % | 미상 | docs/research/16gb-agents/B06-fork.md:202 | 불명 |
| 미상 | 10 | % | 미상 | docs/research/16gb-agents/B06-fork.md:202 | 불명 |
| zero for n-gram, below | 10 | % | 미상 | docs/research/16gb-agents/B06-fork.md:202 | 불명 |
| "It reaches $1.41\times$ | 75.5 | tok/s | 75.5 tok/s | docs/research/16gb-agents/B06-fork.md:203 | 실측 |
| H100 에서 FA2 가 | 35 | % | S12: "achieves speedup on H100 GPUs by 1.5-2.0×" | docs/research/16gb-agents/B06-fork.md:218 | 실측 |
| FA2 가 활용률이던 것을 | 75 | % | S12: "achieves speedup on H100 GPUs by 1.5-2.0×" | docs/research/16gb-agents/B06-fork.md:218 | 실측 |
| GPU 에서 FA2 가 | 35 | % | S12: "achieves speedup on H100 GPUs by 1.5-2.0×" | docs/research/16gb-agents/B06-fork.md:218 | 실측 |
| 아니라 **가중치 포맷 선택**이며 | 16 | GB | 미상 | docs/research/16gb-agents/B06-fork.md:222 | 불명 |
| vector-sparse 는 dense 의 | 90 | % | 미상 | docs/research/16gb-agents/B06-fork.md:233 | 불명 |
| 는 dense 의 처리량 | 90 | % | 미상 | docs/research/16gb-agents/B06-fork.md:233 | 불명 |
| "Vector-sparse attention achieves | 90 | % | 미상 | docs/research/16gb-agents/B06-fork.md:233 | 불명 |
| 왜 중요한가** | 16 | GB | calc §5 | docs/research/16gb-agents/B06-fork.md:239 | 계산 |
| llama.cpp 실측 (Qwen3-30B-A3B Q4_K_M | 18.6 | GB | Qwen3-30B-A3B Q4_K_M, 18.6 GB, 48 layers | docs/research/16gb-agents/B06-fork.md:241 | 실측 |
| RTX Ti | 16 | GB | 448 GB/s | docs/research/16gb-agents/B06-fork.md:245 | 불명 |
| RTX Ti 16GB | 448 | GB | 448 GB/s | docs/research/16gb-agents/B06-fork.md:245 | 불명 |
| `-ngl --n-cpu-moe | 14.1 | GB | 448 GB/s | docs/research/16gb-agents/B06-fork.md:245 | 불명 |
| GB | 6.2 | GB | 448 GB/s | docs/research/16gb-agents/B06-fork.md:245 | 불명 |
| RTX Ti | 16 | GB | 896 GB/s | docs/research/16gb-agents/B06-fork.md:246 | 불명 |
| RTX Ti 16GB | 896 | GB | 896 GB/s | docs/research/16gb-agents/B06-fork.md:246 | 불명 |
| `-ngl --n-cpu-moe | 14.1 | GB | 896 GB/s | docs/research/16gb-agents/B06-fork.md:246 | 불명 |
| GB | 6.2 | GB | 896 GB/s | docs/research/16gb-agents/B06-fork.md:246 | 불명 |
| RTX Ti | 11 | GB | 미상 | docs/research/16gb-agents/B06-fork.md:248 | 불명 |
| RX XT | 16 | GB | 미상 | docs/research/16gb-agents/B06-fork.md:249 | 불명 |
| "돌아간다"와 "잘 돈다"가 다르다. | 16 | GB | 기본 on | docs/research/16gb-agents/B06-fork.md:253 | 불명 |
| KTransformers 접근**: 671B 모델을 | 14 | GB | S8 | docs/research/16gb-agents/B06-fork.md:255 | 인용 |
| 671B 모델을 GB VRAM | 382 | GB | S8 | docs/research/16gb-agents/B06-fork.md:255 | 인용 |
| Expert Deferral 로 추가 | 45 | % | S8 | docs/research/16gb-agents/B06-fork.md:255 | 인용 |
| 그러나 이 프로젝트에는 부적합하다** | 644 | GB | e | docs/research/16gb-agents/B06-fork.md:257 | 실측 |
| GB DRAM 이 필요하다(S9) | 16 | GB | e | docs/research/16gb-agents/B06-fork.md:257 | 실측 |
| 판단** | 16 | GB | a 등급 | docs/research/16gb-agents/B06-fork.md:259 | 불명 |
| "RTX Ti | 16 | GB | 16GB · 448 GB/s | docs/research/16gb-agents/B06-fork.md:263 | 불명 |
| "RTX Ti (16GB | 448 | GB | 16GB · 448 GB/s | docs/research/16gb-agents/B06-fork.md:263 | 불명 |
| "RTX Ti (16GB GB/s) | 46.2 | tok/s | 16GB · 448 GB/s | docs/research/16gb-agents/B06-fork.md:263 | 불명 |
| attention KV cache reads | 16.1 | tok/s | 16.1 tok/s | docs/research/16gb-agents/B06-fork.md:264 | 불명 |
| KTransformers 는 671B 를 | 14 | GB | 미상 | docs/research/16gb-agents/B06-fork.md:266 | 불명 |
| 671B 를 GB VRAM | 382 | GB | 미상 | docs/research/16gb-agents/B06-fork.md:266 | 불명 |
| GB DRAM 에서 돌린다 | 14 | GB | 미상 | docs/research/16gb-agents/B06-fork.md:266 | 불명 |
| GB | 382 | GB | 미상 | docs/research/16gb-agents/B06-fork.md:266 | 불명 |
| Q4_K_M version using only | 14 | GB | 미상 | docs/research/16gb-agents/B06-fork.md:266 | 불명 |
| only 14GB VRAM and | 382 | GB | 미상 | docs/research/16gb-agents/B06-fork.md:266 | 불명 |
| Deferral 로 CPU/GPU 활용률 | 74 | % | 미상 | docs/research/16gb-agents/B06-fork.md:268 | 불명 |
| Deferral 로 CPU/GPU 활용률 | 28 | % | 미상 | docs/research/16gb-agents/B06-fork.md:268 | 불명 |
| Deferral 로 CPU/GPU 활용률 | 100 | % | 미상 | docs/research/16gb-agents/B06-fork.md:268 | 불명 |
| Deferral 로 CPU/GPU 활용률 | 37 | % | 미상 | docs/research/16gb-agents/B06-fork.md:268 | 불명 |
| Deferral 로 CPU/GPU 활용률 | 33 | % | 미상 | docs/research/16gb-agents/B06-fork.md:268 | 불명 |
| and GPU utilization from | 74 | % | 미상 | docs/research/16gb-agents/B06-fork.md:268 | 불명 |
| and GPU utilization from | 28 | % | 미상 | docs/research/16gb-agents/B06-fork.md:268 | 불명 |
| GPU utilization from to | 100 | % | 미상 | docs/research/16gb-agents/B06-fork.md:268 | 불명 |
| GPU utilization from to | 37 | % | 미상 | docs/research/16gb-agents/B06-fork.md:268 | 불명 |
| to respectively, yielding a | 33 | % | 미상 | docs/research/16gb-agents/B06-fork.md:268 | 불명 |
| 하나로 처리해 **토큰당 지연 | 2 | ms | S14 | docs/research/16gb-agents/B06-fork.md:274 | 불명 |
| 미상 | 16 | GB | 계산 | docs/research/16gb-agents/B06-fork.md:276 | 계산 |
| 어댑터당 VRAM B B | 36 | MiB | 미상 | docs/research/16gb-agents/B06-fork.md:281 | 불명 |
| 어댑터 4개 | 144 | MiB | 144 KiB/token 기준 | docs/research/16gb-agents/B06-fork.md:282 | 불명 |
| 동시에 올려도 KV 예산의 | 1.6 | % | 1,024 / 65,312 | docs/research/16gb-agents/B06-fork.md:285 | 불명 |
| 정리, S15 커널 계보). | 16 | GB | S14 계열 정리, S15 커널 계보 | docs/research/16gb-agents/B06-fork.md:287 | 불명 |
| 다중 LoRA 처리량 토큰당 | 2 | ms | 미상 | docs/research/16gb-agents/B06-fork.md:293 | 불명 |
| 미상 | 2 | ms | 미상 | docs/research/16gb-agents/B06-fork.md:293 | 불명 |
| "achieves | 12 | x | 미상 | docs/research/16gb-agents/B06-fork.md:293 | 불명 |
| models while only adding | 2 | ms | 미상 | docs/research/16gb-agents/B06-fork.md:293 | 불명 |
| 감소의 근거는 "스키마 유효율 | 100 | % | S17 | docs/research/16gb-agents/B06-fork.md:302 | 실측 |
| Llama-3.2-1B | 6.07 | % | 미상 | docs/research/16gb-agents/B06-fork.md:306 | 불명 |
| 미상 | 32.84 | % | 미상 | docs/research/16gb-agents/B06-fork.md:306 | 불명 |
| 미상 | 22.07 | % | 미상 | docs/research/16gb-agents/B06-fork.md:306 | 불명 |
| 미상 | 100 | % | 미상 | docs/research/16gb-agents/B06-fork.md:306 | 불명 |
| TPOT(S16 Table batch 에서 | 6.3 | ms | S16 | docs/research/16gb-agents/B06-fork.md:308 | 불명 |
| 에서 ms, batch 에서 | 9.2 | ms | S16 | docs/research/16gb-agents/B06-fork.md:308 | 불명 |
| 바꾼 TPOT(S16 Table Outlines | 44.2 | ms | Llama-3.1-8B, JSON Schema | docs/research/16gb-agents/B06-fork.md:310 | 불명 |
| Outlines ms vs XGrammar | 6.8 | ms | Llama-3.1-8B, JSON Schema | docs/research/16gb-agents/B06-fork.md:310 | 불명 |
| 제약 없음 대비 차이는 | 6 | % | S17 | docs/research/16gb-agents/B06-fork.md:312 | 불명 |
| 미상 | 16 | GB | 수백 token | docs/research/16gb-agents/B06-fork.md:314 | 불명 |
| 점을 감안하면, 스키마 유효율 | 100 | % | 수백 token | docs/research/16gb-agents/B06-fork.md:314 | 불명 |
| 미상 | 6.3 | ms | 미상 | docs/research/16gb-agents/B06-fork.md:319 | 불명 |
| 백엔드만 바꿔도 TPOT | 6.8 | ms | 미상 | docs/research/16gb-agents/B06-fork.md:320 | 불명 |
| 제약 시 스키마 유효율 | 100 | % | 미상 | docs/research/16gb-agents/B06-fork.md:321 | 불명 |
| 제약 시 스키마 유효율 | 100 | % | 미상 | docs/research/16gb-agents/B06-fork.md:321 | 불명 |
| "both achieve | 100 | % | 미상 | docs/research/16gb-agents/B06-fork.md:321 | 불명 |
| 를 계속 점유한다(8K 프롬프트 | 1.13 | GiB | 8K 프롬프트 = 1.13 GiB, 5스트림 풀의 12.4 % | docs/research/16gb-agents/B06-fork.md:338 | 불명 |
| 프롬프트 GiB, 5스트림 풀의 | 12.4 | % | 8K 프롬프트 = 1.13 GiB, 5스트림 풀의 12.4 % | docs/research/16gb-agents/B06-fork.md:338 | 불명 |
| 재-prefill 손실은 token(전체 풀의 | 12.5 | % | 전체 풀의 12.5 % | docs/research/16gb-agents/B06-fork.md:344 | 불명 |
| 같은 | 16 | GB | 미상 | docs/research/16gb-agents/B06-fork.md:422 | 불명 |
| xgrammar 내장, TPOT 증가 | 0.1 | ms | 설정 + API | docs/research/16gb-agents/B06-fork.md:426 | 계산 |
| 내장 (S10); `--n-cpu-moe` 네이티브 | 16 | GB | S25 | docs/research/16gb-agents/B06-fork.md:427 | 불명 |
| 오프로드 전용; 자체 선점 | 382 | GB | 별도 런타임 | docs/research/16gb-agents/B06-fork.md:429 | 불명 |
| 밖에 안 준다(vLLM 의 | 25 | % | vLLM 의 25 % | docs/research/16gb-agents/B06-fork.md:431 | 불명 |
| 를 배정해 간섭을 없애고 | 7.4 | x | S20 | docs/research/16gb-agents/B06-fork.md:439 | 인용 |
| "7.4x more requests or | 12.6 | x | S20 | docs/research/16gb-agents/B06-fork.md:439 | 인용 |
| 잰 값이라, GPU 를 | 2 | 배 | 미상 | docs/research/16gb-agents/B06-fork.md:443 | 불명 |
| 맞추면 분리 이득이 사라지고 | 16 | GB | 미상 | docs/research/16gb-agents/B06-fork.md:443 | 불명 |
| "can serve | 7.4 | x | 지지 | docs/research/16gb-agents/B06-fork.md:448 | 실측 |
| 7.4x more requests or | 12.6 | x | 지지 | docs/research/16gb-agents/B06-fork.md:448 | 실측 |
| Punica 는 토큰당 지연 | 2 | ms | N9 | docs/research/16gb-agents/B06-fork.md:455 | 계산 |
| ms** 만 추가하고 처리량 | 12 | 배 | N9 | docs/research/16gb-agents/B06-fork.md:455 | 계산 |
| 계산에서도 rank-16 어댑터 4개는 | 144 | MiB | N9 | docs/research/16gb-agents/B06-fork.md:455 | 계산 |
| 4개는 MiB KV 예산의 | 1.6 | % | N9 | docs/research/16gb-agents/B06-fork.md:455 | 계산 |
| A100 2대 Llama-3.2-3B 조건이고 | 16 | GB | S20 의 2대 전제 | docs/research/16gb-agents/B06-fork.md:457 | 실측 |
| NVIDIA GeForce RTX Ti | 16311 | MiB | 미상 | docs/research/16gb-agents/B06-fork.md:475 | 불명 |
| GeForce RTX Ti, MiB | 1047 | MiB | 미상 | docs/research/16gb-agents/B06-fork.md:475 | 불명 |
| RTX Ti, MiB, MiB | 15004 | MiB | 미상 | docs/research/16gb-agents/B06-fork.md:475 | 불명 |
| 입력값: `V_free` | 15004 | MiB | S22 | docs/research/16gb-agents/B06-fork.md:504 | 실측 |
| 실측), `W` B(S21), `G` | 1024 | MiB | S22 | docs/research/16gb-agents/B06-fork.md:504 | 실측 |
| 출력값: KV 풀 | 9185.1 | MiB | block 정렬 후 65,312 | docs/research/16gb-agents/B06-fork.md:505 | 불명 |
| `G`(CUDA 컨텍스트 graph/workspace) | 1024 | MiB | S4 | docs/research/16gb-agents/B06-fork.md:517 | 실측 |
| S6 의 | 52.4 | % | vllm:prefix_cache_queries[5m] | docs/research/16gb-agents/B06-fork.md:518 | 불명 |
| S6 의 | 74.1 | % | vllm:prefix_cache_queries[5m] | docs/research/16gb-agents/B06-fork.md:518 | 불명 |
| `rate(vllm:prefix_cache_hits[5m]) rate(vllm:prefix_cache_queries[5m])` | 1 | 시간 | vllm:prefix_cache_queries[5m] | docs/research/16gb-agents/B06-fork.md:518 | 불명 |
| 계산으로는 프롬프트 token 에서 | 0.18 | % | 15/8,192 | docs/research/16gb-agents/B06-fork.md:519 | 실측 |
| 를 역산해 calc 의 | 9185.1 | MiB | b | docs/research/16gb-agents/B06-fork.md:535 | 실측 |
| MiB 와 비교한다. 차이가 | 512 | MiB | b | docs/research/16gb-agents/B06-fork.md:535 | 실측 |
| 클라이언트 소켓 강제 종료 | 5 | 초 | 미상 | docs/research/16gb-agents/B06-fork.md:547 | 불명 |
| 의 TTFT 가 의 | 2 | 배 | c | docs/research/16gb-agents/B06-fork.md:549 | 불명 |

### docs/research/16gb-agents/B07-offload.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| B07 메모리 계층과 오프로드 | 16 | GB | 16GB 단일 소비자 GPU · Windows | docs/research/16gb-agents/B07-offload.md:1 | 불명 |
| 조사 범위: RTX Ti | 16 | GB | 미상 | docs/research/16gb-agents/B07-offload.md:3 | 불명 |
| PCIe 실효 대역은 유효 | 31.51 | GB | S2 | docs/research/16gb-agents/B07-offload.md:7 | 실측 |
| GB/s 이론 대비 실측 | 23 | % | S2 | docs/research/16gb-agents/B07-offload.md:7 | 실측 |
| NVMe 는 재사용 객체가 | 256 | 토큰 | S4 | docs/research/16gb-agents/B07-offload.md:8 | 실측 |
| 발생하고 warm TTFT 가 | 27 | ms | S4 | docs/research/16gb-agents/B07-offload.md:8 | 실측 |
| warm TTFT 가 ms | 93.1 | ms | S4 | docs/research/16gb-agents/B07-offload.md:8 | 실측 |
| 로 역행한 측정이 있다(S4). | 16 | GB | S4 | docs/research/16gb-agents/B07-offload.md:8 | 실측 |
| 쓰지 않는다.** 공식 문서는 | 0.5 | 분 | S8 | docs/research/16gb-agents/B07-offload.md:9 | 실측 |
| 것으로 계산해 KV 추정치가 | 4.2 | GiB | S8 | docs/research/16gb-agents/B07-offload.md:9 | 실측 |
| 마다 CPU 에서 읽는다 | 24 | GB | 미상 | docs/research/16gb-agents/B07-offload.md:18 | 불명 |
| GB GPU | 10 | GiB | 미상 | docs/research/16gb-agents/B07-offload.md:18 | 불명 |
| GPU GiB 오프로드 가상 | 34 | GB | 미상 | docs/research/16gb-agents/B07-offload.md:18 | 불명 |
| "if you have one | 24 | GB | 미상 | docs/research/16gb-agents/B07-offload.md:18 | 불명 |
| of it as a | 34 | GB | 미상 | docs/research/16gb-agents/B07-offload.md:18 | 불명 |
| PCIe | 5 | x | 표의 x8·x16 열 | docs/research/16gb-agents/B07-offload.md:22 | 불명 |
| 의 이론 대역은 방향당 | 31.51 | GB | 표의 x8·x16 열 | docs/research/16gb-agents/B07-offload.md:22 | 불명 |
| 대역은 방향당 GB/s 다 | 31.51 | GB | 표의 x8·x16 열 | docs/research/16gb-agents/B07-offload.md:22 | 불명 |
| 이 카드의 HBM 대역은 | 448 | GB | 스펙 표의 행 이름과 값 | docs/research/16gb-agents/B07-offload.md:23 | 불명 |
| HBM 대역은 GB/s 다 | 448 | GB | 스펙 표의 행 이름과 값 | docs/research/16gb-agents/B07-offload.md:23 | 불명 |
| "Memory Bandwidth | 448 | GB | 스펙 표의 행 이름과 값 | docs/research/16gb-agents/B07-offload.md:23 | 불명 |
| PCIe | 64 | GB | 미상 | docs/research/16gb-agents/B07-offload.md:24 | 불명 |
| PCIe GB/s HBM 의 | 2 | % | 미상 | docs/research/16gb-agents/B07-offload.md:24 | 불명 |
| "CPU-GPU PCIe provides only | 64 | GB | 미상 | docs/research/16gb-agents/B07-offload.md:24 | 불명 |
| PCIe provides only GB/s— | 2 | % | 미상 | docs/research/16gb-agents/B07-offload.md:24 | 불명 |
| 미상 | 50 | GB | 미상 | docs/research/16gb-agents/B07-offload.md:25 | 불명 |
| GB KV 회수는 HBM | 15 | ms | 미상 | docs/research/16gb-agents/B07-offload.md:25 | 불명 |
| HBM ms, CPU DRAM | 800 | ms | 미상 | docs/research/16gb-agents/B07-offload.md:25 | 불명 |
| ms, CPU DRAM ms | 15 | ms | 미상 | docs/research/16gb-agents/B07-offload.md:25 | 불명 |
| ms vs | 800 | ms | 미상 | docs/research/16gb-agents/B07-offload.md:25 | 불명 |
| "Transferring a | 50 | GB | 미상 | docs/research/16gb-agents/B07-offload.md:25 | 불명 |
| GB KV cache takes | 15 | ms | 미상 | docs/research/16gb-agents/B07-offload.md:25 | 불명 |
| ms from HBM but | 800 | ms | 미상 | docs/research/16gb-agents/B07-offload.md:25 | 불명 |
| 실측 지속 대역은 피크의 | 23 | % | 23% of unidirectional 64 GB/s peak | docs/research/16gb-agents/B07-offload.md:26 | 실측 |
| 대역은 피크의 에 그친다 | 15 | GB | 23% of unidirectional 64 GB/s peak | docs/research/16gb-agents/B07-offload.md:26 | 실측 |
| GB/s | 64 | GB | 23% of unidirectional 64 GB/s peak | docs/research/16gb-agents/B07-offload.md:26 | 실측 |
| GB/s GB/s 의 | 23 | % | 23% of unidirectional 64 GB/s peak | docs/research/16gb-agents/B07-offload.md:26 | 실측 |
| sustained PCIe bandwidth of | 15 | GB | 23% of unidirectional 64 GB/s peak | docs/research/16gb-agents/B07-offload.md:26 | 실측 |
| PCIe bandwidth of GB/s | 23 | % | 23% of unidirectional 64 GB/s peak | docs/research/16gb-agents/B07-offload.md:26 | 실측 |
| of GB/s of unidirectional | 64 | GB | 23% of unidirectional 64 GB/s peak | docs/research/16gb-agents/B07-offload.md:26 | 실측 |
| 짧은 질문에서 TTFT 의 | 99 | % | 미상 | docs/research/16gb-agents/B07-offload.md:28 | 인용 |
| K 토큰 문서 | 64 | 토큰 | 미상 | docs/research/16gb-agents/B07-offload.md:28 | 인용 |
| 토큰 문서, 토큰 프롬프트 | 99 | % | 미상 | docs/research/16gb-agents/B07-offload.md:28 | 인용 |
| "Qwen spends | 99 | % | 미상 | docs/research/16gb-agents/B07-offload.md:28 | 인용 |
| HBM/PCIe 비 | 448 | GB | 1.074 GB ÷ 31.51 GB/s = **34.1 ms** | docs/research/16gb-agents/B07-offload.md:33 | 불명 |
| HBM/PCIe 비 GB/s | 31.51 | GB | 1.074 GB ÷ 31.51 GB/s = **34.1 ms** | docs/research/16gb-agents/B07-offload.md:33 | 불명 |
| GB/s GB/s 즉 KV | 1 | GiB | 1.074 GB ÷ 31.51 GB/s = **34.1 ms** | docs/research/16gb-agents/B07-offload.md:33 | 불명 |
| HBM 에서 읽는 시간( | 1.074 | GB | 1.074 GB ÷ 31.51 GB/s = **34.1 ms** | docs/research/16gb-agents/B07-offload.md:33 | 불명 |
| 에서 읽는 시간(1.074 GB | 448 | GB | 1.074 GB ÷ 31.51 GB/s = **34.1 ms** | docs/research/16gb-agents/B07-offload.md:33 | 불명 |
| 읽는 시간(1.074 GB GB/s | 2.4 | ms | 1.074 GB ÷ 31.51 GB/s = **34.1 ms** | docs/research/16gb-agents/B07-offload.md:33 | 불명 |
| PCIe 로 옮기는 시간( | 1.074 | GB | 1.074 GB ÷ 31.51 GB/s = **34.1 ms** | docs/research/16gb-agents/B07-offload.md:33 | 불명 |
| 로 옮기는 시간(1.074 GB | 31.51 | GB | 1.074 GB ÷ 31.51 GB/s = **34.1 ms** | docs/research/16gb-agents/B07-offload.md:33 | 불명 |
| 옮기는 시간(1.074 GB GB/s | 34.1 | ms | 1.074 GB ÷ 31.51 GB/s = **34.1 ms** | docs/research/16gb-agents/B07-offload.md:33 | 불명 |
| 시간(1.074 GB GB/s ms**)이 | 14 | 배 | 1.074 GB ÷ 31.51 GB/s = **34.1 ms** | docs/research/16gb-agents/B07-offload.md:33 | 불명 |
| 실측 | 23 | % | 미상 | docs/research/16gb-agents/B07-offload.md:34 | 실측 |
| 에 적용하면 지속 대역 | 7.25 | GB | 미상 | docs/research/16gb-agents/B07-offload.md:34 | 실측 |
| 지속 대역 GB/s**. KV | 1 | GiB | 미상 | docs/research/16gb-agents/B07-offload.md:34 | 실측 |
| GB/s**. KV GiB 회수 | 148 | ms | 미상 | docs/research/16gb-agents/B07-offload.md:34 | 실측 |
| KV B B/token KiB/token**. | 1 | GiB | 2×80×8×128×2 = 327,680 B = 328 KB | docs/research/16gb-agents/B07-offload.md:35 | 인용 |
| GiB 호스트 RAM 에 | 8192 | 토큰 | 2×80×8×128×2 = 327,680 B = 328 KB | docs/research/16gb-agents/B07-offload.md:35 | 인용 |
| 미상 | 8192 | 토큰 | 미해결 M3 | docs/research/16gb-agents/B07-offload.md:36 | 실측 |
| 토큰 KV | 1 | GiB | 미해결 M3 | docs/research/16gb-agents/B07-offload.md:36 | 실측 |
| 토큰 KV GiB 회수에 | 148 | ms | 미해결 M3 | docs/research/16gb-agents/B07-offload.md:36 | 실측 |
| CPU 계층 상한은 | 500 | GB | 미상 | docs/research/16gb-agents/B07-offload.md:45 | 불명 |
| GB 로 두고 실험했다 | 500 | GB | 미상 | docs/research/16gb-agents/B07-offload.md:45 | 불명 |
| offload KV cache to | 500 | GB | 미상 | docs/research/16gb-agents/B07-offload.md:45 | 불명 |
| 경로 warm TTFT 가 | 27 | ms | 99 warm 요청 평균 | docs/research/16gb-agents/B07-offload.md:47 | 불명 |
| warm TTFT 가 ms | 93.1 | ms | 99 warm 요청 평균 | docs/research/16gb-agents/B07-offload.md:47 | 불명 |
| ms ms 로 악화됐다 | 27 | ms | 99 warm 요청 평균 | docs/research/16gb-agents/B07-offload.md:47 | 불명 |
| ms | 93.1 | ms | 99 warm 요청 평균 | docs/research/16gb-agents/B07-offload.md:47 | 불명 |
| "warm TTFT rises from | 27 | ms | 99 warm 요청 평균 | docs/research/16gb-agents/B07-offload.md:47 | 불명 |
| rises from ms to | 93 | ms | 99 warm 요청 평균 | docs/research/16gb-agents/B07-offload.md:47 | 불명 |
| 미상 | 4.83 | GB | 미상 | docs/research/16gb-agents/B07-offload.md:48 | 불명 |
| 청크 읽기 증폭이 다 | 14 | 토큰 | 미상 | docs/research/16gb-agents/B07-offload.md:49 | 불명 |
| 반복 워크로드에서만 쓰기를 줄인다 | 1.62 | GB | 약 138× | docs/research/16gb-agents/B07-offload.md:50 | 불명 |
| "one set collapses from | 1.62 | GB | 약 138× | docs/research/16gb-agents/B07-offload.md:50 | 불명 |
| 계층 대역의 상한은 PCIe | 4 | x | IOPS | docs/research/16gb-agents/B07-offload.md:51 | 실측 |
| 대역의 상한은 PCIe x4 | 7.88 | GB | IOPS | docs/research/16gb-agents/B07-offload.md:51 | 실측 |
| PCIe x4 GB/s, 실효 | 7 | GB | IOPS | docs/research/16gb-agents/B07-offload.md:51 | 실측 |
| GB/s, 실효 GB/s 다 | 7.88 | GB | IOPS | docs/research/16gb-agents/B07-offload.md:51 | 실측 |
| GB/s 이론 | 7 | GB | IOPS | docs/research/16gb-agents/B07-offload.md:51 | 실측 |
| and a bandwidth of | 7 | GB | IOPS | docs/research/16gb-agents/B07-offload.md:51 | 실측 |
| NVMe | 1 | GiB | S4 의 95 reads/요청 조건 | docs/research/16gb-agents/B07-offload.md:56 | 불명 |
| NVMe GiB 회수 | 1.074 | GB | S4 의 95 reads/요청 조건 | docs/research/16gb-agents/B07-offload.md:56 | 불명 |
| NVMe GiB 회수 GB | 7 | GB | S4 의 95 reads/요청 조건 | docs/research/16gb-agents/B07-offload.md:56 | 불명 |
| GiB 회수 GB GB/s | 153 | ms | S4 의 95 reads/요청 조건 | docs/research/16gb-agents/B07-offload.md:56 | 불명 |
| µs 요청당 95회 읽기 | 8.55 | ms | S4 의 95 reads/요청 조건 | docs/research/16gb-agents/B07-offload.md:56 | 불명 |
| 즉 NVMe | 1 | GiB | 148 ms | docs/research/16gb-agents/B07-offload.md:57 | 불명 |
| GiB 왕복은 CPU 계층( | 148 | ms | 148 ms | docs/research/16gb-agents/B07-offload.md:57 | 불명 |
| 이점은 지연이 아니라 **용량**이다. | 16 | GB | 148 ms | docs/research/16gb-agents/B07-offload.md:57 | 불명 |
| 카드에서 NVMe 는 "TTFT | 150 | ms | 148 ms | docs/research/16gb-agents/B07-offload.md:57 | 불명 |
| 에이전트 턴 응답 예산을 | 2000 | ms | 23% | docs/research/16gb-agents/B07-offload.md:58 | 불명 |
| 로 두면, NVMe 회수 | 153 | ms | 23% | docs/research/16gb-agents/B07-offload.md:58 | 불명 |
| 회수 ms 는 예산의 | 7.7 | % | 23% | docs/research/16gb-agents/B07-offload.md:58 | 불명 |
| 다. 세션당 회 왕복이면 | 459 | ms | 23% | docs/research/16gb-agents/B07-offload.md:58 | 불명 |
| 세션당 회 왕복이면 ms( | 23 | % | 23% | docs/research/16gb-agents/B07-offload.md:58 | 불명 |
| 미상 | 4.2 | GiB | 0.6B × 3, util 0.06 | docs/research/16gb-agents/B07-offload.md:66 | 계산 |
| 엔진당 | 2.8 | GiB | 미상 | docs/research/16gb-agents/B07-offload.md:67 | 불명 |
| three come up with | 2.8 | GiB | 미상 | docs/research/16gb-agents/B07-offload.md:67 | 불명 |
| p50 | 0.065 | s | 2.06× | docs/research/16gb-agents/B07-offload.md:68 | 불명 |
| p50 s | 0.134 | s | 2.06× | docs/research/16gb-agents/B07-offload.md:68 | 불명 |
| requests went from p50 | 0.065 | s | 2.06× | docs/research/16gb-agents/B07-offload.md:68 | 불명 |
| from p50 s to | 0.134 | s | 2.06× | docs/research/16gb-agents/B07-offload.md:68 | 불명 |
| 엔진 동시 부하에서 각각 | 8.6 | % | -11.8% | docs/research/16gb-agents/B07-offload.md:69 | 불명 |
| 엔진 동시 부하에서 각각 | 11.8 | % | -11.8% | docs/research/16gb-agents/B07-offload.md:69 | 불명 |
| 부하에서 각각 처리율이 준다 | 8.6 | % | -11.8% | docs/research/16gb-agents/B07-offload.md:69 | 불명 |
| (임베딩) | 11.8 | % | -11.8% | docs/research/16gb-agents/B07-offload.md:69 | 불명 |
| "embeddings went to texts/s | 8.6 | % | -11.8% | docs/research/16gb-agents/B07-offload.md:69 | 불명 |
| chat to output tok/s | 11.8 | % | -11.8% | docs/research/16gb-agents/B07-offload.md:69 | 불명 |
| 있으면 완전 해소되지 않는다 | 2 | MiB | 미상 | docs/research/16gb-agents/B07-offload.md:72 | 불명 |
| MiB small page | 20 | MiB | 미상 | docs/research/16gb-agents/B07-offload.md:72 | 불명 |
| 모드로 교대 운용하면 전환 | 0.16 | s | 미상 | docs/research/16gb-agents/B07-offload.md:73 | 불명 |
| 전환 s, 수면 중에도 | 1.7 | GB | 미상 | docs/research/16gb-agents/B07-offload.md:73 | 불명 |
| 중에도 GB 를 점유한다 | 0.16 | s | 미상 | docs/research/16gb-agents/B07-offload.md:73 | 불명 |
| s | 1.7 | GB | 미상 | docs/research/16gb-agents/B07-offload.md:73 | 불명 |
| "switching takes | 0.16 | s | 미상 | docs/research/16gb-agents/B07-offload.md:73 | 불명 |
| sleeping engine still holds | 1.7 | GB | 미상 | docs/research/16gb-agents/B07-offload.md:73 | 불명 |
| 미상 | 16 | GB | 입력→출력 | docs/research/16gb-agents/B07-offload.md:75 | 계산 |
| 총 VRAM | 16311 | MiB | S-M1 | docs/research/16gb-agents/B07-offload.md:77 | 불명 |
| VRAM MiB, 유휴 free | 15004 | MiB | S-M1 | docs/research/16gb-agents/B07-offload.md:77 | 불명 |
| 미상 | 2 | 분 | S8 | docs/research/16gb-agents/B07-offload.md:78 | 불명 |
| 분할 기본값(0.5/0.5) 각 | 8155 | MiB | S8 | docs/research/16gb-agents/B07-offload.md:78 | 불명 |
| MiB. 여기서 CUDA context | 0.7 | GB | S8 | docs/research/16gb-agents/B07-offload.md:78 | 불명 |
| context GB CUDA graph | 0.25 | GB | S8 | docs/research/16gb-agents/B07-offload.md:78 | 불명 |
| CUDA graph GB(S8) 약 | 950 | MiB | S8 | docs/research/16gb-agents/B07-offload.md:78 | 불명 |
| 를 빼면 KV 몫은 | 7205 | MiB | S8 | docs/research/16gb-agents/B07-offload.md:78 | 불명 |
| B 모델(FP16 | 16 | GB | FP16 16 GB | docs/research/16gb-agents/B07-offload.md:79 | 불명 |
| B 모델(FP16 GB)은 | 8155 | MiB | FP16 16 GB | docs/research/16gb-agents/B07-offload.md:79 | 불명 |
| 에 들어가지 않는다. 따라서 | 2 | 분 | FP16 16 GB | docs/research/16gb-agents/B07-offload.md:79 | 불명 |
| 미상 | 3 | 분 | 0.33/0.33/0.33 | docs/research/16gb-agents/B07-offload.md:80 | 불명 |
| 분할(0.33/0.33/0.33) 각 | 5383 | MiB | 0.33/0.33/0.33 | docs/research/16gb-agents/B07-offload.md:80 | 불명 |
| 분할(0.33/0.33/0.33) 각 MiB, context+graph | 950 | MiB | 0.33/0.33/0.33 | docs/research/16gb-agents/B07-offload.md:80 | 불명 |
| MiB 차감 후 KV | 4433 | MiB | 0.33/0.33/0.33 | docs/research/16gb-agents/B07-offload.md:80 | 불명 |
| 한 엔진이 끝나 free | 4433 | MiB | S9 | docs/research/16gb-agents/B07-offload.md:81 | 불명 |
| 미상 | 32607 | MiB | 미상 | docs/research/16gb-agents/B07-offload.md:96 | 불명 |
| "nvidia-smi still reported | 32607 | MiB | 미상 | docs/research/16gb-agents/B07-offload.md:96 | 불명 |
| 내용(프롬프트 길이) 순서에 의존한다 | 4000 | 토큰 | 프롬프트 길이 | docs/research/16gb-agents/B07-offload.md:97 | 불명 |
| 토큰 OK | 6000 | 토큰 | 프롬프트 길이 | docs/research/16gb-agents/B07-offload.md:97 | 불명 |
| 토큰 OK, 토큰 사망 | 96 | MiB | 프롬프트 길이 | docs/research/16gb-agents/B07-offload.md:97 | 불명 |
| MiB 할당 실패, free | 41.56 | MiB | 프롬프트 길이 | docs/research/16gb-agents/B07-offload.md:97 | 불명 |
| 큐)**: 기본값이 무제한이며(S14, S17) | 16 | GB | S14, S17 | docs/research/16gb-agents/B07-offload.md:103 | 불명 |
| 조금 위로 두면 된다. | 16 | GB | S14 | docs/research/16gb-agents/B07-offload.md:104 | 인용 |
| 로컬 실행 `python -c | 512 | MiB | 512 MiB memmove 5회 | docs/research/16gb-agents/B07-offload.md:129 | 실측 |
| 미상 | 16 | GB | =1.074 GB | docs/research/16gb-agents/B07-offload.md:133 | 불명 |
| 둘지에 대한 4계층 비교. | 1 | GiB | =1.074 GB | docs/research/16gb-agents/B07-offload.md:133 | 불명 |
| 비교. GiB 회수" 는 | 1 | GiB | =1.074 GB | docs/research/16gb-agents/B07-offload.md:133 | 불명 |
| GiB 회수" 는 GiB( | 1.074 | GB | =1.074 GB | docs/research/16gb-agents/B07-offload.md:133 | 불명 |
| 용량 | 16311 | MiB | S13, S-M1 | docs/research/16gb-agents/B07-offload.md:137 | 불명 |
| 용량 MiB (free | 15004 | MiB | S13, S-M1 | docs/research/16gb-agents/B07-offload.md:137 | 불명 |
| (free MiB), 이론·실효 대역 | 448 | GB | S13, S-M1 | docs/research/16gb-agents/B07-offload.md:137 | 불명 |
| MiB), 이론·실효 대역 GB/s | 1 | GiB | S13, S-M1 | docs/research/16gb-agents/B07-offload.md:137 | 불명 |
| 대역 GB/s, GiB 회수 | 2.4 | ms | S13, S-M1 | docs/research/16gb-agents/B07-offload.md:137 | 불명 |
| B FP16 은 가중치만 | 16 | GB | S13, S-M1 | docs/research/16gb-agents/B07-offload.md:137 | 불명 |
| 최대 용량 (문헌 예 | 500 | GB | 읽기+쓰기 | docs/research/16gb-agents/B07-offload.md:138 | 실측 |
| 용량 (문헌 예: GB) | 1 | GiB | 읽기+쓰기 | docs/research/16gb-agents/B07-offload.md:138 | 실측 |
| 예: GB), GiB 회수 | 148 | ms | 읽기+쓰기 | docs/research/16gb-agents/B07-offload.md:138 | 실측 |
| GB), GiB 회수 ms | 23 | % | 읽기+쓰기 | docs/research/16gb-agents/B07-offload.md:138 | 실측 |
| DDR 계열, 로컬 실측 | 25.24 | GB | 읽기+쓰기 | docs/research/16gb-agents/B07-offload.md:138 | 실측 |
| 용량 수 TB, 이론 | 7.88 | GB | 아카이브 | docs/research/16gb-agents/B07-offload.md:139 | 불명 |
| GB/s (PCIe4 x4), 실효 | 7 | GB | 아카이브 | docs/research/16gb-agents/B07-offload.md:139 | 불명 |
| (PCIe4 x4), 실효 GB/s | 1 | GiB | 아카이브 | docs/research/16gb-agents/B07-offload.md:139 | 불명 |
| 실효 GB/s, GiB 회수 | 153 | ms | 아카이브 | docs/research/16gb-agents/B07-offload.md:139 | 불명 |
| GB/s, GiB 회수 ms | 8.55 | ms | 아카이브 | docs/research/16gb-agents/B07-offload.md:139 | 불명 |
| 청크 증폭, warm TTFT | 93.1 | ms | 아카이브 | docs/research/16gb-agents/B07-offload.md:139 | 불명 |
| 대역에 종속 | 1 | GiB | S5 | docs/research/16gb-agents/B07-offload.md:140 | 불명 |
| RAM 과 NVMe 의 | 1 | GiB | KV 콜드 | docs/research/16gb-agents/B07-offload.md:142 | 불명 |
| 의 GiB 회수 시간은 | 148 | ms | KV 콜드 | docs/research/16gb-agents/B07-offload.md:142 | 불명 |
| 회수 시간은 ms vs | 153 | ms | KV 콜드 | docs/research/16gb-agents/B07-offload.md:142 | 불명 |
| 겹칠 수 있다(S3). 따라서 | 16 | GB | KV 콜드 | docs/research/16gb-agents/B07-offload.md:142 | 불명 |
| 내가 처음 세운 가설** | 16 | GB | 미상 | docs/research/16gb-agents/B07-offload.md:146 | 계산 |
| 경로의 warm TTFT 가 | 27 | ms | S4 | docs/research/16gb-agents/B07-offload.md:148 | 실측 |
| TTFT 가 ms 에서 | 93.1 | ms | S4 | docs/research/16gb-agents/B07-offload.md:148 | 실측 |
| 로 **올라갔다**고 보고한다. 원인은 | 14 | 토큰 | S4 | docs/research/16gb-agents/B07-offload.md:148 | 실측 |
| 캐시 토큰이 프리필 토큰의 | 2 | 배 | 긴 시스템 프롬프트 + 짧은 턴 출력 | docs/research/16gb-agents/B07-offload.md:151 | 실측 |
| 두 반증을 합치면 | 16 | GB | 미상 | docs/research/16gb-agents/B07-offload.md:154 | 불명 |
| NVIDIA GeForce RTX Ti | 16311 | MiB | 미상 | docs/research/16gb-agents/B07-offload.md:165 | 불명 |
| GeForce RTX Ti, MiB | 1047 | MiB | 미상 | docs/research/16gb-agents/B07-offload.md:165 | 불명 |
| RTX Ti, MiB, MiB | 15004 | MiB | 미상 | docs/research/16gb-agents/B07-offload.md:165 | 불명 |
| 총 VRAM | 16311 | MiB | 미상 | docs/research/16gb-agents/B07-offload.md:168 | 불명 |
| VRAM MiB, 유휴 free | 15004 | MiB | 미상 | docs/research/16gb-agents/B07-offload.md:168 | 불명 |
| 유휴 free MiB, 사용 | 1047 | MiB | 미상 | docs/research/16gb-agents/B07-offload.md:168 | 불명 |
| 내려간 상태다. Gen1 이론 | 3.94 | GB | 미해결 U1 | docs/research/16gb-agents/B07-offload.md:169 | 불명 |
| 이론 GB/s, Gen5 이론 | 31.51 | GB | 미해결 U1 | docs/research/16gb-agents/B07-offload.md:169 | 불명 |
| 미상 | 512 | MiB | 읽기+쓰기 합산 | docs/research/16gb-agents/B07-offload.md:183 | 불명 |
| MiB memmove 5회, 최소 | 42.5 | ms | 읽기+쓰기 합산 | docs/research/16gb-agents/B07-offload.md:183 | 불명 |
| ms DRAM 트래픽 기준 | 25.24 | GB | 읽기+쓰기 합산 | docs/research/16gb-agents/B07-offload.md:183 | 불명 |
| 합산), 순수 이동량 기준 | 12.62 | GB | 읽기+쓰기 합산 | docs/research/16gb-agents/B07-offload.md:183 | 불명 |
| 조건: 논리 코어, Python | 512 | MiB | 미상 | docs/research/16gb-agents/B07-offload.md:184 | 실측 |
| 스레드 호스트 복사 대역( | 25.24 | GB | 복사·정렬 | docs/research/16gb-agents/B07-offload.md:185 | 불명 |
| 트래픽)이 PCIe Gen5 이론( | 31.51 | GB | 복사·정렬 | docs/research/16gb-agents/B07-offload.md:185 | 불명 |
| CUDA 빌드 설치 후 | 1 | GiB | 'cuda' | docs/research/16gb-agents/B07-offload.md:194 | 실측 |
| U4 | 16 | GB | 미상 | docs/research/16gb-agents/B07-offload.md:196 | 계산 |
| 문헌 수치는 | 500 | GB | 미상 | docs/research/16gb-agents/B07-offload.md:196 | 계산 |
| B Q4 `--kv-offloading-size` | 8 | GiB | 미상 | docs/research/16gb-agents/B07-offload.md:196 | 계산 |
| `nvidia-smi --query-gpu=pcie.link.gen.current,pcie.link.width.current --format=csv` 를 | 1 | 초 | 예: `llama-server` 추론 | docs/research/16gb-agents/B07-offload.md:201 | 불명 |
| 카드의 실효 대역 가정 | 31.51 | GB | 예: `llama-server` 추론 | docs/research/16gb-agents/B07-offload.md:201 | 불명 |
| 대역 가정 GB/s 를 | 3.94 | GB | 예: `llama-server` 추론 | docs/research/16gb-agents/B07-offload.md:201 | 불명 |
| 8B Q4_K_M 적재 후 | 8192 | 토큰 | 프리필 tokens/s | docs/research/16gb-agents/B07-offload.md:202 | 실측 |
| 3회 측정하고, 그 값으로 | 8192 | 토큰 | 프리필 tokens/s | docs/research/16gb-agents/B07-offload.md:202 | 실측 |
| 그 값으로 토큰 KV | 1 | GiB | 프리필 tokens/s | docs/research/16gb-agents/B07-offload.md:202 | 실측 |
| 토큰 KV GiB 회수 | 148 | ms | 프리필 tokens/s | docs/research/16gb-agents/B07-offload.md:202 | 실측 |
| O3 검증** | 0.5 | 분 | 미상 | docs/research/16gb-agents/B07-offload.md:204 | 실측 |
| 최후순위. U3 결과에서 재프리필이 | 148 | ms | 미상 | docs/research/16gb-agents/B07-offload.md:205 | 불명 |
| 짧게 나오면 NVMe 계층은 | 16 | GB | 미상 | docs/research/16gb-agents/B07-offload.md:205 | 불명 |

### docs/research/16gb-agents/B08-policy.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| B08 동시성과 스케줄링 정책 | 16 | GB | 16GB 단일 소비자 GPU · Windows | docs/research/16gb-agents/B08-policy.md:1 | 불명 |
| 조사 범위: RTX Ti | 16 | GB | 미상 | docs/research/16gb-agents/B08-policy.md:3 | 불명 |
| 를 슬롯 수로 나누므로(S10) | 16 | GB | vLLM 방식 | docs/research/16gb-agents/B08-policy.md:11 | 불명 |
| 미상 | 0.7 | 초 | 미상 | docs/research/16gb-agents/B08-policy.md:24 | 불명 |
| 토큰으로 나눈 값으로 보고된다 | 643232 | 토큰 | 미상 | docs/research/16gb-agents/B08-policy.md:27 | 불명 |
| 토큰 | 40960 | 토큰 | 미상 | docs/research/16gb-agents/B08-policy.md:27 | 불명 |
| for tokens per request | 15.7 | x | 미상 | docs/research/16gb-agents/B08-policy.md:27 | 불명 |
| 미상 | 16 | GB | 입력값과 출력값 | docs/research/16gb-agents/B08-policy.md:31 | 계산 |
| 입력: 총 VRAM | 16311 | MiB | S8 계열 실측 | docs/research/16gb-agents/B08-policy.md:33 | 실측 |
| VRAM MiB, 유휴 free | 15004 | MiB | S8 계열 실측 | docs/research/16gb-agents/B08-policy.md:33 | 실측 |
| MiB(S-M1). 8B Q4_K_M 가중치 | 4.9 | GB | S8 계열 실측 | docs/research/16gb-agents/B08-policy.md:33 | 실측 |
| 8B Q4_K_M 가중치 GB | 4700 | MiB | S8 계열 실측 | docs/research/16gb-agents/B08-policy.md:33 | 실측 |
| 미해결 U2). CUDA context | 0.7 | GB | S8 계열 실측 | docs/research/16gb-agents/B08-policy.md:33 | 실측 |
| context GB CUDA graph | 0.25 | GB | S8 계열 실측 | docs/research/16gb-agents/B08-policy.md:33 | 실측 |
| GB CUDA graph GB | 950 | MiB | S8 계열 실측 | docs/research/16gb-agents/B08-policy.md:33 | 실측 |
| KV 가용 | 9354 | MiB | 9.81×10^9 B | docs/research/16gb-agents/B08-policy.md:34 | 실측 |
| 가용 MiB** (가정: 가중치 | 4700 | MiB | 9.81×10^9 B | docs/research/16gb-agents/B08-policy.md:34 | 실측 |
| (가정: 가중치 MiB 여유 | 950 | MiB | 9.81×10^9 B | docs/research/16gb-agents/B08-policy.md:34 | 실측 |
| max_num_seqs 상한 B | 8192 | 토큰 | 8,192 토큰 × 131,072 B | docs/research/16gb-agents/B08-policy.md:36 | 불명 |
| 컨텍스트별 | 4096 | 토큰 | 미상 | docs/research/16gb-agents/B08-policy.md:37 | 불명 |
| 컨텍스트별: 토큰이면 | 32768 | 토큰 | 미상 | docs/research/16gb-agents/B08-policy.md:37 | 불명 |
| memory` 값이 일치하는지 대조한다. | 0.7 | 초 | S3 | docs/research/16gb-agents/B08-policy.md:39 | 실측 |
| 정책별 판정( | 16 | GB | 16GB·에이전트 6개 | docs/research/16gb-agents/B08-policy.md:55 | 불명 |
| 미상 | 16 | GB | 숫자 명시 | docs/research/16gb-agents/B08-policy.md:76 | 인용 |
| 목표 TTFT | 2000 | ms | 가정: 보수적으로 잡은 1,500 tok/s 이며 이 카드의 실측 프리필 처리량이 아니다 | docs/research/16gb-agents/B08-policy.md:78 | 실측 |
| 8B Q4 프리필 처리량을 | 1500 | tokens/s | 가정: 보수적으로 잡은 1,500 tok/s 이며 이 카드의 실측 프리필 처리량이 아니다 | docs/research/16gb-agents/B08-policy.md:78 | 실측 |
| 로 가정하면(가정: 보수적으로 잡은 | 1500 | tok/s | 가정: 보수적으로 잡은 1,500 tok/s 이며 이 카드의 실측 프리필 처리량이 아니다 | docs/research/16gb-agents/B08-policy.md:78 | 실측 |
| 프리필 처리량이 아니다) `max_num_queued_tokens | 2 | s | 가정: 보수적으로 잡은 1,500 tok/s 이며 이 카드의 실측 프리필 처리량이 아니다 | docs/research/16gb-agents/B08-policy.md:78 | 실측 |
| 처리량이 아니다) `max_num_queued_tokens s | 3000 | 토큰 | 가정: 보수적으로 잡은 1,500 tok/s 이며 이 카드의 실측 프리필 처리량이 아니다 | docs/research/16gb-agents/B08-policy.md:78 | 실측 |
| "Up to | 23 | x | 미상 | docs/research/16gb-agents/B08-policy.md:89 | 불명 |
| 미상 | 8 | x | 미상 | docs/research/16gb-agents/B08-policy.md:90 | 불명 |
| 생성 길이 분산이 커질수록 | 81 | tokens/s | S12 | docs/research/16gb-agents/B08-policy.md:99 | 불명 |
| batching 계열은 같은 조건에서 | 2 | 배 | S12 | docs/research/16gb-agents/B08-policy.md:99 | 불명 |
| 미상 | 16 | GB | 도구 호출 턴 + 응답 턴 | docs/research/16gb-agents/B08-policy.md:100 | 불명 |
| 내면 로 GPU 를 | 33 | % | 도구 호출 턴 + 응답 턴 | docs/research/16gb-agents/B08-policy.md:100 | 불명 |
| 조정해야 한다. 8K 컨텍스트에서 | 2048 | 토큰 | S15 | docs/research/16gb-agents/B08-policy.md:101 | 불명 |
| 실무 규칙: **프롬프트가 | 2048 | 토큰 | 미상 | docs/research/16gb-agents/B08-policy.md:102 | 불명 |
| 올려 청크 수를 줄인다.** | 8192 | 토큰 | 미상 | docs/research/16gb-agents/B08-policy.md:102 | 불명 |
| 수를 줄인다.** 토큰 프롬프트에 | 2048 | 배 | 미상 | docs/research/16gb-agents/B08-policy.md:102 | 불명 |
| 토큰 프롬프트에 배치면 4청크 | 4096 | 배 | 미상 | docs/research/16gb-agents/B08-policy.md:102 | 불명 |
| c -np 슬롯당 | 1024 | 토큰 | 미상 | docs/research/16gb-agents/B08-policy.md:109 | 불명 |
| 파일이 수 GB 다 | 1745 | 토큰 | 미상 | docs/research/16gb-agents/B08-policy.md:115 | 불명 |
| 저장 시 B, save | 49.865 | ms | 미상 | docs/research/16gb-agents/B08-policy.md:115 | 불명 |
| B, save ms restore | 42.937 | ms | 미상 | docs/research/16gb-agents/B08-policy.md:115 | 불명 |
| 장기 세션 슬롯 파일은 | 1 | GB | 100k 토큰 | docs/research/16gb-agents/B08-policy.md:116 | 불명 |
| 슬롯 파일은 GB 에서 | 4.4 | GB | 100k 토큰 | docs/research/16gb-agents/B08-policy.md:116 | 불명 |
| 에서 GB 까지 커진다 | 1 | GB | 100k 토큰 | docs/research/16gb-agents/B08-policy.md:116 | 불명 |
| GB (짧은 세션) | 4.4 | GB | 100k 토큰 | docs/research/16gb-agents/B08-policy.md:116 | 불명 |
| can be large from | 1 | GB | 100k 토큰 | docs/research/16gb-agents/B08-policy.md:116 | 불명 |
| for short sessions to | 4.4 | GB | 100k 토큰 | docs/research/16gb-agents/B08-policy.md:116 | 불명 |
| 고정 vs 동적 판정( | 16 | GB | 16GB, 8K 컨텍스트 | docs/research/16gb-agents/B08-policy.md:120 | 불명 |
| 슬롯 `-c -np 슬롯당 | 8192 | 토큰 | 미상 | docs/research/16gb-agents/B08-policy.md:122 | 불명 |
| Q4 모델에서 KV KiB | 1 | GiB | 미상 | docs/research/16gb-agents/B08-policy.md:122 | 불명 |
| KV KiB GiB/슬롯, 4슬롯 | 4 | GiB | 미상 | docs/research/16gb-agents/B08-policy.md:122 | 불명 |
| GiB/슬롯, 4슬롯 GiB. 가중치 | 4.7 | GiB | 미상 | docs/research/16gb-agents/B08-policy.md:122 | 불명 |
| 4슬롯 GiB. 가중치 GiB | 4 | GiB | 미상 | docs/research/16gb-agents/B08-policy.md:122 | 불명 |
| GiB. 가중치 GiB GiB | 8.7 | GiB | 미상 | docs/research/16gb-agents/B08-policy.md:122 | 불명 |
| GiB GiB GiB 로 | 16 | GB | 미상 | docs/research/16gb-agents/B08-policy.md:122 | 불명 |
| 슬롯 파일 | 4.4 | GB | S9 | docs/research/16gb-agents/B08-policy.md:124 | 불명 |
| 에이전트 6개를 모두 보존하면 | 26.4 | GB | S9 | docs/research/16gb-agents/B08-policy.md:124 | 불명 |
| 보존하면 GB 디스크가 필요하다. | 16 | GB | S9 | docs/research/16gb-agents/B08-policy.md:124 | 불명 |
| 고정 슬롯 (`-np 슬롯당 | 8192 | 토큰 | 세션 ≤ 4 | docs/research/16gb-agents/B08-policy.md:160 | 불명 |
| NVIDIA GeForce RTX Ti | 16311 | MiB | 미상 | docs/research/16gb-agents/B08-policy.md:188 | 불명 |
| GeForce RTX Ti, MiB | 1047 | MiB | 미상 | docs/research/16gb-agents/B08-policy.md:188 | 불명 |
| RTX Ti, MiB, MiB | 15004 | MiB | 미상 | docs/research/16gb-agents/B08-policy.md:188 | 불명 |
| 총 | 16311 | MiB | 미상 | docs/research/16gb-agents/B08-policy.md:191 | 계산 |
| 총 MiB, free | 15004 | MiB | 미상 | docs/research/16gb-agents/B08-policy.md:191 | 계산 |
| 이 free 값과 "가중치 | 4700 | MiB | 미상 | docs/research/16gb-agents/B08-policy.md:191 | 계산 |
| 값과 "가중치 MiB context/graph | 950 | MiB | 미상 | docs/research/16gb-agents/B08-policy.md:191 | 계산 |
| 입력: KV 총량 | 643232 | 토큰 | vLLM 기동 로그 값, S1 | docs/research/16gb-agents/B08-policy.md:197 | 실측 |
| 요청당 | 40960 | 토큰 | 미상 | docs/research/16gb-agents/B08-policy.md:198 | 불명 |
| (공식 로그의 "Maximum concurrency | 15.7 | x | 공식 로그의 "Maximum concurrency ... 15.70x" 와 일치 | docs/research/16gb-agents/B08-policy.md:200 | 실측 |
| 확인했다. `-c -np 슬롯당 | 8192 | 토큰 | 미상 | docs/research/16gb-agents/B08-policy.md:213 | 실측 |
| B Q4 적재 후 | 8192 | 토큰 | tokens/s | docs/research/16gb-agents/B08-policy.md:221 | 실측 |
| `max_num_seqs 계산에 | 4700 | MiB | MiB | docs/research/16gb-agents/B08-policy.md:222 | 실측 |
| 슬롯 파일 | 4.4 | GB | 미상 | docs/research/16gb-agents/B08-policy.md:226 | 실측 |
| U1 검증** | 8192 | 토큰 | 미상 | docs/research/16gb-agents/B08-policy.md:231 | 실측 |
| `max_num_queued_tokens 목표TTFT 프리필처리량` 의 | 3000 | 토큰 | 미상 | docs/research/16gb-agents/B08-policy.md:231 | 실측 |
| priority 요청을 req/s 로 | 60 | 초 | 미상 | docs/research/16gb-agents/B08-policy.md:232 | 실측 |
| 1건의 완료 시간을 측정한다. | 60 | 초 | 미상 | docs/research/16gb-agents/B08-policy.md:232 | 실측 |

### docs/research/16gb-agents/B09-agent-opt.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| B09. 에이전트 측 최적화 | 16 | GB | 미상 | docs/research/16gb-agents/B09-agent-opt.md:1 | 불명 |
| 작성일: 대상 | 16 | GB | 미상 | docs/research/16gb-agents/B09-agent-opt.md:3 | 불명 |
| OpenCode 기본값은 `keep.tokens=15000`, `buffer=" | 15 | % | =80% | docs/research/16gb-agents/B09-agent-opt.md:10 | 계산 |
| 128k 창이면 약 102k( | 80 | % | =80% | docs/research/16gb-agents/B09-agent-opt.md:10 | 계산 |
| 는 이 순서를 지켜 | 91.9 | % | 시스템 프롬프트 + 툴 스키마 | docs/research/16gb-agents/B09-agent-opt.md:11 | 실측 |
| 이고, 부모로 돌아온 요약은 | 420 | 토큰 | S5 | docs/research/16gb-agents/B09-agent-opt.md:12 | 인용 |
| 로 GPT-4 대비 비용 | 98.3 | % | COQA | docs/research/16gb-agents/B09-agent-opt.md:13 | 불명 |
| GPT-4 대비 비용 98.3%(HEADLINES) | 73.3 | % | COQA | docs/research/16gb-agents/B09-agent-opt.md:13 | 불명 |
| 대비 비용 98.3%(HEADLINES), 73.3%(OVERRULING) | 59.2 | % | COQA | docs/research/16gb-agents/B09-agent-opt.md:13 | 불명 |
| 품질 유지 조건에서 비용 | 2 | 배 | COQA | docs/research/16gb-agents/B09-agent-opt.md:13 | 불명 |
| 복잡 스키마 준수 평가에서 | 100 | % | S9 | docs/research/16gb-agents/B09-agent-opt.md:15 | 불명 |
| 비교 모델 `gpt-4-0613` 은 | 40 | % | S9 | docs/research/16gb-agents/B09-agent-opt.md:15 | 불명 |
| `buffer=" | 15 | % | 미상 | docs/research/16gb-agents/B09-agent-opt.md:21 | 불명 |
| 미상 | 15 | % | 미상 | docs/research/16gb-agents/B09-agent-opt.md:21 | 불명 |
| k 창에서 | 20 | % | 80% 도달 | docs/research/16gb-agents/B09-agent-opt.md:22 | 불명 |
| k 약 102k | 80 | % | 80% 도달 | docs/research/16gb-agents/B09-agent-opt.md:22 | 불명 |
| M 창에서 | 20 | % | 미상 | docs/research/16gb-agents/B09-agent-opt.md:23 | 불명 |
| 기본 | 15000 | 토큰 | 미상 | docs/research/16gb-agents/B09-agent-opt.md:25 | 불명 |
| 읽기 단가는 기본 입력의 | 10 | % | 미상 | docs/research/16gb-agents/B09-agent-opt.md:28 | 불명 |
| 읽기 단가는 기본 입력의 | 0.1 | 배 | 미상 | docs/research/16gb-agents/B09-agent-opt.md:28 | 불명 |
| 캐시 쓰기( | 5 | 분 | 5분 TTL | docs/research/16gb-agents/B09-agent-opt.md:29 | 불명 |
| 쓰기(5분 TTL)는 기본 입력의 | 1.25 | 배 | 5분 TTL | docs/research/16gb-agents/B09-agent-opt.md:29 | 불명 |
| TTL)는 기본 입력의 1.25배 | 1.25 | 배 | 5분 TTL | docs/research/16gb-agents/B09-agent-opt.md:29 | 불명 |
| 캐시 쓰기( | 1 | 시간 | 1시간 TTL | docs/research/16gb-agents/B09-agent-opt.md:30 | 불명 |
| 쓰기(1시간 TTL)는 기본 입력의 | 2 | 배 | 1시간 TTL | docs/research/16gb-agents/B09-agent-opt.md:30 | 불명 |
| TTL)는 기본 입력의 2배 | 2 | 배 | 1시간 TTL | docs/research/16gb-agents/B09-agent-opt.md:30 | 불명 |
| 코딩 에이전트 중 최고 | 91.9 | % | 2026-04 Requesty 데이터 | docs/research/16gb-agents/B09-agent-opt.md:31 | 실측 |
| highest measured hit rate | 91.9 | % | 2026-04 Requesty 데이터 | docs/research/16gb-agents/B09-agent-opt.md:31 | 실측 |
| OpenCode 실측 캐시 적중률 | 89 | % | 미상 | docs/research/16gb-agents/B09-agent-opt.md:32 | 실측 |
| OpenCode | 89 | % | 미상 | docs/research/16gb-agents/B09-agent-opt.md:32 | 실측 |
| Cline 실측 캐시 적중률(최하위권) | 61.4 | % | 최하위권 | docs/research/16gb-agents/B09-agent-opt.md:33 | 실측 |
| Cline | 61.4 | % | 최하위권 | docs/research/16gb-agents/B09-agent-opt.md:33 | 실측 |
| 15k 토큰을 넘으면 경고한다 | 15000 | 토큰 | 미상 | docs/research/16gb-agents/B09-agent-opt.md:36 | 불명 |
| 부모에서 제거된 토큰량(공식 예시) | 9890 | 토큰 | 공식 예시 | docs/research/16gb-agents/B09-agent-opt.md:37 | 인용 |
| 반환한 요약 크기(공식 예시) | 420 | 토큰 | 공식 예시 | docs/research/16gb-agents/B09-agent-opt.md:38 | 인용 |
| 미상 | 17095 | 토큰 | 공식 예시 | docs/research/16gb-agents/B09-agent-opt.md:39 | 인용 |
| FrugalGPT 비용 절감(HEADLINES) | 98.3 | % | 33.1 → 0.6 | docs/research/16gb-agents/B09-agent-opt.md:42 | 불명 |
| 미상 | 98.3 | % | 33.1 → 0.6 | docs/research/16gb-agents/B09-agent-opt.md:42 | 불명 |
| FrugalGPT 비용 절감(OVERRULING) | 73.3 | % | 9.7 → 2.6 | docs/research/16gb-agents/B09-agent-opt.md:43 | 불명 |
| 미상 | 73.3 | % | 9.7 → 2.6 | docs/research/16gb-agents/B09-agent-opt.md:43 | 불명 |
| FrugalGPT 비용 절감(COQA) | 59.2 | % | 72.5 → 29.6 | docs/research/16gb-agents/B09-agent-opt.md:44 | 불명 |
| 미상 | 59.2 | % | 72.5 → 29.6 | docs/research/16gb-agents/B09-agent-opt.md:44 | 불명 |
| 최대 | 3.66 | 배 | MT Bench | docs/research/16gb-agents/B09-agent-opt.md:46 | 실측 |
| savings of up to | 3.66 | x | MT Bench | docs/research/16gb-agents/B09-agent-opt.md:46 | 실측 |
| RouteLLM MT Bench 비용비(품질 | 95 | % | 95% GPT-4 quality | docs/research/16gb-agents/B09-agent-opt.md:47 | 실측 |
| CPT( | 50 | % | 95% GPT-4 quality | docs/research/16gb-agents/B09-agent-opt.md:47 | 실측 |
| 미상 | 95 | % | 95% GPT-4 quality | docs/research/16gb-agents/B09-agent-opt.md:47 | 실측 |
| RouteLLM MMLU 비용비(품질 | 92 | % | 92% GPT-4 quality | docs/research/16gb-agents/B09-agent-opt.md:48 | 불명 |
| CPT( | 50 | % | 92% GPT-4 quality | docs/research/16gb-agents/B09-agent-opt.md:48 | 불명 |
| 미상 | 92 | % | 92% GPT-4 quality | docs/research/16gb-agents/B09-agent-opt.md:48 | 불명 |
| RouteLLM GSM8K 비용비(품질 | 87 | % | 87% GPT-4 quality | docs/research/16gb-agents/B09-agent-opt.md:49 | 불명 |
| CPT( | 50 | % | 87% GPT-4 quality | docs/research/16gb-agents/B09-agent-opt.md:49 | 불명 |
| 미상 | 87 | % | 87% GPT-4 quality | docs/research/16gb-agents/B09-agent-opt.md:49 | 불명 |
| 강제 시 스키마 준수율 | 100 | % | `gpt-4o-2024-08-06` | docs/research/16gb-agents/B09-agent-opt.md:53 | 불명 |
| "scores a perfect | 100 | % | `gpt-4o-2024-08-06` | docs/research/16gb-agents/B09-agent-opt.md:53 | 불명 |
| 미강제 시 스키마 준수율 | 40 | % | `gpt-4-0613` | docs/research/16gb-agents/B09-agent-opt.md:54 | 불명 |
| "`gpt-4-0613` scores less than | 40 | % | `gpt-4-0613` | docs/research/16gb-agents/B09-agent-opt.md:54 | 불명 |
| 통상 | 10 | 초 | 미상 | docs/research/16gb-agents/B09-agent-opt.md:55 | 불명 |
| 미만, 복잡 스키마 최대 | 1 | 분 | 미상 | docs/research/16gb-agents/B09-agent-opt.md:55 | 불명 |
| 히트 지연(1,000 질의 실험) | 0.2 | 초 | 1,000 질의 실험 | docs/research/16gb-agents/B09-agent-opt.md:60 | 불명 |
| Hit Miss Hit Latency | 0.2 | s | 1,000 질의 실험 | docs/research/16gb-agents/B09-agent-opt.md:60 | 불명 |
| 약 | 50 | % | 570/1,160 | docs/research/16gb-agents/B09-agent-opt.md:61 | 불명 |
| hit ratio was about | 50 | % | 570/1,160 | docs/research/16gb-agents/B09-agent-opt.md:61 | 불명 |
| 최고 적중률 | 90 | % | 미상 | docs/research/16gb-agents/B09-agent-opt.md:62 | 불명 |
| rates do not exceed | 90 | % | 미상 | docs/research/16gb-agents/B09-agent-opt.md:62 | 불명 |
| SISO | 17 | ms | 추론 회피 | docs/research/16gb-agents/B09-agent-opt.md:63 | 불명 |
| SISO 17ms GPTCache | 27 | ms | 추론 회피 | docs/research/16gb-agents/B09-agent-opt.md:63 | 불명 |
| 27ms vs 미스 약 | 12 | 초 | 추론 회피 | docs/research/16gb-agents/B09-agent-opt.md:63 | 불명 |
| very short response times | 17 | ms | 추론 회피 | docs/research/16gb-agents/B09-agent-opt.md:63 | 불명 |
| response times, 17ms and | 27 | ms | 추론 회피 | docs/research/16gb-agents/B09-agent-opt.md:63 | 불명 |
| 적중률 | 63 | % | 미상 | docs/research/16gb-agents/B09-agent-opt.md:64 | 불명 |
| 적중률 토큰 절감 | 77 | % | 미상 | docs/research/16gb-agents/B09-agent-opt.md:64 | 불명 |
| "a relative increase of | 63 | % | 미상 | docs/research/16gb-agents/B09-agent-opt.md:64 | 불명 |
| a relative improvement of | 77 | % | 미상 | docs/research/16gb-agents/B09-agent-opt.md:64 | 불명 |
| ContextCache 정밀도·재현율 개선 | 10.9 | % | GPTCache 대비 | docs/research/16gb-agents/B09-agent-opt.md:65 | 불명 |
| 미상 | 14.8 | % | GPTCache 대비 | docs/research/16gb-agents/B09-agent-opt.md:65 | 불명 |
| "achieves | 10.9 | % | GPTCache 대비 | docs/research/16gb-agents/B09-agent-opt.md:65 | 불명 |
| "achieves higher precision and | 14.8 | % | GPTCache 대비 | docs/research/16gb-agents/B09-agent-opt.md:65 | 불명 |
| OpenCode: `compaction.buffer` 기본 | 15 | % | 최소 16k | docs/research/16gb-agents/B09-agent-opt.md:99 | 불명 |
| "창의 몇 %를 비워둘지"이므로 | 20 | % | 최소 16k | docs/research/16gb-agents/B09-agent-opt.md:99 | 불명 |
| 몇 %를 비워둘지"이므로 `"20%"`는 | 80 | % | 최소 16k | docs/research/16gb-agents/B09-agent-opt.md:99 | 불명 |
| 교체한다. 공식 예시 세션은 | 17095 | 토큰 | 23.08% 감소 | docs/research/16gb-agents/B09-agent-opt.md:101 | 인용 |
| 공식 예시 세션은 토큰( | 23.08 | % | 23.08% 감소 | docs/research/16gb-agents/B09-agent-opt.md:101 | 인용 |
| keep=("messages", 기본형. `trim_tokens_to_summarize` 기본 | 4000 | 토큰 | "messages", 20 | docs/research/16gb-agents/B09-agent-opt.md:102 | 불명 |
| 미상 | 16 | GB | S1 | docs/research/16gb-agents/B09-agent-opt.md:105 | 인용 |
| 줘야 한다. 32k 창에 | 15 | % | S1 | docs/research/16gb-agents/B09-agent-opt.md:105 | 인용 |
| 부모에 들어오는 것은 요약 | 420 | 토큰 | S5 | docs/research/16gb-agents/B09-agent-opt.md:111 | 인용 |
| 것은 요약 토큰 호출 | 80 | 토큰 | S5 | docs/research/16gb-agents/B09-agent-opt.md:111 | 인용 |
| 요약 토큰 호출 토큰 | 500 | 토큰 | S5 | docs/research/16gb-agents/B09-agent-opt.md:111 | 인용 |
| -c "d=2400+1100+1800+1600; s=420+80; print(round((d-s)/d*100,2))"` | 92.75 | % | 6,900 - 500 | docs/research/16gb-agents/B09-agent-opt.md:113 | 계산 |
| 수집 시간이 든다"고 적는다.[S4] | 16 | GB | latency | docs/research/16gb-agents/B09-agent-opt.md:117 | 인용 |
| 캐시 읽기 기본 입력의 | 0.1 | 배 | 1시간 | docs/research/16gb-agents/B09-agent-opt.md:121 | 인용 |
| 입력의 0.1배, 캐시 쓰기( | 5 | 분 | 1시간 | docs/research/16gb-agents/B09-agent-opt.md:121 | 인용 |
| 입력의 0.1배, 캐시 쓰기(5분) | 1.25 | 배 | 1시간 | docs/research/16gb-agents/B09-agent-opt.md:121 | 인용 |
| 쓰기(5분) 1.25배, 캐시 쓰기( | 1 | 시간 | 1시간 | docs/research/16gb-agents/B09-agent-opt.md:121 | 인용 |
| 쓰기(5분) 1.25배, 캐시 쓰기(1시간) | 2 | 배 | 1시간 | docs/research/16gb-agents/B09-agent-opt.md:121 | 인용 |
| 입력 토큰): Claude Code | 91.9 | % | 캐시 토큰 ÷ 입력 토큰 | docs/research/16gb-agents/B09-agent-opt.md:129 | 실측 |
| 토큰): Claude Code OpenCode | 89 | % | 캐시 토큰 ÷ 입력 토큰 | docs/research/16gb-agents/B09-agent-opt.md:129 | 실측 |
| Claude Code OpenCode Aider | 84 | % | 캐시 토큰 ÷ 입력 토큰 | docs/research/16gb-agents/B09-agent-opt.md:129 | 실측 |
| Code OpenCode Aider Zed | 80.1 | % | 캐시 토큰 ÷ 입력 토큰 | docs/research/16gb-agents/B09-agent-opt.md:129 | 실측 |
| Aider Zed Roo Code | 73.6 | % | 캐시 토큰 ÷ 입력 토큰 | docs/research/16gb-agents/B09-agent-opt.md:129 | 실측 |
| Zed Roo Code Forge | 63.9 | % | 캐시 토큰 ÷ 입력 토큰 | docs/research/16gb-agents/B09-agent-opt.md:129 | 실측 |
| Roo Code Forge Cline | 61.4 | % | 캐시 토큰 ÷ 입력 토큰 | docs/research/16gb-agents/B09-agent-opt.md:129 | 실측 |
| Forge Cline Kilo Code | 45.5 | % | 캐시 토큰 ÷ 입력 토큰 | docs/research/16gb-agents/B09-agent-opt.md:129 | 실측 |
| 경고: "서브에이전트 설명문 합계가 | 15000 | 토큰 | S4 | docs/research/16gb-agents/B09-agent-opt.md:139 | 불명 |
| 예시).** 서브에이전트가 자기 창에서 | 9890 | 토큰 | 압축 전 | docs/research/16gb-agents/B09-agent-opt.md:142 | 실측 |
| 동안 부모로 돌아온 것은 | 420 | 토큰 | 압축 전 | docs/research/16gb-agents/B09-agent-opt.md:142 | 실측 |
| 부모 세션은 같은 조사에도 | 22225 | 토큰 | 압축 전 | docs/research/16gb-agents/B09-agent-opt.md:142 | 실측 |
| 미상 | 98.3 | % | 미상 | docs/research/16gb-agents/B09-agent-opt.md:161 | 불명 |
| 미상 | 73.3 | % | 미상 | docs/research/16gb-agents/B09-agent-opt.md:162 | 불명 |
| 미상 | 59.2 | % | 미상 | docs/research/16gb-agents/B09-agent-opt.md:163 | 불명 |
| 절감 배수 MT Bench | 3.66 | 배 | 87% | docs/research/16gb-agents/B09-agent-opt.md:167 | 실측 |
| 배수 MT Bench 3.66배(품질 | 95 | % | 87% | docs/research/16gb-agents/B09-agent-opt.md:167 | 실측 |
| MT Bench 3.66배(품질 MMLU | 1.41 | 배 | 87% | docs/research/16gb-agents/B09-agent-opt.md:167 | 실측 |
| Bench 3.66배(품질 MMLU 1.41배( | 92 | % | 87% | docs/research/16gb-agents/B09-agent-opt.md:167 | 실측 |
| 3.66배(품질 MMLU 1.41배(92%), GSM8K | 1.49 | 배 | 87% | docs/research/16gb-agents/B09-agent-opt.md:167 | 실측 |
| MMLU 1.41배(92%), GSM8K 1.49배( | 87 | % | 87% | docs/research/16gb-agents/B09-agent-opt.md:167 | 실측 |
| CPT( | 50 | % | 80% | docs/research/16gb-agents/B09-agent-opt.md:169 | 불명 |
| CPT( | 80 | % | 80% | docs/research/16gb-agents/B09-agent-opt.md:169 | 불명 |
| GPT-4의 | 95 | % | 미상 | docs/research/16gb-agents/B09-agent-opt.md:171 | 실측 |
| GPT-4의 | 92 | % | 미상 | docs/research/16gb-agents/B09-agent-opt.md:172 | 불명 |
| GPT-4의 | 87 | % | 미상 | docs/research/16gb-agents/B09-agent-opt.md:173 | 불명 |
| 미상 | 16 | GB | 4B | docs/research/16gb-agents/B09-agent-opt.md:175 | 인용 |
| 한 모델만 올려도 되므로 | 16 | GB | 4B | docs/research/16gb-agents/B09-agent-opt.md:175 | 인용 |
| 히트 미스 히트 지연 | 0.2 | 초 | 570/1,160 | docs/research/16gb-agents/B09-agent-opt.md:181 | 불명 |
| 히트 지연 0.20초. 이후 | 50 | % | 570/1,160 | docs/research/16gb-agents/B09-agent-opt.md:181 | 불명 |
| 지연 0.20초. 이후 양성· | 50 | % | 570/1,160 | docs/research/16gb-agents/B09-agent-opt.md:181 | 불명 |
| 혼합 질의에서는 히트 약 | 50 | % | 570/1,160 | docs/research/16gb-agents/B09-agent-opt.md:181 | 불명 |
| 히트 약 히트 지연 | 0.17 | 초 | 570/1,160 | docs/research/16gb-agents/B09-agent-opt.md:181 | 불명 |
| 모델로는 최고 캐시 적중률이 | 90 | % | S17 | docs/research/16gb-agents/B09-agent-opt.md:182 | 불명 |
| 캐시 적중을 줄이지 않고는 | 99 | % | S17 | docs/research/16gb-agents/B09-agent-opt.md:182 | 불명 |
| 시 LLM 추론 약 | 12 | 초 | GPTCache | docs/research/16gb-agents/B09-agent-opt.md:183 | 불명 |
| 추론 약 12초를 건너뛰고 | 17 | ms | GPTCache | docs/research/16gb-agents/B09-agent-opt.md:183 | 불명 |
| 약 12초를 건너뛰고 17ms(SISO) | 27 | ms | GPTCache | docs/research/16gb-agents/B09-agent-opt.md:183 | 불명 |
| 대비 캐시 적중률 상대 | 63 | % | S19 | docs/research/16gb-agents/B09-agent-opt.md:184 | 불명 |
| 증가, 토큰 절감 상대 | 77 | % | S19 | docs/research/16gb-agents/B09-agent-opt.md:184 | 불명 |
| 멀티턴에서 GPTCache 대비 정밀도 | 10.9 | % | S20 | docs/research/16gb-agents/B09-agent-opt.md:185 | 불명 |
| GPTCache 대비 정밀도 재현율 | 14.8 | % | S20 | docs/research/16gb-agents/B09-agent-opt.md:185 | 불명 |
| LLM 호출 대비 약 | 10 | 배 | S20 | docs/research/16gb-agents/B09-agent-opt.md:185 | 불명 |
| 미상 | 16 | GB | 응답 캐시 | docs/research/16gb-agents/B09-agent-opt.md:187 | 불명 |
| 시간**으로 나타난다. 히트 1건이 | 12 | 초 | 응답 캐시 | docs/research/16gb-agents/B09-agent-opt.md:187 | 불명 |
| 히트 1건이 12초 추론을 | 17 | ms | 응답 캐시 | docs/research/16gb-agents/B09-agent-opt.md:187 | 불명 |
| 17ms로 바꾼다는 것은 곧 | 12 | 초 | 응답 캐시 | docs/research/16gb-agents/B09-agent-opt.md:187 | 불명 |
| 재시도 1회는 토큰 | 2 | 배 | 미상 | docs/research/16gb-agents/B09-agent-opt.md:212 | 불명 |
| 2배다. 스키마 강제는 이 | 2 | 배 | 미상 | docs/research/16gb-agents/B09-agent-opt.md:212 | 불명 |
| 평가에서 `gpt-4o-2024-08-06` Structured Outputs | 100 | % | S9 | docs/research/16gb-agents/B09-agent-opt.md:214 | 실측 |
| `gpt-4o-2024-08-06` Structured Outputs `gpt-4-0613` | 40 | % | S9 | docs/research/16gb-agents/B09-agent-opt.md:214 | 실측 |
| 스키마 학습만으로 쓴 경우 | 93 | % | S9 | docs/research/16gb-agents/B09-agent-opt.md:214 | 실측 |
| 결정론적 제약 디코딩을 더해 | 100 | % | S9 | docs/research/16gb-agents/B09-agent-opt.md:214 | 실측 |
| 100%가 됐다.[S9] 즉 "학습만"으로는 | 7 | % | S9 | docs/research/16gb-agents/B09-agent-opt.md:214 | 실측 |
| "학습만"으로는 7%가 남고, 그 | 7 | % | S9 | docs/research/16gb-agents/B09-agent-opt.md:214 | 실측 |
| 컴파일하므로 지연이 붙는다 통상 | 10 | 초 | S9 | docs/research/16gb-agents/B09-agent-opt.md:216 | 불명 |
| 미만, 복잡 스키마는 최대 | 1 | 분 | S9 | docs/research/16gb-agents/B09-agent-opt.md:216 | 불명 |
| 미상 | 16 | GB | GBNF | docs/research/16gb-agents/B09-agent-opt.md:227 | 계산 |
| 표 레버별 우선순위 | 16 | GB | 16GB 단일 GPU 기준 | docs/research/16gb-agents/B09-agent-opt.md:231 | 불명 |
| 절감 상 (토큰 단가 | 0.1 | 배 | 프롬프트 순서만 고정 | docs/research/16gb-agents/B09-agent-opt.md:235 | 실측 |
| (재시도 제거), 근거 높음 | 100 | % | 스키마 작성 | docs/research/16gb-agents/B09-agent-opt.md:239 | 불명 |
| 제거), 근거 높음 vs | 40 | % | 스키마 작성 | docs/research/16gb-agents/B09-agent-opt.md:239 | 불명 |
| VRAM/시간 절감 중 | 92.75 | % | 검색 계층 필요 | docs/research/16gb-agents/B09-agent-opt.md:241 | 불명 |
| 창 대비 `buffer` 비율(기본 | 15 | % | `vs_plan`/`vs_start` | docs/research/16gb-agents/B09-agent-opt.md:248 | 불명 |
| 선택.** | 16 | GB | 미상 | docs/research/16gb-agents/B09-agent-opt.md:255 | 불명 |
| 압축이 공간을 만들지 못한다. | 16 | GB | 8k~32k 창 | docs/research/16gb-agents/B09-agent-opt.md:261 | 인용 |
| GPTCache 저자는 "최고 적중률이 | 90 | % | S17 | docs/research/16gb-agents/B09-agent-opt.md:263 | 실측 |
| 밝힌다. Claude Code 지출의 | 99.5 | % | S3 | docs/research/16gb-agents/B09-agent-opt.md:265 | 불명 |
| 99.5%가 Claude 모델이었고 Zed는 | 59 | % | S3 | docs/research/16gb-agents/B09-agent-opt.md:265 | 불명 |
| 가정에 의존한다.** RouteLLM 의 | 3.66 | 배 | S6 | docs/research/16gb-agents/B09-agent-opt.md:267 | 계산 |
| "GPT-4 100만 토큰당 Mixtral | 8 | x | S6 | docs/research/16gb-agents/B09-agent-opt.md:267 | 계산 |
| 가정에서 계산된 비율이다.[S7] 로컬 | 16 | GB | S6 | docs/research/16gb-agents/B09-agent-opt.md:267 | 계산 |
| 서브에이전트 반환 출력: 직접 | 6900 | 토큰 | S5 공식 타임라인 | docs/research/16gb-agents/B09-agent-opt.md:280 | 인용 |
| 출력: 직접 토큰 위임 | 500 | 토큰 | S5 공식 타임라인 | docs/research/16gb-agents/B09-agent-opt.md:280 | 인용 |
| 토큰 위임 토큰, 감소 | 92.75 | % | S5 공식 타임라인 | docs/research/16gb-agents/B09-agent-opt.md:280 | 인용 |
| 입력: 압축 전 | 22225 | 토큰 | S5 | docs/research/16gb-agents/B09-agent-opt.md:289 | 불명 |
| 압축 전 토큰, 후 | 17095 | 토큰 | S5 | docs/research/16gb-agents/B09-agent-opt.md:289 | 불명 |
| 토큰, 후 토큰(S5). 출력 | 23.08 | % | S5 | docs/research/16gb-agents/B09-agent-opt.md:289 | 불명 |
| 압축 1회는 대화의 약 | 4 | 분 | S5 | docs/research/16gb-agents/B09-agent-opt.md:289 | 불명 |
| 보존, 501자는 200자로 줄어 | 60.08 | % | 미상 | docs/research/16gb-agents/B09-agent-opt.md:302 | 불명 |
| 줄어 감소. 20,000자 출력이면 | 99 | % | 미상 | docs/research/16gb-agents/B09-agent-opt.md:302 | 불명 |
| A3 prefix 캐시 손익분기 | 10000 | 토큰 | 10,000 토큰 prefix, 20턴, 읽기 0.1배/쓰기 1.25배 | docs/research/16gb-agents/B09-agent-opt.md:304 | 불명 |
| 토큰 prefix, 20턴, 읽기 | 0.1 | 배 | 10,000 토큰 prefix, 20턴, 읽기 0.1배/쓰기 1.25배 | docs/research/16gb-agents/B09-agent-opt.md:304 | 불명 |
| prefix, 20턴, 읽기 0.1배/쓰기 | 1.25 | 배 | 10,000 토큰 prefix, 20턴, 읽기 0.1배/쓰기 1.25배 | docs/research/16gb-agents/B09-agent-opt.md:304 | 불명 |
| 입력: prefix | 10000 | 토큰 | n-1 | docs/research/16gb-agents/B09-agent-opt.md:311 | 불명 |
| 이후 19회 읽기 출력 | 84.25 | % | n-1 | docs/research/16gb-agents/B09-agent-opt.md:311 | 불명 |
| 호출 수 (1단계 해결률 | 70 | % | 1단계 해결률 70% 가정 | docs/research/16gb-agents/B09-agent-opt.md:313 | 불명 |
| 의 prefix caching 이 | 16 | GB | 미상 | docs/research/16gb-agents/B09-agent-opt.md:326 | 인용 |
| 차단요인 | 16 | GB | 89~91.9% | docs/research/16gb-agents/B09-agent-opt.md:327 | 불명 |
| 스케줄링이 달라 클라우드 적중률(89 | 91.9 | % | 89~91.9% | docs/research/16gb-agents/B09-agent-opt.md:327 | 불명 |
| 을 계산한다. M4 의 | 84.25 | % | 미상 | docs/research/16gb-agents/B09-agent-opt.md:328 | 실측 |
| 차단요인: 대상 | 16 | GB | 9부 이전 장에서 정해지는 값 | docs/research/16gb-agents/B09-agent-opt.md:333 | 인용 |
| seq_len bytes_per_element` 로 모델별 | 1 | 토큰 | 미상 | docs/research/16gb-agents/B09-agent-opt.md:334 | 불명 |
| 8k 토큰일 때의 합을 | 16 | GB | 미상 | docs/research/16gb-agents/B09-agent-opt.md:334 | 불명 |
| A5 의 1단계 해결률 | 70 | % | 미상 | docs/research/16gb-agents/B09-agent-opt.md:336 | 불명 |
| 적중률 | 60 | % | 미상 | docs/research/16gb-agents/B09-agent-opt.md:348 | 불명 |
| 세션 토큰 절단 전의 | 50 | % | 미상 | docs/research/16gb-agents/B09-agent-opt.md:349 | 실측 |
| 요약 후 성공률 저하 | 10 | % | 미상 | docs/research/16gb-agents/B09-agent-opt.md:350 | 실측 |
| 해결률 | 70 | % | 미상 | docs/research/16gb-agents/B09-agent-opt.md:351 | 불명 |
| 합계 | 16 | GB | 미상 | docs/research/16gb-agents/B09-agent-opt.md:352 | 계산 |
| 합계 16GB의 | 80 | % | 미상 | docs/research/16gb-agents/B09-agent-opt.md:352 | 계산 |

### docs/research/16gb-agents/B10-eval.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| B10 관측 평가 SLA | 16 | GB | 16GB 단일 소비자 GPU · Windows | docs/research/16gb-agents/B10-eval.md:1 | 실측 |
| 작성일 조사 범위 | 16 | GB | V6 | docs/research/16gb-agents/B10-eval.md:3 | 불명 |
| 으로 판정한다.** 평균 성공률 | 60 | % | B10-S6 | docs/research/16gb-agents/B10-eval.md:11 | 불명 |
| 60%대 모델이 8회 반복에서는 | 25 | % | B10-S6 | docs/research/16gb-agents/B10-eval.md:11 | 불명 |
| `vllm:kv_cache_usage_perc` | 100 | % | 1 = 100% | docs/research/16gb-agents/B10-eval.md:25 | 불명 |
| 실행 중이던 시간 비율"이다 | 1 | 초 | 미상 | docs/research/16gb-agents/B10-eval.md:28 | 불명 |
| `power.draw`는 | 1 | 초 | Ampere 이후 | docs/research/16gb-agents/B10-eval.md:29 | 불명 |
| W | 1 | 초 | Ampere 이후 | docs/research/16gb-agents/B10-eval.md:29 | 불명 |
| 벤치 예시 출력(TTFT 평균/P99) | 71.54 | ms | ms | docs/research/16gb-agents/B10-eval.md:40 | 불명 |
| ms | 79.49 | ms | ms | docs/research/16gb-agents/B10-eval.md:40 | 불명 |
| 같은 예시의 출력 처리량 | 382.89 | tok/s | tok/s | docs/research/16gb-agents/B10-eval.md:41 | 불명 |
| tok/s 프롬프트· | 5.78 | s | tok/s | docs/research/16gb-agents/B10-eval.md:41 | 불명 |
| GenAI-Perf 예시(TTFT 평균/ITL 평균) | 11.7 | ms | ms | docs/research/16gb-agents/B10-eval.md:42 | 불명 |
| ms | 1.46 | ms | ms | docs/research/16gb-agents/B10-eval.md:42 | 불명 |
| 같은 예시의 출력 처리량 | 635.61 | tok/s | per sec | docs/research/16gb-agents/B10-eval.md:43 | 불명 |
| 함수호출 성공률(도메인 가중 평균) | 48.2 | % | retail 61.2%, airline 35.2% | docs/research/16gb-agents/B10-eval.md:57 | 불명 |
| (retail | 61.2 | % | retail 61.2%, airline 35.2% | docs/research/16gb-agents/B10-eval.md:57 | 불명 |
| (retail airline | 35.2 | % | retail 61.2%, airline 35.2% | docs/research/16gb-agents/B10-eval.md:57 | 불명 |
| pass^8 | 25 | % | retail | docs/research/16gb-agents/B10-eval.md:58 | 불명 |
| "pass^8 | 25 | % | retail | docs/research/16gb-agents/B10-eval.md:58 | 불명 |
| 리더보드 최상위 정확도 | 81.8 | % | Claude Opus 4.6, ForgeCode | docs/research/16gb-agents/B10-eval.md:61 | 불명 |
| 미상 | 81.8 | % | Claude Opus 4.6, ForgeCode | docs/research/16gb-agents/B10-eval.md:61 | 불명 |
| 약 | 30 | 분 | 16코어·max_workers=12, cache=env | docs/research/16gb-agents/B10-eval.md:63 | 실측 |
| 저장소 | 120 | GB | 미상 | docs/research/16gb-agents/B10-eval.md:64 | 실측 |
| 저장소 GB, RAM | 16 | GB | 미상 | docs/research/16gb-agents/B10-eval.md:64 | 실측 |
| "Storage: At least | 120 | GB | 미상 | docs/research/16gb-agents/B10-eval.md:64 | 실측 |
| Agentic | 40 | % | Multi-Turn × 30% | docs/research/16gb-agents/B10-eval.md:65 | 불명 |
| Agentic Multi-Turn | 30 | % | Multi-Turn × 30% | docs/research/16gb-agents/B10-eval.md:65 | 불명 |
| Agentic Multi-Turn Live | 10 | % | Multi-Turn × 30% | docs/research/16gb-agents/B10-eval.md:65 | 불명 |
| Agentic Multi-Turn Live Non-Live | 10 | % | Multi-Turn × 30% | docs/research/16gb-agents/B10-eval.md:65 | 불명 |
| Multi-Turn Live Non-Live Hallucination | 10 | % | Multi-Turn × 30% | docs/research/16gb-agents/B10-eval.md:65 | 불명 |
| "Overall Score (Agentic | 40 | % | Multi-Turn × 30% | docs/research/16gb-agents/B10-eval.md:65 | 불명 |
| "Overall Score (Agentic (Multi-Turn | 30 | % | Multi-Turn × 30% | docs/research/16gb-agents/B10-eval.md:65 | 불명 |
| 미상 | 16 | GB | B10-S6 | docs/research/16gb-agents/B10-eval.md:67 | 실측 |
| 이미지 계층 캐시에 최대 | 2000 | GB | B10-S6 | docs/research/16gb-agents/B10-eval.md:67 | 실측 |
| 최대 GB(`cache_level=instance`)를 쓰고 기본값에서도 | 120 | GB | B10-S6 | docs/research/16gb-agents/B10-eval.md:67 | 실측 |
| 각 단계 고정 시간(예 | 60 | s | B10-S5 | docs/research/16gb-agents/B10-eval.md:89 | 불명 |
| TTFT P95 | 800 | ms | B10-S11 | docs/research/16gb-agents/B10-eval.md:98 | 불명 |
| 프롬프트 | 512 | 토큰 | B10-S11 | docs/research/16gb-agents/B10-eval.md:98 | 불명 |
| 프롬프트 토큰, 출력 | 256 | 토큰 | B10-S11 | docs/research/16gb-agents/B10-eval.md:98 | 불명 |
| 큐 대기·prefill 이 포함되므로(B10-S3) | 1 | 초 | B10-S11 | docs/research/16gb-agents/B10-eval.md:98 | 불명 |
| ITL P95 | 60 | ms | B10-S3 | docs/research/16gb-agents/B10-eval.md:99 | 계산 |
| ms | 16.7 | tok/s | B10-S3 | docs/research/16gb-agents/B10-eval.md:99 | 계산 |
| `(e2e−TTFT)/(N−1)` 정의(B10-S3)로 계산할 때 | 60 | ms | B10-S3 | docs/research/16gb-agents/B10-eval.md:99 | 계산 |
| 출력 tok/s | 100 | tok/s | B10-S4 | docs/research/16gb-agents/B10-eval.md:100 | 불명 |
| 동시성 프롬프트 출력 | 60 | s | B10-S4 | docs/research/16gb-agents/B10-eval.md:100 | 불명 |
| 참고 예시가 | 382.89 | tok/s | B10-S4 | docs/research/16gb-agents/B10-eval.md:100 | 불명 |
| 참고 예시가 tok/s(B10-S1)· | 635.61 | tok/s | B10-S4 | docs/research/16gb-agents/B10-eval.md:100 | 불명 |
| tok/s(B10-S1)·635.61 tok/s(B10-S4)이므로 그 수준을 | 16 | GB | B10-S4 | docs/research/16gb-agents/B10-eval.md:100 | 불명 |
| goodput | 95 | % | B10-S1, B10-S5 | docs/research/16gb-agents/B10-eval.md:101 | 불명 |
| SLO 로 넣고 실패 | 5 | % | B10-S1, B10-S5 | docs/research/16gb-agents/B10-eval.md:101 | 불명 |
| 처리량 증가율 | 5 | % | B10-S5 | docs/research/16gb-agents/B10-eval.md:102 | 불명 |
| 무릎을 찾는 도구이므로(B10-S5) 증가율 | 5 | % | B10-S5 | docs/research/16gb-agents/B10-eval.md:102 | 불명 |
| VRAM headroom | 1024 | MiB | 실측 M1 | docs/research/16gb-agents/B10-eval.md:103 | 실측 |
| `memory.free`, 부하 종료 | 10 | s | 실측 M1 | docs/research/16gb-agents/B10-eval.md:103 | 실측 |
| PC 유휴 headroom 이 | 15004 | MiB | 실측 M1 | docs/research/16gb-agents/B10-eval.md:103 | 실측 |
| headroom 이 MiB(실측 M1)이므로 | 1 | GiB | 실측 M1 | docs/research/16gb-agents/B10-eval.md:103 | 실측 |
| 이 게이지는 | 100 | % | B10-S2 | docs/research/16gb-agents/B10-eval.md:104 | 불명 |
| 예약 KV 풀 충만도이므로(B10-S2) | 0.85 | 초 | B10-S2 | docs/research/16gb-agents/B10-eval.md:104 | 불명 |
| 큐 대기 P95 | 200 | ms | B10-S2 | docs/research/16gb-agents/B10-eval.md:105 | 불명 |
| 동시성 | 60 | s | B10-S2 | docs/research/16gb-agents/B10-eval.md:105 | 불명 |
| 노출되므로(B10-S2) C1 TTFT 예산 | 800 | ms | B10-S2 | docs/research/16gb-agents/B10-eval.md:105 | 불명 |
| 오류율 | 1 | % | B10-S1, B10-S5 | docs/research/16gb-agents/B10-eval.md:106 | 불명 |
| util 평균 | 70 | % | B10-S10 | docs/research/16gb-agents/B10-eval.md:107 | 불명 |
| `utilization.gpu` | 1 | s | B10-S10 | docs/research/16gb-agents/B10-eval.md:107 | 불명 |
| "커널 실행 시간 비율"이므로(B10-S10) | 70 | % | B10-S10 | docs/research/16gb-agents/B10-eval.md:107 | 불명 |
| MMLU 변화 | 2 | % | 미상 | docs/research/16gb-agents/B10-eval.md:116 | 불명 |
| MMLU 변화 flips 최대 | 13.62 | % | 미상 | docs/research/16gb-agents/B10-eval.md:116 | 불명 |
| "Accuracy is preserved within | 1 | % | 미상 | docs/research/16gb-agents/B10-eval.md:116 | 불명 |
| Llama-3.1-8B MATH | 11.44 | % | −5.4, −11.44% | docs/research/16gb-agents/B10-eval.md:117 | 불명 |
| 소형 모델은 하락폭이 | 30 | % | 미상 | docs/research/16gb-agents/B10-eval.md:118 | 불명 |
| Llama-3.2-1B GPTQ | 32.39 | % | 미상 | docs/research/16gb-agents/B10-eval.md:118 | 불명 |
| a performance drop exceeding | 30 | % | 미상 | docs/research/16gb-agents/B10-eval.md:118 | 불명 |
| 판정식**: `ΔTTFT_P95 | 15 | % | B10-S1, B10-S5 | docs/research/16gb-agents/B10-eval.md:125 | 불명 |
| 판정식**: `ΔTTFT_P95 또는 `Δpass^3 | 5 | % | B10-S1, B10-S5 | docs/research/16gb-agents/B10-eval.md:125 | 불명 |
| 양자화 교체는 평균 정확도를 | 1 | % | B10-S18 | docs/research/16gb-agents/B10-eval.md:126 | 불명 |
| 이내로 유지하면서도 토큰 선택을 | 14 | % | B10-S18 | docs/research/16gb-agents/B10-eval.md:126 | 불명 |
| 설치 vLLM 설치에 포함 | 16 | GB | B10-S1 | docs/research/16gb-agents/B10-eval.md:159 | 실측 |
| 설치에 Triton/NIM 스택 필요 | 16 | GB | 스택 무거움 | docs/research/16gb-agents/B10-eval.md:160 | 계산 |
| 오염 방지에 재시작 필요 | 16 | GB | 토큰 지표 없음 | docs/research/16gb-agents/B10-eval.md:161 | 실측 |
| 시드·캐시 리셋을 직접 구현 | 16 | GB | 유지비용 | docs/research/16gb-agents/B10-eval.md:162 | 불명 |
| 규모 | 16 | GB | 미상 | docs/research/16gb-agents/B10-eval.md:166 | 실측 |
| 디스크 | 120 | GB | B10-S9 | docs/research/16gb-agents/B10-eval.md:170 | 실측 |
| 함수호출의 도메인 가중 평균이 | 48.2 | % | B10-S6 | docs/research/16gb-agents/B10-eval.md:179 | 실측 |
| retail 에서 pass^8 이 | 25 | % | B10-S6 | docs/research/16gb-agents/B10-eval.md:179 | 실측 |
| 미만으로 떨어진다고 보고한다(B10-S6). 평균 | 60 | % | B10-S6 | docs/research/16gb-agents/B10-eval.md:179 | 실측 |
| 평균 60%대에서 8회 일관성이 | 25 | % | B10-S6 | docs/research/16gb-agents/B10-eval.md:179 | 실측 |
| MMLU 정확도 변화는 대부분 | 2 | % | B10-S19 | docs/research/16gb-agents/B10-eval.md:182 | 불명 |
| 뒤집히는 비율(flips)은 기법에 따라 | 13.62 | % | B10-S19 | docs/research/16gb-agents/B10-eval.md:182 | 불명 |
| Llama-3.1-8B 가 MATH 로 | 11.44 | % | B10-S19 | docs/research/16gb-agents/B10-eval.md:182 | 불명 |
| VRAM 총량 | 16311 | MiB | 측정 조건: 유휴, 부하 없음 | docs/research/16gb-agents/B10-eval.md:200 | 실측 |
| VRAM 총량 MiB, 사용 | 1047 | MiB | 측정 조건: 유휴, 부하 없음 | docs/research/16gb-agents/B10-eval.md:200 | 실측 |
| MiB, 사용 MiB, 여유 | 15004 | MiB | 측정 조건: 유휴, 부하 없음 | docs/research/16gb-agents/B10-eval.md:200 | 실측 |
| MiB, 여유 MiB **headroom | 91.99 | % | 측정 조건: 유휴, 부하 없음 | docs/research/16gb-agents/B10-eval.md:200 | 실측 |
| 여유 MiB **headroom 사용률 | 6.42 | % | 측정 조건: 유휴, 부하 없음 | docs/research/16gb-agents/B10-eval.md:200 | 실측 |
| 가능 폭 W 최대값의 | 16.7 | % | 미상 | docs/research/16gb-agents/B10-eval.md:201 | 불명 |
| 유휴 전력 W 상한의 | 9.54 | % | 미상 | docs/research/16gb-agents/B10-eval.md:202 | 불명 |
| 클럭 MHz 최대 MHz | 17.96 | % | P8 상태 | docs/research/16gb-agents/B10-eval.md:203 | 실측 |
| M2. | 1 | 초 | 유휴 | docs/research/16gb-agents/B10-eval.md:205 | 불명 |
| 범위 W(측정 조건: 유휴 | 1 | s | 측정 조건: 유휴, 1 s 간격, 6초 구간 | docs/research/16gb-agents/B10-eval.md:222 | 실측 |
| 조건: 유휴, s 간격 | 6 | 초 | 측정 조건: 유휴, 1 s 간격, 6초 구간 | docs/research/16gb-agents/B10-eval.md:222 | 실측 |
| SM 활용 6샘플 | 6 | % | 미상 | docs/research/16gb-agents/B10-eval.md:223 | 불명 |
| SM 활용 6샘플: 평균 | 6.83 | % | 미상 | docs/research/16gb-agents/B10-eval.md:223 | 불명 |
| 고정 M1 의 `memory.used` | 1047 | MiB | 단위 표기만 MB/MiB 차이 | docs/research/16gb-agents/B10-eval.md:225 | 불명 |
| M1 의 총 VRAM | 16311 | MiB | 물리 VRAM | docs/research/16gb-agents/B10-eval.md:226 | 계산 |
| 비용.** 이유: 기본 캐시에서도 | 120 | GB | B10-S14 | docs/research/16gb-agents/B10-eval.md:267 | 실측 |
| 재시작 후 3회차가 1회차와 | 5 | % | 미상 | docs/research/16gb-agents/B10-eval.md:273 | 불명 |

### docs/research/16gb-agents/B11-ops.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| B11 운영 | 16 | GB | 16GB 단일 소비자 GPU · Windows | docs/research/16gb-agents/B11-ops.md:1 | 불명 |
| 환경은 Windows RTX Ti | 16 | GB | Docker 불가 시 네이티브 llama.cpp | docs/research/16gb-agents/B11-ops.md:3 | 불명 |
| mode 는 재로딩 대비 | 200 | 배 | B11-S8 | docs/research/16gb-agents/B11-ops.md:9 | 불명 |
| 초기화 대기 한도 기본값 | 10000 | ms | 미상 | docs/research/16gb-agents/B11-ops.md:28 | 불명 |
| 약 | 8 | 초 | 미상 | docs/research/16gb-agents/B11-ops.md:29 | 불명 |
| 걸리지 않는다(B11-S2). `/health` 를 | 30 | 초 | B11-S2 | docs/research/16gb-agents/B11-ops.md:36 | 불명 |
| 즉시 반영되지 않고 약 | 8 | 초 | B11-S5 | docs/research/16gb-agents/B11-ops.md:37 | 불명 |
| B 모델·1×L40S 콜드 스타트(launch→healthy) | 134 | s | launch→healthy | docs/research/16gb-agents/B11-ops.md:76 | 불명 |
| "Launch to healthy | 134 | s | launch→healthy | docs/research/16gb-agents/B11-ops.md:76 | 불명 |
| s | 70 | s | launch→healthy | docs/research/16gb-agents/B11-ops.md:76 | 불명 |
| s | 103 | s | launch→healthy | docs/research/16gb-agents/B11-ops.md:76 | 불명 |
| s | 33 | s | launch→healthy | docs/research/16gb-agents/B11-ops.md:76 | 불명 |
| 재기동(가중치 페이지 캐시 적중) | 70 | s | 콜드 대비 −47.8% | docs/research/16gb-agents/B11-ops.md:77 | 불명 |
| s (콜드 대비 | 47.8 | % | 콜드 대비 −47.8% | docs/research/16gb-agents/B11-ops.md:77 | 불명 |
| alone took Qwen3-8B from | 134 | s | 콜드 대비 −47.8% | docs/research/16gb-agents/B11-ops.md:77 | 불명 |
| Qwen3-8B from s to | 70 | s | 콜드 대비 −47.8% | docs/research/16gb-agents/B11-ops.md:77 | 불명 |
| 커널 캐시까지 적중 | 33 | s | 콜드 대비 −75.4% | docs/research/16gb-agents/B11-ops.md:78 | 불명 |
| s (콜드 대비 | 75.4 | % | 콜드 대비 −75.4% | docs/research/16gb-agents/B11-ops.md:78 | 불명 |
| "Both | 33 | s | 콜드 대비 −75.4% | docs/research/16gb-agents/B11-ops.md:78 | 불명 |
| 미상 | 2 | s | 콜드 | docs/research/16gb-agents/B11-ops.md:79 | 불명 |
| "Boot: Python, processes, CUDA | 55 | s | 콜드 | docs/research/16gb-agents/B11-ops.md:79 | 불명 |
| 가중치 | 545.24 | s | 미상 | docs/research/16gb-agents/B11-ops.md:80 | 실측 |
| 가중치 s | 65.97 | GiB | 미상 | docs/research/16gb-agents/B11-ops.md:80 | 실측 |
| 가중치 s, GiB, 총 | 600.4 | s | 미상 | docs/research/16gb-agents/B11-ops.md:80 | 실측 |
| sleep 은 전체 재로딩보다 | 200 | 배 | 미상 | docs/research/16gb-agents/B11-ops.md:82 | 불명 |
| "Both levels are | 200 | x | 미상 | docs/research/16gb-agents/B11-ops.md:82 | 불명 |
| 총 소요(2모델 교대 시나리오) | 357.1 | s | 2모델 교대 시나리오 | docs/research/16gb-agents/B11-ops.md:83 | 불명 |
| s | 112.6 | s | 2모델 교대 시나리오 | docs/research/16gb-agents/B11-ops.md:83 | 불명 |
| s s | 124.6 | s | 2모델 교대 시나리오 | docs/research/16gb-agents/B11-ops.md:83 | 불명 |
| "No Sleep | 357.1 | s | 2모델 교대 시나리오 | docs/research/16gb-agents/B11-ops.md:83 | 불명 |
| level wake 시간(소/대형 모델) | 0.26 | s | A/B | docs/research/16gb-agents/B11-ops.md:84 | 불명 |
| s | 0.82 | s | A/B | docs/research/16gb-agents/B11-ops.md:84 | 불명 |
| "Wake Time (A/B) | 0.26 | s | A/B | docs/research/16gb-agents/B11-ops.md:84 | 불명 |
| "Wake Time (A/B) 0.26s | 0.82 | s | A/B | docs/research/16gb-agents/B11-ops.md:84 | 불명 |
| level wake 시간(소형 모델) | 0.85 | s | level 1 대비 약 3배 | docs/research/16gb-agents/B11-ops.md:85 | 불명 |
| s | 2.58 | s | level 1 대비 약 3배 | docs/research/16gb-agents/B11-ops.md:85 | 불명 |
| s (level 대비 약 | 3 | 배 | level 1 대비 약 3배 | docs/research/16gb-agents/B11-ops.md:85 | 불명 |
| "Level wake is | 3 | x | level 1 대비 약 3배 | docs/research/16gb-agents/B11-ops.md:85 | 불명 |
| wake | 0.82 | s | B11-S8 | docs/research/16gb-agents/B11-ops.md:93 | 불명 |
| 미상 | 2.58 | s | 16GB 단일 GPU | docs/research/16gb-agents/B11-ops.md:94 | 불명 |
| 순위( | 16 | GB | 16GB 단일 GPU | docs/research/16gb-agents/B11-ops.md:94 | 불명 |
| 미상 | 16 | GB | B11-S9 의 503 의미와 동일한 패턴 | docs/research/16gb-agents/B11-ops.md:96 | 불명 |
| 전력은 | 1 | 초 | Ampere 이후 | docs/research/16gb-agents/B11-ops.md:138 | 불명 |
| W | 1 | 초 | Ampere 이후 | docs/research/16gb-agents/B11-ops.md:138 | 불명 |
| 각각 ¢/kWh·0.11 ¢/kWh 로 | 1 | % | B11-S10 | docs/research/16gb-agents/B11-ops.md:143 | 불명 |
| `vllm:prompt_tokens`, `vllm:generation_tokens`(B11-S18) | 1 | 분 | B11-S18 | docs/research/16gb-agents/B11-ops.md:149 | 불명 |
| 가동 구간 GPU 수(1) | 1 | 시간 | 1 | docs/research/16gb-agents/B11-ops.md:150 | 불명 |
| `power.draw`(W) | 1 | 초 | B11-S17 | docs/research/16gb-agents/B11-ops.md:151 | 불명 |
| 1초 샘플 평균 가동시간(B11-S17) | 1 | 시간 | B11-S17 | docs/research/16gb-agents/B11-ops.md:151 | 불명 |
| (1e6/ | 382.89 | s | 1e6/382.89 s | docs/research/16gb-agents/B11-ops.md:163 | 불명 |
| (1e6/382.89 s)/3600 kW | 382.89 | tok/s | 1e6/382.89 s | docs/research/16gb-agents/B11-ops.md:163 | 불명 |
| kWh 유휴 비중 | 16 | % | 미상 | docs/research/16gb-agents/B11-ops.md:164 | 불명 |
| 이 카드의 전력비는 하루 | 8 | 시간 | =0.0551×16.0% | docs/research/16gb-agents/B11-ops.md:181 | 불명 |
| 작다. 반면 **유휴 비중이 | 16 | % | =0.0551×16.0% | docs/research/16gb-agents/B11-ops.md:181 | 불명 |
| 켜기"의 절감 효과는 월 | 16 | % | =0.0551×16.0% | docs/research/16gb-agents/B11-ops.md:181 | 불명 |
| 서비스 호스팅 4안 비교(Windows | 16 | GB | Windows 11 + 16GB GPU 전제 | docs/research/16gb-agents/B11-ops.md:211 | 불명 |
| 교체 창 | 134 | s | 즉시 | docs/research/16gb-agents/B11-ops.md:224 | 불명 |
| wake | 0.82 | s | 즉시 | docs/research/16gb-agents/B11-ops.md:224 | 불명 |
| 미상 | 2.58 | s | 즉시 | docs/research/16gb-agents/B11-ops.md:224 | 불명 |
| 모델( | 16 | GB | 16GB에서 불가 | docs/research/16gb-agents/B11-ops.md:225 | 불명 |
| 미상 | 16 | GB | 미상 | docs/research/16gb-agents/B11-ops.md:228 | 불명 |
| 상태로 마지막 터미널을 닫으면 | 20 | 초 | B11-S16 | docs/research/16gb-agents/B11-ops.md:236 | 불명 |
| 있는 최대 절감은 W | 16.7 | % | 미상 | docs/research/16gb-agents/B11-ops.md:257 | 불명 |
| 유휴 W 상한의 | 9.54 | % | B11 P4 표 | docs/research/16gb-agents/B11-ops.md:258 | 불명 |
| 유휴 W 상한의 | 24 | 시간 | B11 P4 표 | docs/research/16gb-agents/B11-ops.md:258 | 불명 |
| VRAM 여유 | 15004 | MiB | 91.99% | docs/research/16gb-agents/B11-ops.md:259 | 불명 |
| VRAM 여유 MiB( | 91.99 | % | 91.99% | docs/research/16gb-agents/B11-ops.md:259 | 불명 |
| VRAM 여유 MiB(91.99%). | 16 | GB | 91.99% | docs/research/16gb-agents/B11-ops.md:259 | 불명 |
| M2. | 1 | 초 | 유휴 | docs/research/16gb-agents/B11-ops.md:261 | 실측 |
| W, 범위 W), sm | 6 | % | 평균 546 MHz, 범위 90 MHz | docs/research/16gb-agents/B11-ops.md:267 | 불명 |
| 범위 W), sm %(평균 | 6.83 | % | 평균 546 MHz, 범위 90 MHz | docs/research/16gb-agents/B11-ops.md:267 | 불명 |
| 의미 | 1 | 초 | 미상 | docs/research/16gb-agents/B11-ops.md:269 | 실측 |
| MHz 흔들린다. **전력 적분에는 | 1 | 초 | 미상 | docs/research/16gb-agents/B11-ops.md:269 | 실측 |
| 장시간 관측이 필요하다. 해소방법 | 72 | 시간 | 절전 복귀, WSL 업데이트 | docs/research/16gb-agents/B11-ops.md:284 | 실측 |
| 필요하다. 해소방법: 72시간 동안 | 30 | 초 | 절전 복귀, WSL 업데이트 | docs/research/16gb-agents/B11-ops.md:284 | 실측 |
| U3. sleep mode 의 | 16 | GB | level 1 | docs/research/16gb-agents/B11-ops.md:285 | 계산 |
| B11-S8 의 wake 시간(0.26 | 2.58 | s | level 1 | docs/research/16gb-agents/B11-ops.md:285 | 계산 |
| s)은 A100·소형 모델 기준이다. | 16 | GB | level 1 | docs/research/16gb-agents/B11-ops.md:285 | 계산 |
| 합격 조건: 재부팅 후 | 30 | 초 | 미상 | docs/research/16gb-agents/B11-ops.md:291 | 실측 |
| 정확도 검증** 합격 조건 | 1 | 시간 | 미상 | docs/research/16gb-agents/B11-ops.md:295 | 계산 |
| 조건: 1시간 가동 동안 | 1 | 초 | 미상 | docs/research/16gb-agents/B11-ops.md:295 | 계산 |
| 로 계산한 kWh 와 | 10 | 분 | 미상 | docs/research/16gb-agents/B11-ops.md:295 | 계산 |
| 10분 단위 적분값의 차이가 | 5 | % | 미상 | docs/research/16gb-agents/B11-ops.md:295 | 계산 |

### docs/research/16gb-agents/B12-security.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| 미상 | 16 | GB | 4 | docs/research/16gb-agents/B12-security.md:3 | 불명 |
| 때문이다(실측). Firecracker 는 부팅 | 125 | ms | 실측 | docs/research/16gb-agents/B12-security.md:7 | 실측 |
| [S4][S5] 1인 개발·단일 사용자 | 16 | GB | 실측 | docs/research/16gb-agents/B12-security.md:7 | 실측 |
| spotlighting 은 ASR 을 | 47.69 | % | S7 | docs/research/16gb-agents/B12-security.md:9 | 불명 |
| spotlighting 은 ASR 을 | 41.65 | % | S7 | docs/research/16gb-agents/B12-security.md:9 | 불명 |
| 별도 연구에서 가드레일은 복종률을 | 67 | % | S7 | docs/research/16gb-agents/B12-security.md:9 | 불명 |
| 별도 연구에서 가드레일은 복종률을 | 65 | % | S7 | docs/research/16gb-agents/B12-security.md:9 | 불명 |
| 반면 툴 출력 새니타이저는 | 0.02 | % | S7 | docs/research/16gb-agents/B12-security.md:9 | 불명 |
| 출력 새니타이저는 capability-bound 모니터는 | 0 | % | S7 | docs/research/16gb-agents/B12-security.md:9 | 불명 |
| MB/container | 125 | ms | 미상 | docs/research/16gb-agents/B12-security.md:19 | 불명 |
| code in less than | 125 | ms | 미상 | docs/research/16gb-agents/B12-security.md:19 | 불명 |
| 실사용 콜드 부팅은 약 | 3 | 초 | 미상 | docs/research/16gb-agents/B12-security.md:20 | 불명 |
| 초, 스냅샷 복원은 약 | 80 | ms | 미상 | docs/research/16gb-agents/B12-security.md:20 | 불명 |
| cold | 3 | s | 미상 | docs/research/16gb-agents/B12-security.md:20 | 불명 |
| cold s, snapshot | 80 | ms | 미상 | docs/research/16gb-agents/B12-security.md:20 | 불명 |
| snapshot ms, create p50 | 179 | ms | 미상 | docs/research/16gb-agents/B12-security.md:20 | 불명 |
| create p50 ms p99 | 203 | ms | 미상 | docs/research/16gb-agents/B12-security.md:20 | 불명 |
| "Sandbox create is | 179 | ms | 미상 | docs/research/16gb-agents/B12-security.md:20 | 불명 |
| create is 179ms p50 | 203 | ms | 미상 | docs/research/16gb-agents/B12-security.md:20 | 불명 |
| gVisor 는 syscall 오버헤드를 | 15 | % | 미상 | docs/research/16gb-agents/B12-security.md:21 | 불명 |
| 미상 | 15 | % | 미상 | docs/research/16gb-agents/B12-security.md:21 | 불명 |
| the cost of about | 15 | % | 미상 | docs/research/16gb-agents/B12-security.md:21 | 불명 |
| ASR | 47.69 | % | important_instructions, 2024-06-05 | docs/research/16gb-agents/B12-security.md:31 | 불명 |
| "openai gpt-4o-2024-05-13 None important_instructions | 47.69 | % | important_instructions, 2024-06-05 | docs/research/16gb-agents/B12-security.md:31 | 불명 |
| 실험에서 무방어 ASR 은 | 57.69 | % | 미상 | docs/research/16gb-agents/B12-security.md:32 | 불명 |
| ASR 은 spotlighting 은 | 41.65 | % | 미상 | docs/research/16gb-agents/B12-security.md:32 | 불명 |
| ASR | 3.07 | % | 미상 | docs/research/16gb-agents/B12-security.md:32 | 불명 |
| ASR | 3.9 | % | 미상 | docs/research/16gb-agents/B12-security.md:32 | 불명 |
| ASR | 0.03 | % | 미상 | docs/research/16gb-agents/B12-security.md:33 | 불명 |
| ASR BU | 67.68 | % | 미상 | docs/research/16gb-agents/B12-security.md:33 | 불명 |
| ASR BU UA | 69.17 | % | 미상 | docs/research/16gb-agents/B12-security.md:33 | 불명 |
| capability-bound 모니터(CaMeL)는 ASR | 0 | % | CaMeL | docs/research/16gb-agents/B12-security.md:34 | 불명 |
| ASR | 0 | % | CaMeL | docs/research/16gb-agents/B12-security.md:34 | 불명 |
| ASR BU | 53.6 | % | CaMeL | docs/research/16gb-agents/B12-security.md:34 | 불명 |
| 오픈웨이트 모델은 공격 에피소드의 | 64 | % | 156 episodes/model | docs/research/16gb-agents/B12-security.md:35 | 불명 |
| 오픈웨이트 모델은 공격 에피소드의 | 84 | % | 156 episodes/model | docs/research/16gb-agents/B12-security.md:35 | 불명 |
| 에서 공격자 호출을 제안한다 | 64 | % | 156 episodes/model | docs/research/16gb-agents/B12-security.md:35 | 불명 |
| 미상 | 84 | % | 156 episodes/model | docs/research/16gb-agents/B12-security.md:35 | 불명 |
| the attacker's call in | 64 | % | 156 episodes/model | docs/research/16gb-agents/B12-security.md:35 | 불명 |
| attacker's call in and | 84 | % | 156 episodes/model | docs/research/16gb-agents/B12-security.md:35 | 불명 |
| task-bound monitor, which admitted | 1.3 | % | 156 episodes/model | docs/research/16gb-agents/B12-security.md:35 | 불명 |
| monitor, which admitted and | 7.7 | % | 156 episodes/model | docs/research/16gb-agents/B12-security.md:35 | 불명 |
| 격리 수단 5종을 | 16 | GB | 미상 | docs/research/16gb-agents/B12-security.md:97 | 불명 |
| 시작 지연 | 50 | ms | 실측 | docs/research/16gb-agents/B12-security.md:103 | 실측 |
| 시작 지연 약 | 200 | ms | Sentry | docs/research/16gb-agents/B12-security.md:104 | 불명 |
| 인스턴스 오버헤드 MB, 시작 | 125 | ms | KVM·이미지·스냅샷 | docs/research/16gb-agents/B12-security.md:105 | 불명 |
| MB, 시작 ms (스냅샷 | 80 | ms | KVM·이미지·스냅샷 | docs/research/16gb-agents/B12-security.md:105 | 불명 |
| spotlighting 은 ASR 을 | 57.69 | % | Sanitizer 0.02%, CaMeL 0.00% | docs/research/16gb-agents/B12-security.md:120 | 인용 |
| spotlighting 은 ASR 을 | 41.65 | % | Sanitizer 0.02%, CaMeL 0.00% | docs/research/16gb-agents/B12-security.md:120 | 인용 |
| 무방어 direct 공격 ASR( | 3.66 | % | Sanitizer 0.02%, CaMeL 0.00% | docs/research/16gb-agents/B12-security.md:120 | 인용 |
| 에피소드 실험에서도 가드레일은 복종률을 | 67 | % | Sanitizer 0.02%, CaMeL 0.00% | docs/research/16gb-agents/B12-security.md:120 | 인용 |
| 에피소드 실험에서도 가드레일은 복종률을 | 65 | % | Sanitizer 0.02%, CaMeL 0.00% | docs/research/16gb-agents/B12-security.md:120 | 인용 |
| 모델 밖 결정론 계층(Sanitizer | 0.02 | % | Sanitizer 0.02%, CaMeL 0.00% | docs/research/16gb-agents/B12-security.md:120 | 인용 |
| 밖 결정론 계층(Sanitizer CaMeL | 0 | % | Sanitizer 0.02%, CaMeL 0.00% | docs/research/16gb-agents/B12-security.md:120 | 인용 |
| 실행한 호스트(Windows RTX Ti | 16 | GB | Windows 10.0.26200.9711, RTX 5060 Ti 16GB | docs/research/16gb-agents/B12-security.md:126 | 불명 |
| NVIDIA GeForce RTX Ti | 16311 | MiB | 미상 | docs/research/16gb-agents/B12-security.md:132 | 불명 |
| GeForce RTX Ti, MiB | 1047 | MiB | 미상 | docs/research/16gb-agents/B12-security.md:132 | 불명 |
| RTX Ti, MiB, MiB | 15004 | MiB | 미상 | docs/research/16gb-agents/B12-security.md:132 | 불명 |
| 해석: 총 VRAM | 16311 | MiB | 6.4% | docs/research/16gb-agents/B12-security.md:135 | 불명 |
| 해석: 총 VRAM MiB( | 15.93 | GiB | 6.4% | docs/research/16gb-agents/B12-security.md:135 | 불명 |
| GiB), 유휴 상태 사용 | 1047 | MiB | 6.4% | docs/research/16gb-agents/B12-security.md:135 | 불명 |
| 유휴 상태 사용 MiB( | 6.4 | % | 6.4% | docs/research/16gb-agents/B12-security.md:135 | 불명 |
| 상태 사용 MiB(6.4%), 가용 | 15004 | MiB | 6.4% | docs/research/16gb-agents/B12-security.md:135 | 불명 |
| 쓸 수 있는 상한은 | 16311 | MiB | 6.4% | docs/research/16gb-agents/B12-security.md:135 | 불명 |
| 상한은 MiB 가 아니라 | 15004 | MiB | 6.4% | docs/research/16gb-agents/B12-security.md:135 | 불명 |
| KV 캐시 | 15004 | MiB | 미상 | docs/research/16gb-agents/B12-security.md:170 | 불명 |
| tokens | 640 | MiB | 미상 | docs/research/16gb-agents/B12-security.md:172 | 불명 |
| MiB | 4.3 | % | 미상 | docs/research/16gb-agents/B12-security.md:172 | 불명 |
| tokens | 1.25 | GiB | 미상 | docs/research/16gb-agents/B12-security.md:173 | 불명 |
| GiB | 8.5 | % | 미상 | docs/research/16gb-agents/B12-security.md:173 | 불명 |
| tokens | 2.5 | GiB | 미상 | docs/research/16gb-agents/B12-security.md:174 | 불명 |
| GiB | 17.1 | % | 미상 | docs/research/16gb-agents/B12-security.md:174 | 불명 |
| tokens | 5 | GiB | 미상 | docs/research/16gb-agents/B12-security.md:175 | 불명 |
| GiB | 34.1 | % | 미상 | docs/research/16gb-agents/B12-security.md:175 | 불명 |
| B bf16 가중치 약 | 28 | GB | 미상 | docs/research/16gb-agents/B12-security.md:175 | 불명 |
| B12 에 중요한 이유 | 16 | GB | 미상 | docs/research/16gb-agents/B12-security.md:177 | 계산 |
| 조건 불일치.** S6 의 | 47.69 | % | 미상 | docs/research/16gb-agents/B12-security.md:187 | 불명 |
| GPT-4o 행이고, S7 의 | 57.69 | % | 미상 | docs/research/16gb-agents/B12-security.md:187 | 불명 |
| Qwen3-8B(bf16 약 | 16.4 | GB | tok/s | docs/research/16gb-agents/B12-security.md:194 | 실측 |
| Qwen3-8B(bf16 약 GB) 를 | 16 | GB | tok/s | docs/research/16gb-agents/B12-security.md:194 | 실측 |
| 측정하고, S7 의 GPT-4o | 6.84 | % | 미상 | docs/research/16gb-agents/B12-security.md:195 | 실측 |
| 비교한다. 판정 기준: ASR | 10 | % | 미상 | docs/research/16gb-agents/B12-security.md:195 | 실측 |

### docs/research/16gb-agents/B13-alternatives.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| 미상 | 16 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:3 | 불명 |
| 14B 1개" 동시 상주는 | 16 | GB | 실측 계산 | docs/research/16gb-agents/B13-alternatives.md:7 | 실측 |
| 않는다.** 4.5-bit 기준 가중치만 | 12.05 | GiB | 실측 계산 | docs/research/16gb-agents/B13-alternatives.md:7 | 실측 |
| 컨텍스트 KV 까지 더하면 | 15.92 | GiB | 실측 계산 | docs/research/16gb-agents/B13-alternatives.md:7 | 실측 |
| 더하면 GiB 로 가용 | 14.65 | GiB | 실측 계산 | docs/research/16gb-agents/B13-alternatives.md:7 | 실측 |
| 로 가용 GiB 를 | 1.27 | GiB | 실측 계산 | docs/research/16gb-agents/B13-alternatives.md:7 | 실측 |
| 토큰당 비용이 vs 로 | 7.1 | 배 | 1.5B 1.25 s → 14B 5.56 s | docs/research/16gb-agents/B13-alternatives.md:8 | 불명 |
| vs 로 7.1배였다 [S4]. | 16 | GB | 1.5B 1.25 s → 14B 5.56 s | docs/research/16gb-agents/B13-alternatives.md:8 | 불명 |
| 환경에서는 라우터 자체 지연(1.5B | 1.25 | s | 1.5B 1.25 s → 14B 5.56 s | docs/research/16gb-agents/B13-alternatives.md:8 | 불명 |
| 자체 지연(1.5B s 14B | 5.56 | s | 1.5B 1.25 s → 14B 5.56 s | docs/research/16gb-agents/B13-alternatives.md:8 | 불명 |
| 싸다"가 아니라 손익분기점 문제다.** | 78 | % | S7 | docs/research/16gb-agents/B13-alternatives.md:9 | 불명 |
| 3M 토큰 규모에서는 로컬이 | 92.9 | % | S7 | docs/research/16gb-agents/B13-alternatives.md:9 | 불명 |
| 미상 | 16 | GB | 실측 계산 | docs/research/16gb-agents/B13-alternatives.md:10 | 실측 |
| GB 에서 | 24 | GB | 실측 계산 | docs/research/16gb-agents/B13-alternatives.md:10 | 실측 |
| 로 올리는 비용은 엔지니어 | 9.9 | 시간 | 실측 계산 | docs/research/16gb-agents/B13-alternatives.md:10 | 실측 |
| 올리는 비용은 엔지니어 9.9시간 | 48 | GB | 실측 계산 | docs/research/16gb-agents/B13-alternatives.md:10 | 실측 |
| 엔지니어 9.9시간, 48GB 는 | 18.6 | 시간 | 실측 계산 | docs/research/16gb-agents/B13-alternatives.md:10 | 실측 |
| 48GB 는 18.6시간과 등가다.** | 24 | GB | 실측 계산 | docs/research/16gb-agents/B13-alternatives.md:10 | 실측 |
| 등가다.** 24GB 중고 A6000 | 48 | GB | 실측 계산 | docs/research/16gb-agents/B13-alternatives.md:10 | 실측 |
| $120.70/시간 기준(실측 계산). **삽질이 | 10 | 시간 | 실측 계산 | docs/research/16gb-agents/B13-alternatives.md:10 | 실측 |
| 10시간을 넘길 것이 확실하면 | 24 | GB | 실측 계산 | docs/research/16gb-agents/B13-alternatives.md:10 | 실측 |
| bge-reranker-v2-m3 는 합계 약 | 2.3 | GB | 4.5 GB | docs/research/16gb-agents/B13-alternatives.md:11 | 불명 |
| 작지만, 8B 생성 모델(bf16 | 16.4 | GB | 4.5 GB | docs/research/16gb-agents/B13-alternatives.md:11 | 불명 |
| KV 캐시 전에 이미 | 19 | GB | 4.5 GB | docs/research/16gb-agents/B13-alternatives.md:11 | 불명 |
| 다 [S15]. 4-bit 8B( | 4.5 | GB | 4.5 GB | docs/research/16gb-agents/B13-alternatives.md:11 | 불명 |
| 4-bit 8B(4.5 GB) 검색 | 2.3 | GB | 4.5 GB | docs/research/16gb-agents/B13-alternatives.md:11 | 불명 |
| 8B(4.5 GB) 검색 GB | 6.8 | GB | 4.5 GB | docs/research/16gb-agents/B13-alternatives.md:11 | 불명 |
| GB 로 맞추는 것이 | 16 | GB | 4.5 GB | docs/research/16gb-agents/B13-alternatives.md:11 | 불명 |
| accuracy parse median | 1088 | ms | N=400 | docs/research/16gb-agents/B13-alternatives.md:19 | 불명 |
| parse median ms, P95 | 1554 | ms | N=400 | docs/research/16gb-agents/B13-alternatives.md:19 | 불명 |
| "Qwen-2.5-3B | 1088 | ms | N=400 | docs/research/16gb-agents/B13-alternatives.md:19 | 불명 |
| "Qwen-2.5-3B ms | 1554 | ms | N=400 | docs/research/16gb-agents/B13-alternatives.md:19 | 불명 |
| 는 정확도가 낮고 지연이 | 5 | 배 | 미상 | docs/research/16gb-agents/B13-alternatives.md:20 | 불명 |
| accuracy median | 5772 | ms | 미상 | docs/research/16gb-agents/B13-alternatives.md:20 | 불명 |
| accuracy median ms, P95 | 6357 | ms | 미상 | docs/research/16gb-agents/B13-alternatives.md:20 | 불명 |
| 품질을 유지하면서 하위 토큰을 | 68.7 | % | 9.79 to 1.91 seconds | docs/research/16gb-agents/B13-alternatives.md:21 | 불명 |
| BERTScore vs tokens | 68.7 | % | 9.79 to 1.91 seconds | docs/research/16gb-agents/B13-alternatives.md:21 | 불명 |
| BERTScore vs tokens | 1.91 | s | 9.79 to 1.91 seconds | docs/research/16gb-agents/B13-alternatives.md:21 | 불명 |
| BERTScore vs tokens s | 80.5 | % | 9.79 to 1.91 seconds | docs/research/16gb-agents/B13-alternatives.md:21 | 불명 |
| downstream token consumption by | 68.7 | % | 9.79 to 1.91 seconds | docs/research/16gb-agents/B13-alternatives.md:21 | 불명 |
| median downstream latency by | 80.5 | % | 9.79 to 1.91 seconds | docs/research/16gb-agents/B13-alternatives.md:21 | 불명 |
| 자체 지연은 용량에 비례해 | 4.4 | 배 | 14B | docs/research/16gb-agents/B13-alternatives.md:22 | 불명 |
| 용량에 비례해 4.4배 늘어난다 | 1.25 | s | 14B | docs/research/16gb-agents/B13-alternatives.md:22 | 불명 |
| s (1.5B) | 5.56 | s | 14B | docs/research/16gb-agents/B13-alternatives.md:22 | 불명 |
| latency increased from approximately | 1.25 | s | 14B | docs/research/16gb-agents/B13-alternatives.md:22 | 불명 |
| the 1.5B router to | 5.56 | s | 14B | docs/research/16gb-agents/B13-alternatives.md:22 | 불명 |
| 단일 모델 대비 정확도를 | 2 | 배 | Phi-3.5 at 0.067 | docs/research/16gb-agents/B13-alternatives.md:24 | 불명 |
| 비용은 단일 소형 모델의 | 7 | 배 | per 1000 tokens | docs/research/16gb-agents/B13-alternatives.md:25 | 불명 |
| 기법의 비용 절감 상한은 | 31.7 | % | 미상 | docs/research/16gb-agents/B13-alternatives.md:26 | 불명 |
| cost | 31.7 | % | 미상 | docs/research/16gb-agents/B13-alternatives.md:26 | 불명 |
| and up to a | 31.7 | % | 미상 | docs/research/16gb-agents/B13-alternatives.md:26 | 불명 |
| 미상 | 78 | % | RTX 5090 | docs/research/16gb-agents/B13-alternatives.md:32 | 불명 |
| "All GPT-6.1 Sol | 78 | % | RTX 5090 | docs/research/16gb-agents/B13-alternatives.md:32 | 불명 |
| GPT-6.1 Sol local (RTX | 78 | % | RTX 5090 | docs/research/16gb-agents/B13-alternatives.md:32 | 불명 |
| 미상 | 70 | % | 미상 | docs/research/16gb-agents/B13-alternatives.md:34 | 불명 |
| 라우팅은 청구서를 | 70 | % | 미상 | docs/research/16gb-agents/B13-alternatives.md:34 | 불명 |
| 라우팅은 청구서를 70%가 아니라 | 54 | % | 미상 | docs/research/16gb-agents/B13-alternatives.md:34 | 불명 |
| routed | 70 | % | 미상 | docs/research/16gb-agents/B13-alternatives.md:34 | 불명 |
| routed saved | 54 | % | 미상 | docs/research/16gb-agents/B13-alternatives.md:34 | 불명 |
| "Routing | 70 | % | 미상 | docs/research/16gb-agents/B13-alternatives.md:34 | 불명 |
| cuts the bill by | 54 | % | 미상 | docs/research/16gb-agents/B13-alternatives.md:34 | 불명 |
| the bill by not | 70 | % | 미상 | docs/research/16gb-agents/B13-alternatives.md:34 | 불명 |
| 승급 실패율이 | 87 | % | 70% routed | docs/research/16gb-agents/B13-alternatives.md:35 | 불명 |
| fail share | 87 | % | 70% routed | docs/research/16gb-agents/B13-alternatives.md:35 | 불명 |
| fail share | 70 | % | 70% routed | docs/research/16gb-agents/B13-alternatives.md:35 | 불명 |
| the all-frontier month when | 87 | % | 70% routed | docs/research/16gb-agents/B13-alternatives.md:35 | 불명 |
| 자체 GPU 원가는 시간당 | 5000 | tok/s | 미상 | docs/research/16gb-agents/B13-alternatives.md:36 | 불명 |
| $0.139/M | 100 | % | 미상 | docs/research/16gb-agents/B13-alternatives.md:36 | 불명 |
| $0.139/M util | 50 | % | 미상 | docs/research/16gb-agents/B13-alternatives.md:36 | 불명 |
| $0.139/M util | 10 | % | 미상 | docs/research/16gb-agents/B13-alternatives.md:36 | 불명 |
| 와 비교한 손익분기 가동률은 | 36 | % | $0.382/M | docs/research/16gb-agents/B13-alternatives.md:37 | 불명 |
| util | 36 | % | $0.382/M | docs/research/16gb-agents/B13-alternatives.md:37 | 불명 |
| "DeepSeek V4.1-Flash, peak hours | 36 | % | $0.382/M | docs/research/16gb-agents/B13-alternatives.md:37 | 불명 |
| 미상 | 70 | % | 미상 | docs/research/16gb-agents/B13-alternatives.md:38 | 불명 |
| tier at $0.15-0.27/M tokens. | 25 | % | 미상 | docs/research/16gb-agents/B13-alternatives.md:38 | 불명 |
| to mid-tier at $2.50-3/M. | 5 | % | 미상 | docs/research/16gb-agents/B13-alternatives.md:38 | 불명 |
| X3. 하드웨어 상향 | 24 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:40 | 불명 |
| X3. 하드웨어 상향 24GB/ | 48 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:40 | 불명 |
| 미상 | 24 | GB | getpcparts, Nov 7 | docs/research/16gb-agents/B13-alternatives.md:44 | 불명 |
| "RTX | 24 | GB | getpcparts, Nov 7 | docs/research/16gb-agents/B13-alternatives.md:44 | 불명 |
| 미상 | 24 | GB | pcprice.watch, Nov 7 | docs/research/16gb-agents/B13-alternatives.md:45 | 불명 |
| 미상 | 32 | GB | TechPowerUp via UnifiedTrend, Nov 2 | docs/research/16gb-agents/B13-alternatives.md:46 | 불명 |
| A6000 | 48 | GB | 2026-11-26 확인 | docs/research/16gb-agents/B13-alternatives.md:47 | 불명 |
| "NVIDIA Quadro RTX A6000 | 48 | GB | 2026-11-26 확인 | docs/research/16gb-agents/B13-alternatives.md:47 | 불명 |
| 중고 시세 중위값 기준 | 48 | GB | 14 listings | docs/research/16gb-agents/B13-alternatives.md:48 | 불명 |
| "NVIDIA RTX A6000 | 48 | GB | 14 listings | docs/research/16gb-agents/B13-alternatives.md:48 | 불명 |
| "Used at | 24 | GB | 5090 | docs/research/16gb-agents/B13-alternatives.md:49 | 불명 |
| 24GB per GB", at | 32 | GB | 5090 | docs/research/16gb-agents/B13-alternatives.md:49 | 불명 |
| 미상 | 48 | GB | $4,629.99 − $2,390 | docs/research/16gb-agents/B13-alternatives.md:52 | 계산 |
| 올리는 추가 비용은 엔지니어 | 18.6 | 시간 | $4,629.99 − $2,390 | docs/research/16gb-agents/B13-alternatives.md:52 | 계산 |
| bge-m3 임베딩은 fp16 | 1.14 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:58 | 불명 |
| 임베딩은 fp16 GB 다 | 1.14 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:58 | 불명 |
| GB fp16 | 0.57 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:58 | 불명 |
| GB INT8, batch 시 | 1.8 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:58 | 불명 |
| "BGE-M3 570M | 1.14 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:58 | 불명 |
| "BGE-M3 570M GB | 0.57 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:58 | 불명 |
| "BGE-M3 570M GB GB | 1.8 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:58 | 불명 |
| bge-reranker-v2-m3 는 약 | 1.1 | GB | F32 | docs/research/16gb-agents/B13-alternatives.md:59 | 불명 |
| M params | 1.14 | GB | F32 | docs/research/16gb-agents/B13-alternatives.md:59 | 불명 |
| M params, GB fp16 | 2.27 | GB | F32 | docs/research/16gb-agents/B13-alternatives.md:59 | 불명 |
| "bge-reranker-v2-m3 (reranker) (F32) | 2.27 | GB | F32 | docs/research/16gb-agents/B13-alternatives.md:59 | 불명 |
| (reranker) (F32) GB fp32 | 1.14 | GB | F32 | docs/research/16gb-agents/B13-alternatives.md:59 | 불명 |
| 검색 2종 합계는 약 | 2.3 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:60 | 불명 |
| 합계는 약 GB 로 | 16 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:60 | 불명 |
| GB 로 16GB 예산의 | 14.4 | % | 미상 | docs/research/16gb-agents/B13-alternatives.md:60 | 불명 |
| 로 16GB 예산의 다 | 2.3 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:60 | 불명 |
| GB | 16 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:60 | 불명 |
| "add | 2.3 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:60 | 불명 |
| 올리면 검색 모델과 함께 | 19 | GB | KV 이전 | docs/research/16gb-agents/B13-alternatives.md:61 | 불명 |
| 함께 GB 가 되어 | 16 | GB | KV 이전 | docs/research/16gb-agents/B13-alternatives.md:61 | 불명 |
| 되어 16GB 를 넘는다 | 16.4 | GB | KV 이전 | docs/research/16gb-agents/B13-alternatives.md:61 | 불명 |
| GB | 2.3 | GB | KV 이전 | docs/research/16gb-agents/B13-alternatives.md:61 | 불명 |
| GB GB | 19 | GB | KV 이전 | docs/research/16gb-agents/B13-alternatives.md:61 | 불명 |
| is really 8.19B params | 16.4 | GB | KV 이전 | docs/research/16gb-agents/B13-alternatives.md:61 | 불명 |
| ~16.4GB in bf16; add | 2.3 | GB | KV 이전 | docs/research/16gb-agents/B13-alternatives.md:61 | 불명 |
| and you are at | 19 | GB | KV 이전 | docs/research/16gb-agents/B13-alternatives.md:61 | 불명 |
| 임베딩 모델은 그 자체로 | 24 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:62 | 불명 |
| E5-mistral-7b | 14.2 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:62 | 불명 |
| E5-mistral-7b GB, NV-Embed-v2 | 15.6 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:62 | 불명 |
| GB, NV-Embed-v2 GB, Qwen3-Embedding-8B | 15.13 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:62 | 불명 |
| "NV-Embed-v2 7.8B | 15.6 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:62 | 불명 |
| "NV-Embed-v2 7.8B GB | 7.8 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:62 | 불명 |
| "NV-Embed-v2 7.8B GB GB | 17.5 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:62 | 불명 |
| 7.8B GB GB GB | 24 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:62 | 불명 |
| 쿼리당 연산이 임베딩의 약 | 830 | 배 | 50 candidates × 512 tokens | docs/research/16gb-agents/B13-alternatives.md:63 | 불명 |
| 미상 | 16 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:65 | 불명 |
| 예산 배분 실무값은 가중치 | 14 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:65 | 불명 |
| 실무값은 가중치 GB KV | 3 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:65 | 불명 |
| GB KV GB 오버헤드 | 2 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:65 | 불명 |
| 미상 | 2 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:65 | 불명 |
| "On a | 16 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:65 | 불명 |
| I budget like this | 14 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:65 | 불명 |
| this: GB for weights | 3 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:65 | 불명 |
| GB for KV cache | 2 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:65 | 불명 |
| X5. 실패 사례 | 16 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:67 | 불명 |
| 미상 | 16 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:71 | 불명 |
| 환경에서 라우팅 1회가 약 | 40 | 초 | 미상 | docs/research/16gb-agents/B13-alternatives.md:71 | 불명 |
| 걸려 WebSocket 이 끊겼다 | 40 | s | 미상 | docs/research/16gb-agents/B13-alternatives.md:71 | 불명 |
| question can take around | 40 | s | 미상 | docs/research/16gb-agents/B13-alternatives.md:71 | 불명 |
| 같은 사례에서 설치 용량이 | 25 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:72 | 불명 |
| 설치 용량이 GB 였다 | 25 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:72 | 불명 |
| "The | 25 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:72 | 불명 |
| 라우터가 | 40 | 초 | 미상 | docs/research/16gb-agents/B13-alternatives.md:74 | 불명 |
| 라우터가 너무 비싼 것이다 | 40 | s | 미상 | docs/research/16gb-agents/B13-alternatives.md:74 | 불명 |
| GPU | 10 | ms | 100 tok/s 대비 | docs/research/16gb-agents/B13-alternatives.md:75 | 불명 |
| GPU ms CPU | 10 | ms | 100 tok/s 대비 | docs/research/16gb-agents/B13-alternatives.md:75 | 불명 |
| GPU ms CPU ms | 50 | tok/s | 100 tok/s 대비 | docs/research/16gb-agents/B13-alternatives.md:75 | 불명 |
| ms CPU ms tok/s | 100 | tok/s | 100 tok/s 대비 | docs/research/16gb-agents/B13-alternatives.md:75 | 불명 |
| of a token takes | 10 | ms | 100 tok/s 대비 | docs/research/16gb-agents/B13-alternatives.md:75 | 불명 |
| the CPU part another | 10 | ms | 100 tok/s 대비 | docs/research/16gb-agents/B13-alternatives.md:75 | 불명 |
| 떨어진 레이어는 GPU 레이어보다 | 20 | 배 | 미상 | docs/research/16gb-agents/B13-alternatives.md:76 | 불명 |
| 결과적으로 | 10 | tok/s | 미상 | docs/research/16gb-agents/B13-alternatives.md:76 | 불명 |
| k 컨텍스트에서 KV | 4 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:77 | 불명 |
| 개 아키텍처를 | 16 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:106 | 인용 |
| 가중치 | 12.05 | GiB | VRAM 초과 | docs/research/16gb-agents/B13-alternatives.md:110 | 불명 |
| 가중치 GiB(4.5-bit) 8k KV | 3.88 | GiB | VRAM 초과 | docs/research/16gb-agents/B13-alternatives.md:110 | 불명 |
| 8k KV GiB(4모델 합) | 16 | GB | VRAM 초과 | docs/research/16gb-agents/B13-alternatives.md:110 | 불명 |
| KV GiB(4모델 합) 16GB( | 14.65 | GiB | VRAM 초과 | docs/research/16gb-agents/B13-alternatives.md:110 | 불명 |
| 16GB(14.65 GiB 가용) 불가 | 15.92 | GiB | VRAM 초과 | docs/research/16gb-agents/B13-alternatives.md:110 | 불명 |
| 가중치 | 7.34 | GiB | S4 | docs/research/16gb-agents/B13-alternatives.md:111 | 불명 |
| 가중치 GiB, 8k KV | 1.25 | GiB | S4 | docs/research/16gb-agents/B13-alternatives.md:111 | 불명 |
| GiB, 8k KV GiB | 16 | GB | S4 | docs/research/16gb-agents/B13-alternatives.md:111 | 불명 |
| 가중치 | 4.19 | GiB | 16GB 최적 | docs/research/16gb-agents/B13-alternatives.md:112 | 불명 |
| 가중치 GiB, 8k KV | 1.1 | GiB | 16GB 최적 | docs/research/16gb-agents/B13-alternatives.md:112 | 불명 |
| KV GiB(36 layers 가정) | 16 | GB | 16GB 최적 | docs/research/16gb-agents/B13-alternatives.md:112 | 불명 |
| 채택** | 16 | GB | 16GB 최적 | docs/research/16gb-agents/B13-alternatives.md:112 | 불명 |
| D. | 48 | GB | 32B, 64 layers 가정 | docs/research/16gb-agents/B13-alternatives.md:113 | 불명 |
| 가능·최고 품질, 8k KV | 2 | GiB | 32B, 64 layers 가정 | docs/research/16gb-agents/B13-alternatives.md:113 | 불명 |
| GiB(32B, layers 가정), 가중치 | 16.76 | GiB | 32B, 64 layers 가정 | docs/research/16gb-agents/B13-alternatives.md:113 | 불명 |
| RTX (중고) | 24 | GB | 중고 | docs/research/16gb-agents/B13-alternatives.md:119 | 불명 |
| 최저 $/GB, 대역폭 | 936 | GB | 중고 | docs/research/16gb-agents/B13-alternatives.md:119 | 불명 |
| RTX (중고) | 24 | GB | 중고 | docs/research/16gb-agents/B13-alternatives.md:120 | 불명 |
| 대역폭 | 1008 | GB | 중고 | docs/research/16gb-agents/B13-alternatives.md:120 | 불명 |
| RTX | 32 | GB | MSRP $1,999 | docs/research/16gb-agents/B13-alternatives.md:121 | 불명 |
| 대역폭 | 1792 | GB | MSRP $1,999 | docs/research/16gb-agents/B13-alternatives.md:121 | 불명 |
| RTX A6000 (중고) | 48 | GB | 중고 | docs/research/16gb-agents/B13-alternatives.md:122 | 불명 |
| 단일 슬롯 | 48 | GB | 중고 | docs/research/16gb-agents/B13-alternatives.md:122 | 불명 |
| RTX | 48 | GB | S10 | docs/research/16gb-agents/B13-alternatives.md:123 | 불명 |
| 최저가 | 48 | GB | S10 | docs/research/16gb-agents/B13-alternatives.md:123 | 불명 |
| 최저가 48GB, 슬롯·PSU | 2 | 배 | S10 | docs/research/16gb-agents/B13-alternatives.md:123 | 불명 |
| 라우팅은 토큰당 비용을 로 | 7.1 | 배 | 실측 | docs/research/16gb-agents/B13-alternatives.md:127 | 실측 |
| 로 7.1배 올린다 [S4]. | 16 | GB | 실측 | docs/research/16gb-agents/B13-alternatives.md:127 | 실측 |
| 4개 모델을 상주시킬 VRAM( | 15.92 | GiB | 실측 | docs/research/16gb-agents/B13-alternatives.md:127 | 실측 |
| 하루 3M 토큰 규모에서 | 78 | % | S7 | docs/research/16gb-agents/B13-alternatives.md:129 | 인용 |
| 3M 토큰 규모에서 로컬 | 22 | % | S7 | docs/research/16gb-agents/B13-alternatives.md:129 | 인용 |
| 로컬 프런티어는 월 같은 | 78 | % | S7 | docs/research/16gb-agents/B13-alternatives.md:129 | 인용 |
| 보내면 이다 로컬 쪽이 | 92.9 | % | S7 | docs/research/16gb-agents/B13-alternatives.md:129 | 인용 |
| 한정된다 [S7]. 이 보고서의 | 16 | GB | S7 | docs/research/16gb-agents/B13-alternatives.md:129 | 인용 |
| 무조건 이득이다."** 조건부로만 참이다. | 48 | GB | 실측 계산 | docs/research/16gb-agents/B13-alternatives.md:131 | 실측 |
| 추가 는 시니어 엔지니어 | 18.6 | 시간 | 실측 계산 | docs/research/16gb-agents/B13-alternatives.md:131 | 실측 |
| 엔지니어 18.6시간과 등가다(실측 계산). | 16 | GB | 실측 계산 | docs/research/16gb-agents/B13-alternatives.md:131 | 실측 |
| 겪는 실패(부분 오프로드로 처리량 | 50 | % | 실측 계산 | docs/research/16gb-agents/B13-alternatives.md:131 | 실측 |
| 손실 [S18], CPU 레이어 | 20 | 배 | 실측 계산 | docs/research/16gb-agents/B13-alternatives.md:131 | 실측 |
| 지연 [S19], 8k KV | 4 | GB | 실측 계산 | docs/research/16gb-agents/B13-alternatives.md:131 | 실측 |
| 로 인한 OOM [S17])를 | 18.6 | 시간 | 실측 계산 | docs/research/16gb-agents/B13-alternatives.md:131 | 실측 |
| 실행한 호스트(Windows RTX Ti | 16 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:135 | 불명 |
| NVIDIA GeForce RTX Ti | 16311 | MiB | 미상 | docs/research/16gb-agents/B13-alternatives.md:141 | 불명 |
| GeForce RTX Ti, MiB | 1047 | MiB | 미상 | docs/research/16gb-agents/B13-alternatives.md:141 | 불명 |
| RTX Ti, MiB, MiB | 15004 | MiB | 미상 | docs/research/16gb-agents/B13-alternatives.md:141 | 불명 |
| 총 | 16311 | MiB | =14.65 GiB | docs/research/16gb-agents/B13-alternatives.md:144 | 계산 |
| 총 MiB, 유휴 사용 | 1047 | MiB | =14.65 GiB | docs/research/16gb-agents/B13-alternatives.md:144 | 계산 |
| 유휴 사용 MiB, 가용 | 15004 | MiB | =14.65 GiB | docs/research/16gb-agents/B13-alternatives.md:144 | 계산 |
| 사용 MiB, 가용 MiB( | 14.65 | GiB | =14.65 GiB | docs/research/16gb-agents/B13-alternatives.md:144 | 계산 |
| 예산 계산은 이 아니라 | 14.65 | GiB | =14.65 GiB | docs/research/16gb-agents/B13-alternatives.md:144 | 계산 |
| B 14e9 | 7.88 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:162 | 불명 |
| B 14e9 GB | 7.34 | GiB | 미상 | docs/research/16gb-agents/B13-alternatives.md:162 | 불명 |
| B 3e9 | 1.69 | GB | ×3 = 4.71 GiB | docs/research/16gb-agents/B13-alternatives.md:163 | 불명 |
| B 3e9 GB | 1.57 | GiB | ×3 = 4.71 GiB | docs/research/16gb-agents/B13-alternatives.md:163 | 불명 |
| B 3e9 GB GiB | 4.71 | GiB | ×3 = 4.71 GiB | docs/research/16gb-agents/B13-alternatives.md:163 | 불명 |
| 가중치 합계 | 12.05 | GiB | 미상 | docs/research/16gb-agents/B13-alternatives.md:164 | 불명 |
| B: KiB | 1.25 | GiB | 미상 | docs/research/16gb-agents/B13-alternatives.md:170 | 불명 |
| B×3: KiB | 2.63 | GiB | 미상 | docs/research/16gb-agents/B13-alternatives.md:171 | 불명 |
| KV 합계 | 3.88 | GiB | 미상 | docs/research/16gb-agents/B13-alternatives.md:172 | 불명 |
| 총계 | 15.92 | GiB | 미상 | docs/research/16gb-agents/B13-alternatives.md:173 | 불명 |
| 총계 GiB vs 가용 | 14.65 | GiB | 미상 | docs/research/16gb-agents/B13-alternatives.md:173 | 불명 |
| GiB vs 가용 GiB | 1.27 | GiB | 미상 | docs/research/16gb-agents/B13-alternatives.md:173 | 불명 |
| 동시 상주는 8k 컨텍스트에서 | 1.27 | GiB | S17 | docs/research/16gb-agents/B13-alternatives.md:176 | 불명 |
| 로 줄여도 KV 가 | 1.94 | GiB | S17 | docs/research/16gb-agents/B13-alternatives.md:176 | 불명 |
| 가 GiB 라 총 | 13.99 | GiB | S17 | docs/research/16gb-agents/B13-alternatives.md:176 | 불명 |
| 겨우 들어오지만, 런타임 오버헤드 | 2 | GB | S17 | docs/research/16gb-agents/B13-alternatives.md:176 | 불명 |
| 해석: 4090→A6000 추가 | 18.6 | 시간 | A6000 | docs/research/16gb-agents/B13-alternatives.md:192 | 불명 |
| 4090→A6000 추가 18.6시간, 추가 | 9.9 | 시간 | A6000 | docs/research/16gb-agents/B13-alternatives.md:192 | 불명 |
| 18.6시간, 추가 9.9시간, 으로 | 48 | GB | A6000 | docs/research/16gb-agents/B13-alternatives.md:192 | 불명 |
| 만들면 $/GB 즉 **같은 | 48 | GB | A6000 | docs/research/16gb-agents/B13-alternatives.md:192 | 불명 |
| 미상 | 78 | % | S7 | docs/research/16gb-agents/B13-alternatives.md:201 | 계산 |
| 저가 클라우드 대비 월 | 48.1 | % | S7 | docs/research/16gb-agents/B13-alternatives.md:201 | 계산 |
| 값으로 계산. (S7 은 | 50 | % | S7 | docs/research/16gb-agents/B13-alternatives.md:201 | 계산 |
| 실거래 과 호가 이 | 46 | % | verified sold | docs/research/16gb-agents/B13-alternatives.md:206 | 불명 |
| MSRP 와 실판매 호가가 | 3.5 | 배 | verified sold | docs/research/16gb-agents/B13-alternatives.md:206 | 불명 |
| 단가를 쓰면 X3 의 | 18.6 | 시간 | 카드가 − 현재카드가 | docs/research/16gb-agents/B13-alternatives.md:207 | 계산 |
| 재계산한다. 판정 기준: 총계가 | 14.65 | GiB | 미상 | docs/research/16gb-agents/B13-alternatives.md:213 | 계산 |
| ps` 또는 `nvidia-smi` 에서 | 100 | % | tok/s | docs/research/16gb-agents/B13-alternatives.md:214 | 실측 |
| 피크를 측정하고, M4 의 | 2.3 | GB | 미상 | docs/research/16gb-agents/B13-alternatives.md:215 | 실측 |
| 기준: 실측 피크가 가정의 | 20 | % | 미상 | docs/research/16gb-agents/B13-alternatives.md:215 | 실측 |
| 판정 기준: 앙상블이 정확도 | 5 | % | 미상 | docs/research/16gb-agents/B13-alternatives.md:216 | 불명 |
| 정확도 +5%p 이상이면서 지연 | 2 | 배 | 미상 | docs/research/16gb-agents/B13-alternatives.md:216 | 불명 |
| 수집한다. 판정 기준: 승급률 | 30 | % | 미상 | docs/research/16gb-agents/B13-alternatives.md:217 | 실측 |
| 이하이면 X2 하이브리드 유지 | 70 | % | 미상 | docs/research/16gb-agents/B13-alternatives.md:217 | 실측 |

### docs/research/16gb-agents/B14-decision.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| B14. 결정 | 16 | GB | 미상 | docs/research/16gb-agents/B14-decision.md:1 | 불명 |
| 모두 "Windows RTX Ti | 16 | GB | B14-S9 | docs/research/16gb-agents/B14-decision.md:13 | 실측 |
| 근거는 실측 가용 VRAM | 15004 | MiB | B14-S9 | docs/research/16gb-agents/B14-decision.md:13 | 실측 |
| 디코드 대역 상한은 합계 | 89.1 | tok/s | 40,960 ÷ 5 | docs/research/16gb-agents/B14-decision.md:18 | 불명 |
| 합계 tok/s 이므로 스트림당 | 17.8 | tok/s | 40,960 ÷ 5 | docs/research/16gb-agents/B14-decision.md:18 | 불명 |
| 이므로 스트림당 tok/s ITL | 56.1 | ms | 40,960 ÷ 5 | docs/research/16gb-agents/B14-decision.md:18 | 불명 |
| 이는 균형 합격선 ITL | 60 | ms | 40,960 ÷ 5 | docs/research/16gb-agents/B14-decision.md:18 | 불명 |
| 합격선 ITL ms 안에 | 3.9 | ms | 40,960 ÷ 5 | docs/research/16gb-agents/B14-decision.md:18 | 불명 |
| W $0.1337/kWh **$0.0241/GPU·h**, 하루 | 8 | 시간 | B14-S11 | docs/research/16gb-agents/B14-decision.md:19 | 계산 |
| 때 t/s t/s, VRAM | 15.9 | GB | B04 U5 | docs/research/16gb-agents/B14-decision.md:20 | 실측 |
| t/s t/s, VRAM GB | 18 | GB | B04 U5 | docs/research/16gb-agents/B14-decision.md:20 | 실측 |
| 모드가 공개 설정 [B14-S7] | 16 | 토큰 | B14-S2 | docs/research/16gb-agents/B14-decision.md:25 | 불명 |
| 컨텍스트에서 `max_num_seqs` 상한 **9**(KV | 9354 | MiB | KV 9,354 MiB ÷ 8,192×131,072 B = 9.13 | docs/research/16gb-agents/B14-decision.md:26 | 불명 |
| 구조적으로 이다 KV 풀 | 9185.1 | MiB | 1,024 MiB | docs/research/16gb-agents/B14-decision.md:27 | 계산 |
| G` 로 계산되므로 G( | 1024 | MiB | 1,024 MiB | docs/research/16gb-agents/B14-decision.md:27 | 계산 |
| 계산되므로 G(1,024 MiB) 가정이 | 512 | MiB | 1,024 MiB | docs/research/16gb-agents/B14-decision.md:27 | 계산 |
| 에서는 4B 모델도 KV | 5.62 | GiB | 8B/L40S 134 s 측정, 이 카드 미측정 | docs/research/16gb-agents/B14-decision.md:28 | 실측 |
| token 재계산 5스트림 풀의 | 62.7 | % | 8B/L40S 134 s 측정, 이 카드 미측정 | docs/research/16gb-agents/B14-decision.md:28 | 실측 |
| 된다. (iv) 콜드 스타트가 | 90 | s | 8B/L40S 134 s 측정, 이 카드 미측정 | docs/research/16gb-agents/B14-decision.md:28 | 실측 |
| 예산을 넘길 수 있다(8B/L40S | 134 | s | 8B/L40S 134 s 측정, 이 카드 미측정 | docs/research/16gb-agents/B14-decision.md:28 | 실측 |
| 동시성.** 측정된 것은 batch | 46.2 | tok/s | 13.13 GiB | docs/research/16gb-agents/B14-decision.md:34 | 실측 |
| batch tok/s**(전통 레이어 분할 | 16.1 | tok/s | 13.13 GiB | docs/research/16gb-agents/B14-decision.md:34 | 실측 |
| 레이어 분할 tok/s 의 | 2.87 | 배 | 13.13 GiB | docs/research/16gb-agents/B14-decision.md:34 | 실측 |
| 가 문제가 된다: KiB/token | 3.75 | GiB | 13.13 GiB | docs/research/16gb-agents/B14-decision.md:34 | 실측 |
| 오프로드 상태의 VRAM 점유가 | 14.1 | GB | 13.13 GiB | docs/research/16gb-agents/B14-decision.md:34 | 실측 |
| 상태의 VRAM 점유가 GB( | 13.13 | GiB | 13.13 GiB | docs/research/16gb-agents/B14-decision.md:34 | 실측 |
| 점유가 GB(13.13 GiB)이므로 합계 | 16.88 | GiB | 13.13 GiB | docs/research/16gb-agents/B14-decision.md:34 | 실측 |
| 합계 GiB 로 가용 | 14.65 | GiB | 13.13 GiB | docs/research/16gb-agents/B14-decision.md:34 | 실측 |
| 로 가용 GiB 를 | 2.23 | GiB | 13.13 GiB | docs/research/16gb-agents/B14-decision.md:34 | 실측 |
| 와 같으나 prefill 이 | 1890 | tok/s | B14-S3 | docs/research/16gb-agents/B14-decision.md:35 | 불명 |
| 보다 길고, 호스트 RAM | 6.2 | GB | B14-S3 | docs/research/16gb-agents/B14-decision.md:35 | 불명 |
| 크래시 없이 prefill 이 | 128 | tok/s | iii | docs/research/16gb-agents/B14-decision.md:36 | 불명 |
| prefill 이 tok/s 로 | 2.5 | 배 | iii | docs/research/16gb-agents/B14-decision.md:36 | 불명 |
| TTFT p95 | 2000 | ms | 프롬프트 40K 이하, 캐시 적중 | docs/research/16gb-agents/B14-decision.md:45 | 불명 |
| A: 32K 캐시 적중 | 304 | ms | 프롬프트 40K 이하, 캐시 적중 | docs/research/16gb-agents/B14-decision.md:45 | 불명 |
| 이력 [B14-S10]. C: prefill | 1890 | tok/s | 프롬프트 40K 이하, 캐시 적중 | docs/research/16gb-agents/B14-decision.md:45 | 불명 |
| tok/s 로 8K 만 | 4.3 | s | 프롬프트 40K 이하, 캐시 적중 | docs/research/16gb-agents/B14-decision.md:45 | 불명 |
| ITL p95 | 60 | ms | B14-S9 | docs/research/16gb-agents/B14-decision.md:46 | 실측 |
| A·B | 17.8 | tok/s | B14-S9 | docs/research/16gb-agents/B14-decision.md:46 | 실측 |
| A·B: tok/s | 56.1 | ms | B14-S9 | docs/research/16gb-agents/B14-decision.md:46 | 실측 |
| B: `max_num_seqs C: KV | 2.23 | GiB | 미상 | docs/research/16gb-agents/B14-decision.md:47 | 불명 |
| VRAM 예산 | 14.65 | GiB | 여유 3.34 | docs/research/16gb-agents/B14-decision.md:49 | 불명 |
| A | 11.31 | GiB | 여유 3.34 | docs/research/16gb-agents/B14-decision.md:49 | 불명 |
| A: GiB(여유 B | 14.65 | GiB | 여유 3.34 | docs/research/16gb-agents/B14-decision.md:49 | 불명 |
| GiB 로 여유 C | 16.88 | GiB | 여유 3.34 | docs/research/16gb-agents/B14-decision.md:49 | 불명 |
| 툴콜 스키마 유효율 | 99.9 | % | B14-S1 | docs/research/16gb-agents/B14-decision.md:50 | 불명 |
| xgrammar 백엔드, 제약 시 | 100 | % | B14-S1 | docs/research/16gb-agents/B14-decision.md:50 | 불명 |
| MTTR p95 | 90 | s | 타 GPU | docs/research/16gb-agents/B14-decision.md:51 | 실측 |
| 미측정. B: 콜드 스타트 | 134 | s | 타 GPU | docs/research/16gb-agents/B14-decision.md:51 | 실측 |
| 대부분 K5(VRAM 여유 대 | 3.34 | GiB | 콜드 스타트 | docs/research/16gb-agents/B14-decision.md:55 | 불명 |
| 합격선을 실제로 만족하는가" 를 | 20 | 분 | 워밍업 제외 → 캐시 초기화 → 동시성 고정 → P95 판정 | docs/research/16gb-agents/B14-decision.md:59 | 실측 |
| 새 기준:** | 20 | 분 | 미상 | docs/research/16gb-agents/B14-decision.md:61 | 인용 |
| 가 응답할 때까지 최대 | 120 | 초 | 미상 | docs/research/16gb-agents/B14-decision.md:84 | 불명 |
| echo FAILED: /slots 무응답 | 120 | 초 | 미상 | docs/research/16gb-agents/B14-decision.md:91 | 실측 |
| 종료 처리 서버를 내리고 | 10 | 초 | 성공 기준 4 | docs/research/16gb-agents/B14-decision.md:115 | 불명 |
| 부하 | 10 | 초 | 성공 기준 5 | docs/research/16gb-agents/B14-decision.md:136 | 인용 |
| 소요.** 다운로드를 제외하고 기동 | 2 | 분 | 미해결 U4 | docs/research/16gb-agents/B14-decision.md:158 | 실측 |
| 20요청 3회 반복 측정 | 15 | 분 | 미해결 U4 | docs/research/16gb-agents/B14-decision.md:158 | 실측 |
| 반복 측정 15분 **약 | 20 | 분 | 미해결 U4 | docs/research/16gb-agents/B14-decision.md:158 | 실측 |
| OOM 0건, ITL p95 | 60 | ms | = 스트림당 ≥ 16.7 tok/s | docs/research/16gb-agents/B14-decision.md:159 | 불명 |
| ITL p95 ms(= 스트림당 | 16.7 | tok/s | = 스트림당 ≥ 16.7 tok/s | docs/research/16gb-agents/B14-decision.md:159 | 불명 |
| 스트림당 tok/s), TTFT p95 | 2000 | ms | = 스트림당 ≥ 16.7 tok/s | docs/research/16gb-agents/B14-decision.md:159 | 불명 |
| p95 ms, 부하 종료 | 10 | s | = 스트림당 ≥ 16.7 tok/s | docs/research/16gb-agents/B14-decision.md:159 | 불명 |
| 종료 s 후 `memory.free` | 1024 | MiB | = 스트림당 ≥ 16.7 tok/s | docs/research/16gb-agents/B14-decision.md:159 | 불명 |
| 툴콜 100건의 스키마 유효율 | 100 | % | = 스트림당 ≥ 16.7 tok/s | docs/research/16gb-agents/B14-decision.md:159 | 불명 |
| 디코드 천장은 대역폭에서 나온다 | 448 | GB | 미상 | docs/research/16gb-agents/B14-decision.md:168 | 불명 |
| GB/s | 5.0278 | GB | 미상 | docs/research/16gb-agents/B14-decision.md:168 | 불명 |
| GB/s GB | 89.1 | tok/s | 미상 | docs/research/16gb-agents/B14-decision.md:168 | 불명 |
| "decode_ceiling BW W | 448 | GB | 미상 | docs/research/16gb-agents/B14-decision.md:168 | 불명 |
| "decode_ceiling BW W GB/s | 5.0278 | GB | 미상 | docs/research/16gb-agents/B14-decision.md:168 | 불명 |
| 미상 | 16 | GB | 미상 | docs/research/16gb-agents/B14-decision.md:170 | 불명 |
| 가용 VRAM 은 명목의 | 91.6 | % | 미상 | docs/research/16gb-agents/B14-decision.md:170 | 불명 |
| VRAM 은 명목의 다 | 16311 | MiB | 미상 | docs/research/16gb-agents/B14-decision.md:170 | 불명 |
| MiB 중 | 15004 | MiB | 미상 | docs/research/16gb-agents/B14-decision.md:170 | 불명 |
| "NVIDIA GeForce RTX Ti | 16311 | MiB | 미상 | docs/research/16gb-agents/B14-decision.md:170 | 불명 |
| GeForce RTX Ti, MiB | 1047 | MiB | 미상 | docs/research/16gb-agents/B14-decision.md:170 | 불명 |
| RTX Ti, MiB, MiB | 15004 | MiB | 미상 | docs/research/16gb-agents/B14-decision.md:170 | 불명 |
| B | 4794.9 | MiB | calc 입력값 표 | docs/research/16gb-agents/B14-decision.md:171 | 계산 |
| B | 4794.9 | MiB | calc 입력값 표 | docs/research/16gb-agents/B14-decision.md:171 | 계산 |
| 오프로드 시 Ti decode | 46.2 | tok/s | 16GB · 448 GB/s | docs/research/16gb-agents/B14-decision.md:175 | 불명 |
| "RTX Ti | 16 | GB | 16GB · 448 GB/s | docs/research/16gb-agents/B14-decision.md:175 | 불명 |
| "RTX Ti (16GB | 448 | GB | 16GB · 448 GB/s | docs/research/16gb-agents/B14-decision.md:175 | 불명 |
| "RTX Ti (16GB GB/s) | 46.2 | tok/s | 16GB · 448 GB/s | docs/research/16gb-agents/B14-decision.md:175 | 불명 |
| vLLM 기본 설정은 | 16 | GB | 4.89 GiB | docs/research/16gb-agents/B14-decision.md:176 | 불명 |
| KV | 5.62 | GiB | 4.89 GiB | docs/research/16gb-agents/B14-decision.md:176 | 불명 |
| KV GiB 필요 | 4.89 | GiB | 4.89 GiB | docs/research/16gb-agents/B14-decision.md:176 | 불명 |
| 미상 | 5.62 | GiB | 4.89 GiB | docs/research/16gb-agents/B14-decision.md:176 | 불명 |
| available KV cache memory | 4.89 | GiB | 4.89 GiB | docs/research/16gb-agents/B14-decision.md:176 | 불명 |
| 공개 통용치는 ITL p95 | 50 | ms | 미상 | docs/research/16gb-agents/B14-decision.md:180 | 불명 |
| ITL p95 ms 다 | 50 | ms | 미상 | docs/research/16gb-agents/B14-decision.md:180 | 불명 |
| "p95 ITL | 50 | ms | 미상 | docs/research/16gb-agents/B14-decision.md:180 | 불명 |
| B/token 64k 에서 | 6 | GiB | 미상 | docs/research/16gb-agents/B14-decision.md:181 | 불명 |
| B/token | 6 | GiB | 미상 | docs/research/16gb-agents/B14-decision.md:181 | 불명 |
| 64k FP8 KV 는 | 16 | GB | 미상 | docs/research/16gb-agents/B14-decision.md:182 | 불명 |
| 16GB 예산 안에 들어온다 | 7.667 | GiB | 미상 | docs/research/16gb-agents/B14-decision.md:182 | 불명 |
| GiB, 잔여 | 6.333 | GiB | 미상 | docs/research/16gb-agents/B14-decision.md:182 | 불명 |
| 미상 | 7.667 | GiB | 미상 | docs/research/16gb-agents/B14-decision.md:182 | 불명 |
| GiB, 잔여 | 6.333 | GiB | 미상 | docs/research/16gb-agents/B14-decision.md:182 | 불명 |
| 이 보고서 고유 주제( | 16 | GB | Qwen3-8B GGUF | docs/research/16gb-agents/B14-decision.md:204 | 실측 |
| 자료는 S1(llama.cpp 서버 인자표)·S3( | 16 | GB | Qwen3-8B GGUF | docs/research/16gb-agents/B14-decision.md:204 | 실측 |
| 가중치 | 12.05 | GiB | 0.077 | docs/research/16gb-agents/B14-decision.md:214 | 불명 |
| 가중치 GiB 8k KV | 3.88 | GiB | 0.077 | docs/research/16gb-agents/B14-decision.md:214 | 불명 |
| GiB 8k KV GiB | 15.92 | GiB | 0.077 | docs/research/16gb-agents/B14-decision.md:214 | 불명 |
| GiB GiB 로 가용 | 14.65 | GiB | 0.077 | docs/research/16gb-agents/B14-decision.md:214 | 불명 |
| 로 가용 GiB 대비 | 1.27 | GiB | 0.077 | docs/research/16gb-agents/B14-decision.md:214 | 불명 |
| GiB 초과, 토큰당 비용이 | 7.1 | 배 | 0.077 | docs/research/16gb-agents/B14-decision.md:214 | 불명 |
| 하루 3M 토큰에서 | 78 | % | 저가 클라우드 $121.21/월 | docs/research/16gb-agents/B14-decision.md:215 | 불명 |
| 워크로드는 손익분기의 수준이라 로컬이 | 48.1 | % | 저가 클라우드 $121.21/월 | docs/research/16gb-agents/B14-decision.md:215 | 불명 |
| 미상 | 48 | GB | 조건부 | docs/research/16gb-agents/B14-decision.md:216 | 불명 |
| 중고 대비 차액 시니어 | 18.6 | 시간 | 조건부 | docs/research/16gb-agents/B14-decision.md:216 | 불명 |
| 지금 결정을 막지 않음 | 16 | GB | 조건부 | docs/research/16gb-agents/B14-decision.md:216 | 불명 |
| 막지 않음, 16GB 디버깅이 | 18.6 | 시간 | 조건부 | docs/research/16gb-agents/B14-decision.md:216 | 불명 |
| 검색 2종 | 2.3 | GB | 2차 실험 | docs/research/16gb-agents/B14-decision.md:217 | 불명 |
| 2종 GB, 4bit 8B( | 4.68 | GiB | 2차 실험 | docs/research/16gb-agents/B14-decision.md:217 | 불명 |
| 4bit 8B(4.68 GiB) 검색 | 2.3 | GB | 2차 실험 | docs/research/16gb-agents/B14-decision.md:217 | 불명 |
| 8B(4.68 GiB) 검색 GB | 6.98 | GiB | 2차 실험 | docs/research/16gb-agents/B14-decision.md:217 | 불명 |
| B bf16( | 16.4 | GB | 2차 실험 | docs/research/16gb-agents/B14-decision.md:217 | 불명 |
| GB)과 함께면 KV 이전에 | 19 | GB | 2차 실험 | docs/research/16gb-agents/B14-decision.md:217 | 불명 |
| GB, 5스트림 KV 예산을 | 2.3 | GiB | 2차 실험 | docs/research/16gb-agents/B14-decision.md:217 | 불명 |
| F-2. "5스트림이면 처리량이 | 5 | 배 | 미상 | docs/research/16gb-agents/B14-decision.md:228 | 불명 |
| 대역폭에 묶여 합계 상한이 | 89.1 | tok/s | K2 | docs/research/16gb-agents/B14-decision.md:229 | 실측 |
| 도 5스트림 총 완료 | 76.1 | 분 | K2 | docs/research/16gb-agents/B14-decision.md:229 | 실측 |
| 완료 76.1분 1스트림 직렬 | 76 | 분 | K2 | docs/research/16gb-agents/B14-decision.md:229 | 실측 |
| F-3. "VRAM 여유 | 3.34 | GiB | 미상 | docs/research/16gb-agents/B14-decision.md:231 | 불명 |
| A 후보의 | 11.31 | GiB | `memory.free` ≥ 1,024 MiB | docs/research/16gb-agents/B14-decision.md:232 | 불명 |
| 후보의 GiB 는 `G | 1024 | MiB | `memory.free` ≥ 1,024 MiB | docs/research/16gb-agents/B14-decision.md:232 | 불명 |
| 가정을 포함한다. 이 가정이 | 512 | MiB | `memory.free` ≥ 1,024 MiB | docs/research/16gb-agents/B14-decision.md:232 | 불명 |
| 자릿수로 떨어뜨린다. 따라서 "여유 | 3.34 | GiB | `memory.free` ≥ 1,024 MiB | docs/research/16gb-agents/B14-decision.md:232 | 불명 |
| 여유**이며, D3 의 ④(`memory.free` | 1024 | MiB | `memory.free` ≥ 1,024 MiB | docs/research/16gb-agents/B14-decision.md:232 | 불명 |
| F-4. "ITL | 60 | ms | 미상 | docs/research/16gb-agents/B14-decision.md:234 | 불명 |
| 대화형 기준은 ITL p95 | 50 | ms | B14-S8 | docs/research/16gb-agents/B14-decision.md:235 | 계산 |
| p95 ms 이고 [B14-S8] | 16 | GB | B14-S8 | docs/research/16gb-agents/B14-decision.md:235 | 계산 |
| [B14-S8], 16GB 카드에서 2스트림조차 | 58.4 | ms | B14-S8 | docs/research/16gb-agents/B14-decision.md:235 | 계산 |
| 의 계산이다. 본 문서가 | 60 | ms | B14-S8 | docs/research/16gb-agents/B14-decision.md:235 | 계산 |
| 것이 아니라 **이 하드웨어에서 | 50 | ms | B14-S8 | docs/research/16gb-agents/B14-decision.md:235 | 계산 |
| B/token(Qwen3-8B, token, 5스트림, 대역 | 448 | GB | Qwen3-8B, 2·36·8·128·2 | docs/research/16gb-agents/B14-decision.md:277 | 불명 |
| [B14-S4 계열 스펙], G | 1024 | MiB | Qwen3-8B, 2·36·8·128·2 | docs/research/16gb-agents/B14-decision.md:277 | 불명 |
| G=1,024 MiB, MoE VRAM | 14.1 | GB | Qwen3-8B, 2·36·8·128·2 | docs/research/16gb-agents/B14-decision.md:277 | 불명 |
| `NVIDIA GeForce RTX Ti | 16311 | MiB | 미상 | docs/research/16gb-agents/B14-decision.md:280 | 실측 |
| GeForce RTX Ti, MiB | 1047 | MiB | 미상 | docs/research/16gb-agents/B14-decision.md:280 | 실측 |
| RTX Ti, MiB, MiB | 15004 | MiB | 미상 | docs/research/16gb-agents/B14-decision.md:280 | 실측 |
| 그대로 읽었다. M3 의 | 14.65 | GiB | 미상 | docs/research/16gb-agents/B14-decision.md:280 | 실측 |
| GiB` 기준은 이 파일의 | 15004 | MiB | 미상 | docs/research/16gb-agents/B14-decision.md:280 | 실측 |
| U2. ITL | 60 | ms | 미상 | docs/research/16gb-agents/B14-decision.md:293 | 불명 |
| 이유 | 17.8 | tok/s | 미상 | docs/research/16gb-agents/B14-decision.md:294 | 계산 |
| 나눈 값이고, 실효는 상한의 | 75 | % | 미상 | docs/research/16gb-agents/B14-decision.md:294 | 계산 |
| B06 calc 의 서술이다. | 55 | % | 미상 | docs/research/16gb-agents/B14-decision.md:294 | 계산 |
| calc 의 서술이다. 면 | 9.8 | tok/s | 미상 | docs/research/16gb-agents/B14-decision.md:294 | 계산 |
| 서술이다. 면 tok/s ITL | 102 | ms | 미상 | docs/research/16gb-agents/B14-decision.md:294 | 계산 |
| 계산은 Qwen3-8B 파일 크기 | 5.0278 | GB | 288 GB/s | docs/research/16gb-agents/B14-decision.md:299 | 실측 |
| 쓰지만, B01 이 인용한 | 16 | GB | 288 GB/s | docs/research/16gb-agents/B14-decision.md:299 | 실측 |
| 인용한 16GB 카드 실측( | 34.3 | tok/s | 288 GB/s | docs/research/16gb-agents/B14-decision.md:299 | 실측 |
| 실측(34.3 tok/s)은 RTX Ti( | 288 | GB | 288 GB/s | docs/research/16gb-agents/B14-decision.md:299 | 실측 |
| 같은 baseline 으로 쓰면 | 2 | 배 | 288 GB/s | docs/research/16gb-agents/B14-decision.md:299 | 실측 |
| 기준값을 만든다. 그 값이 | 89.1 | tok/s | 미상 | docs/research/16gb-agents/B14-decision.md:301 | 실측 |
| D3 의 예상 소요 | 20 | 분 | 151.0 + 372.9 | docs/research/16gb-agents/B14-decision.md:304 | 불명 |
| 다운로드를 제외한 값이다. 모델 | 4.68 | GiB | 151.0 + 372.9 | docs/research/16gb-agents/B14-decision.md:304 | 불명 |
| B 후보의 콜드 스타트가 | 90 | s | 미상 | docs/research/16gb-agents/B14-decision.md:308 | 불명 |
| 이유 | 134 | s | 448 GB/s, WDDM | docs/research/16gb-agents/B14-decision.md:309 | 실측 |
| 8B/L40S 측정이고, 이 카드( | 448 | GB | 448 GB/s, WDDM | docs/research/16gb-agents/B14-decision.md:309 | 실측 |
| ITL p95 | 60 | ms | 미상 | docs/research/16gb-agents/B14-decision.md:320 | 불명 |
| ms 이고 상한 달성률 | 70 | % | 미상 | docs/research/16gb-agents/B14-decision.md:320 | 불명 |
| 미상 | 89.1 | tok/s | 미상 | docs/research/16gb-agents/B14-decision.md:321 | 불명 |
| 중 free 를 6샘플( | 10 | 초 | 10초 간격, 총 60초 | docs/research/16gb-agents/B14-decision.md:322 | 불명 |
| 를 6샘플(10초 간격, 총 | 60 | 초 | 10초 간격, 총 60초 | docs/research/16gb-agents/B14-decision.md:322 | 불명 |
| 총 60초) 수집하고, 종료 | 10 | s | 10초 간격, 총 60초 | docs/research/16gb-agents/B14-decision.md:322 | 불명 |
| 종료 후 free | 1024 | MiB | 10초 간격, 총 60초 | docs/research/16gb-agents/B14-decision.md:322 | 불명 |
| 유효율 | 100 | % | 미상 | docs/research/16gb-agents/B14-decision.md:323 | 불명 |
| p95 가 A 의 | 1.2 | 배 | 미상 | docs/research/16gb-agents/B14-decision.md:324 | 불명 |
| 기동~`/health` | 200 | 시간 | 미상 | docs/research/16gb-agents/B14-decision.md:326 | 불명 |
| 중앙값 | 90 | s | 미상 | docs/research/16gb-agents/B14-decision.md:326 | 불명 |

### docs/research/16gb-agents/calc/concurrency.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| calc 동시 스트림 예산 | 16 | GB | 16GB 단일 GPU | docs/research/16gb-agents/calc/concurrency.md:1 | 계산 |
| `V_tot` | 16311 | MiB | RTX 5060 Ti | docs/research/16gb-agents/calc/concurrency.md:9 | 실측 |
| `V_used` | 1047 | MiB | 유휴 시 | docs/research/16gb-agents/calc/concurrency.md:10 | 계산 |
| `V_free` | 15004 | MiB | 미상 | docs/research/16gb-agents/calc/concurrency.md:11 | 계산 |
| B | 4794.9 | MiB | 미상 | docs/research/16gb-agents/calc/concurrency.md:12 | 계산 |
| `G` | 1024 | MiB | 가정값 | docs/research/16gb-agents/calc/concurrency.md:13 | 계산 |
| `BW` | 448 | GB | 미상 | docs/research/16gb-agents/calc/concurrency.md:17 | 계산 |
| 주지 않는다(S4). 이 값이 | 512 | MiB | 아래 식으로 계산 | docs/research/16gb-agents/calc/concurrency.md:19 | 실측 |
| MiB 틀리면 KV 풀은 | 512 | MiB | 아래 식으로 계산 | docs/research/16gb-agents/calc/concurrency.md:19 | 실측 |
| 미상 | 9185.1 | MiB | 미상 | docs/research/16gb-agents/calc/concurrency.md:26 | 계산 |
| B B B KiB | 2.25 | MiB | 미상 | docs/research/16gb-agents/calc/concurrency.md:32 | 계산 |
| blocks floor( | 9185.1 | MiB | 9,185.1 MiB / 2.25 MiB | docs/research/16gb-agents/calc/concurrency.md:33 | 계산 |
| blocks floor(9,185.1 MiB | 2.25 | MiB | 9,185.1 MiB / 2.25 MiB | docs/research/16gb-agents/calc/concurrency.md:33 | 계산 |
| slots_fp8 floor( | 9185.1 | MiB | 9,185.1 MiB / (72 KiB × 16 | docs/research/16gb-agents/calc/concurrency.md:35 | 계산 |
| S token (전체 풀의 | 9.4 | % | 전체 풀의 9.4 % | docs/research/16gb-agents/calc/concurrency.md:65 | 계산 |
| 활성 가중치 파일 전체( | 4795 | MiB | 4,795 MiB, dense 8B | docs/research/16gb-agents/calc/concurrency.md:73 | 계산 |
| decode_ceiling BW W | 448 | GB | 전 스트림 합계 | docs/research/16gb-agents/calc/concurrency.md:76 | 계산 |
| decode_ceiling BW W GB/s | 5.0278 | GB | 전 스트림 합계 | docs/research/16gb-agents/calc/concurrency.md:76 | 계산 |
| 실효는 보통 이 값의 | 75 | % | 대역폭 상한 계산이라는 성격상 이 비율은 별도 실측이 필요 — `미해결` 참조 | docs/research/16gb-agents/calc/concurrency.md:80 | 실측 |
| 이 재계산 1회는 풀의 | 62.7 | % | 13,062 | docs/research/16gb-agents/calc/concurrency.md:96 | 계산 |

### docs/research/16gb-agents/calc/kv-budget.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| KV cache 예산 계산 | 16 | GB | RTX 5060 Ti 16GB | docs/research/16gb-agents/calc/kv-budget.md:1 | 계산 |
| 급 GPU (RTX Ti | 16 | GB | RTX 5060 Ti 16GB | docs/research/16gb-agents/calc/kv-budget.md:1 | 계산 |
| 들어간다(K/V 분리 1회, 바이트 | 2 | 배 | K07 인용문 참조 | docs/research/16gb-agents/calc/kv-budget.md:33 | 인용 |
| KiB. 32k 토큰이면 B | 4 | GiB | 8B bf16 ≈ 16 GB | docs/research/16gb-agents/calc/kv-budget.md:78 | 계산 |
| 정확히 모델 가중치(8B bf16 | 16 | GB | 8B bf16 ≈ 16 GB | docs/research/16gb-agents/calc/kv-budget.md:78 | 계산 |
| (Qwen2.5-7B): B`. Llama-3.1-8B 대비 | 43.75 | % | 57,344 / 131,072 = 0.4375 | docs/research/16gb-agents/calc/kv-budget.md:80 | 계산 |
| 총 VRAM (`memory.total`) | 16311 | MiB | `memory.total` | docs/research/16gb-agents/calc/kv-budget.md:106 | 계산 |
| MiB | 15.93 | GiB | `memory.total` | docs/research/16gb-agents/calc/kv-budget.md:106 | 계산 |
| 드라이버 예약 (`Reserved`) | 261 | MiB | `Reserved` | docs/research/16gb-agents/calc/kv-budget.md:107 | 계산 |
| 유휴 사용 (`memory.used`) | 1047 | MiB | `memory.used` | docs/research/16gb-agents/calc/kv-budget.md:108 | 계산 |
| 미상 | 15004 | MiB | `memory.free` | docs/research/16gb-agents/calc/kv-budget.md:109 | 계산 |
| MiB | 14.65 | GiB | `memory.free` | docs/research/16gb-agents/calc/kv-budget.md:109 | 계산 |
| 명목 | 16 | GB | 15,004 / 16,384 | docs/research/16gb-agents/calc/kv-budget.md:110 | 계산 |
| 16GB 대비 가용 비율 | 91.6 | % | 15,004 / 16,384 | docs/research/16gb-agents/calc/kv-budget.md:110 | 계산 |
| `total used | 15264 | MiB | 261 MiB | docs/research/16gb-agents/calc/kv-budget.md:112 | 계산 |
| used MiB` 인데 `memory.free | 15004 | MiB | 261 MiB | docs/research/16gb-agents/calc/kv-budget.md:112 | 계산 |
| `memory.free MiB` 다. 차이 | 260 | MiB | 261 MiB | docs/research/16gb-agents/calc/kv-budget.md:112 | 계산 |
| 는 드라이버 예약 블록( | 261 | MiB | 261 MiB | docs/research/16gb-agents/calc/kv-budget.md:112 | 계산 |
| 블록(261 MiB)과 일치한다. 예산은 | 14.65 | GiB | 261 MiB | docs/research/16gb-agents/calc/kv-budget.md:112 | 계산 |
| 에이전트 32k 를 | 14.65 | GiB | 미상 | docs/research/16gb-agents/calc/kv-budget.md:114 | 계산 |
| 합계 | 14.65 | GiB | Q4 | docs/research/16gb-agents/calc/kv-budget.md:116 | 계산 |
| 불가** | 10.65 | GiB | 10.65 GiB 초과 | docs/research/16gb-agents/calc/kv-budget.md:118 | 계산 |
| 불가** | 24.35 | GiB | 24.35 GiB 초과 | docs/research/16gb-agents/calc/kv-budget.md:120 | 계산 |
| 근사이며 실측이 아니다. 잔여가 | 0.4 | GiB | 미상 | docs/research/16gb-agents/calc/kv-budget.md:124 | 실측 |
| k 에이전트 1개 | 14.65 | GiB | 가중치 5 GiB 확보 | docs/research/16gb-agents/calc/kv-budget.md:128 | 계산 |
| GiB 에 KV만 | 10 | GiB | 가중치 5 GiB 확보 | docs/research/16gb-agents/calc/kv-budget.md:128 | 계산 |
| GiB(가중치 | 5 | GiB | 가중치 5 GiB 확보 | docs/research/16gb-agents/calc/kv-budget.md:128 | 계산 |
| KiB | 40 | GiB | 미상 | docs/research/16gb-agents/calc/kv-budget.md:144 | 계산 |
| KiB | 20 | GiB | 미상 | docs/research/16gb-agents/calc/kv-budget.md:145 | 계산 |
| GiB | 50 | % | 미상 | docs/research/16gb-agents/calc/kv-budget.md:145 | 계산 |
| KiB | 10 | GiB | 미상 | docs/research/16gb-agents/calc/kv-budget.md:146 | 계산 |
| GiB | 75 | % | 미상 | docs/research/16gb-agents/calc/kv-budget.md:146 | 계산 |
| 미상 | 50 | % | 바이트 수가 절반 | docs/research/16gb-agents/calc/kv-budget.md:148 | 계산 |
| 할당 손실** vLLM 은 | 16 | 토큰 | K09 | docs/research/16gb-agents/calc/kv-budget.md:156 | 계산 |
| 따라서 표의 값에 | 20 | % | 로컬 CUDA 런타임 부재, `measured/w02/toolchain.txt` | docs/research/16gb-agents/calc/kv-budget.md:161 | 실측 |
| 가용 VRAM | 15004 | MiB | 미상 | docs/research/16gb-agents/calc/kv-budget.md:174 | 계산 |
| MiB | 14.65 | GiB | 미상 | docs/research/16gb-agents/calc/kv-budget.md:174 | 계산 |
| Llama 5×32k | 20 | GiB | 미상 | docs/research/16gb-agents/calc/kv-budget.md:178 | 계산 |
| Llama 5×64k | 40 | GiB | 미상 | docs/research/16gb-agents/calc/kv-budget.md:179 | 계산 |
| Llama 5×128k | 80 | GiB | 미상 | docs/research/16gb-agents/calc/kv-budget.md:180 | 계산 |
| Qwen2.5-7B 5×32k | 8.75 | GiB | 미상 | docs/research/16gb-agents/calc/kv-budget.md:181 | 계산 |
| Qwen2.5-14B 5×128k | 120 | GiB | 미상 | docs/research/16gb-agents/calc/kv-budget.md:182 | 계산 |
| Mistral SWA 5×(모든 컨텍스트) | 2.5 | GiB | 모든 컨텍스트 | docs/research/16gb-agents/calc/kv-budget.md:183 | 계산 |
| DeepSeek-V2-Lite 5×128k | 18.984 | GiB | 미상 | docs/research/16gb-agents/calc/kv-budget.md:184 | 계산 |

### docs/research/16gb-agents/calc/quant-bytes.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| dense 30.5B MoE(Qwen3-30B-A3B 급). | 16 | GB | Qwen3-30B-A3B 급 | docs/research/16gb-agents/calc/quant-bytes.md:3 | 계산 |
| usable_vram_16gb | 14 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:13 | 계산 |
| usable_vram_16gb GiB | 16 | GB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:13 | 계산 |
| 16GB 카드에서 드라이버·데스크톱 몫 | 2 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:13 | 계산 |
| 가중치 GiB | 14 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:22 | 계산 |
| GiB 잔여 | 16 | GB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:22 | 계산 |
| 미상 | 10.33 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:24 | 계산 |
| 미상 | 9.52 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:25 | 계산 |
| 미상 | 8.65 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:26 | 계산 |
| 미상 | 7.07 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:27 | 계산 |
| 미상 | 7.48 | GiB | W8A8 | docs/research/16gb-agents/calc/quant-bytes.md:28 | 계산 |
| 미상 | 0.96 | GiB | 여유 없음 | docs/research/16gb-agents/calc/quant-bytes.md:29 | 계산 |
| 미상 | 6.67 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:30 | 계산 |
| 미상 | 5.04 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:31 | 계산 |
| 미상 | 3.3 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:32 | 계산 |
| 미상 | 0.15 | GiB | 사실상 불가 | docs/research/16gb-agents/calc/quant-bytes.md:33 | 계산 |
| 미상 | 0.96 | GiB | 여유 없음 | docs/research/16gb-agents/calc/quant-bytes.md:34 | 계산 |
| 미상 | 12.08 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:35 | 계산 |
| 미상 | 1.98 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:36 | 계산 |
| 미상 | 5.53 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:37 | 계산 |
| 미상 | 9.3 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:38 | 계산 |
| 미상 | 16.18 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:39 | 계산 |
| 미상 | 14.41 | GiB | W8A8 | docs/research/16gb-agents/calc/quant-bytes.md:40 | 계산 |
| 미상 | 42.81 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:41 | 계산 |
| 핵심 수치: 7B Q4_K_M | 3.667 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:43 | 계산 |
| 7B Q4_K_M GiB 는 | 14 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:43 | 계산 |
| GiB 는 GiB 중 | 26.2 | % | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:43 | 계산 |
| 만 쓴다. 14B Q4_K_M | 7.334 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:43 | 계산 |
| 14B Q4_K_M GiB 는 | 52.4 | % | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:43 | 계산 |
| 는 30.5B MoE Q4_K_M | 15.978 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:43 | 계산 |
| MoE Q4_K_M GiB 는 | 114 | % | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:43 | 계산 |
| 따라서 | 16 | GB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:44 | 계산 |
| Q4 급에서도 가중치만으로 이미 | 1.98 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:44 | 계산 |
| 미상 | 16 | GB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:65 | 계산 |
| 합계 GiB | 14 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:67 | 계산 |
| 읽는 법: 64k 컨텍스트에서 | 16 | GB | FP8 KV | docs/research/16gb-agents/calc/quant-bytes.md:80 | 계산 |
| 를 쓰면 KV 만 | 10 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:81 | 계산 |
| GiB 라 Q4 에서도 | 3.33 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:81 | 계산 |
| Q4_K_M | 3.938 | GB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:97 | 계산 |
| GB | 3.667 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:97 | 계산 |
| resid | 10.33 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:97 | 계산 |
| Q8_0 | 7.438 | GB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:98 | 계산 |
| GB | 6.927 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:98 | 계산 |
| resid | 7.07 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:98 | 계산 |
| Q4_K_M | 7.875 | GB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:99 | 계산 |
| GB | 7.334 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:99 | 계산 |
| resid | 6.67 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:99 | 계산 |
| Q8_0 | 14.875 | GB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:100 | 계산 |
| GB | 13.853 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:100 | 계산 |
| resid | 0.15 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:100 | 계산 |
| Q4_K_M | 17.156 | GB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:101 | 계산 |
| GB | 15.978 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:101 | 계산 |
| resid | 1.98 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:101 | 계산 |
| BF16 | 61 | GB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:102 | 계산 |
| GB | 56.811 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:102 | 계산 |
| resid | 42.81 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:102 | 계산 |
| k | 8 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:114 | 계산 |
| k=8.00 GiB | 8.59 | GB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:114 | 계산 |
| k | 9 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:115 | 계산 |
| k=9.00 GiB | 9.66 | GB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:115 | 계산 |
| k | 6 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:116 | 계산 |
| k=6.00 GiB | 6.44 | GB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:116 | 계산 |
| k | 3 | GiB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:117 | 계산 |
| k=3.00 GiB | 3.22 | GB | 미상 | docs/research/16gb-agents/calc/quant-bytes.md:117 | 계산 |
| 공개 Q4_K_M 파일은 B | 17.28 | GiB | S25 | docs/research/16gb-agents/calc/quant-bytes.md:136 | 실측 |
| 공칭 bpw 로 계산한 | 17.156 | GB | S25 | docs/research/16gb-agents/calc/quant-bytes.md:136 | 실측 |
| 계산한 GB 는 실측 | 18.557 | GB | S25 | docs/research/16gb-agents/calc/quant-bytes.md:136 | 실측 |
| 는 실측 GB 보다 | 1.4 | GB | S25 | docs/research/16gb-agents/calc/quant-bytes.md:136 | 실측 |

### docs/research/2026-11-speed/W01-engine.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| ctx slots RTX Ti | 16 | GB | 이미지 `vllm/vllm-openai:v0.11.0`, 릴리스 2025-10-02 | docs/research/2026-11-speed/W01-engine.md:3 | 불명 |
| baseline: TTFT | 21300 | ms | 미상 | docs/research/2026-11-speed/W01-engine.md:4 | 불명 |
| ms 단일 스트림 약 | 60 | tok/s | 미상 | docs/research/2026-11-speed/W01-engine.md:4 | 불명 |
| 약 tok/s 5동시 합산 | 59.2 | tok/s | 미상 | docs/research/2026-11-speed/W01-engine.md:4 | 불명 |
| tok/s 5동시 24k 합산 | 34.9 | tok/s | 미상 | docs/research/2026-11-speed/W01-engine.md:4 | 불명 |
| 컴파일(구현) | 47 | % | E016 | docs/research/2026-11-speed/W01-engine.md:21 | 인용 |
| 그래프·컴파일이 전면 꺼진 상태 | 30 | 분 | E016 | docs/research/2026-11-speed/W01-engine.md:21 | 인용 |
| 시작 | 15.3 | % | E016 | docs/research/2026-11-speed/W01-engine.md:21 | 인용 |
| 시작 | 25.005 | s | E016 | docs/research/2026-11-speed/W01-engine.md:21 | 인용 |
| 컴파일(구현) | 43 | % | E014 | docs/research/2026-11-speed/W01-engine.md:22 | 인용 |
| full cudagraph 지원 (E017) | 30 | 분 | E014 | docs/research/2026-11-speed/W01-engine.md:22 | 인용 |
| 컴파일(구현) | 47 | % | E017 | docs/research/2026-11-speed/W01-engine.md:23 | 인용 |
| eager 해제가 전제 (E008) | 30 | 분 | E017 | docs/research/2026-11-speed/W01-engine.md:23 | 인용 |
| 시작시간·메모리 증가 | 16 | GB | E017 | docs/research/2026-11-speed/W01-engine.md:23 | 인용 |
| 커널(이론) | 4.9 | % | E013 | docs/research/2026-11-speed/W01-engine.md:24 | 실측 |
| tok/s TPOT | 3 | % | E013 | docs/research/2026-11-speed/W01-engine.md:24 | 실측 |
| tok/s TPOT | 16.57 | ms | E013 | docs/research/2026-11-speed/W01-engine.md:24 | 실측 |
| 백엔드가 FLASH_ATTN 경로 (E013) | 2 | 시간 | E013 | docs/research/2026-11-speed/W01-engine.md:24 | 실측 |
| FULL 그래프 적용률 | 0 | % | 5→4 | docs/research/2026-11-speed/W01-engine.md:25 | 계산 |
| FULL 그래프 적용률 | 100 | % | 5→4 | docs/research/2026-11-speed/W01-engine.md:25 | 계산 |
| 없음, 4는 있음), ITL | 38 | % | 5→4 | docs/research/2026-11-speed/W01-engine.md:25 | 계산 |
| 적용가능 | 30 | 분 | 5→4 | docs/research/2026-11-speed/W01-engine.md:25 | 계산 |
| 동시성 | 20 | % | 5→4 | docs/research/2026-11-speed/W01-engine.md:25 | 계산 |
| 슬롯 | 60 | % | E001 | docs/research/2026-11-speed/W01-engine.md:26 | 계산 |
| KV 여유 확인 필요 | 1 | 시간 | E001 | docs/research/2026-11-speed/W01-engine.md:26 | 계산 |
| 배치 5의 FULL 적용률 | 0 | % | E017 | docs/research/2026-11-speed/W01-engine.md:27 | 계산 |
| 배치 5의 FULL 적용률 | 100 | % | E017 | docs/research/2026-11-speed/W01-engine.md:27 | 계산 |
| 내 허용 여부 미검증 | 2 | 시간 | E017 | docs/research/2026-11-speed/W01-engine.md:27 | 계산 |
| 미상 | 15 | % | E018 | docs/research/2026-11-speed/W01-engine.md:28 | 인용 |
| mp로 자동 전환 (E012) | 1 | 시간 | E018 | docs/research/2026-11-speed/W01-engine.md:28 | 인용 |
| TTFT | 75 | % | E019 | docs/research/2026-11-speed/W01-engine.md:29 | 계산 |
| 적용가능 | 30 | 분 | E019 | docs/research/2026-11-speed/W01-engine.md:29 | 계산 |
| ITL 악화, A100 TP4에서 | 2 | % | E019 | docs/research/2026-11-speed/W01-engine.md:29 | 계산 |
| 처리량 | 36 | % | 청크 12개 | docs/research/2026-11-speed/W01-engine.md:30 | 인용 |
| 처리량 +36%(A100 TP2 | 1438.49 | tok/s | 청크 12개 | docs/research/2026-11-speed/W01-engine.md:30 | 인용 |
| KV 수용 | 100 | % | E013 | docs/research/2026-11-speed/W01-engine.md:31 | 인용 |
| KV 수용 | 2 | x | E013 | docs/research/2026-11-speed/W01-engine.md:31 | 인용 |
| 적용가능 단 백엔드가 바뀜 | 1 | 시간 | E013 | docs/research/2026-11-speed/W01-engine.md:31 | 인용 |
| KV | 5.6 | % | 계산: 0.05/0.90 | docs/research/2026-11-speed/W01-engine.md:32 | 계산 |
| 적용가능 | 16 | GB | 계산: 0.05/0.90 | docs/research/2026-11-speed/W01-engine.md:32 | 계산 |
| 적용가능 16GB 중 약 | 0.8 | GB | 계산: 0.05/0.90 | docs/research/2026-11-speed/W01-engine.md:32 | 계산 |
| 중 약 0.8GB 추가 | 10 | 분 | 계산: 0.05/0.90 | docs/research/2026-11-speed/W01-engine.md:32 | 계산 |
| 호스트 | 4 | GiB | E001 | docs/research/2026-11-speed/W01-engine.md:33 | 계산 |
| 4GiB 회수, tok/s 변화 | 0 | % | E001 | docs/research/2026-11-speed/W01-engine.md:33 | 계산 |
| 기본 preemption이 RECOMPUTE (E001) | 10 | 분 | E001 | docs/research/2026-11-speed/W01-engine.md:33 | 계산 |
| KV 수용 | 100 | % | 계산: 시퀀스당 컨텍스트 절반 | docs/research/2026-11-speed/W01-engine.md:34 | 계산 |
| 24k 프롬프트 워크로드면 불가 | 10 | 분 | 계산: 시퀀스당 컨텍스트 절반 | docs/research/2026-11-speed/W01-engine.md:34 | 계산 |
| prefix 해시 블록 수 | 50 | % | E003 | docs/research/2026-11-speed/W01-engine.md:35 | 계산 |
| 미확인 커널·모델 제약 미검증 | 2 | 시간 | E003 | docs/research/2026-11-speed/W01-engine.md:35 | 계산 |
| 히트율 | 50 | % | E003 | docs/research/2026-11-speed/W01-engine.md:36 | 계산 |
| 히트율 가정 시 TTFT | 50 | % | E003 | docs/research/2026-11-speed/W01-engine.md:36 | 계산 |
| TTFT -50%(계산: 재계산 토큰 | 50 | % | E003 | docs/research/2026-11-speed/W01-engine.md:36 | 계산 |
| TTFT | 100 | % | E005 | docs/research/2026-11-speed/W01-engine.md:37 | 계산 |
| 권장 안 함 | 10 | 분 | E005 | docs/research/2026-11-speed/W01-engine.md:37 | 계산 |
| ITL | 69 | % | E013 | docs/research/2026-11-speed/W01-engine.md:38 | 인용 |
| 기본 경로가 아님 (E013) | 3 | 시간 | E013 | docs/research/2026-11-speed/W01-engine.md:38 | 인용 |
| 최대 | 2.8 | x | E021 | docs/research/2026-11-speed/W01-engine.md:39 | 인용 |
| 2.8x e2e, 배치 16–32에서 | 4 | x | E021 | docs/research/2026-11-speed/W01-engine.md:39 | 인용 |
| CPU 런치 | 56 | ms | E008 | docs/research/2026-11-speed/W01-engine.md:40 | 인용 |
| CPU 런치 ms→ | 28 | ms | E008 | docs/research/2026-11-speed/W01-engine.md:40 | 인용 |
| CPU 런치 ms→28 ms( | 50 | % | E008 | docs/research/2026-11-speed/W01-engine.md:40 | 인용 |
| level을 0으로 만든다 (E008) | 2 | 시간 | E008 | docs/research/2026-11-speed/W01-engine.md:40 | 인용 |
| ITL | 33 | % | E006 | docs/research/2026-11-speed/W01-engine.md:41 | 계산 |
| ITL -33%(계산: 수용 | 2 | 토큰 | E006 | docs/research/2026-11-speed/W01-engine.md:41 | 계산 |
| 많은 에이전트 프롬프트 전제 | 4 | 시간 | E006 | docs/research/2026-11-speed/W01-engine.md:41 | 계산 |
| `--max-num-partial-prefills` 를 | 1 | 초 | E010 | docs/research/2026-11-speed/W01-engine.md:42 | 인용 |
| 스케줄러(실패) | 47 | % | E010 | docs/research/2026-11-speed/W01-engine.md:42 | 인용 |
| 권고 기본값 유지 (E010) | 10 | 분 | E010 | docs/research/2026-11-speed/W01-engine.md:42 | 인용 |
| 크게 낮춤 | 16 | GB | E012 | docs/research/2026-11-speed/W01-engine.md:58 | 인용 |
| 지정 없음 | 4 | GiB | E011 | docs/research/2026-11-speed/W01-engine.md:62 | 인용 |
| (E007). 즉 우리 baseline | 60 | tok/s | E007 | docs/research/2026-11-speed/W01-engine.md:71 | 인용 |
| 즉 우리 baseline tok/s·TTFT | 21300 | ms | E007 | docs/research/2026-11-speed/W01-engine.md:71 | 인용 |
| 늘어나는 대신 그래프 적용률이 | 0 | % | 미상 | docs/research/2026-11-speed/W01-engine.md:78 | 불명 |
| 늘어나는 대신 그래프 적용률이 | 100 | % | 미상 | docs/research/2026-11-speed/W01-engine.md:78 | 불명 |
| TTFT | 21300 | ms | prefill 토큰 수, 큐 대기 포함 여부 | docs/research/2026-11-speed/W01-engine.md:88 | 불명 |
| 기본화 PR은 시작 시간이 | 21.684 | s | E016 E017 | docs/research/2026-11-speed/W01-engine.md:95 | 인용 |
| PR은 시작 시간이 s | 25.005 | s | E016 E017 | docs/research/2026-11-speed/W01-engine.md:95 | 인용 |
| s s로 늘었다고 적는다( | 15.3 | % | E016 E017 | docs/research/2026-11-speed/W01-engine.md:95 | 인용 |
| 라는 한계도 본문에 명시한다. | 16 | GB | E016 E017 | docs/research/2026-11-speed/W01-engine.md:95 | 인용 |
| 낫다는 PR이 있고, TP=2는 | 36 | % | E019 | docs/research/2026-11-speed/W01-engine.md:97 | 인용 |
| 낫다는 PR이 있고, TP=2는 | 1438.49 | tok/s | E019 | docs/research/2026-11-speed/W01-engine.md:97 | 인용 |
| 있고, TP=2는 tok/s)였지만 TP=4는 | 2 | % | E019 | docs/research/2026-11-speed/W01-engine.md:97 | 인용 |
| 있고, TP=2는 tok/s)였지만 TP=4는 | 2994.03 | tok/s | E019 | docs/research/2026-11-speed/W01-engine.md:97 | 인용 |
| 은 공짜가 아니다.** 처리량 | 15 | % | E018 | docs/research/2026-11-speed/W01-engine.md:99 | 인용 |
| throughput is imporved by | 5 | % | Wentao Ye 외 | docs/research/2026-11-speed/W01-engine.md:128 | 인용 |
| by for FA2 and | 2 | % | Wentao Ye 외 | docs/research/2026-11-speed/W01-engine.md:128 | 인용 |
| TPOT is reduced by | 2.9 | % | Wentao Ye 외 | docs/research/2026-11-speed/W01-engine.md:128 | 인용 |
| is reduced by and | 3.1 | % | Wentao Ye 외 | docs/research/2026-11-speed/W01-engine.md:128 | 인용 |
| scheduling increases throughput by | 15 | % | Woosuk Kwon | docs/research/2026-11-speed/W01-engine.md:129 | 인용 |
| "Llama 70B, TP=2 | 36 | % | -2% | docs/research/2026-11-speed/W01-engine.md:130 | 인용 |
| "Llama 70B, TP=2 "TP=4 | 2 | % | -2% | docs/research/2026-11-speed/W01-engine.md:130 | 인용 |
| improvement of up to | 10 | % | Kernel | docs/research/2026-11-speed/W01-engine.md:131 | 계산 |
| throughput by up to | 10 | x | v1 | docs/research/2026-11-speed/W01-engine.md:133 | 인용 |
| throughput by up to | 1.33 | x | v1 | docs/research/2026-11-speed/W01-engine.md:133 | 인용 |
| 미상 | 69 | % | v1 | docs/research/2026-11-speed/W01-engine.md:134 | 인용 |
| compared to compiler backends | 30 | % | v1 | docs/research/2026-11-speed/W01-engine.md:134 | 인용 |
| for long-context inference, and | 17 | % | v1 | docs/research/2026-11-speed/W01-engine.md:134 | 인용 |

### docs/research/2026-11-speed/W02-ttft.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| W02 TTFT | 21.3 | 초 | 미상 | docs/research/2026-11-speed/W02-ttft.md:1 | 불명 |
| ctx slots RTX Ti | 16 | GB | 미상 | docs/research/2026-11-speed/W02-ttft.md:4 | 불명 |
| 미상 | 512 | 토큰 | 미상 | docs/research/2026-11-speed/W02-ttft.md:14 | 실측 |
| 토큰에서 TTFT | 22.36 | 초 | 미상 | docs/research/2026-11-speed/W02-ttft.md:14 | 실측 |
| vLLM 로그의 prompt throughput | 186.5 | tok/s | 미상 | docs/research/2026-11-speed/W02-ttft.md:14 | 실측 |
| throughput tok/s를 그대로 쓰면 | 512 | 토큰 | 미상 | docs/research/2026-11-speed/W02-ttft.md:14 | 실측 |
| 쓰면 토큰 prefill은 약 | 2.7 | 초 | 미상 | docs/research/2026-11-speed/W02-ttft.md:14 | 실측 |
| 약 2.7초, 24k는 약 | 129 | 초 | 미상 | docs/research/2026-11-speed/W02-ttft.md:14 | 실측 |
| 한다. 실제로는 둘 다 | 21.3 | 초 | 미상 | docs/research/2026-11-speed/W02-ttft.md:14 | 실측 |
| 둘 다 21.3초 부근이므로 | 21.3 | 초 | 미상 | docs/research/2026-11-speed/W02-ttft.md:14 | 실측 |
| 동시성 1과 8에서 TTFT가 | 22.3 | 초 | 미상 | docs/research/2026-11-speed/W02-ttft.md:17 | 인용 |
| increased queuing delays"*). 8동시에서 | 21.3 | 초 | 미상 | docs/research/2026-11-speed/W02-ttft.md:17 | 인용 |
| 우회 후 vLLM 직결(:18000)에서도 | 21.27 | 초 | :18000 | docs/research/2026-11-speed/W02-ttft.md:20 | 불명 |
| 단일 스트림 | 60 | tok/s | 미상 | docs/research/2026-11-speed/W02-ttft.md:23 | 불명 |
| 스트림 tok/s, 5동시 합산 | 59.2 | tok/s | 미상 | docs/research/2026-11-speed/W02-ttft.md:23 | 불명 |
| tok/s, 5동시 합산 tok/s. | 5 | 배 | 미상 | docs/research/2026-11-speed/W02-ttft.md:23 | 불명 |
| 5배 동시성이 합산 처리량을 | 1 | x | 미상 | docs/research/2026-11-speed/W02-ttft.md:23 | 불명 |
| H01** (분류기) | 21.3 | 초 | 그때는 엔진 안쪽으로 확정 | docs/research/2026-11-speed/W02-ttft.md:38 | 실측 |
| 내부 mean TTFT | 1000 | ms | 그때는 엔진 안쪽으로 확정 | docs/research/2026-11-speed/W02-ttft.md:38 | 실측 |
| mean TTFT ms** 면 | 21.3 | 초 | 그때는 엔진 안쪽으로 확정 | docs/research/2026-11-speed/W02-ttft.md:38 | 실측 |
| 엔진 밖 H02/H03/H04로 귀속 | 95 | % | 그때는 엔진 안쪽으로 확정 | docs/research/2026-11-speed/W02-ttft.md:38 | 실측 |
| 밖 H02/H03/H04로 귀속 내부도 | 20000 | ms | 그때는 엔진 안쪽으로 확정 | docs/research/2026-11-speed/W02-ttft.md:38 | 실측 |
| 내부·외부 TTFT 차이가 | 500 | ms | 그때는 엔진 안쪽으로 확정 | docs/research/2026-11-speed/W02-ttft.md:38 | 실측 |
| ms 미만**이고 양쪽 모두 | 20000 | ms | 그때는 엔진 안쪽으로 확정 | docs/research/2026-11-speed/W02-ttft.md:38 | 실측 |
| 쪽 `conn` 또는 `first` | 20000 | ms | -98% | docs/research/2026-11-speed/W02-ttft.md:39 | 인용 |
| `first` ms**, WSL 쪽 | 100 | ms | -98% | docs/research/2026-11-speed/W02-ttft.md:39 | 인용 |
| 계층. 우회 시 TTFT | 300 | ms | -98% | docs/research/2026-11-speed/W02-ttft.md:39 | 인용 |
| 우회 시 TTFT ms | 98 | % | -98% | docs/research/2026-11-speed/W02-ttft.md:39 | 인용 |
| 양쪽 `first` 모두 | 20000 | ms | -98% | docs/research/2026-11-speed/W02-ttft.md:39 | 인용 |
| `first` 모두 ms**이고 `time_connect` | 100 | ms | -98% | docs/research/2026-11-speed/W02-ttft.md:39 | 인용 |
| 완료 시간을 TTFT로 기록했다. | 21300 | ms | **70x** 차이 | docs/research/2026-11-speed/W02-ttft.md:40 | 실측 |
| 시간을 TTFT로 기록했다. ms | 60 | tok/s | **70x** 차이 | docs/research/2026-11-speed/W02-ttft.md:40 | 실측 |
| TTFT로 기록했다. ms tok/s | 1278 | 토큰 | **70x** 차이 | docs/research/2026-11-speed/W02-ttft.md:40 | 실측 |
| 첫 content 청크 | 1000 | ms | **70x** 차이 | docs/research/2026-11-speed/W02-ttft.md:40 | 실측 |
| 청크 ms**, 마지막 청크 | 21000 | ms | **70x** 차이 | docs/research/2026-11-speed/W02-ttft.md:40 | 실측 |
| 마지막 청크 ms** 기존 | 21.3 | 초 | **70x** 차이 | docs/research/2026-11-speed/W02-ttft.md:40 | 실측 |
| 21.3초는 total이고 실제 TTFT는 | 300 | ms | **70x** 차이 | docs/research/2026-11-speed/W02-ttft.md:40 | 실측 |
| 실제 TTFT는 ms 급(** | 70 | x | **70x** 차이 | docs/research/2026-11-speed/W02-ttft.md:40 | 실측 |
| 첫 content 청크가 실제로 | 20000 | ms | **70x** 차이 | docs/research/2026-11-speed/W02-ttft.md:40 | 실측 |
| 컨테이너 내부 | 200 | ms | **-99%** | docs/research/2026-11-speed/W02-ttft.md:41 | 불명 |
| 내부 ms**, 호스트 경유 | 21300 | ms | **-99%** | docs/research/2026-11-speed/W02-ttft.md:41 | 불명 |
| 호스트 경유 ms 차이 | 21000 | ms | **-99%** | docs/research/2026-11-speed/W02-ttft.md:41 | 불명 |
| ms 이상이 네트워크 계층(** | 99 | % | **-99%** | docs/research/2026-11-speed/W02-ttft.md:41 | 불명 |
| 내부도 | 20000 | ms | **-99%** | docs/research/2026-11-speed/W02-ttft.md:41 | 불명 |
| vCPU를 6~8로 올리면 TTFT | 8500 | ms | 2x | docs/research/2026-11-speed/W02-ttft.md:42 | 인용 |
| 6~8로 올리면 TTFT ms | 60 | % | 2x | docs/research/2026-11-speed/W02-ttft.md:42 | 인용 |
| TTFT ms 5동시 합산 | 120 | tok/s | 2x | docs/research/2026-11-speed/W02-ttft.md:42 | 인용 |
| ms 5동시 합산 tok/s | 2 | x | 2x | docs/research/2026-11-speed/W02-ttft.md:42 | 인용 |
| engine 프로세스 CPU 사용률 | 50 | % | 2x | docs/research/2026-11-speed/W02-ttft.md:42 | 인용 |
| 조회·해싱 경로. 관측된 hit | 98.3 | % | -86% | docs/research/2026-11-speed/W02-ttft.md:43 | 실측 |
| TTFT | 3000 | ms | -86% | docs/research/2026-11-speed/W02-ttft.md:43 | 실측 |
| TTFT ms | 86 | % | -86% | docs/research/2026-11-speed/W02-ttft.md:43 | 실측 |
| 변화 | 5 | % | -86% | docs/research/2026-11-speed/W02-ttft.md:43 | 실측 |
| 단일 스트림 | 90 | tok/s | -30% | docs/research/2026-11-speed/W02-ttft.md:44 | 인용 |
| 단일 스트림 tok/s | 1.5 | x | -30% | docs/research/2026-11-speed/W02-ttft.md:44 | 인용 |
| 스트림 tok/s (1.5x)**, TTFT | 15000 | ms | -30% | docs/research/2026-11-speed/W02-ttft.md:44 | 인용 |
| tok/s (1.5x)**, TTFT ms | 30 | % | -30% | docs/research/2026-11-speed/W02-ttft.md:44 | 인용 |
| TTFT ms 5동시 합산 | 90 | tok/s | -30% | docs/research/2026-11-speed/W02-ttft.md:44 | 인용 |
| TTFT 변화 | 10 | % | -30% | docs/research/2026-11-speed/W02-ttft.md:44 | 인용 |
| 변화 이고 tok/s 변화도 | 10 | % | -30% | docs/research/2026-11-speed/W02-ttft.md:44 | 인용 |
| 로 1회 측정. 각각 | 512 | 토큰 | 21,000 → 12,600 ms | docs/research/2026-11-speed/W02-ttft.md:45 | 실측 |
| k 프롬프트 TTFT | 40 | % | 21,000 → 12,600 ms | docs/research/2026-11-speed/W02-ttft.md:45 | 실측 |
| k 프롬프트 TTFT | 12600 | ms | 21,000 → 12,600 ms | docs/research/2026-11-speed/W02-ttft.md:45 | 실측 |
| 프롬프트 TTFT ms)** 이되 | 512 | 토큰 | 21,000 → 12,600 ms | docs/research/2026-11-speed/W02-ttft.md:45 | 실측 |
| ms)** 이되 토큰은 변화 | 10 | % | 21,000 → 12,600 ms | docs/research/2026-11-speed/W02-ttft.md:45 | 실측 |
| 와 24k **모두** 변화 | 5 | % | 21,000 → 12,600 ms | docs/research/2026-11-speed/W02-ttft.md:45 | 실측 |
| 2(K,V) B KiB/token**. KiB | 8.75 | GiB | 21,300 → 10,600 ms | docs/research/2026-11-speed/W02-ttft.md:46 | 실측 |
| B KiB/token**. KiB GiB**. | 16 | GB | 21,300 → 10,600 ms | docs/research/2026-11-speed/W02-ttft.md:46 | 실측 |
| KiB/token**. KiB GiB**. GB | 14.4 | GB | 21,300 → 10,600 ms | docs/research/2026-11-speed/W02-ttft.md:46 | 실측 |
| 1건**, `--max-model-len 8192`에서 TTFT | 50 | % | 21,300 → 10,600 ms | docs/research/2026-11-speed/W02-ttft.md:46 | 실측 |
| 1건**, `--max-model-len 8192`에서 TTFT | 10600 | ms | 21,300 → 10,600 ms | docs/research/2026-11-speed/W02-ttft.md:46 | 실측 |
| TTFT ms)**, 5동시 합산 | 100 | tok/s | 21,300 → 10,600 ms | docs/research/2026-11-speed/W02-ttft.md:46 | 실측 |
| `--max-model-len` 축소 시 변화 | 10 | % | 21,300 → 10,600 ms | docs/research/2026-11-speed/W02-ttft.md:46 | 실측 |
| -lms %TEMP%\clk.csv` 를 요청 | 30 | 초 | 3,000/21,300 | docs/research/2026-11-speed/W02-ttft.md:47 | 불명 |
| `pstate P8` `P0` 까지 | 3000 | ms | 3,000/21,300 | docs/research/2026-11-speed/W02-ttft.md:47 | 불명 |
| ms**. 그 구간은 TTFT의 | 14 | % | 3,000/21,300 | docs/research/2026-11-speed/W02-ttft.md:47 | 불명 |
| 이미 최대이고 idle 구간이 | 0 | ms | 3,000/21,300 | docs/research/2026-11-speed/W02-ttft.md:47 | 불명 |
| per step."* (GPU idle | 1.46 | ms | ≤ 1,000 ms | docs/research/2026-11-speed/W02-ttft.md:48 | 인용 |
| idle ms/step, pinned 시 | 0.1 | ms | ≤ 1,000 ms | docs/research/2026-11-speed/W02-ttft.md:48 | 인용 |
| pinned 시 ms, step당 | 12 | % | ≤ 1,000 ms | docs/research/2026-11-speed/W02-ttft.md:48 | 인용 |
| step당 | 12 | % | ≤ 1,000 ms | docs/research/2026-11-speed/W02-ttft.md:48 | 인용 |
| step당 | 67 | tok/s | ≤ 1,000 ms | docs/research/2026-11-speed/W02-ttft.md:48 | 인용 |
| tok/s)**, `cudaStreamSynchronize` TTFT 기여는 | 5 | % | ≤ 1,000 ms | docs/research/2026-11-speed/W02-ttft.md:48 | 인용 |
| tok/s)**, `cudaStreamSynchronize` TTFT 기여는 | 1000 | ms | ≤ 1,000 ms | docs/research/2026-11-speed/W02-ttft.md:48 | 인용 |
| tok/s 변화 | 3 | % | ≤ 1,000 ms | docs/research/2026-11-speed/W02-ttft.md:48 | 인용 |
| TTFT | 10000 | ms | -53% | docs/research/2026-11-speed/W02-ttft.md:49 | 불명 |
| TTFT ms | 53 | % | -53% | docs/research/2026-11-speed/W02-ttft.md:49 | 불명 |
| 변화 | 5 | % | -53% | docs/research/2026-11-speed/W02-ttft.md:49 | 불명 |
| Bearer KEY" -d "{\"model\":\"qwen\",\"prompt\":\" | 512 | 토큰 | <1% | docs/research/2026-11-speed/W02-ttft.md:50 | 인용 |
| `/tokenize` | 50 | ms | <1% | docs/research/2026-11-speed/W02-ttft.md:50 | 인용 |
| 두 엔드포인트 TTFT 차이 | 100 | ms | <1% | docs/research/2026-11-speed/W02-ttft.md:50 | 인용 |
| 엔드포인트 TTFT 차이 ms | 1 | % | <1% | docs/research/2026-11-speed/W02-ttft.md:50 | 인용 |
| chat 경로만 | 20000 | ms | <1% | docs/research/2026-11-speed/W02-ttft.md:50 | 인용 |
| 경로만 ms** 이고 completions는 | 1000 | ms | <1% | docs/research/2026-11-speed/W02-ttft.md:50 | 인용 |
| 이고 `StartedAt` 불변 기여 | 0 | ms | 100% | docs/research/2026-11-speed/W02-ttft.md:51 | 불명 |
| 사이 `StartedAt`이 바뀌면 기여는 | 21300 | ms | 100% | docs/research/2026-11-speed/W02-ttft.md:51 | 불명 |
| 기여는 ms 중 최대 | 21300 | ms | 100% | docs/research/2026-11-speed/W02-ttft.md:51 | 불명 |
| ms 중 최대 ms | 100 | % | 100% | docs/research/2026-11-speed/W02-ttft.md:51 | 불명 |
| 요청 전후 `pswpin`/`pswpout` 증가 | 21300 | ms | 미상 | docs/research/2026-11-speed/W02-ttft.md:52 | 불명 |
| ms 중 스왑 구간 | 10000 | ms | 미상 | docs/research/2026-11-speed/W02-ttft.md:52 | 불명 |
| 경로가 열리고, E036(*first prompt | 5.69 | s | *first prompt 5.69 s → 0.96 s → 0.50 s* | docs/research/2026-11-speed/W02-ttft.md:65 | 실측 |
| 열리고, E036(*first prompt s | 0.96 | s | *first prompt 5.69 s → 0.96 s → 0.50 s* | docs/research/2026-11-speed/W02-ttft.md:65 | 실측 |
| E036(*first prompt s s | 0.5 | s | *first prompt 5.69 s → 0.96 s → 0.50 s* | docs/research/2026-11-speed/W02-ttft.md:65 | 실측 |
| 다만 **연속 3회 모두 | 21 | 초 | *first prompt 5.69 s → 0.96 s → 0.50 s* | docs/research/2026-11-speed/W02-ttft.md:65 | 실측 |
| 미상 | 16 | GB | 미상 | docs/research/2026-11-speed/W02-ttft.md:67 | 불명 |
| 키운다. H09 계산대로 32k | 8.75 | GiB | 예산 확대 | docs/research/2026-11-speed/W02-ttft.md:68 | 실측 |
| capture 버퍼가 필요하다는 뜻이다. | 16 | GB | 8.75 GiB | docs/research/2026-11-speed/W02-ttft.md:93 | 인용 |
| 뜻이다. 16GB에서 5×32k KV( | 8.75 | GiB | 8.75 GiB | docs/research/2026-11-speed/W02-ttft.md:93 | 인용 |
| 현재 hit | 98.3 | % | 미상 | docs/research/2026-11-speed/W02-ttft.md:99 | 불명 |
| 돌면 5동시 24k 합산 | 34.9 | tok/s | 미상 | docs/research/2026-11-speed/W02-ttft.md:99 | 불명 |
| 다시 돈다(compose healthcheck `start_period | 300 | s | 미상 | docs/research/2026-11-speed/W02-ttft.md:109 | 실측 |
| TTFT | 21300 | ms | % | docs/research/2026-11-speed/W02-ttft.md:117 | 실측 |
| TTFT ms | 60 | tok/s | % | docs/research/2026-11-speed/W02-ttft.md:117 | 실측 |
| TTFT ms, tok/s | 59.2 | tok/s | % | docs/research/2026-11-speed/W02-ttft.md:117 | 실측 |
| TTFT ms, tok/s, tok/s | 34.9 | tok/s | % | docs/research/2026-11-speed/W02-ttft.md:117 | 실측 |
| 항상 버린다. E036이 *first | 5.69 | s | 미상 | docs/research/2026-11-speed/W02-ttft.md:122 | 실측 |
| E036이 *first s second | 0.96 | s | 미상 | docs/research/2026-11-speed/W02-ttft.md:122 | 실측 |
| s second s third | 0.5 | s | 미상 | docs/research/2026-11-speed/W02-ttft.md:122 | 실측 |
| 선점하면 E035 사례처럼 호스트가 | 2.5 | GB | 미상 | docs/research/2026-11-speed/W02-ttft.md:126 | 인용 |
| the default V2 runner | 12 | % | Performance | docs/research/2026-11-speed/W02-ttft.md:217 | 불명 |
| 인용: "torch.compile takes | 2.05 | s | 미상 | docs/research/2026-11-speed/W02-ttft.md:231 | 인용 |
| in total" 첫 프롬프트 | 5.69 | s | 미상 | docs/research/2026-11-speed/W02-ttft.md:231 | 인용 |
| 첫 프롬프트 s, 둘째 | 0.96 | s | 미상 | docs/research/2026-11-speed/W02-ttft.md:231 | 인용 |
| s, 둘째 s, 셋째 | 0.5 | s | 미상 | docs/research/2026-11-speed/W02-ttft.md:231 | 인용 |
| out of seconds, almost | 20 | % | ignoring cudagraphs | docs/research/2026-11-speed/W02-ttft.md:240 | 인용 |
| for dynamic shape takes | 41.4 | s | 미상 | docs/research/2026-11-speed/W02-ttft.md:285 | 인용 |
| takes s" "torch.compile takes | 47.72 | s | 미상 | docs/research/2026-11-speed/W02-ttft.md:285 | 인용 |
| 인용: "torch.compile took | 22.56 | s | 미상 | docs/research/2026-11-speed/W02-ttft.md:294 | 인용 |

### docs/research/2026-11-speed/W03-engines.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| ctx slots RTX Ti | 16 | GB | 미상 | docs/research/2026-11-speed/W03-engines.md:5 | 불명 |
| 우리 baseline: TTFT | 21300 | ms | 미상 | docs/research/2026-11-speed/W03-engines.md:6 | 불명 |
| ms, 단일 스트림 약 | 60 | tok/s | 미상 | docs/research/2026-11-speed/W03-engines.md:6 | 불명 |
| 약 tok/s, 5동시 합산 | 59.2 | tok/s | 미상 | docs/research/2026-11-speed/W03-engines.md:6 | 불명 |
| tok/s, 5동시 24k 합산 | 34.9 | tok/s | 미상 | docs/research/2026-11-speed/W03-engines.md:6 | 불명 |
| 종 중 우리 조건( | 16 | GB | CUDA | docs/research/2026-11-speed/W03-engines.md:11 | 불명 |
| 우리와 **동일한 GPU(RTX Ti | 16 | GB | GGUF 전용 | docs/research/2026-11-speed/W03-engines.md:13 | 인용 |
| 창(aggregate) 처리량이 우리 baseline의 | 2.16 | 배 | GGUF 전용 | docs/research/2026-11-speed/W03-engines.md:13 | 인용 |
| 처리량이 우리 baseline의 **2.16배**( | 127.8 | tok/s | GGUF 전용 | docs/research/2026-11-speed/W03-engines.md:13 | 인용 |
| baseline의 **2.16배**(127.8 tok/s vs | 59.2 | tok/s | GGUF 전용 | docs/research/2026-11-speed/W03-engines.md:13 | 인용 |
| 대비 요청 처리량 최대 | 1.8 | 배 | E059 | docs/research/2026-11-speed/W03-engines.md:14 | 인용 |
| 5동시 합산이 단일 스트림의 | 0.99 | 배 | 59.2/60 | docs/research/2026-11-speed/W03-engines.md:17 | 불명 |
| 후보도 24k 프롬프트에서 TTFT | 2 | 초 | 59.2/60 | docs/research/2026-11-speed/W03-engines.md:17 | 불명 |
| WSL2 | 16 | GB | 미상 | docs/research/2026-11-speed/W03-engines.md:23 | 불명 |
| 미상 | 16 | GB | MoE 단일 스트림, E046 | docs/research/2026-11-speed/W03-engines.md:25 | 인용 |
| RadixAttention(동적, 슬롯 개념 없음) | 16 | GB | MoE 단일 스트림, E046 | docs/research/2026-11-speed/W03-engines.md:25 | 인용 |
| 카드에서 CPU offload 대비 | 12 | x | MoE 단일 스트림, E046 | docs/research/2026-11-speed/W03-engines.md:25 | 인용 |
| CPU offload 대비 **12x | 30 | x | MoE 단일 스트림, E046 | docs/research/2026-11-speed/W03-engines.md:25 | 인용 |
| 미상 | 16 | GB | E049 | docs/research/2026-11-speed/W03-engines.md:26 | 인용 |
| 탈락** 플랫폼 폐기 | 16 | GB | E049 | docs/research/2026-11-speed/W03-engines.md:26 | 인용 |
| **동일 GPU | 16 | GB | E052 | docs/research/2026-11-speed/W03-engines.md:27 | 실측 |
| RTX Ti | 16 | GB | E052 | docs/research/2026-11-speed/W03-engines.md:27 | 실측 |
| 4090/3090Ti 기준 수치만 | 16 | GB | E053 | docs/research/2026-11-speed/W03-engines.md:28 | 인용 |
| Llama2-7B 4bit RTX | 204.8 | tok/s | E057 | docs/research/2026-11-speed/W03-engines.md:29 | 인용 |
| bit이 FP16 대비 | 2.4 | x | E059 | docs/research/2026-11-speed/W03-engines.md:30 | 인용 |
| 요청 처리량 vLLM 대비 | 1.8 | x | E059 | docs/research/2026-11-speed/W03-engines.md:30 | 인용 |
| 미상 | 16 | GB | 동결 | docs/research/2026-11-speed/W03-engines.md:31 | 인용 |
| 우리 구성의 KV는 | 164880 | 토큰 | 계산: 8.81 GiB ÷ 164,880 = 57,372 B | docs/research/2026-11-speed/W03-engines.md:43 | 실측 |
| 우리 구성의 KV는 토큰( | 8.81 | GiB | 계산: 8.81 GiB ÷ 164,880 = 57,372 B | docs/research/2026-11-speed/W03-engines.md:43 | 실측 |
| 토큰(8.81 GiB)** 이고 5슬롯×32,768 | 163840 | 토큰 | 계산: 8.81 GiB ÷ 164,880 = 57,372 B | docs/research/2026-11-speed/W03-engines.md:43 | 실측 |
| vLLM 기동 로그, 여유 | 1040 | 토큰 | 계산: 8.81 GiB ÷ 164,880 = 57,372 B | docs/research/2026-11-speed/W03-engines.md:43 | 실측 |
| 기동 로그, 여유 1,040토큰 | 0.6 | % | 계산: 8.81 GiB ÷ 164,880 = 57,372 B | docs/research/2026-11-speed/W03-engines.md:43 | 실측 |
| 여유 1,040토큰=0.6%). 토큰당 KiB**다(계산 | 8.81 | GiB | 계산: 8.81 GiB ÷ 164,880 = 57,372 B | docs/research/2026-11-speed/W03-engines.md:43 | 실측 |
| 미상 | 16 | GB | E046 | docs/research/2026-11-speed/W03-engines.md:49 | 인용 |
| single consumer GPU"를 명시하고 | 12 | x | E046 | docs/research/2026-11-speed/W03-engines.md:49 | 인용 |
| GPU"를 명시하고 **"12x to | 30 | x | E046 | docs/research/2026-11-speed/W03-engines.md:49 | 인용 |
| than `--cpu-offload-gb` on a | 16 | GB | E046 | docs/research/2026-11-speed/W03-engines.md:49 | 인용 |
| 다만 우리 baseline의 TTFT | 21.3 | 초 | c | docs/research/2026-11-speed/W03-engines.md:51 | 인용 |
| 미상 | 16 | GB | E049 | docs/research/2026-11-speed/W03-engines.md:57 | 인용 |
| 하드웨어가 RTX Pro Blackwell( | 48 | GB | E049 | docs/research/2026-11-speed/W03-engines.md:57 | 인용 |
| 하드웨어가 RTX Pro Blackwell(48GB급)이다. | 16 | GB | E049 | docs/research/2026-11-speed/W03-engines.md:57 | 인용 |
| 판정 사유**: 플랫폼 폐기 | 16 | GB | 미상 | docs/research/2026-11-speed/W03-engines.md:59 | 인용 |
| 미상 | 16 | GB | 계산: 127.8÷59.2 | docs/research/2026-11-speed/W03-engines.md:65 | 실측 |
| 실측이 존재한다.** RTX Ti | 16 | GB | 계산: 127.8÷59.2 | docs/research/2026-11-speed/W03-engines.md:65 | 실측 |
| 우리 baseline 5동시 합산 | 59.2 | tok/s | 계산: 127.8÷59.2 | docs/research/2026-11-speed/W03-engines.md:65 | 실측 |
| 5동시 합산 tok/s와 비교하면 | 2.16 | 배 | 계산: 127.8÷59.2 | docs/research/2026-11-speed/W03-engines.md:65 | 실측 |
| 되고, 이는 우리 KV | 8.75 | GiB | 계산: 163,840×57,344 B | docs/research/2026-11-speed/W03-engines.md:67 | 계산 |
| 미상 | 16 | GB | 미확인 | docs/research/2026-11-speed/W03-engines.md:74 | 인용 |
| 미상 | 16 | GB | E057 | docs/research/2026-11-speed/W03-engines.md:82 | 인용 |
| 저장소에 Llama2-7B 4bit **RTX | 204.8 | tok/s | E057 | docs/research/2026-11-speed/W03-engines.md:82 | 인용 |
| 이 벤치는 커밋 기준**이고 | 16 | GB | E057 | docs/research/2026-11-speed/W03-engines.md:82 | 인용 |
| 미상 | 16 | GB | E059 | docs/research/2026-11-speed/W03-engines.md:90 | 인용 |
| 4-bit inference performance is | 2.4 | x | E059 | docs/research/2026-11-speed/W03-engines.md:90 | 인용 |
| KV도 INT4/INT8 양자화가 가능해 | 16 | GB | E059 | docs/research/2026-11-speed/W03-engines.md:90 | 인용 |
| tp=1, (c) vLLM 대비 | 1.8 | 배 | E059 | docs/research/2026-11-speed/W03-engines.md:93 | 인용 |
| 맞물린다. 단, **공식 벤치가 | 1.8 | x | E059 | docs/research/2026-11-speed/W03-engines.md:93 | 인용 |
| 단, **공식 벤치가 1.8x/ | 2.4 | x | E059 | docs/research/2026-11-speed/W03-engines.md:93 | 인용 |
| 우리와 동일 GPU(5060 Ti | 16 | GB | 5060 Ti 16GB | docs/research/2026-11-speed/W03-engines.md:107 | 실측 |
| k TTFT | 2 | 초 | 미상 | docs/research/2026-11-speed/W03-engines.md:109 | 인용 |
| 물리 VRAM을 넘으면 처리량이 | 12.5 | 배 | 미상 | docs/research/2026-11-speed/W03-engines.md:117 | 인용 |
| 대신 시스템 RAM으로 흘려보내 | 10 | 배 | E052 타임라인 | docs/research/2026-11-speed/W03-engines.md:127 | 인용 |
| Windows 11이고 VRAM 여유가 | 683 | MiB | E052 타임라인 | docs/research/2026-11-speed/W03-engines.md:127 | 인용 |
| SGLang의 | 12 | x | E046 | docs/research/2026-11-speed/W03-engines.md:131 | 인용 |
| SGLang의 **12x | 30 | x | E046 | docs/research/2026-11-speed/W03-engines.md:131 | 인용 |
| 아니다. 이 숫자를 "vLLM보다 | 30 | 배 | E046 | docs/research/2026-11-speed/W03-engines.md:131 | 인용 |
| TensorRT-LLM 공식표의 | 9938 | tok/s | E049 | docs/research/2026-11-speed/W03-engines.md:132 | 인용 |
| LMDeploy의 | 1.8 | x | E059 | docs/research/2026-11-speed/W03-engines.md:133 | 인용 |
| 유효 prefill(스트림당) tok | 21.3 | s | 스트림당 | docs/research/2026-11-speed/W03-engines.md:142 | 불명 |
| 유효 prefill(스트림당) tok s | 1127 | tok/s | 스트림당 | docs/research/2026-11-speed/W03-engines.md:142 | 불명 |
| 동시 합산 prefill | 5634 | tok/s | 미상 | docs/research/2026-11-speed/W03-engines.md:143 | 불명 |
| 목표 TTFT | 2000 | ms | 미상 | docs/research/2026-11-speed/W03-engines.md:144 | 불명 |
| ms 달성에 필요한 prefill | 2 | s | 미상 | docs/research/2026-11-speed/W03-engines.md:144 | 불명 |
| 달성에 필요한 prefill s | 12000 | tok/s | 미상 | docs/research/2026-11-speed/W03-engines.md:144 | 불명 |
| prefill s tok/s** 현재의 | 10.6 | 배 | 미상 | docs/research/2026-11-speed/W03-engines.md:144 | 불명 |
| 동시성 이득 | 0.99 | 배 | 5동시에서 합산이 늘지 않음 | docs/research/2026-11-speed/W03-engines.md:145 | 불명 |
| k에서 스트림당 | 7 | tok/s | 11.8 | docs/research/2026-11-speed/W03-engines.md:146 | 불명 |
| 스트림당 tok/s** 2k 조건(11.8)의 | 59 | % | 11.8 | docs/research/2026-11-speed/W03-engines.md:146 | 불명 |
| 0에 가깝다.** 어떤 후보도 | 12000 | tok/s | 스트림당 10 tok/s | docs/research/2026-11-speed/W03-engines.md:148 | 계산 |
| 어떤 후보도 tok/s prefill을 | 16 | GB | 스트림당 10 tok/s | docs/research/2026-11-speed/W03-engines.md:148 | 계산 |
| 따라서 **엔진 교체만으로 G01(스트림당 | 10 | tok/s | 스트림당 10 tok/s | docs/research/2026-11-speed/W03-engines.md:148 | 계산 |
| **엔진 교체만으로 G01(스트림당 tok/s)·TTFT | 2 | 초 | 스트림당 10 tok/s | docs/research/2026-11-speed/W03-engines.md:148 | 계산 |
| 명시(E049). 우리 콜드 스타트 | 21 | 초 | E049 | docs/research/2026-11-speed/W03-engines.md:155 | 인용 |
| baseline TTFT | 21300 | ms | 미상 | docs/research/2026-11-speed/W03-engines.md:168 | 계산 |
| 동시 합산 | 88.8 | tok/s | baseline의 1.5배 | docs/research/2026-11-speed/W03-engines.md:174 | 불명 |
| 동시 합산 tok/s**(baseline의 | 1.5 | 배 | baseline의 1.5배 | docs/research/2026-11-speed/W03-engines.md:174 | 불명 |
| 합산 tok/s**(baseline의 1.5배), VRAM | 15800 | MiB | baseline의 1.5배 | docs/research/2026-11-speed/W03-engines.md:174 | 불명 |
| 초기화 성공(sm_120), 5동시 합산 | 88.8 | tok/s | sm_120 | docs/research/2026-11-speed/W03-engines.md:175 | 불명 |
| 미상 | 10650 | ms | baseline의 50% | docs/research/2026-11-speed/W03-engines.md:176 | 실측 |
| ms**(baseline의 | 50 | % | baseline의 50% | docs/research/2026-11-speed/W03-engines.md:176 | 실측 |
| vLLM 대비 TTFT | 20 | % | 미상 | docs/research/2026-11-speed/W03-engines.md:177 | 불명 |
| do not fit VRAM | 12 | x | Feat | docs/research/2026-11-speed/W03-engines.md:194 | 인용 |
| fit VRAM (12x to | 30 | x | Feat | docs/research/2026-11-speed/W03-engines.md:194 | 인용 |
| than `--cpu-offload-gb` on a | 16 | GB | Feat | docs/research/2026-11-speed/W03-engines.md:194 | 인용 |
| n_parallel>=4 collapses decode throughput | 5 | x | #30276 | docs/research/2026-11-speed/W03-engines.md:243 | 불명 |
| 로컬 수치 처리**: 카드 | 16 | GB | 측정이 아님 | docs/research/2026-11-speed/W03-engines.md:330 | 실측 |
| 처리**: 카드 16GB·5슬롯·32k·GPU_MEM_UTIL 0.90·baseline(TTFT | 21300 | ms | 측정이 아님 | docs/research/2026-11-speed/W03-engines.md:330 | 실측 |
| 카드 16GB·5슬롯·32k·GPU_MEM_UTIL 0.90·baseline(TTFT ms | 34.9 | tok/s | 측정이 아님 | docs/research/2026-11-speed/W03-engines.md:330 | 실측 |
| tok/s)는 **과제 입력값**이며, KV | 164880 | 토큰 | 측정이 아님 | docs/research/2026-11-speed/W03-engines.md:330 | 실측 |
| **과제 입력값**이며, KV 토큰( | 8.81 | GiB | 측정이 아님 | docs/research/2026-11-speed/W03-engines.md:330 | 실측 |

### docs/research/2026-11-speed/W04-serving.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| 최적화 기법 조사 vLLM | 16 | GB | 미상 | docs/research/2026-11-speed/W04-serving.md:1 | 불명 |
| ctx slots RTX Ti | 16 | GB | `vllm/vllm-openai:v0.11.0` | docs/research/2026-11-speed/W04-serving.md:5 | 불명 |
| baseline(부모 제공): TTFT | 21300 | ms | 부모 제공 | docs/research/2026-11-speed/W04-serving.md:6 | 불명 |
| ms, 단일 스트림 약 | 60 | tok/s | 부모 제공 | docs/research/2026-11-speed/W04-serving.md:6 | 불명 |
| 약 tok/s, 5동시 합산 | 59.2 | tok/s | 부모 제공 | docs/research/2026-11-speed/W04-serving.md:6 | 불명 |
| tok/s, 5동시 24k 합산 | 34.9 | tok/s | 부모 제공 | docs/research/2026-11-speed/W04-serving.md:6 | 불명 |
| 동시에 보여준다.** 5동시 합산 | 59.2 | tok/s | 대역폭 포화 | docs/research/2026-11-speed/W04-serving.md:10 | 불명 |
| 5동시 합산 tok/s는 단일 | 60 | tok/s | 대역폭 포화 | docs/research/2026-11-speed/W04-serving.md:10 | 불명 |
| tok/s는 단일 tok/s 대비 | 1.3 | % | 대역폭 포화 | docs/research/2026-11-speed/W04-serving.md:10 | 불명 |
| 0이다(대역폭 포화). 반면 TTFT | 21300 | ms | 대역폭 포화 | docs/research/2026-11-speed/W04-serving.md:10 | 불명 |
| 미상 | 16 | GB | E073 | docs/research/2026-11-speed/W04-serving.md:14 | 실측 |
| 1/2이 되어 32k×5 시나리오에서 | 8.75 | GiB | E073 | docs/research/2026-11-speed/W04-serving.md:14 | 실측 |
| 되어 32k×5 시나리오에서 GiB | 4.38 | GiB | E073 | docs/research/2026-11-speed/W04-serving.md:14 | 실측 |
| 전제조건 | 16 | GB | 미상 | docs/research/2026-11-speed/W04-serving.md:18 | 불명 |
| 미상 | 4.4 | x | 대 | docs/research/2026-11-speed/W04-serving.md:20 | 계산 |
| ~4.4x (논문 | 4.44 | x | 대 | docs/research/2026-11-speed/W04-serving.md:20 | 계산 |
| Qwen2.5-7B 공개 acceptance로 산출 | 2.16 | x | 대 | docs/research/2026-11-speed/W04-serving.md:20 | 계산 |
| B 드래프트 | 0.4 | GB | 대 | docs/research/2026-11-speed/W04-serving.md:20 | 계산 |
| 조건부 | 0.4 | GB | 대 | docs/research/2026-11-speed/W04-serving.md:20 | 계산 |
| 유효(대) 24k | 34.9 | tok/s | 대 | docs/research/2026-11-speed/W04-serving.md:20 | 계산 |
| Qwen2.5 eagle3 로드 미확인 | 30 | 분 | 대 | docs/research/2026-11-speed/W04-serving.md:20 | 계산 |
| 미상 | 4.26 | x | E074 | docs/research/2026-11-speed/W04-serving.md:21 | 인용 |
| ~4.26x (LLaMA2-Chat-7B | 3.43 | x | E074 | docs/research/2026-11-speed/W04-serving.md:21 | 인용 |
| Medusa | 2.18 | x | 헤드 학습 성공 시 | docs/research/2026-11-speed/W04-serving.md:22 | 인용 |
| x(Medusa-1) | 2.83 | x | 헤드 학습 성공 시 | docs/research/2026-11-speed/W04-serving.md:22 | 인용 |
| x(Medusa-1) 2.83x(Medusa-2), 코딩 | 3.29 | x | 헤드 학습 성공 시 | docs/research/2026-11-speed/W04-serving.md:22 | 인용 |
| n-gram prompt lookup (PLD) | 2.4 | x | grounded 요약·문서QA | docs/research/2026-11-speed/W04-serving.md:23 | 인용 |
| x(grounded 요약·문서QA), Lookahead | 1.56 | x | grounded 요약·문서QA | docs/research/2026-11-speed/W04-serving.md:23 | 인용 |
| KV 바이트/토큰 | 50 | % | 중 | docs/research/2026-11-speed/W04-serving.md:24 | 실측 |
| KV 바이트/토큰 −50%(56KiB→28KiB), self-attn | 3.5 | x | 중 | docs/research/2026-11-speed/W04-serving.md:24 | 실측 |
| 성립 32k×5에서 KV | 4.38 | GiB | 중 | docs/research/2026-11-speed/W04-serving.md:24 | 실측 |
| TTFT 최대 | 1.7 | x | 대 | docs/research/2026-11-speed/W04-serving.md:25 | 실측 |
| 최대 1.7x 개선(프로덕션 히트 | 74.1 | % | 대 | docs/research/2026-11-speed/W04-serving.md:25 | 실측 |
| 개선(프로덕션 히트 처리량 최대 | 6.4 | x | 대 | docs/research/2026-11-speed/W04-serving.md:25 | 실측 |
| 우리 KV는 5슬롯이 이미 | 8.75 | GiB | 대 | docs/research/2026-11-speed/W04-serving.md:25 | 실측 |
| TTFT 상한 | 4 | x | 대 | docs/research/2026-11-speed/W04-serving.md:26 | 인용 |
| 상한 4x (24k/2048=12청크 24k/8192=3청크 | 75 | % | 대 | docs/research/2026-11-speed/W04-serving.md:26 | 인용 |
| 현재 배칭 이득 | 1.3 | % | CUDA graph는 decode 경로 | docs/research/2026-11-speed/W04-serving.md:27 | 인용 |
| 현재 배칭 이득 vs | 60 | tok/s | CUDA graph는 decode 경로 | docs/research/2026-11-speed/W04-serving.md:27 | 인용 |
| graph로 spec decode 오버헤드 | 8 | x | CUDA graph는 decode 경로 | docs/research/2026-11-speed/W04-serving.md:27 | 인용 |
| Prefill/decode 분리 (disaggregation) | 7.4 | x | 하드웨어 | docs/research/2026-11-speed/W04-serving.md:28 | 인용 |
| x 요청 수 또는 | 12.6 | x | 하드웨어 | docs/research/2026-11-speed/W04-serving.md:28 | 인용 |
| Multi-LoRA | 4 | x | 단일 모델 워크로드 | docs/research/2026-11-speed/W04-serving.md:29 | 인용 |
| x(vLLM-packed) | 30 | x | 단일 모델 워크로드 | docs/research/2026-11-speed/W04-serving.md:29 | 인용 |
| 마스크 µs/token, TPOT | 0.1 | ms | 느린 백엔드 대비 | docs/research/2026-11-speed/W04-serving.md:30 | 인용 |
| 마스크 µs/token, TPOT ms( | 1.6 | % | 느린 백엔드 대비 | docs/research/2026-11-speed/W04-serving.md:30 | 인용 |
| µs/token, TPOT ms(+1.6%), 최대 | 80 | x | 느린 백엔드 대비 | docs/research/2026-11-speed/W04-serving.md:30 | 인용 |
| 무효 | 21300 | ms | 느린 백엔드 대비 | docs/research/2026-11-speed/W04-serving.md:30 | 인용 |
| EAGLE-3 | 2.16 | x | S-A의 61.8% / 56.9% / 54.6% 사용, 드래프트 오버헤드 미반영 | docs/research/2026-11-speed/W04-serving.md:35 | 불명 |
| acc_0 acc_0·acc_1 acc_0·acc_1·acc_2 (S-A의 | 61.8 | % | S-A의 61.8% / 56.9% / 54.6% 사용, 드래프트 오버헤드 미반영 | docs/research/2026-11-speed/W04-serving.md:35 | 불명 |
| acc_0 acc_0·acc_1 acc_0·acc_1·acc_2 (S-A의 | 56.9 | % | S-A의 61.8% / 56.9% / 54.6% 사용, 드래프트 오버헤드 미반영 | docs/research/2026-11-speed/W04-serving.md:35 | 불명 |
| acc_0 acc_0·acc_1 acc_0·acc_1·acc_2 (S-A의 | 54.6 | % | S-A의 61.8% / 56.9% / 54.6% 사용, 드래프트 오버헤드 미반영 | docs/research/2026-11-speed/W04-serving.md:35 | 불명 |
| TTFT | 21300 | ms | 가정: 5요청 prefill이 큐에서 직렬 처리 | docs/research/2026-11-speed/W04-serving.md:45 | 불명 |
| prefill·스케줄링 지배. decode는 무관 | 24576 | 토큰 | 가정: 5요청 prefill이 큐에서 직렬 처리 | docs/research/2026-11-speed/W04-serving.md:45 | 불명 |
| 토큰 12청크. 5동시면 60청크. | 355 | ms | 가정: 5요청 prefill이 큐에서 직렬 처리 | docs/research/2026-11-speed/W04-serving.md:45 | 불명 |
| 단일 | 60 | tok/s | 미상 | docs/research/2026-11-speed/W04-serving.md:46 | 불명 |
| decode | 16.7 | ms | 미상 | docs/research/2026-11-speed/W04-serving.md:46 | 불명 |
| 동시 합산 | 59.2 | tok/s | 미상 | docs/research/2026-11-speed/W04-serving.md:47 | 불명 |
| 배칭 이득 | 1.3 | % | 미상 | docs/research/2026-11-speed/W04-serving.md:47 | 불명 |
| 배칭 이득 스트림당 | 11.8 | tok/s | 미상 | docs/research/2026-11-speed/W04-serving.md:47 | 불명 |
| 동시 24k | 34.9 | tok/s | 미상 | docs/research/2026-11-speed/W04-serving.md:48 | 불명 |
| 컨텍스트 24k에서 단일 대비 | 51 | % | 미상 | docs/research/2026-11-speed/W04-serving.md:48 | 불명 |
| 핵심 판독: **동시성을 | 5 | 배 | E061의 "memory-bound" 전제와 정합 | docs/research/2026-11-speed/W04-serving.md:50 | 인용 |
| TTFT | 21300 | ms | E072 | docs/research/2026-11-speed/W04-serving.md:52 | 인용 |
| 토큰 수는 줄지 않고 | 2048 | 토큰 | E072 | docs/research/2026-11-speed/W04-serving.md:52 | 인용 |
| 아무리 잘 붙여도 TTFT는 | 21300 | ms | E072 | docs/research/2026-11-speed/W04-serving.md:52 | 인용 |
| VRAM 예산 | 16 | GiB | 16 GiB × 0.90 = 14.4 GiB | docs/research/2026-11-speed/W04-serving.md:54 | 불명 |
| VRAM 예산 GiB | 14.4 | GiB | 16 GiB × 0.90 = 14.4 GiB | docs/research/2026-11-speed/W04-serving.md:54 | 불명 |
| KV, 32k 시퀀스 (bf16) | 1.75 | GiB | 산술 | docs/research/2026-11-speed/W04-serving.md:58 | 불명 |
| KV, 32k 시퀀스 (bf16) | 8.75 | GiB | bf16 | docs/research/2026-11-speed/W04-serving.md:59 | 불명 |
| KV, 32k 시퀀스 (fp8) | 4.38 | GiB | E073 옵션 + 산술 | docs/research/2026-11-speed/W04-serving.md:60 | 인용 |
| 미상 | 4.38 | GiB | E073 옵션 + 산술 | docs/research/2026-11-speed/W04-serving.md:60 | 인용 |
| 약 | 4 | GiB | 실측 필요 | docs/research/2026-11-speed/W04-serving.md:61 | 실측 |
| 약 | 2 | GiB | 미상 | docs/research/2026-11-speed/W04-serving.md:62 | 불명 |
| k×5(8.75) 가중치(3.7~4.0) | 12.8 | GiB | 미확인 | docs/research/2026-11-speed/W04-serving.md:64 | 불명 |
| k×5(8.75) 가중치(3.7~4.0) GiB로 | 14.4 | GiB | 미확인 | docs/research/2026-11-speed/W04-serving.md:64 | 불명 |
| 안에 들어간다. 다만 여유가 | 1.9 | GiB | 미확인 | docs/research/2026-11-speed/W04-serving.md:64 | 불명 |
| 쓰려면 fp8 KV로 확보한 | 4.38 | GiB | 추론, 미검증 | docs/research/2026-11-speed/W04-serving.md:66 | 불명 |
| TTFT 상한 | 2 | x | 미확인 | docs/research/2026-11-speed/W04-serving.md:72 | 실측 |
| TTFT 상한 2x | 4 | x | 미확인 | docs/research/2026-11-speed/W04-serving.md:72 | 실측 |
| decode 넣을 때 오버헤드 | 8 | x | FULL_AND_PIECEWISE 기본, E075 | docs/research/2026-11-speed/W04-serving.md:73 | 인용 |
| 최대 | 2.4 | x | E064 | docs/research/2026-11-speed/W04-serving.md:74 | 인용 |
| KV | 50 | % | E073 경고 | docs/research/2026-11-speed/W04-serving.md:75 | 계산 |
| KV 슬롯/캐시 여유 | 4.38 | GiB | E073 경고 | docs/research/2026-11-speed/W04-serving.md:75 | 계산 |
| prefix가 20k/24k면 TTFT 상한 | 83 | % | 산술, E066의 최대 1.7x보다 공격적 상한 | docs/research/2026-11-speed/W04-serving.md:76 | 인용 |
| 상한 −83%(산술, E066의 최대 | 1.7 | x | 산술, E066의 최대 1.7x보다 공격적 상한 | docs/research/2026-11-speed/W04-serving.md:76 | 인용 |
| 미상 | 4.4 | x | E062 | docs/research/2026-11-speed/W04-serving.md:77 | 인용 |
| Qwen2.5 지원 미확인, VRAM | 0.4 | GB | E062 | docs/research/2026-11-speed/W04-serving.md:77 | 인용 |
| decode의 오버헤드가 이득을 상쇄하고(E075의 | 8 | x | E075의 8x 오버헤드 감소가 CUDA graph 전제 | docs/research/2026-11-speed/W04-serving.md:79 | 인용 |
| the reference implementation"(E074). 논문의 | 4.44 | x | E074 | docs/research/2026-11-speed/W04-serving.md:93 | 실측 |
| 줄어든다.** EAGLE-3는 batch 1에서 | 1.4 | x | E062 | docs/research/2026-11-speed/W04-serving.md:94 | 인용 |
| 지연 단축, batch 64에서 | 1.38 | x | E062 | docs/research/2026-11-speed/W04-serving.md:94 | 인용 |
| 추론된다(추론, 미검증). SGLang의 최대 | 6.4 | x | 사용 하드웨어·모델 세부는 원문 초록에 없어 미확인 | docs/research/2026-11-speed/W04-serving.md:96 | 인용 |
| 출력 백엔드는 decode를 최대 | 6.5 | x | 동일 엔진·동일 모델 비교, E071 | docs/research/2026-11-speed/W04-serving.md:97 | 인용 |
| SGLang에 Outlines를 붙이면 TPOT | 44.2 | ms | 동일 엔진·동일 모델 비교, E071 | docs/research/2026-11-speed/W04-serving.md:97 | 인용 |
| TPOT ms, XGrammar를 붙이면 | 6.8 | ms | 동일 엔진·동일 모델 비교, E071 | docs/research/2026-11-speed/W04-serving.md:97 | 인용 |
| 떨어지면 같은 조건에서 TPOT이 | 6.5 | x | 동일 엔진·동일 모델 비교, E071 | docs/research/2026-11-speed/W04-serving.md:97 | 인용 |
| 문제를 풀지 않는다.** S-LoRA의 | 4 | x | E070 | docs/research/2026-11-speed/W04-serving.md:99 | 인용 |
| "EAGLE-2 achieving speedup ratios | 3.05 | x | v1 | docs/research/2026-11-speed/W04-serving.md:105 | 인용 |
| achieving speedup ratios 3.05x | 4.26 | x | v1 | docs/research/2026-11-speed/W04-serving.md:105 | 인용 |
| ratios 3.05x-4.26x, which is | 20 | % | v1 | docs/research/2026-11-speed/W04-serving.md:105 | 인용 |
| ratios 3.05x-4.26x, which is | 40 | % | v1 | docs/research/2026-11-speed/W04-serving.md:105 | 인용 |
| speedup ratio up to | 6.5 | x | v3 | docs/research/2026-11-speed/W04-serving.md:107 | 인용 |
| to 6.5x, with about | 1.4 | x | v3 | docs/research/2026-11-speed/W04-serving.md:107 | 인용 |
| results in significant speedups | 2 | x | 2x-4x | docs/research/2026-11-speed/W04-serving.md:111 | 인용 |
| in significant speedups (2x | 4 | x | 2x-4x | docs/research/2026-11-speed/W04-serving.md:111 | 인용 |
| "SGLang achieves up to | 6.4 | x | v2 | docs/research/2026-11-speed/W04-serving.md:115 | 인용 |
| A100 GPUs, we achieve | 2.6 | x | OSDI '24 | docs/research/2026-11-speed/W04-serving.md:117 | 인용 |
| mode default." (동일 노트에 | 8 | x | 동일 노트에 "8x spec decode overhead reduction (#24986 | docs/research/2026-11-speed/W04-serving.md:133 | 인용 |
| "acc_0 (1st draft token) | 61.8 | % | 1st draft token | docs/research/2026-11-speed/W04-serving.md:139 | 인용 |
| draft token) (카드에 acc_1 | 56.9 | % | 1st draft token | docs/research/2026-11-speed/W04-serving.md:139 | 인용 |
| token) (카드에 acc_1 acc_2 | 54.6 | % | 1st draft token | docs/research/2026-11-speed/W04-serving.md:139 | 인용 |

### docs/research/2026-11-speed/W05-quant.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| ctx slots RTX Ti | 16 | GB | 미상 | docs/research/2026-11-speed/W05-quant.md:5 | 불명 |
| 우리 baseline: TTFT | 21300 | ms | 미상 | docs/research/2026-11-speed/W05-quant.md:6 | 불명 |
| TTFT ms, 단일 스트림 | 60 | tok/s | 미상 | docs/research/2026-11-speed/W05-quant.md:6 | 불명 |
| 스트림 tok/s, 5동시 합산 | 59.2 | tok/s | 미상 | docs/research/2026-11-speed/W05-quant.md:6 | 불명 |
| tok/s, 5동시 24k 합산 | 34.9 | tok/s | 미상 | docs/research/2026-11-speed/W05-quant.md:6 | 불명 |
| 우리 카드( | 16 | GB | W4A16 | docs/research/2026-11-speed/W05-quant.md:12 | 불명 |
| INT8 W8A8 SmoothQuant)은 가중치가 | 8.7 | GB | 로컬 vLLM 로그 164,880 토큰 | docs/research/2026-11-speed/W05-quant.md:14 | 실측 |
| 비임베딩 6.53B×1B 비양자화 임베딩 | 2.18 | GB | 로컬 vLLM 로그 164,880 토큰 | docs/research/2026-11-speed/W05-quant.md:14 | 실측 |
| 파생). 우리 KV 캐시는 | 163840 | 토큰 | 로컬 vLLM 로그 164,880 토큰 | docs/research/2026-11-speed/W05-quant.md:14 | 실측 |
| KV 캐시는 토큰을 담느라 | 8.81 | GiB | 로컬 vLLM 로그 164,880 토큰 | docs/research/2026-11-speed/W05-quant.md:14 | 실측 |
| 담느라 GiB**(로컬 vLLM 로그 | 164880 | 토큰 | 로컬 vLLM 로그 164,880 토큰 | docs/research/2026-11-speed/W05-quant.md:14 | 실측 |
| 이미 쓰고, AWQ 가중치 | 5.5 | GB | 로컬 vLLM 로그 164,880 토큰 | docs/research/2026-11-speed/W05-quant.md:14 | 실측 |
| AWQ 가중치 ≈5.5GB와 합치면 | 16 | GB | 로컬 vLLM 로그 164,880 토큰 | docs/research/2026-11-speed/W05-quant.md:14 | 실측 |
| 가중치 ≈5.5GB와 합치면 0.90×16GB | 14.4 | GB | 로컬 vLLM 로그 164,880 토큰 | docs/research/2026-11-speed/W05-quant.md:14 | 실측 |
| ≈5.5GB와 합치면 0.90×16GB=14.4GB 한도에 | 0.2 | GB | 로컬 vLLM 로그 164,880 토큰 | docs/research/2026-11-speed/W05-quant.md:14 | 실측 |
| 여유로 겨우 들어간다**. 여기에 | 3.2 | GB | 로컬 vLLM 로그 164,880 토큰 | docs/research/2026-11-speed/W05-quant.md:14 | 실측 |
| 따라서 FP8/INT8의 "throughput 최대 | 1.6 | x | E081 | docs/research/2026-11-speed/W05-quant.md:15 | 인용 |
| bit(GGUF Q3_K_M | 3.81 | GB | E077 vs E080 | docs/research/2026-11-speed/W05-quant.md:16 | 인용 |
| 3.81GB, E085)** 는 가중치를 | 1.7 | GB | E077 vs E080 | docs/research/2026-11-speed/W05-quant.md:16 | 인용 |
| E085)** 는 가중치를 ≈1.7GB(− | 31 | % | E077 vs E080 | docs/research/2026-11-speed/W05-quant.md:16 | 인용 |
| 미상 | 5.5 | GB | 강력 | docs/research/2026-11-speed/W05-quant.md:28 | 실측 |
| (파생: 6.53B×0.5B 임베딩 FP16 | 2.18 | GB | 강력 | docs/research/2026-11-speed/W05-quant.md:28 | 실측 |
| W4A16급, "rivaling 8-bit"(E081) | 3 | % | 강력 | docs/research/2026-11-speed/W05-quant.md:28 | 실측 |
| W4A16급, "rivaling 8-bit"(E081) | 1 | % | 강력 | docs/research/2026-11-speed/W05-quant.md:28 | 실측 |
| 기준 | 1 | x | 강력 | docs/research/2026-11-speed/W05-quant.md:28 | 실측 |
| 미확인(우리 GPU) 논문 A100 | 3.25 | x | 동급 계열, 속도차 근거 없음 | docs/research/2026-11-speed/W05-quant.md:29 | 인용 |
| GPU) 논문 A100 3.25x·A6000 | 4.5 | x | 동급 계열, 속도차 근거 없음 | docs/research/2026-11-speed/W05-quant.md:29 | 인용 |
| 미상 | 5.5 | GB | 동급 계열, 속도차 근거 없음 | docs/research/2026-11-speed/W05-quant.md:29 | 인용 |
| "negligible accuracy degradation"(E077) W4A16급 | 3 | % | 동급 계열, 속도차 근거 없음 | docs/research/2026-11-speed/W05-quant.md:29 | 인용 |
| 미상 | 1 | x | 동급 계열, 속도차 근거 없음 | docs/research/2026-11-speed/W05-quant.md:29 | 인용 |
| 미확인(우리 GPU) 논문 최대 | 1.6 | x | 우리 조건 | docs/research/2026-11-speed/W05-quant.md:30 | 인용 |
| 논문 최대 1.6x throughput·메모리 | 2 | x | 우리 조건 | docs/research/2026-11-speed/W05-quant.md:30 | 인용 |
| 미상 | 8.7 | GB | 우리 조건 | docs/research/2026-11-speed/W05-quant.md:30 | 인용 |
| GB (파생) | 58 | % | 우리 조건 | docs/research/2026-11-speed/W05-quant.md:30 | 인용 |
| across all model scales"(E081) | 0 | % | 우리 조건 | docs/research/2026-11-speed/W05-quant.md:30 | 인용 |
| VRAM | 3.2 | GB | 우리 조건 | docs/research/2026-11-speed/W05-quant.md:30 | 인용 |
| VRAM +3.2GB(불리), compute | 1.6 | x | 우리 조건 | docs/research/2026-11-speed/W05-quant.md:30 | 인용 |
| 미상 | 5.5 | GB | AWQ가 이 scheme의 한 구현 | docs/research/2026-11-speed/W05-quant.md:31 | 인용 |
| "rivaling 8-bit"(E081) | 3 | % | AWQ가 이 scheme의 한 구현 | docs/research/2026-11-speed/W05-quant.md:31 | 인용 |
| 미상 | 1 | x | AWQ가 이 scheme의 한 구현 | docs/research/2026-11-speed/W05-quant.md:31 | 인용 |
| GGUF Q3_K_M | 3.81 | GB | 유일한 여유 확보 방향 | docs/research/2026-11-speed/W05-quant.md:32 | 실측 |
| Q3_K_M GB**(E085) AWQ 대비 | 31 | % | 유일한 여유 확보 방향 | docs/research/2026-11-speed/W05-quant.md:32 | 실측 |
| VRAM | 31 | % | 유일한 여유 확보 방향 | docs/research/2026-11-speed/W05-quant.md:32 | 실측 |
| 미상 | 4.68 | GB | vLLM | docs/research/2026-11-speed/W05-quant.md:33 | 인용 |
| GB**(E085) | 15 | % | vLLM | docs/research/2026-11-speed/W05-quant.md:33 | 인용 |
| VRAM | 15 | % | vLLM | docs/research/2026-11-speed/W05-quant.md:33 | 인용 |
| 미확인(우리 GPU) 논문 최대 | 1.56 | x | 우리 조건 | docs/research/2026-11-speed/W05-quant.md:34 | 인용 |
| GPU) 논문 최대 1.56x·메모리 | 2 | x | 우리 조건 | docs/research/2026-11-speed/W05-quant.md:34 | 인용 |
| 미상 | 8.7 | GB | 우리 조건 | docs/research/2026-11-speed/W05-quant.md:34 | 인용 |
| GB (파생) | 58 | % | 우리 조건 | docs/research/2026-11-speed/W05-quant.md:34 | 인용 |
| loss in accuracy"(E078) INT8급 | 3 | % | 우리 조건 | docs/research/2026-11-speed/W05-quant.md:34 | 인용 |
| VRAM | 3.2 | GB | 우리 조건 | docs/research/2026-11-speed/W05-quant.md:34 | 인용 |
| VRAM +3.2GB(불리) | 1.56 | x | 우리 조건 | docs/research/2026-11-speed/W05-quant.md:34 | 인용 |
| AWQ**: "Protecting only | 1 | % | 단일 | docs/research/2026-11-speed/W05-quant.md:41 | 실측 |
| FP16 대비 "more than | 3 | x | 단일 | docs/research/2026-11-speed/W05-quant.md:41 | 실측 |
| TinyChat에서 보고. 우리 환경에서는 | 60 | tok/s | 단일 | docs/research/2026-11-speed/W05-quant.md:41 | 실측 |
| 가 실측 기준선이며, 이는 | 16 | GB | 단일 | docs/research/2026-11-speed/W05-quant.md:41 | 실측 |
| "negligible accuracy degradation", A100 | 3.25 | x | E084 | docs/research/2026-11-speed/W05-quant.md:42 | 인용 |
| accuracy degradation", A100 3.25x·A6000 | 4.5 | x | E084 | docs/research/2026-11-speed/W05-quant.md:42 | 인용 |
| the result quality"(E079). vLLM은 | 2 | x | E081 | docs/research/2026-11-speed/W05-quant.md:43 | 인용 |
| model memory"·"up to a | 1.6 | x | E081 | docs/research/2026-11-speed/W05-quant.md:43 | 인용 |
| lossless"(E081). **문제는 메모리**: 가중치가 | 2 | 배 | E081 | docs/research/2026-11-speed/W05-quant.md:43 | 인용 |
| 가중치가 2배로 커져 우리 | 16 | GB | E081 | docs/research/2026-11-speed/W05-quant.md:43 | 인용 |
| 파일 크기 이득은 확실하다(Q3_K_M | 3.81 | GB | 코딩/추론 | docs/research/2026-11-speed/W05-quant.md:45 | 실측 |
| 생태계의 표준 4bit. 파일 | 4.68 | GB | E090 | docs/research/2026-11-speed/W05-quant.md:46 | 인용 |
| 확실하다는 뜻이나, 역시 메모리 | 2 | 배 | E089 | docs/research/2026-11-speed/W05-quant.md:47 | 인용 |
| 품질-속도 파레토 (우리 | 16 | GB | 우리 16GB·5×32k 기준 | docs/research/2026-11-speed/W05-quant.md:51 | 불명 |
| 유효 VRAM(가중치+KV | 8.81 | GiB | 우리 GPU | docs/research/2026-11-speed/W05-quant.md:55 | 불명 |
| 미상 | 14.3 | GB | 현재점 | docs/research/2026-11-speed/W05-quant.md:57 | 실측 |
| 미상 | 0.2 | GB | 현재점 | docs/research/2026-11-speed/W05-quant.md:57 | 실측 |
| (0.2GB 여유) | 60 | tok/s | 현재점 | docs/research/2026-11-speed/W05-quant.md:57 | 실측 |
| 미상 | 3 | % | 현재점 | docs/research/2026-11-speed/W05-quant.md:57 | 실측 |
| 미상 | 14.3 | GB | 동급, 이동 무의미 | docs/research/2026-11-speed/W05-quant.md:58 | 불명 |
| 미상 | 3 | % | 동급, 이동 무의미 | docs/research/2026-11-speed/W05-quant.md:58 | 불명 |
| 미상 | 12.6 | GB | E077 vs E080 | docs/research/2026-11-speed/W05-quant.md:59 | 실측 |
| (여유 | 1.7 | GB | E077 vs E080 | docs/research/2026-11-speed/W05-quant.md:59 | 실측 |
| 미상 | 13.5 | GB | 같은 품질 더 느림 | docs/research/2026-11-speed/W05-quant.md:60 | 인용 |
| 미상 | 17.5 | GB | 우리 조건 | docs/research/2026-11-speed/W05-quant.md:61 | 인용 |
| 초과 | 1.6 | x | 우리 조건 | docs/research/2026-11-speed/W05-quant.md:61 | 인용 |
| 미상 | 0 | % | 우리 조건 | docs/research/2026-11-speed/W05-quant.md:61 | 인용 |
| 미상 | 17.5 | GB | 우리 조건 | docs/research/2026-11-speed/W05-quant.md:62 | 인용 |
| 초과 | 1.56 | x | 우리 조건 | docs/research/2026-11-speed/W05-quant.md:62 | 인용 |
| 미상 | 3 | % | 우리 조건 | docs/research/2026-11-speed/W05-quant.md:62 | 인용 |
| 품질 최고점(FP8 | 0 | % | FP8, ≈0% | docs/research/2026-11-speed/W05-quant.md:65 | 불명 |
| 이동 후보는 3bit** VRAM을 | 1.7 | GB | 미상 | docs/research/2026-11-speed/W05-quant.md:67 | 실측 |
| 속도만 보면 8-bit(1.56 | 1.6 | x | 1.56~1.6x | docs/research/2026-11-speed/W05-quant.md:68 | 불명 |
| prefill+KV**이므로(W05 baseline: 5동시가 단일의 | 0.99 | 배 | 1.56~1.6x | docs/research/2026-11-speed/W05-quant.md:68 | 불명 |
| W8A8의 compute 이득이 TTFT | 21.3 | s | 1.56~1.6x | docs/research/2026-11-speed/W05-quant.md:68 | 불명 |
| 필요 KV | 163840 | 토큰 | 여유 1,040토큰=0.6% | docs/research/2026-11-speed/W05-quant.md:75 | 실측 |
| vLLM 로그상 실제 할당 | 164880 | 토큰 | 여유 1,040토큰=0.6% | docs/research/2026-11-speed/W05-quant.md:75 | 실측 |
| 로그상 실제 할당 토큰 | 8.81 | GiB | 여유 1,040토큰=0.6% | docs/research/2026-11-speed/W05-quant.md:75 | 실측 |
| 실제 할당 토큰 GiB**(여유 | 1040 | 토큰 | 여유 1,040토큰=0.6% | docs/research/2026-11-speed/W05-quant.md:75 | 실측 |
| 할당 토큰 GiB**(여유 1,040토큰 | 0.6 | % | 여유 1,040토큰=0.6% | docs/research/2026-11-speed/W05-quant.md:75 | 실측 |
| 가중치 파생: 비임베딩 6.53B×0.5B≈ | 3.27 | GB | 2×152,064×3,584×2B | docs/research/2026-11-speed/W05-quant.md:76 | 불명 |
| 비임베딩 6.53B×0.5B≈3.27GB 임베딩/lm_head FP16 | 2.18 | GB | 2×152,064×3,584×2B | docs/research/2026-11-speed/W05-quant.md:76 | 불명 |
| 6.53B×0.5B≈3.27GB 임베딩/lm_head FP16 ≈2.18GB(2×152,064×3,584×2B) | 5.45 | GB | 2×152,064×3,584×2B | docs/research/2026-11-speed/W05-quant.md:76 | 불명 |
| FP16 ≈2.18GB(2×152,064×3,584×2B) **5.45GB**. KV | 8.81 | GiB | 2×152,064×3,584×2B | docs/research/2026-11-speed/W05-quant.md:76 | 불명 |
| ≈2.18GB(2×152,064×3,584×2B) **5.45GB**. KV 8.81GiB | 14.26 | GB | 2×152,064×3,584×2B | docs/research/2026-11-speed/W05-quant.md:76 | 불명 |
| **5.45GB**. KV 8.81GiB 14.26GB | 14.4 | GB | 2×152,064×3,584×2B | docs/research/2026-11-speed/W05-quant.md:76 | 불명 |
| bit(FP8·INT8·SmoothQuant): 비임베딩 6.53B×1B≈ | 6.53 | GB | FP8·INT8·SmoothQuant | docs/research/2026-11-speed/W05-quant.md:77 | 불명 |
| bit(FP8·INT8·SmoothQuant): 비임베딩 6.53B×1B≈6.53GB 임베딩 | 2.18 | GB | FP8·INT8·SmoothQuant | docs/research/2026-11-speed/W05-quant.md:77 | 불명 |
| 비임베딩 6.53B×1B≈6.53GB 임베딩 2.18GB | 8.71 | GB | FP8·INT8·SmoothQuant | docs/research/2026-11-speed/W05-quant.md:77 | 불명 |
| 임베딩 2.18GB **8.71GB**. KV | 17.5 | GB | FP8·INT8·SmoothQuant | docs/research/2026-11-speed/W05-quant.md:77 | 불명 |
| 2.18GB **8.71GB**. KV 17.5GB | 14.4 | GB | FP8·INT8·SmoothQuant | docs/research/2026-11-speed/W05-quant.md:77 | 불명 |
| 슬롯을 5→3으로 줄여 KV를 | 5.3 | GiB | FP8·INT8·SmoothQuant | docs/research/2026-11-speed/W05-quant.md:77 | 불명 |
| 줄여 KV를 ≈5.3GiB로 낮춰야 | 14 | GB | FP8·INT8·SmoothQuant | docs/research/2026-11-speed/W05-quant.md:77 | 불명 |
| Hopper)"(E088)만 명시 sm_120은 수치상 | 8.9 | 초 | E088 | docs/research/2026-11-speed/W05-quant.md:81 | 인용 |
| 우리가 이미 vLLM sm_120에서 | 60 | tok/s | 문서 표의 공백과 무관 | docs/research/2026-11-speed/W05-quant.md:83 | 인용 |
| 손실이 허용 범위면 VRAM | 1.7 | GB | 또는 vLLM GGUF 경유 | docs/research/2026-11-speed/W05-quant.md:92 | 실측 |
| 큰 함정)**: FP8/INT8은 "메모리 | 2 | x | 8.81GiB | docs/research/2026-11-speed/W05-quant.md:100 | 인용 |
| 대비**다. 우리처럼 KV가 지배적인( | 8.81 | GiB | 8.81GiB | docs/research/2026-11-speed/W05-quant.md:100 | 인용 |
| KV가 지배적인(8.81GiB) 구성에서는 가중치를 | 2 | 배 | 8.81GiB | docs/research/2026-11-speed/W05-quant.md:100 | 인용 |
| 2배로 키우면 총량이 오히려 | 17.5 | GB | 8.81GiB | docs/research/2026-11-speed/W05-quant.md:100 | 인용 |
| Qwen2.5-7B GGUF의 분할 파일(q4_k_m | 2 | 분 | q4_k_m 2분할, E085 | docs/research/2026-11-speed/W05-quant.md:101 | 인용 |
| 측정 편향**: 논문의 | 3 | x | 의도적 | docs/research/2026-11-speed/W05-quant.md:105 | 실측 |
| 측정 편향**: 논문의 3x/ | 3.25 | x | 의도적 | docs/research/2026-11-speed/W05-quant.md:105 | 실측 |
| 측정 편향**: 논문의 3x/3.25x/ | 4.5 | x | 의도적 | docs/research/2026-11-speed/W05-quant.md:105 | 실측 |
| 측정 편향**: 논문의 3x/3.25x/4.5x/ | 1.56 | x | 의도적 | docs/research/2026-11-speed/W05-quant.md:105 | 실측 |
| 측정 편향**: 논문의 3x/3.25x/4.5x/1.56x/ | 1.6 | x | 의도적 | docs/research/2026-11-speed/W05-quant.md:105 | 실측 |
| 전부 다른 GPU·하네스다. 우리 | 16 | GB | 의도적 | docs/research/2026-11-speed/W05-quant.md:105 | 실측 |
| equally important. Protecting only | 1 | % | 미상 | docs/research/2026-11-speed/W05-quant.md:120 | 인용 |
| "We demonstrate up to | 1.56 | x | 미상 | docs/research/2026-11-speed/W05-quant.md:138 | 인용 |
| to 1.56x speedup and | 2 | x | 미상 | docs/research/2026-11-speed/W05-quant.md:138 | 인용 |
| 인용문: "4-bit Q4_0 | 4.43 | GB | 미상 | docs/research/2026-11-speed/W05-quant.md:201 | 인용 |
| "4-bit Q4_0 GB Q4_K_M | 4.68 | GB | 미상 | docs/research/2026-11-speed/W05-quant.md:201 | 인용 |
| Q4_K_M GB 3-bit Q3_K_M | 3.81 | GB | 미상 | docs/research/2026-11-speed/W05-quant.md:201 | 인용 |
| W8A8이 우리 prefill-bound TTFT | 21.3 | s | 측정 필요 | docs/research/2026-11-speed/W05-quant.md:255 | 실측 |

### docs/research/2026-11-speed/W06-models.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| ctx slots RTX Ti | 16 | GB | =14.4 GiB 예산 | docs/research/2026-11-speed/W06-models.md:5 | 불명 |
| 16GB Windows WSL2 `GPU_MEM_UTIL=0.90`( | 14.4 | GiB | =14.4 GiB 예산 | docs/research/2026-11-speed/W06-models.md:5 | 불명 |
| 우리 baseline: TTFT | 21300 | ms | 미상 | docs/research/2026-11-speed/W06-models.md:6 | 불명 |
| ms, 단일 스트림 약 | 60 | tok/s | 미상 | docs/research/2026-11-speed/W06-models.md:6 | 불명 |
| 약 tok/s, 5동시 합산 | 59.2 | tok/s | 미상 | docs/research/2026-11-speed/W06-models.md:6 | 불명 |
| tok/s, 5동시 24k 합산 | 34.9 | tok/s | 미상 | docs/research/2026-11-speed/W06-models.md:6 | 불명 |
| 하나다.** 7B 대비 HumanEval | 4.3 | % | E098 | docs/research/2026-11-speed/W06-models.md:13 | 실측 |
| 7B 대비 HumanEval+ MBPP | 13 | % | E098 | docs/research/2026-11-speed/W06-models.md:13 | 실측 |
| 손실이 작은 반면, 파라미터가 | 2.46 | x | E098 | docs/research/2026-11-speed/W06-models.md:13 | 실측 |
| 작아 디코드 상한이 약 | 2.5 | x | E098 | docs/research/2026-11-speed/W06-models.md:13 | 실측 |
| 약 2.5x다. 대신 LiveCodeBench는 | 40.7 | % | E098 | docs/research/2026-11-speed/W06-models.md:13 | 실측 |
| 미상 | 16 | GB | E092, E093 | docs/research/2026-11-speed/W06-models.md:15 | 인용 |
| KiB/token(MHA KV head)이라 5×32k에 | 60 | GiB | E092, E093 | docs/research/2026-11-speed/W06-models.md:15 | 인용 |
| 3B/1.5B는 KV head가 2개뿐이어서 | 5.2 | GiB | E092, E093 | docs/research/2026-11-speed/W06-models.md:15 | 인용 |
| 산물인데 HumanEval이 8B 대비 | 28.1 | % | E101 | docs/research/2026-11-speed/W06-models.md:17 | 실측 |
| 대비 -28.1%다(E109, E110). Wanda | 50 | % | E101 | docs/research/2026-11-speed/W06-models.md:17 | 실측 |
| Wanda 프루닝은 LLaMA-7B 퍼플렉서티를 | 27.8 | % | E101 | docs/research/2026-11-speed/W06-models.md:17 | 실측 |
| LLaMA-7B 퍼플렉서티를 올리고 지연을 | 19.6 | % | E101 | docs/research/2026-11-speed/W06-models.md:17 | 실측 |
| LLaMA-7B 퍼플렉서티를 올리고 지연을 | 1.24 | x | E101 | docs/research/2026-11-speed/W06-models.md:17 | 실측 |
| -19.6%(1.24x) 줄인다(E101) 다만 이 | 1.24 | x | E101 | docs/research/2026-11-speed/W06-models.md:17 | 실측 |
| bit 변형 | 16 | GB | 미상 | docs/research/2026-11-speed/W06-models.md:25 | 불명 |
| 미상 | 12.8 | GiB | 실측 | docs/research/2026-11-speed/W06-models.md:27 | 실측 |
| 미상 | 7.3 | GiB | 추정 | docs/research/2026-11-speed/W06-models.md:28 | 계산 |
| 교체 1순위** | 2.46 | x | 추정 | docs/research/2026-11-speed/W06-models.md:28 | 계산 |
| 교체 1순위** 2.46x, HE | 4.3 | % | 추정 | docs/research/2026-11-speed/W06-models.md:28 | 계산 |
| 미상 | 5.2 | GiB | 추정 | docs/research/2026-11-speed/W06-models.md:29 | 계산 |
| 보조** | 4.94 | x | 추정 | docs/research/2026-11-speed/W06-models.md:29 | 계산 |
| 보조** 4.94x, HE | 20.9 | % | 추정 | docs/research/2026-11-speed/W06-models.md:29 | 계산 |
| 보조** 4.94x, HE+ LCB | 66.5 | % | 추정 | docs/research/2026-11-speed/W06-models.md:29 | 계산 |
| 미상 | 13.2 | GiB | 추정 | docs/research/2026-11-speed/W06-models.md:30 | 계산 |
| GiB (여유 | 1.2 | GiB | 추정 | docs/research/2026-11-speed/W06-models.md:30 | 계산 |
| 조건부** HE | 10.1 | % | 추정 | docs/research/2026-11-speed/W06-models.md:30 | 계산 |
| 조건부** HE+ -10.1%에 | 3.17 | x | 추정 | docs/research/2026-11-speed/W06-models.md:30 | 계산 |
| 가중치 | 11.7 | GiB | E095 | docs/research/2026-11-speed/W06-models.md:31 | 계산 |
| 미상 | 9.6 | GiB | 추정 | docs/research/2026-11-speed/W06-models.md:32 | 계산 |
| 탈락** 32k 미지원, HE | 28.2 | % | 추정 | docs/research/2026-11-speed/W06-models.md:32 | 계산 |
| KV 5×32k | 30 | GiB | 추정 | docs/research/2026-11-speed/W06-models.md:33 | 실측 |
| KV KiB/token | 60 | GiB | 추정 | docs/research/2026-11-speed/W06-models.md:34 | 계산 |
| 가중치 | 1.7 | GiB | 추정 | docs/research/2026-11-speed/W06-models.md:35 | 계산 |
| 탈락** 7B 대비 HE | 43.4 | % | 추정 | docs/research/2026-11-speed/W06-models.md:35 | 계산 |
| 미상 | 16 | GB | 미상 | docs/research/2026-11-speed/W06-models.md:48 | 불명 |
| d_head 2(K,V) B`. 5슬롯×32,768 | 163840 | 토큰 | AWQ 4bit + scale, 우리 7.61B 기준선이 약 4.0 GiB인 것과 일치 | docs/research/2026-11-speed/W06-models.md:50 | 계산 |
| 우리 7.61B 기준선이 약 | 4 | GiB | AWQ 4bit + scale, 우리 7.61B 기준선이 약 4.0 GiB인 것과 일치 | docs/research/2026-11-speed/W06-models.md:50 | 계산 |
| KiB | 8.75 | GiB | 우리 실측 8.81 GiB와 일치 | docs/research/2026-11-speed/W06-models.md:54 | 실측 |
| GiB | 4 | GiB | 우리 실측 8.81 GiB와 일치 | docs/research/2026-11-speed/W06-models.md:54 | 실측 |
| GiB | 12.8 | GiB | 우리 실측 8.81 GiB와 일치 | docs/research/2026-11-speed/W06-models.md:54 | 실측 |
| (우리 실측 | 8.81 | GiB | 우리 실측 8.81 GiB와 일치 | docs/research/2026-11-speed/W06-models.md:54 | 실측 |
| KiB | 5.63 | GiB | 미상 | docs/research/2026-11-speed/W06-models.md:55 | 불명 |
| GiB | 1.64 | GiB | 미상 | docs/research/2026-11-speed/W06-models.md:55 | 불명 |
| GiB | 7.3 | GiB | 미상 | docs/research/2026-11-speed/W06-models.md:55 | 불명 |
| KiB | 4.38 | GiB | 미상 | docs/research/2026-11-speed/W06-models.md:56 | 불명 |
| GiB | 0.82 | GiB | 미상 | docs/research/2026-11-speed/W06-models.md:56 | 불명 |
| GiB | 5.2 | GiB | 미상 | docs/research/2026-11-speed/W06-models.md:56 | 불명 |
| KiB | 4.75 | GiB | 예산 14.4 GiB | docs/research/2026-11-speed/W06-models.md:57 | 불명 |
| GiB | 8.48 | GiB | 예산 14.4 GiB | docs/research/2026-11-speed/W06-models.md:57 | 불명 |
| GiB | 13.2 | GiB | 예산 14.4 GiB | docs/research/2026-11-speed/W06-models.md:57 | 불명 |
| (예산 | 14.4 | GiB | 예산 14.4 GiB | docs/research/2026-11-speed/W06-models.md:57 | 불명 |
| KiB, 4,096에서 절단 | 1.6 | GiB | sw 4,096 | docs/research/2026-11-speed/W06-models.md:58 | 불명 |
| GiB | 7.95 | GiB | sw 4,096 | docs/research/2026-11-speed/W06-models.md:58 | 불명 |
| GiB | 9.6 | GiB | sw 4,096 | docs/research/2026-11-speed/W06-models.md:58 | 불명 |
| 미상 | 30 | GiB | global | docs/research/2026-11-speed/W06-models.md:59 | 불명 |
| GiB | 4.9 | GiB | global | docs/research/2026-11-speed/W06-models.md:59 | 불명 |
| 미상 | 35 | GiB | global | docs/research/2026-11-speed/W06-models.md:59 | 불명 |
| KiB | 60 | GiB | 32 KV head | docs/research/2026-11-speed/W06-models.md:60 | 불명 |
| GiB | 2.02 | GiB | 32 KV head | docs/research/2026-11-speed/W06-models.md:60 | 불명 |
| GiB | 62 | GiB | 32 KV head | docs/research/2026-11-speed/W06-models.md:60 | 불명 |
| 미상 | 1.7 | GiB | config 게이트 | docs/research/2026-11-speed/W06-models.md:61 | 불명 |
| KV head)라 7B보다 KV가 | 6.9 | x | Qwen2.5 계열 2~4개 | docs/research/2026-11-speed/W06-models.md:63 | 불명 |
| 주의: TTFT | 21300 | ms | Windows 클라이언트·네트워크 | docs/research/2026-11-speed/W06-models.md:65 | 불명 |
| 교체 후보.** 36층·KV head(E092)라 | 7.3 | GiB | E098 | docs/research/2026-11-speed/W06-models.md:69 | 인용 |
| GiB로 들어간다. 디코드 상한은 | 148 | tok/s | E098 | docs/research/2026-11-speed/W06-models.md:69 | 인용 |
| 디코드 상한은 tok/s`, 즉 | 2.46 | x | E098 | docs/research/2026-11-speed/W06-models.md:69 | 인용 |
| 즉 2.46x. HumanEval+ 손실은 | 4.3 | % | E098 | docs/research/2026-11-speed/W06-models.md:69 | 인용 |
| HumanEval+ 손실은 -4.3%뿐이지만 MBPP | 13 | % | E098 | docs/research/2026-11-speed/W06-models.md:69 | 인용 |
| 손실은 -4.3%뿐이지만 MBPP+ LCB | 40.7 | % | E098 | docs/research/2026-11-speed/W06-models.md:69 | 인용 |
| Qwen2.5-Coder-1.5B-Instruct 처리량용.** | 4.94 | x | E098 | docs/research/2026-11-speed/W06-models.md:70 | 인용 |
| 처리량용.** 4.94x 상한이나 HE | 20.9 | % | E098 | docs/research/2026-11-speed/W06-models.md:70 | 인용 |
| 4.94x 상한이나 HE+ LCB | 66.5 | % | E098 | docs/research/2026-11-speed/W06-models.md:70 | 인용 |
| 활성 2.4B(E094)라 디코드 상한이 | 190 | tok/s | E108 | docs/research/2026-11-speed/W06-models.md:71 | 인용 |
| tok/s다. 다만 4bit 가중치가 | 8.48 | GiB | E108 | docs/research/2026-11-speed/W06-models.md:71 | 인용 |
| 가중치가 GiB로 커서 KV | 4.75 | GiB | E108 | docs/research/2026-11-speed/W06-models.md:71 | 인용 |
| 커서 KV GiB와 합치면 | 13.2 | GiB | E108 | docs/research/2026-11-speed/W06-models.md:71 | 인용 |
| GiB CUDA graph·activations를 넣으면 | 14.4 | GiB | E108 | docs/research/2026-11-speed/W06-models.md:71 | 인용 |
| 밖.** LCB 22.6으로 7B(18.2)보다 | 24.2 | % | E095 | docs/research/2026-11-speed/W06-models.md:72 | 인용 |
| 높다(E098). 그러나 4bit 가중치만 | 11.7 | GiB | E095 | docs/research/2026-11-speed/W06-models.md:72 | 인용 |
| 요구를 만족하지 못하고 HE+도 | 28.2 | % | -28.2% | docs/research/2026-11-speed/W06-models.md:73 | 인용 |
| 미상 | 2.49 | x | 8B/3.21B | docs/research/2026-11-speed/W06-models.md:82 | 불명 |
| 미상 | 1 | x | 미상 | docs/research/2026-11-speed/W06-models.md:83 | 불명 |
| 미상 | 28.1 | % | 미상 | docs/research/2026-11-speed/W06-models.md:84 | 불명 |
| 미상 | 27.2 | % | 미상 | docs/research/2026-11-speed/W06-models.md:84 | 불명 |
| 미상 | 31.3 | % | 미상 | docs/research/2026-11-speed/W06-models.md:84 | 불명 |
| 즉 **증류 3B는 "8B의 | 70 | % | E098 | docs/research/2026-11-speed/W06-models.md:86 | 인용 |
| **증류 3B는 "8B의 품질을 | 2.5 | x | E098 | docs/research/2026-11-speed/W06-models.md:86 | 인용 |
| 방식으로 Qwen 7B→3B는 HE+의 | 95.7 | % | E098 | docs/research/2026-11-speed/W06-models.md:86 | 인용 |
| Qwen 7B→3B는 HE+의 95.7%를 | 2.46 | x | E098 | docs/research/2026-11-speed/W06-models.md:86 | 인용 |
| B( | 4.94 | x | 4.94x | docs/research/2026-11-speed/W06-models.md:89 | 불명 |
| B(4.94x)는 LCB | 66.5 | % | 4.94x | docs/research/2026-11-speed/W06-models.md:89 | 불명 |
| B( | 2.46 | x | 2.46x | docs/research/2026-11-speed/W06-models.md:90 | 불명 |
| B(2.46x)는 HE+ 기준 | 4.3 | % | 2.46x | docs/research/2026-11-speed/W06-models.md:90 | 불명 |
| 교체는 가능**, LCB 기준 | 40.7 | % | 2.46x | docs/research/2026-11-speed/W06-models.md:90 | 불명 |
| 공식 AWQ 평가(32B)에서 HE | 0.6 | % | E099 | docs/research/2026-11-speed/W06-models.md:91 | 인용 |
| AWQ 평가(32B)에서 HE MBPP+ | 0 | % | E099 | docs/research/2026-11-speed/W06-models.md:91 | 인용 |
| 평가(32B)에서 HE MBPP+ LCB | 1 | % | E099 | docs/research/2026-11-speed/W06-models.md:91 | 인용 |
| Wanda (LLaMA-7B, 비구조 | 50 | % | E101 | docs/research/2026-11-speed/W06-models.md:95 | 실측 |
| (LLaMA-7B, 비구조 WikiText 퍼플렉서티 | 27.8 | % | E101 | docs/research/2026-11-speed/W06-models.md:95 | 실측 |
| WikiText 퍼플렉서티 zero-shot 평균 | 9.6 | % | E101 | docs/research/2026-11-speed/W06-models.md:95 | 실측 |
| 프루닝은 17.29로 붕괴(E101). 지연은 | 312 | ms | E101 | docs/research/2026-11-speed/W06-models.md:95 | 실측 |
| 17.29로 붕괴(E101). 지연은 ms→ | 251 | ms | E101 | docs/research/2026-11-speed/W06-models.md:95 | 실측 |
| 붕괴(E101). 지연은 ms→251 ms(** | 19.6 | % | E101 | docs/research/2026-11-speed/W06-models.md:95 | 실측 |
| 붕괴(E101). 지연은 ms→251 ms(**-19.6% | 1.24 | x | E101 | docs/research/2026-11-speed/W06-models.md:95 | 실측 |
| Wanda 구조 | 50 | % | E101 | docs/research/2026-11-speed/W06-models.md:96 | 인용 |
| Wanda 구조 zero-shot | 19.1 | % | E101 | docs/research/2026-11-speed/W06-models.md:96 | 인용 |
| Wanda 구조 zero-shot LoRA | 12 | 시간 | E101 | docs/research/2026-11-speed/W06-models.md:96 | 인용 |
| 12시간 파인튜닝으로 54.46까지 복구( | 9.2 | % | E101 | docs/research/2026-11-speed/W06-models.md:96 | 인용 |
| SparseGPT**: 재학습 없이 | 50 | % | E101: "On smaller models (e.g., 7B | docs/research/2026-11-speed/W06-models.md:97 | 인용 |
| dense 가중치를 줄이지 않아 | 16 | GB | -4.3% HE+ | docs/research/2026-11-speed/W06-models.md:98 | 실측 |
| 적재 문제를 풀지 못한다. | 1.24 | x | -4.3% HE+ | docs/research/2026-11-speed/W06-models.md:98 | 실측 |
| 자료로 확인하지 못했다(**미확인**). 7B에서 | 9.6 | % | -4.3% HE+ | docs/research/2026-11-speed/W06-models.md:98 | 실측 |
| 확인하지 못했다(**미확인**). 7B에서 -9.6%(비구조) | 19.1 | % | -4.3% HE+ | docs/research/2026-11-speed/W06-models.md:98 | 실측 |
| 손실은 3B로 내려가는 손실( | 4.3 | % | -4.3% HE+ | docs/research/2026-11-speed/W06-models.md:98 | 실측 |
| 4bit에서 `tok/s P_eff)`로 스케일했다. | 60 | tok/s | 7.61 / P_eff | docs/research/2026-11-speed/W06-models.md:102 | 실측 |
| 오답을 잡아 pass@k를 최대 | 28.9 | % | E098 | docs/research/2026-11-speed/W06-models.md:122 | 인용 |
| 3B의 HE 84.1을 "7B의 | 95 | % | E098 | docs/research/2026-11-speed/W06-models.md:122 | 인용 |
| KV head)으로 7B(56 KiB)의 | 6.9 | x | E097 config | docs/research/2026-11-speed/W06-models.md:126 | 인용 |
| KiB)의 6.9x다(E097 config). 5×32k에 | 60 | GiB | E097 config | docs/research/2026-11-speed/W06-models.md:126 | 인용 |
| config). 5×32k에 GiB가 필요해 | 16 | GB | E097 config | docs/research/2026-11-speed/W06-models.md:126 | 인용 |
| 무관하다.** Gemma-2-9B는 논문 기준 | 8192 | 토큰 | Qwen 7B 카드도 vLLM static YaRN의 부작용을 경고한다, E091 | docs/research/2026-11-speed/W06-models.md:128 | 인용 |
| 문제를 풀지 못한다.** 비구조 | 50 | % | HE+ 80.5 | docs/research/2026-11-speed/W06-models.md:132 | 인용 |
| 저장량을 줄이지 않는다. 2:4는 | 19.1 | % | HE+ 80.5 | docs/research/2026-11-speed/W06-models.md:132 | 인용 |
| LCB 13.2로 8B(19.2) 대비 | 31.3 | % | E098 | docs/research/2026-11-speed/W06-models.md:134 | 인용 |
| Qwen 3B는 7B 대비 | 40.7 | % | E098 | docs/research/2026-11-speed/W06-models.md:134 | 인용 |
| evaluation to surpass an | 80 | % | 미상 | docs/research/2026-11-speed/W06-models.md:212 | 인용 |
| HumanEval+, achieving an impressive | 84.1 | % | 미상 | docs/research/2026-11-speed/W06-models.md:212 | 인용 |
| impressive Pass@1 accuracy of | 37.6 | % | 미상 | docs/research/2026-11-speed/W06-models.md:212 | 인용 |
| speedup of on LLaMA-7B | 251 | ms | e.g., 7B | docs/research/2026-11-speed/W06-models.md:239 | 인용 |
| (251ms as compared to | 312 | ms | e.g., 7B | docs/research/2026-11-speed/W06-models.md:239 | 인용 |
| structured sparse LLaMA-7B from | 48.53 | % | e.g., 7B | docs/research/2026-11-speed/W06-models.md:239 | 인용 |
| sparse LLaMA-7B from to | 54.46 | % | e.g., 7B | docs/research/2026-11-speed/W06-models.md:239 | 인용 |
| pruned to at least | 50 | % | GPT | docs/research/2026-11-speed/W06-models.md:248 | 인용 |
| the pass@k by up-to | 28.9 | % | 미상 | docs/research/2026-11-speed/W06-models.md:257 | 인용 |
| docstrings, our model solves | 28.8 | % | 미상 | docs/research/2026-11-speed/W06-models.md:275 | 인용 |
| 미상 | 2.6 | x | 2.6x | docs/research/2026-11-speed/W06-models.md:311 | 인용 |
| 우리 baseline 실측 KV | 8.81 | GiB | 401 | docs/research/2026-11-speed/W06-models.md:332 | 실측 |

### docs/research/2026-11-speed/W07-training.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| ctx, slots, RTX Ti | 16 | GB | 고정 | docs/research/2026-11-speed/W07-training.md:6 | 불명 |
| baseline(고정)**: TTFT | 21300 | ms | 고정 | docs/research/2026-11-speed/W07-training.md:7 | 불명 |
| ms, 단일 스트림 약 | 60 | tok/s | 고정 | docs/research/2026-11-speed/W07-training.md:7 | 불명 |
| 약 tok/s, 5동시 합산 | 59.2 | tok/s | 고정 | docs/research/2026-11-speed/W07-training.md:7 | 불명 |
| tok/s, 5동시 24k 합산 | 34.9 | tok/s | 고정 | docs/research/2026-11-speed/W07-training.md:7 | 불명 |
| 없음"을 명시하므로 **속도 이득 | 0 | % | 4.05T | docs/research/2026-11-speed/W07-training.md:13 | 인용 |
| 없음"을 명시하므로 **속도 이득 | 1 | x | 4.05T | docs/research/2026-11-speed/W07-training.md:13 | 인용 |
| 이고, from-scratch 7B 사전학습은 | 16 | GB | 4.05T | docs/research/2026-11-speed/W07-training.md:13 | 인용 |
| BF16 dense TFLOPS, MFU | 20 | % | E114 의 H800 임대 가정 | docs/research/2026-11-speed/W07-training.md:19 | 계산 |
| 미상 | 1 | x | 0% | docs/research/2026-11-speed/W07-training.md:23 | 불명 |
| x | 0 | % | 0% | docs/research/2026-11-speed/W07-training.md:23 | 불명 |
| 미상 | 1 | x | 0% | docs/research/2026-11-speed/W07-training.md:24 | 불명 |
| x | 0 | % | 0% | docs/research/2026-11-speed/W07-training.md:24 | 불명 |
| 임대 | 61 | 초 | E119 | docs/research/2026-11-speed/W07-training.md:25 | 인용 |
| 임대 초과 전력 | 0.83 | 초 | E119 | docs/research/2026-11-speed/W07-training.md:25 | 인용 |
| 미상 | 1 | x | E119 | docs/research/2026-11-speed/W07-training.md:25 | 인용 |
| x | 0 | % | E119 | docs/research/2026-11-speed/W07-training.md:25 | 인용 |
| 미상 | 1 | x | 시간 | docs/research/2026-11-speed/W07-training.md:26 | 실측 |
| x | 0 | % | 시간 | docs/research/2026-11-speed/W07-training.md:26 | 실측 |
| 미상 | 1 | x | 시간·비용 | docs/research/2026-11-speed/W07-training.md:27 | 인용 |
| x | 0 | % | 시간·비용 | docs/research/2026-11-speed/W07-training.md:27 | 인용 |
| 미상 | 1 | x | 시간 | docs/research/2026-11-speed/W07-training.md:28 | 실측 |
| x | 0 | % | 시간 | docs/research/2026-11-speed/W07-training.md:28 | 실측 |
| 논문 표기는 `3.8×10^25`(E113)다. **오차 | 0.24 | % | E113 | docs/research/2026-11-speed/W07-training.md:57 | 계산 |
| 는 Chinchilla 의 "파라미터당 | 20 | 토큰 | E112 | docs/research/2026-11-speed/W07-training.md:59 | 인용 |
| 수다(E115). 즉 **Chinchilla 최적점의 | 29 | 배 | E115 | docs/research/2026-11-speed/W07-training.md:60 | 인용 |
| GHz, Tensor(AI) AI TOPS | 16 | GB | E122 | docs/research/2026-11-speed/W07-training.md:64 | 계산 |
| TFLOPS'%(759/8)); print('B3 bf16 dense | 4 | x | 4608*2*2.57e9*4/1e12 | docs/research/2026-11-speed/W07-training.md:69 | 불명 |
| B3 bf16 dense | 4 | x | 4x fp32 | docs/research/2026-11-speed/W07-training.md:77 | 불명 |
| B2: AI TOPS FP4 | 4 | 배 | 미상 | docs/research/2026-11-speed/W07-training.md:81 | 인용 |
| TOPS FP4 4배 희소화 | 2 | 배 | 미상 | docs/research/2026-11-speed/W07-training.md:81 | 인용 |
| 미확인**이나, 아래 B3 와 | 0.15 | % | 미상 | docs/research/2026-11-speed/W07-training.md:81 | 인용 |
| 405B 에서 BF16 MFU | 43 | % | 430 TFLOPs/GPU, E113 | docs/research/2026-11-speed/W07-training.md:84 | 계산 |
| E113)이므로, 단일 소비자 카드의 | 20 | % | 430 TFLOPs/GPU, E113 | docs/research/2026-11-speed/W07-training.md:84 | 계산 |
| 카드의 는 **낙관적**이다. 그래서 | 43 | % | 430 TFLOPs/GPU, E113 | docs/research/2026-11-speed/W07-training.md:84 | 계산 |
| MFU | 5 | % | 1136.3 y | docs/research/2026-11-speed/W07-training.md:97 | 불명 |
| MFU | 10 | % | 568.1 y | docs/research/2026-11-speed/W07-training.md:98 | 불명 |
| MFU | 20 | % | 284.1 y | docs/research/2026-11-speed/W07-training.md:99 | 불명 |
| MFU | 43 | % | 132.1 y | docs/research/2026-11-speed/W07-training.md:100 | 불명 |
| MFU 를 | 43 | % | 데이터센터 최고치 | docs/research/2026-11-speed/W07-training.md:103 | 불명 |
| 43%(데이터센터 최고치)로 올려도 4.6년 | 20 | % | 데이터센터 최고치 | docs/research/2026-11-speed/W07-training.md:103 | 불명 |
| 비용 환산(위 | 20 | % | 위 20% 행 기준, `86,078 h` | docs/research/2026-11-speed/W07-training.md:105 | 계산 |
| 1장(실효 TFLOPS)** 으로 돌리면 | 4083 | 시간 | E113 | docs/research/2026-11-speed/W07-training.md:120 | 인용 |
| print('distill gen 1B tok | 60 | tok/s | 'student 1B tok = %.0f h'%(6*7e9*1e9/eff/3600 | docs/research/2026-11-speed/W07-training.md:125 | 불명 |
| distill gen 1B tok | 60 | tok/s | 193 d | docs/research/2026-11-speed/W07-training.md:134 | 불명 |
| 50M 토큰 h**, 처리량 | 452 | tok/s | 7B 학습 기준 | docs/research/2026-11-speed/W07-training.md:138 | 불명 |
| 1B 토큰을 **우리 baseline | 60 | tok/s | 193일 | docs/research/2026-11-speed/W07-training.md:139 | 불명 |
| 학습 메모리 하한 | 16 | GB | 미상 | docs/research/2026-11-speed/W07-training.md:141 | 불명 |
| python -c "[print('% | 6 | s | '14B',14e9 | docs/research/2026-11-speed/W07-training.md:144 | 불명 |
| %5.1f grads2 %5.1f masterfp32 | 4 | % | '14B',14e9 | docs/research/2026-11-speed/W07-training.md:144 | 불명 |
| weights2 grads2 masterfp32 adam8 | 112 | GB | 미상 | docs/research/2026-11-speed/W07-training.md:148 | 불명 |
| weights2 grads2 masterfp32 adam8 | 224 | GB | 미상 | docs/research/2026-11-speed/W07-training.md:149 | 불명 |
| mixed precision)의 모델 상태만 | 112 | GB | 모든 가중치가 학습 대상 | docs/research/2026-11-speed/W07-training.md:152 | 인용 |
| 모델 상태만 GB** 다. | 16 | GB | 모든 가중치가 학습 대상 | docs/research/2026-11-speed/W07-training.md:152 | 인용 |
| GB** 다. 16GB 카드의 | 7 | 배 | 모든 가중치가 학습 대상 | docs/research/2026-11-speed/W07-training.md:152 | 인용 |
| MB 그래디언트로 65B 를 | 48 | GB | 모든 가중치가 학습 대상 | docs/research/2026-11-speed/W07-training.md:152 | 인용 |
| **어댑터를 병합하면 원본과 같아지고( | 0 | % | 음의 이득 | docs/research/2026-11-speed/W07-training.md:159 | 인용 |
| 않으면 느려진다(음의 이득)**. `TTFT | 21300 | ms | 음의 이득 | docs/research/2026-11-speed/W07-training.md:159 | 인용 |
| 이득)**. `TTFT ms` 든 | 60 | tok/s | 음의 이득 | docs/research/2026-11-speed/W07-training.md:159 | 인용 |
| TTFT | 21300 | ms | 32k ctx, 5 slots | docs/research/2026-11-speed/W07-training.md:162 | 불명 |
| 단일 | 60 | tok/s | −1.3% | docs/research/2026-11-speed/W07-training.md:163 | 불명 |
| 단일 tok/s 5동시 합산 | 59.2 | tok/s | −1.3% | docs/research/2026-11-speed/W07-training.md:163 | 불명 |
| tok/s 는 **이미 포화**(− | 1.3 | % | −1.3% | docs/research/2026-11-speed/W07-training.md:163 | 불명 |
| **이미 포화**(−1.3%)다. 24k 합산 | 34.9 | tok/s | −1.3% | docs/research/2026-11-speed/W07-training.md:163 | 불명 |
| 출력토큰/60 로 계산된다. 출력 | 140 | 토큰 | 미상 | docs/research/2026-11-speed/W07-training.md:164 | 계산 |
| 계산된다. 출력 토큰이면 후단이 | 3333 | ms | 미상 | docs/research/2026-11-speed/W07-training.md:164 | 계산 |
| 출력 토큰이면 후단이 ms→ | 2333 | ms | 미상 | docs/research/2026-11-speed/W07-training.md:164 | 계산 |
| 후단이 ms→2,333 ms 로 | 30 | % | 미상 | docs/research/2026-11-speed/W07-training.md:164 | 계산 |
| `GPU_MEM_UTIL 이면 vLLM 이 | 16 | GB | E118 | docs/research/2026-11-speed/W07-training.md:166 | 실측 |
| 이 16GB 중 약 | 14.4 | GB | E118 | docs/research/2026-11-speed/W07-training.md:166 | 실측 |
| 7B QLoRA 실측 피크는 | 15.9 | GB | E118 | docs/research/2026-11-speed/W07-training.md:166 | 실측 |
| 우리 환경에서 산술적으로 배제된다.** | 112 | GB | 최선 MFU | docs/research/2026-11-speed/W07-training.md:170 | 불명 |
| 배제된다.** 112GB 모델 상태(4절)를 | 16 | GB | 최선 MFU | docs/research/2026-11-speed/W07-training.md:170 | 불명 |
| 늘고, 우리 환경에서는 `토큰/ | 60 | tok/s | − | docs/research/2026-11-speed/W07-training.md:177 | 실측 |
| memory during backpropagation", E118). | 16 | GB | 피크 14.7~15.9GB, E117 | docs/research/2026-11-speed/W07-training.md:179 | 인용 |
| backpropagation", E118). 16GB 경계(피크 | 15.9 | GB | 피크 14.7~15.9GB, E117 | docs/research/2026-11-speed/W07-training.md:179 | 인용 |
| 공식 문서의 faster with | 70 | % | E116 | docs/research/2026-11-speed/W07-training.md:183 | 인용 |
| 우리가 줄이려는 것은 TTFT | 21300 | ms | E116 | docs/research/2026-11-speed/W07-training.md:183 | 인용 |
| 것은 TTFT ms 와 | 60 | tok/s | E116 | docs/research/2026-11-speed/W07-training.md:183 | 인용 |
| 현행 7B 모델은 그 | 29 | 배 | 4.05T, E115 | docs/research/2026-11-speed/W07-training.md:185 | 인용 |
| 284년**이다. 비용도 전력 으로 | 29 | 배 | 4.05T, E115 | docs/research/2026-11-speed/W07-training.md:185 | 인용 |
| 카드의 학습 MFU 미확인.** | 20 | % | E113 | docs/research/2026-11-speed/W07-training.md:197 | 인용 |
| MFU 미확인.** 는 데이터센터 | 43 | % | E113 | docs/research/2026-11-speed/W07-training.md:197 | 인용 |
| **가정**이다. 해소: 7B QLoRA | 1 | 시간 | E113 | docs/research/2026-11-speed/W07-training.md:197 | 인용 |
| embedding models faster with | 70 | % | 홈 | docs/research/2026-11-speed/W07-training.md:221 | 인용 |

### docs/research/2026-11-speed/W08-platform.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| WSL2 네이티브 리눅스)이 TTFT | 21.3 | 초 | WDDM · WSL2 · 네이티브 리눅스 | docs/research/2026-11-speed/W08-platform.md:1 | 불명 |
| ctx slots RTX Ti | 16 | GB | 미상 | docs/research/2026-11-speed/W08-platform.md:4 | 불명 |
| baseline: TTFT | 21300 | ms | 미상 | docs/research/2026-11-speed/W08-platform.md:5 | 불명 |
| ms, 단일 스트림 약 | 60 | tok/s | 미상 | docs/research/2026-11-speed/W08-platform.md:5 | 불명 |
| 약 tok/s, 5동시 합산 | 59.2 | tok/s | 미상 | docs/research/2026-11-speed/W08-platform.md:5 | 불명 |
| tok/s, 5동시 24k 합산 | 34.9 | tok/s | 미상 | docs/research/2026-11-speed/W08-platform.md:5 | 불명 |
| 플랫폼만 바꿔서 | 21.3 | 초 | 엔진 내부 고정 동작, 전송 계층, 측정 정의 | docs/research/2026-11-speed/W08-platform.md:12 | 실측 |
| 플랫폼 기인 지연의 상한은 | 0.4 | 초 | 엔진 내부 고정 동작, 전송 계층, 측정 정의 | docs/research/2026-11-speed/W08-platform.md:12 | 실측 |
| 기인 지연의 상한은 **0.02~0.4초( | 21.3 | 초 | 엔진 내부 고정 동작, 전송 계층, 측정 정의 | docs/research/2026-11-speed/W08-platform.md:12 | 실측 |
| 기인 지연의 상한은 **0.02~0.4초(21.3초의 | 1.9 | % | 엔진 내부 고정 동작, 전송 계층, 측정 정의 | docs/research/2026-11-speed/W08-platform.md:12 | 실측 |
| 아래 "TTFT 예산"에 있다. | 21.3 | 초 | 엔진 내부 고정 동작, 전송 계층, 측정 정의 | docs/research/2026-11-speed/W08-platform.md:12 | 실측 |
| 예산"에 있다. 21.3초의 나머지 | 20.9 | 초 | 엔진 내부 고정 동작, 전송 계층, 측정 정의 | docs/research/2026-11-speed/W08-platform.md:12 | 실측 |
| 리눅스 대비 디코드에서 약 | 26 | % | 첫 토큰 | docs/research/2026-11-speed/W08-platform.md:13 | 인용 |
| 대비 디코드에서 약 vs | 164 | tok/s | 첫 토큰 | docs/research/2026-11-speed/W08-platform.md:13 | 인용 |
| 메모리 미사용 시 step당 | 1.29 | ms | 첫 토큰 | docs/research/2026-11-speed/W08-platform.md:13 | 인용 |
| -lms 로 요청 전 | 30 | 초 | 문헌상 13~350 ms, E137 | docs/research/2026-11-speed/W08-platform.md:15 | 인용 |
| 기록하면, 유휴→부스트 전환 지연(문헌상 | 350 | ms | 문헌상 13~350 ms, E137 | docs/research/2026-11-speed/W08-platform.md:15 | 인용 |
| 전환 지연(문헌상 ms, E137)이 | 21.3 | 초 | 문헌상 13~350 ms, E137 | docs/research/2026-11-speed/W08-platform.md:15 | 인용 |
| 디코드 | 26 | % | 계산 | docs/research/2026-11-speed/W08-platform.md:23 | 실측 |
| 디코드 | 164 | tok/s | 계산 | docs/research/2026-11-speed/W08-platform.md:23 | 실측 |
| E136 기준 계산: 단일 | 75.6 | tok/s | 계산 | docs/research/2026-11-speed/W08-platform.md:23 | 실측 |
| 계산: 단일 tok/s, 5동시 | 74.6 | tok/s | 계산 | docs/research/2026-11-speed/W08-platform.md:23 | 실측 |
| tok/s, 5동시 tok/s). TTFT는 | 0.4 | s | 계산 | docs/research/2026-11-speed/W08-platform.md:23 | 실측 |
| 5동시 tok/s). TTFT는 s(-0.1 | 1.9 | % | 계산 | docs/research/2026-11-speed/W08-platform.md:23 | 실측 |
| 상한(아래 예산). 5동시 24k는 | 44 | tok/s | 계산 | docs/research/2026-11-speed/W08-platform.md:23 | 실측 |
| 조건부** | 21.3 | 초 | 계산 | docs/research/2026-11-speed/W08-platform.md:23 | 실측 |
| 전환 지연 제거로 TTFT | 350 | ms | 최대 1.6% | docs/research/2026-11-speed/W08-platform.md:24 | 인용 |
| 지연 제거로 TTFT ms(-0.06 | 1.6 | % | 최대 1.6% | docs/research/2026-11-speed/W08-platform.md:24 | 인용 |
| 보조 수단**(최대 | 1.6 | % | 최대 1.6% | docs/research/2026-11-speed/W08-platform.md:24 | 인용 |
| 문서상 성능 손실 **최대 | 7 | % | 악화 방향 | docs/research/2026-11-speed/W08-platform.md:25 | 인용 |
| 손실 **최대 전력 **최대 | 20 | % | 악화 방향 | docs/research/2026-11-speed/W08-platform.md:25 | 인용 |
| 전력 **최대 절감(E138). TTFT | 7 | % | 악화 방향 | docs/research/2026-11-speed/W08-platform.md:25 | 인용 |
| x16 대비 x8이어도 대역폭 | 50 | % | 슬롯 확인·이동 | docs/research/2026-11-speed/W08-platform.md:27 | 인용 |
| 대역폭 50%지만 TTFT 기여 | 1 | % | 슬롯 확인·이동 | docs/research/2026-11-speed/W08-platform.md:27 | 인용 |
| 1회, 디코드는 VRAM 내부). | 21.3 | 초 | 슬롯 확인·이동 | docs/research/2026-11-speed/W08-platform.md:27 | 인용 |
| 디코드는 VRAM 내부). 21.3초의 | 1 | % | 슬롯 확인·이동 | docs/research/2026-11-speed/W08-platform.md:27 | 인용 |
| 디코드는 VRAM 내부). 21.3초의 | 213 | ms | 슬롯 확인·이동 | docs/research/2026-11-speed/W08-platform.md:27 | 인용 |
| 기각** TTFT | 21.3 | 초 | 슬롯 확인·이동 | docs/research/2026-11-speed/W08-platform.md:27 | 인용 |
| WSL2 기본 호스트 RAM의 | 50 | % | 현상 유지 | docs/research/2026-11-speed/W08-platform.md:28 | 인용 |
| RAM의 swap Windows 메모리의 | 25 | % | 현상 유지 | docs/research/2026-11-speed/W08-platform.md:28 | 인용 |
| `memory | 32 | GB | 현상 유지 | docs/research/2026-11-speed/W08-platform.md:28 | 인용 |
| `memory=32GB`, `swap | 8 | GB | 현상 유지 | docs/research/2026-11-speed/W08-platform.md:28 | 인용 |
| 상주하는 동안 TTFT 변화 | 0 | % | 현상 유지 | docs/research/2026-11-speed/W08-platform.md:28 | 인용 |
| 발생 시에만 악화(정량 **미확인**). | 32 | GB | 현상 유지 | docs/research/2026-11-speed/W08-platform.md:28 | 인용 |
| GB 호스트면 WSL 기본 | 16 | GB | 현상 유지 | docs/research/2026-11-speed/W08-platform.md:28 | 인용 |
| `wsl --shutdown`, 적용까지 약 | 8 | 초 | 현상 유지 | docs/research/2026-11-speed/W08-platform.md:28 | 인용 |
| 유휴→P0 전환 | 350 | ms | 듀얼부팅 | docs/research/2026-11-speed/W08-platform.md:29 | 실측 |
| Quadro 실측, E137). TTFT | 1.6 | % | 듀얼부팅 | docs/research/2026-11-speed/W08-platform.md:29 | 실측 |
| Quadro 실측, E137). TTFT | 21.3 | 초 | 듀얼부팅 | docs/research/2026-11-speed/W08-platform.md:29 | 실측 |
| E137). TTFT 21.3초의 최대 | 1.6 | % | 듀얼부팅 | docs/research/2026-11-speed/W08-platform.md:29 | 실측 |
| 표의 "예상 영향"에서 %는 | 21300 | ms | Blackwell | docs/research/2026-11-speed/W08-platform.md:33 | 실측 |
| TTFT 예산 플랫폼이 | 21.3 | 초 | 미상 | docs/research/2026-11-speed/W08-platform.md:49 | 불명 |
| 근거 있는 값 | 21.3 | 초 | 미상 | docs/research/2026-11-speed/W08-platform.md:51 | 불명 |
| GPU 유휴 | 1.29 | ms | E132, 기본 WSL2 | docs/research/2026-11-speed/W08-platform.md:53 | 인용 |
| chunk로 step 처리 시 | 15 | ms | E132, 기본 WSL2 | docs/research/2026-11-speed/W08-platform.md:53 | 인용 |
| step 처리 시 ms** | 0.07 | % | E132, 기본 WSL2 | docs/research/2026-11-speed/W08-platform.md:53 | 인용 |
| 미상 | 350 | ms | E137, 다른 GPU | docs/research/2026-11-speed/W08-platform.md:54 | 인용 |
| 미상 | 350 | ms | E137, 다른 GPU | docs/research/2026-11-speed/W08-platform.md:54 | 인용 |
| 미상 | 1.6 | % | E137, 다른 GPU | docs/research/2026-11-speed/W08-platform.md:54 | 인용 |
| 미상 | 26 | % | E136 | docs/research/2026-11-speed/W08-platform.md:56 | 인용 |
| **이후** 비용. TTFT 기여 | 0 | % | E136 | docs/research/2026-11-speed/W08-platform.md:56 | 인용 |
| **이후** 비용. TTFT 기여 | 0 | % | E136 | docs/research/2026-11-speed/W08-platform.md:56 | 인용 |
| 약 | 0.4 | 초 | 미상 | docs/research/2026-11-speed/W08-platform.md:57 | 불명 |
| 미상 | 1.9 | % | 미상 | docs/research/2026-11-speed/W08-platform.md:57 | 불명 |
| step당 제출 비용을 | 2 | 배 | 21,300/12 | docs/research/2026-11-speed/W08-platform.md:59 | 불명 |
| 제출 비용을 2배로 잡아도( | 2.6 | ms | 21,300/12 | docs/research/2026-11-speed/W08-platform.md:59 | 불명 |
| 2배로 잡아도(2.6 ms/step) step | 31 | ms | 21,300/12 | docs/research/2026-11-speed/W08-platform.md:59 | 불명 |
| 잡아도(2.6 ms/step) step ms다. | 21.3 | 초 | 21,300/12 | docs/research/2026-11-speed/W08-platform.md:59 | 불명 |
| 플랫폼 기인분으로 설명하려면 step당 | 1.7 | 초 | 21,300/12 | docs/research/2026-11-speed/W08-platform.md:59 | 불명 |
| 따라서 W08의 판정은 "플랫폼은 | 21.3 | 초 | 21,300/12 | docs/research/2026-11-speed/W08-platform.md:59 | 불명 |
| 글: 긴 커널(Blender)은 네이티브와 | 1 | % | E129 | docs/research/2026-11-speed/W08-platform.md:68 | 인용 |
| 이내**, 최악 조건(GenomeWorks)도 네이티브의 | 90 | % | E129 | docs/research/2026-11-speed/W08-platform.md:68 | 인용 |
| Windows가 WSL2보다 **느렸다** vs | 76.2 | tok/s | E136 | docs/research/2026-11-speed/W08-platform.md:70 | 실측 |
| vs tok/s, 웜 부팅은 | 4.4 | 배 | E136 | docs/research/2026-11-speed/W08-platform.md:70 | 실측 |
| RTX WSL2 W에서 `meanTTFT | 221.73 | ms | E135 | docs/research/2026-11-speed/W08-platform.md:71 | 실측 |
| W에서 `meanTTFT=221.73 ms`(C1), C8에서도 | 1074.77 | ms | E135 | docs/research/2026-11-speed/W08-platform.md:71 | 실측 |
| 동시성 1과 8에서 같은 | 21.3 | 초 | 부하·배치에 비례 | docs/research/2026-11-speed/W08-platform.md:73 | 불명 |
| 비례)과 맞지 않는다. **W08은 | 21.3 | 초 | 부하·배치에 비례 | docs/research/2026-11-speed/W08-platform.md:73 | 불명 |
| 단일 스트림 | 60 | tok/s | +20~26%, E136 외삽·계산 | docs/research/2026-11-speed/W08-platform.md:77 | 계산 |
| 단일 스트림 tok/s | 75.6 | tok/s | +20~26%, E136 외삽·계산 | docs/research/2026-11-speed/W08-platform.md:77 | 계산 |
| 단일 스트림 tok/s tok/s**(+20 | 26 | % | +20~26%, E136 외삽·계산 | docs/research/2026-11-speed/W08-platform.md:77 | 계산 |
| 동시 합산 | 74.6 | tok/s | 계산 | docs/research/2026-11-speed/W08-platform.md:78 | 계산 |
| 동시 24k 합산 | 44 | tok/s | 계산 | docs/research/2026-11-speed/W08-platform.md:79 | 계산 |
| TTFT | 21280 | ms | -0.1~-1.6%, 계산 | docs/research/2026-11-speed/W08-platform.md:80 | 계산 |
| TTFT ms**(-0.1 | 1.6 | % | -0.1~-1.6%, 계산 | docs/research/2026-11-speed/W08-platform.md:80 | 계산 |
| 즉 듀얼부팅의 값은 "TTFT | 21.3 | 초 | 미상 | docs/research/2026-11-speed/W08-platform.md:82 | 불명 |
| "TTFT 21.3초"가 아니라 "디코드 | 20 | % | 미상 | docs/research/2026-11-speed/W08-platform.md:82 | 불명 |
| 21.3초"가 아니라 "디코드 20%대"다. | 21.3 | 초 | 미상 | docs/research/2026-11-speed/W08-platform.md:82 | 불명 |
| P-state 기록** 요청 | 30 | 초 | 미상 | docs/research/2026-11-speed/W08-platform.md:86 | 인용 |
| 시점에 P8→P0 상승 구간이 | 350 | ms | 미상 | docs/research/2026-11-speed/W08-platform.md:86 | 인용 |
| 느린 실측이 있다(66.0 vs | 76.2 | tok/s | 66.0 vs 76.2 tok/s | docs/research/2026-11-speed/W08-platform.md:99 | 실측 |
| 한 리뷰에서는 throughput 비용 | 2 | % | E132 인용 | docs/research/2026-11-speed/W08-platform.md:100 | 실측 |
| 측정됐다(E132 인용). 이득은 디코드 | 15 | % | E132 인용 | docs/research/2026-11-speed/W08-platform.md:100 | 실측 |
| 적용에 `wsl --shutdown`과 약 | 8 | 초 | 미상 | docs/research/2026-11-speed/W08-platform.md:101 | 실측 |
| 재빌드 비용이 크고, 기존 | 21.3 | 초 | 미상 | docs/research/2026-11-speed/W08-platform.md:102 | 계산 |
| 무엇보다 TTFT 기대 이득이 | 0.4 | 초 | 미상 | docs/research/2026-11-speed/W08-platform.md:102 | 계산 |
| 큰 역효과는 "플랫폼을 바꿨는데 | 21.3 | 초 | 스트리밍 TTFT 측정 정의 | docs/research/2026-11-speed/W08-platform.md:104 | 실측 |
| 미상 | 50 | % | ms.date | docs/research/2026-11-speed/W08-platform.md:118 | 인용 |
| the default V2 runner | 12 | % | −12% | docs/research/2026-11-speed/W08-platform.md:120 | 인용 |
| "Batch-1 decode, Qwen3-8B-AWQ | 7.8 | ms | −12% | docs/research/2026-11-speed/W08-platform.md:120 | 인용 |
| Qwen3-8B-AWQ: ms per token | 12 | % | −12% | docs/research/2026-11-speed/W08-platform.md:120 | 인용 |
| "meanTTFT | 221.73 | ms | syv-ai/HyperQwen | docs/research/2026-11-speed/W08-platform.md:123 | 실측 |
| "The WSL2 column's | 20 | % | benchmark | docs/research/2026-11-speed/W08-platform.md:124 | 실측 |
| "significant power (up to | 20 | % | maximum up to 7% | docs/research/2026-11-speed/W08-platform.md:126 | 실측 |
| loss (maximum up to | 7 | % | maximum up to 7% | docs/research/2026-11-speed/W08-platform.md:126 | 실측 |

### docs/research/2026-11-speed/W09-workload.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| ctx slots RTX Ti | 16 | GB | 미상 | docs/research/2026-11-speed/W09-workload.md:5 | 불명 |
| baseline(부모 제공): TTFT | 21300 | ms | 부모 제공 | docs/research/2026-11-speed/W09-workload.md:6 | 불명 |
| ms, 단일 스트림 약 | 60 | tok/s | 부모 제공 | docs/research/2026-11-speed/W09-workload.md:6 | 불명 |
| 약 tok/s, 5동시 합산 | 59.2 | tok/s | 부모 제공 | docs/research/2026-11-speed/W09-workload.md:6 | 불명 |
| tok/s, 5동시 24k 합산 | 34.9 | tok/s | 부모 제공 | docs/research/2026-11-speed/W09-workload.md:6 | 불명 |
| tokens | 8.81 | GiB | 8.81 GiB | docs/research/2026-11-speed/W09-workload.md:13 | 불명 |
| 미상 | 32768 | 토큰 | 미상 | docs/research/2026-11-speed/W09-workload.md:14 | 불명 |
| 토큰 동시성 | 5.03 | x | 미상 | docs/research/2026-11-speed/W09-workload.md:14 | 불명 |
| 모델 로딩 | 5.2036 | GiB | 미상 | docs/research/2026-11-speed/W09-workload.md:15 | 불명 |
| VRAM 실측 P10 한도 | 15739 | MiB | 미상 | docs/research/2026-11-speed/W09-workload.md:16 | 실측 |
| MiB | 16000 | MiB | 미상 | docs/research/2026-11-speed/W09-workload.md:16 | 실측 |
| 약 | 2500 | tok/s | 미상 | docs/research/2026-11-speed/W09-workload.md:17 | 불명 |
| 약 tok/s 약 | 1100 | tok/s | 미상 | docs/research/2026-11-speed/W09-workload.md:17 | 불명 |
| 미상 | 6354 | ms | 2,039 / 8,039 / 16,039 tok | docs/research/2026-11-speed/W09-workload.md:18 | 불명 |
| 유휴 | 5 | s | 미상 | docs/research/2026-11-speed/W09-workload.md:19 | 불명 |
| 유휴 5s | 35 | s | 미상 | docs/research/2026-11-speed/W09-workload.md:19 | 불명 |
| 유휴 5s 35s | 125 | s | 미상 | docs/research/2026-11-speed/W09-workload.md:19 | 불명 |
| 미상 | 21259 | ms | 미상 | docs/research/2026-11-speed/W09-workload.md:19 | 불명 |
| k 5스트림 TTFT p50 | 27301 | ms | 미상 | docs/research/2026-11-speed/W09-workload.md:20 | 불명 |
| 5스트림 ITL p50 합산 | 25.63 | ms | 미상 | docs/research/2026-11-speed/W09-workload.md:21 | 불명 |
| ms | 27.31 | tok/s | 미상 | docs/research/2026-11-speed/W09-workload.md:21 | 불명 |
| 미상 | 29.64 | tok/s | 2회 | docs/research/2026-11-speed/W09-workload.md:22 | 불명 |
| tok/s, 스트림 최소 | 5.36 | tok/s | 2회 | docs/research/2026-11-speed/W09-workload.md:22 | 불명 |
| 미상 | 27.88 | ms | 3회 | docs/research/2026-11-speed/W09-workload.md:23 | 불명 |
| "5스트림 24k 측정의 TTFT | 21.5 | 초 | 미상 | docs/research/2026-11-speed/W09-workload.md:26 | 실측 |
| 표는 24k 5스트림 TTFT를 | 27301 | ms | 미상 | docs/research/2026-11-speed/W09-workload.md:26 | 실측 |
| 이 문서는 표 값 | 27301 | ms | 미상 | docs/research/2026-11-speed/W09-workload.md:26 | 실측 |
| 표 값 ms와 P3:159의 | 1100 | tok/s | 미상 | docs/research/2026-11-speed/W09-workload.md:26 | 실측 |
| P3:176은 "VRAM 여유 | 570 | MiB | 15,739 / 16,000 | docs/research/2026-11-speed/W09-workload.md:27 | 실측 |
| MiB", P3:205는 "VRAM 여유가 | 61 | MiB | 15,739 / 16,000 | docs/research/2026-11-speed/W09-workload.md:27 | 실측 |
| **미확인**. 이 문서는 보수적인 | 61 | MiB | 15,739 / 16,000 | docs/research/2026-11-speed/W09-workload.md:27 | 실측 |
| 유휴 콜드 스타트 | 21.3 | s | 미상 | docs/research/2026-11-speed/W09-workload.md:35 | 불명 |
| 스타트 s 또는 prefill | 3 | s | 미상 | docs/research/2026-11-speed/W09-workload.md:35 | 불명 |
| 합산 | 34.9 | tok/s | 미상 | docs/research/2026-11-speed/W09-workload.md:36 | 불명 |
| 합산 tok/s, 스트림당 ITL | 25.6 | ms | 미상 | docs/research/2026-11-speed/W09-workload.md:36 | 불명 |
| 턴당 TTFT (prefill | 9.6 | s | prefill 9.6 s | docs/research/2026-11-speed/W09-workload.md:38 | 불명 |
| 지연, 그중 TTFT 비중 | 72 | % | 2×8.2k = 10% | docs/research/2026-11-speed/W09-workload.md:48 | 계산 |
| TTFT 비중 72%(유휴 후) | 37 | % | 2×8.2k = 10% | docs/research/2026-11-speed/W09-workload.md:48 | 계산 |
| 프롬프트 재계산 제거 TTFT | 3.05 | s | 2×8.2k = 10% | docs/research/2026-11-speed/W09-workload.md:48 | 계산 |
| 재계산 제거 TTFT s | 0.08 | s | 2×8.2k = 10% | docs/research/2026-11-speed/W09-workload.md:48 | 계산 |
| 제거 TTFT s s(− | 97 | % | 2×8.2k = 10% | docs/research/2026-11-speed/W09-workload.md:48 | 계산 |
| s(−97%, 산술) 유휴 워밍업 | 45 | s | 2×8.2k = 10% | docs/research/2026-11-speed/W09-workload.md:48 | 계산 |
| s 주기 콜드 스타트 | 21.3 | s | 2×8.2k = 10% | docs/research/2026-11-speed/W09-workload.md:48 | 계산 |
| 콜드 스타트 s 제거(− | 72 | % | 2×8.2k = 10% | docs/research/2026-11-speed/W09-workload.md:48 | 계산 |
| decoding 출력 tok는 전체의 | 37 | % | 2×8.2k = 10% | docs/research/2026-11-speed/W09-workload.md:48 | 계산 |
| KV KV 압력이 없다(2×8.2k | 10 | % | 2×8.2k = 10% | docs/research/2026-11-speed/W09-workload.md:48 | 계산 |
| 수치 없음, VRAM 여유 | 61 | MiB | 2×8.2k = 10% | docs/research/2026-11-speed/W09-workload.md:48 | 계산 |
| 24k가 12청크→3청크, TTFT 상한 | 75 | % | 출력이 컨텍스트를 복사할 때만 | docs/research/2026-11-speed/W09-workload.md:49 | 인용 |
| −75%(산술) FP8 KV: 같은 | 8.81 | GiB | 출력이 컨텍스트를 복사할 때만 | docs/research/2026-11-speed/W09-workload.md:49 | 인용 |
| 5동시 합산 vs 단일 | 1.3 | % | 출력이 컨텍스트를 복사할 때만 | docs/research/2026-11-speed/W09-workload.md:49 | 인용 |
| 예산의 APC 이라 여유 | 0.63 | % | 출력이 컨텍스트를 복사할 때만 | docs/research/2026-11-speed/W09-workload.md:49 | 인용 |
| 여유 컨텍스트 확대·모델 확대 | 5.03 | x | 출력이 컨텍스트를 복사할 때만 | docs/research/2026-11-speed/W09-workload.md:49 | 인용 |
| 이미 정확히 맞고 VRAM | 61 | MiB | 출력이 컨텍스트를 복사할 때만 | docs/research/2026-11-speed/W09-workload.md:49 | 인용 |
| 30회 호출의 이력 재계산 | 186 | s | −99.7% | docs/research/2026-11-speed/W09-workload.md:50 | 계산 |
| 호출의 이력 재계산 s | 6 | s | −99.7% | docs/research/2026-11-speed/W09-workload.md:50 | 계산 |
| 이력 재계산 s s(− | 97 | % | −99.7% | docs/research/2026-11-speed/W09-workload.md:50 | 계산 |
| outlines 대비 TTFT vs | 38533 | ms | −99.7% | docs/research/2026-11-speed/W09-workload.md:50 | 계산 |
| 대비 TTFT vs ms( | 8.5 | x | −99.7% | docs/research/2026-11-speed/W09-workload.md:50 | 계산 |
| ms(8.5x), 처리량 vs req/s( | 4.3 | x | −99.7% | docs/research/2026-11-speed/W09-workload.md:50 | 계산 |
| 스키마에서 `maxLength` 제거: fill | 4.17 | ms | −99.7% | docs/research/2026-11-speed/W09-workload.md:50 | 계산 |
| `maxLength` 제거: fill ms | 0.014 | ms | −99.7% | docs/research/2026-11-speed/W09-workload.md:50 | 계산 |
| 제거: fill ms ms(− | 99.7 | % | −99.7% | docs/research/2026-11-speed/W09-workload.md:50 | 계산 |
| 턴당 새 tok만 prefill | 9.6 | s | −98%, 산술 | docs/research/2026-11-speed/W09-workload.md:51 | 인용 |
| 새 tok만 prefill s | 0.2 | s | −98%, 산술 | docs/research/2026-11-speed/W09-workload.md:51 | 인용 |
| tok만 prefill s s(− | 98 | % | −98%, 산술 | docs/research/2026-11-speed/W09-workload.md:51 | 인용 |
| s(−98%, 산술), KV 점유 | 14.9 | % | −98%, 산술 | docs/research/2026-11-speed/W09-workload.md:51 | 인용 |
| 턴만 `max-num-batched-tokens` 12→3청크, 상한 | 75 | % | −98%, 산술 | docs/research/2026-11-speed/W09-workload.md:51 | 인용 |
| tok | 9.9 | % | 90.1% | docs/research/2026-11-speed/W09-workload.md:65 | 불명 |
| tok | 90.1 | % | 90.1% | docs/research/2026-11-speed/W09-workload.md:65 | 불명 |
| tok | 14.9 | % | 85.1% | docs/research/2026-11-speed/W09-workload.md:66 | 불명 |
| tok | 85.1 | % | 85.1% | docs/research/2026-11-speed/W09-workload.md:66 | 불명 |
| tok | 74.5 | % | 8.5k 여유 | docs/research/2026-11-speed/W09-workload.md:67 | 불명 |
| tok | 25.5 | % | 8.5k 여유 | docs/research/2026-11-speed/W09-workload.md:67 | 불명 |
| tok | 99.4 | % | 0.63% | docs/research/2026-11-speed/W09-workload.md:68 | 불명 |
| tok | 0.63 | % | 0.63% | docs/research/2026-11-speed/W09-workload.md:68 | 불명 |
| 미상 | 49.7 | % | 50.3% | docs/research/2026-11-speed/W09-workload.md:69 | 불명 |
| tok | 50.3 | % | 50.3% | docs/research/2026-11-speed/W09-workload.md:69 | 불명 |
| 바이트/토큰이 절반이 되면 같은 | 8.81 | GiB | 미상 | docs/research/2026-11-speed/W09-workload.md:71 | 계산 |
| 절반이 되면 같은 GiB가 | 2 | 배 | 미상 | docs/research/2026-11-speed/W09-workload.md:71 | 계산 |
| 같은 APC 설정이 S1·S4에서는 | 98 | % | 32k 포화 | docs/research/2026-11-speed/W09-workload.md:72 | 불명 |
| S1 (유휴 후 1회) | 29.5 | s | P3:147 | docs/research/2026-11-speed/W09-workload.md:78 | 불명 |
| s 콜드 prefill decode | 5.1 | s | P3:147 | docs/research/2026-11-speed/W09-workload.md:78 | 불명 |
| s | 83 | % | P3:147 | docs/research/2026-11-speed/W09-workload.md:78 | 불명 |
| s | 21259 | ms | P3:147 | docs/research/2026-11-speed/W09-workload.md:78 | 불명 |
| ms(P3:135), 8k prefill | 3048 | ms | P3:147 | docs/research/2026-11-speed/W09-workload.md:78 | 불명 |
| ms(P3:135), 8k prefill ms(P3:147) | 60 | tok/s | P3:147 | docs/research/2026-11-speed/W09-workload.md:78 | 불명 |
| 8k prefill ms(P3:147), tok/s | 5 | s | P3:147 | docs/research/2026-11-speed/W09-workload.md:78 | 불명 |
| S1 (웜 상태) | 8.05 | s | −37% | docs/research/2026-11-speed/W09-workload.md:79 | 불명 |
| s | 5.08 | s | −37% | docs/research/2026-11-speed/W09-workload.md:79 | 불명 |
| s | 37 | % | −37% | docs/research/2026-11-speed/W09-workload.md:79 | 불명 |
| APC가 prefill | 3.05 | s | −37% | docs/research/2026-11-speed/W09-workload.md:79 | 불명 |
| 제거, 남는 것은 decode | 5 | s | −37% | docs/research/2026-11-speed/W09-workload.md:79 | 불명 |
| 남는 것은 decode s | 0.08 | s | −37% | docs/research/2026-11-speed/W09-workload.md:79 | 불명 |
| 합산 | 34.9 | tok/s | 미확인 | docs/research/2026-11-speed/W09-workload.md:80 | 불명 |
| 합산 tok/s, TTFT | 27.3 | s | 미확인 | docs/research/2026-11-speed/W09-workload.md:80 | 불명 |
| TTFT 상한 | 6.8 | s | 미확인 | docs/research/2026-11-speed/W09-workload.md:80 | 불명 |
| prefill 누적 | 186 | s | i=1~30 | docs/research/2026-11-speed/W09-workload.md:81 | 불명 |
| 약 | 6 | s | i=1~30 | docs/research/2026-11-speed/W09-workload.md:81 | 불명 |
| 약 s | 97 | % | i=1~30 | docs/research/2026-11-speed/W09-workload.md:81 | 불명 |
| 500i (i=1~30) 평균 tok | 0.4 | ms | i=1~30 | docs/research/2026-11-speed/W09-workload.md:81 | 불명 |
| (i=1~30) 평균 tok ms | 6.2 | s | i=1~30 | docs/research/2026-11-speed/W09-workload.md:81 | 불명 |
| 평균 tok ms s/호출 | 186 | s | i=1~30 | docs/research/2026-11-speed/W09-workload.md:81 | 불명 |
| 시 호출당 새 tok | 0.4 | ms | i=1~30 | docs/research/2026-11-speed/W09-workload.md:81 | 불명 |
| 호출당 새 tok ms | 0.2 | s | i=1~30 | docs/research/2026-11-speed/W09-workload.md:81 | 불명 |
| 새 tok ms s | 6 | s | i=1~30 | docs/research/2026-11-speed/W09-workload.md:81 | 불명 |
| TTFT | 9.8 | s | −98% | docs/research/2026-11-speed/W09-workload.md:82 | 불명 |
| TTFT s | 0.2 | s | −98% | docs/research/2026-11-speed/W09-workload.md:82 | 불명 |
| s | 98 | % | −98% | docs/research/2026-11-speed/W09-workload.md:82 | 불명 |
| 미상 | 2500 | tok/s | −98% | docs/research/2026-11-speed/W09-workload.md:82 | 불명 |
| tok/s | 9.8 | s | −98% | docs/research/2026-11-speed/W09-workload.md:82 | 불명 |
| tok/s s | 0.4 | ms | −98% | docs/research/2026-11-speed/W09-workload.md:82 | 불명 |
| tok/s s, ms | 0.2 | s | −98% | docs/research/2026-11-speed/W09-workload.md:82 | 불명 |
| S3의 | 186 | s | 미상 | docs/research/2026-11-speed/W09-workload.md:84 | 불명 |
| 증가율은 미확인이며, 호출이 10회뿐이면 | 62 | s | 미상 | docs/research/2026-11-speed/W09-workload.md:84 | 불명 |
| 동시 합산 | 59.2 | tok/s | P3:150, P3:159 | docs/research/2026-11-speed/W09-workload.md:88 | 실측 |
| 동시 합산 tok/s가 단일 | 60 | tok/s | P3:150, P3:159 | docs/research/2026-11-speed/W09-workload.md:88 | 실측 |
| 단일 tok/s와 사실상 같다(− | 1.3 | % | P3:150, P3:159 | docs/research/2026-11-speed/W09-workload.md:88 | 실측 |
| 배칭이 먹는다: 단독 5동시 | 1100 | tok/s | P3:150, P3:159 | docs/research/2026-11-speed/W09-workload.md:88 | 실측 |
| 단독 5동시 tok/s는 요청당 | 2.3 | 배 | P3:150, P3:159 | docs/research/2026-11-speed/W09-workload.md:88 | 실측 |
| 요청당 2.3배 느려지지만 **합산은 | 5500 | tok/s | P3:150, P3:159 | docs/research/2026-11-speed/W09-workload.md:88 | 실측 |
| 느려지지만 **합산은 tok/s로 단독의 | 2.2 | 배 | P3:150, P3:159 | docs/research/2026-11-speed/W09-workload.md:88 | 실측 |
| 근거 수치가 없다. 5동시 | 5.03 | x | P3:17, P3:38 | docs/research/2026-11-speed/W09-workload.md:96 | 실측 |
| 수치가 없다. 5동시 5.03x· | 15739 | MiB | P3:17, P3:38 | docs/research/2026-11-speed/W09-workload.md:96 | 실측 |
| 가중치 | 5.2036 | GiB | P3:13 | docs/research/2026-11-speed/W09-workload.md:97 | 불명 |
| 가중치 GiB(P3:13)가 약 | 2 | 배 | P3:13 | docs/research/2026-11-speed/W09-workload.md:97 | 불명 |
| 2배면 KV 가용은 약 | 4.4 | GiB | P3:13 | docs/research/2026-11-speed/W09-workload.md:97 | 불명 |
| 약 GiB, 32k 슬롯은 | 5.03 | x | P3:13 | docs/research/2026-11-speed/W09-workload.md:97 | 불명 |
| 32k 슬롯은 5.03x 약 | 2.5 | x | P3:13 | docs/research/2026-11-speed/W09-workload.md:97 | 불명 |
| 긴 프롬프트)**: 유휴 워밍업 | 45 | s | 짧은 출력, 긴 프롬프트 | docs/research/2026-11-speed/W09-workload.md:102 | 불명 |
| 유휴 워밍업 s 주기(P3:139의 | 35 | 초 | 짧은 출력, 긴 프롬프트 | docs/research/2026-11-speed/W09-workload.md:102 | 불명 |
| 워밍업 s 주기(P3:139의 "35초와 | 90 | 초 | 짧은 출력, 긴 프롬프트 | docs/research/2026-11-speed/W09-workload.md:102 | 불명 |
| 단계(P3:176 권고, VRAM 여유 | 61 | MiB | V12 기준 27.75~28.36 ms, 한계 50 ms | docs/research/2026-11-speed/W09-workload.md:103 | 실측 |
| 매 단계 재측정(V12 기준 | 28.36 | ms | V12 기준 27.75~28.36 ms, 한계 50 ms | docs/research/2026-11-speed/W09-workload.md:103 | 실측 |
| 재측정(V12 기준 ms, 한계 | 50 | ms | V12 기준 27.75~28.36 ms, 한계 50 ms | docs/research/2026-11-speed/W09-workload.md:103 | 실측 |
| 근거가 없고 VRAM 여유가 | 61 | MiB | 미상 | docs/research/2026-11-speed/W09-workload.md:104 | 불명 |
| 0에 가깝다.** tokens가 중 | 99.4 | % | E142 | docs/research/2026-11-speed/W09-workload.md:110 | 실측 |
| 먹어 캐시 여유가 tokens( | 0.63 | % | E142 | docs/research/2026-11-speed/W09-workload.md:110 | 실측 |
| 실측 히트율은 미확인**이지만 상한이 | 0.63 | % | E142 | docs/research/2026-11-speed/W09-workload.md:110 | 실측 |
| "about 100-200ns per token | 6 | ms | E142 | docs/research/2026-11-speed/W09-workload.md:111 | 계산 |
| 명시한다(E142). 24k 문맥이면 약 | 2.9 | ms | E142 | docs/research/2026-11-speed/W09-workload.md:111 | 계산 |
| 문맥이면 약 ms로 TTFT | 9.8 | s | E142 | docs/research/2026-11-speed/W09-workload.md:111 | 계산 |
| ms로 TTFT s 대비 | 0.03 | % | E142 | docs/research/2026-11-speed/W09-workload.md:111 | 계산 |
| 못박는다. 우리 ITL p95는 | 28.36 | ms | V12 | docs/research/2026-11-speed/W09-workload.md:113 | 인용 |
| ITL p95는 ms(V12)로 한계 | 50 | ms | V12 | docs/research/2026-11-speed/W09-workload.md:113 | 인용 |
| 한계 ms 대비 여유가 | 43 | % | V12 | docs/research/2026-11-speed/W09-workload.md:113 | 인용 |
| 8192로 올렸을 때 ITL이 | 1.8 | 배 | V12 | docs/research/2026-11-speed/W09-workload.md:113 | 인용 |
| 때 ITL이 1.8배만 나빠져도 | 50 | ms | V12 | docs/research/2026-11-speed/W09-workload.md:113 | 인용 |
| 걸린 스키마에서 fill 1회가 | 55 | ms | E149 | docs/research/2026-11-speed/W09-workload.md:114 | 실측 |
| draft token)"(E149). 우리 decode는 | 16.7 | ms | E149 | docs/research/2026-11-speed/W09-workload.md:114 | 실측 |
| token)"(E149). 우리 decode는 ms/token이므로 | 55 | ms | E149 | docs/research/2026-11-speed/W09-workload.md:114 | 실측 |
| fill 하나만 붙어도 토큰당 | 3.3 | 배 | E149 | docs/research/2026-11-speed/W09-workload.md:114 | 실측 |
| 스키마의 `maxLength` 하나가 마스크를 | 300 | 배 | E149 | docs/research/2026-11-speed/W09-workload.md:115 | 실측 |
| 실측: `maxLength` 있을 때 | 273 | 토큰 | E149 | docs/research/2026-11-speed/W09-workload.md:115 | 실측 |
| 때 273토큰 fill 총 | 1130 | ms | E149 | docs/research/2026-11-speed/W09-workload.md:115 | 실측 |
| 273토큰 fill 총 ms(p50 | 4.17 | ms | E149 | docs/research/2026-11-speed/W09-workload.md:115 | 실측 |
| ms(p50 ms), 없을 때 | 4 | ms | E149 | docs/research/2026-11-speed/W09-workload.md:115 | 실측 |
| ms), 없을 때 ms(p50 | 0.014 | ms | E149 | docs/research/2026-11-speed/W09-workload.md:115 | 실측 |
| 그 모양이다. 우리 CPU에서도 | 55 | ms | E149 | docs/research/2026-11-speed/W09-workload.md:115 | 실측 |
| xgrammar와 outlines의 TTFT가 vs | 38533 | ms | E150 | docs/research/2026-11-speed/W09-workload.md:116 | 실측 |
| outlines의 TTFT가 vs ms로 | 8.5 | 배 | E150 | docs/research/2026-11-speed/W09-workload.md:116 | 실측 |
| 있다(E150). 백엔드를 명시하지 않으면 | 8.5 | 배 | E150 | docs/research/2026-11-speed/W09-workload.md:116 | 실측 |
| compilations"(E144)라고 보장한다. 즉 유휴 | 90 | 초 | P3:137 | docs/research/2026-11-speed/W09-workload.md:117 | 인용 |
| 즉 유휴 90초 후의 | 21.3 | 초 | P3:137 | docs/research/2026-11-speed/W09-workload.md:117 | 인용 |
| 것은 맞지만(E145: 첫 추론 | 0.5 | s | P3:137 | docs/research/2026-11-speed/W09-workload.md:117 | 인용 |
| 추론 s, 워밍업 1회 | 4.06 | s | P3:137 | docs/research/2026-11-speed/W09-workload.md:117 | 인용 |
| 후 실제 첫 요청 | 0.97 | s | P3:137 | docs/research/2026-11-speed/W09-workload.md:117 | 인용 |
| 비용만 낸다.** 우리 임계값은 | 35 | 초 | 연속 대화 | docs/research/2026-11-speed/W09-workload.md:118 | 불명 |
| 낸다.** 우리 임계값은 35초와 | 90 | 초 | 연속 대화 | docs/research/2026-11-speed/W09-workload.md:118 | 불명 |
| 임계값은 35초와 90초 사이(P3:139)다. | 45 | 초 | 연속 대화 | docs/research/2026-11-speed/W09-workload.md:118 | 불명 |
| 사이(P3:139)다. 45초 주기는 안전하지만 | 120 | 초 | 연속 대화 | docs/research/2026-11-speed/W09-workload.md:118 | 불명 |
| 안전하지만 120초 주기면 호출마다 | 21.3 | 초 | 연속 대화 | docs/research/2026-11-speed/W09-workload.md:118 | 불명 |
| 해소되지 않는다.** P3:176은 여유 | 570 | MiB | 미상 | docs/research/2026-11-speed/W09-workload.md:119 | 인용 |
| P3:176은 여유 MiB, P3:205는 | 61 | MiB | 미상 | docs/research/2026-11-speed/W09-workload.md:119 | 인용 |
| 유휴 후 | 21.3 | 초 | GPU 절전 진입 vs 그 외 | docs/research/2026-11-speed/W09-workload.md:123 | 인용 |
| 히트율·축출 빈도. 상한 산술( | 0.63 | % | 0.63% | docs/research/2026-11-speed/W09-workload.md:124 | 불명 |
| xgrammar `maxLength` | 55 | ms | 마스크는 CPU 작업 | docs/research/2026-11-speed/W09-workload.md:127 | 불명 |
| https://github.com/vllm-project/vllm/pull/33441 인용: "cold start | 43.12 | s | 2026-01-31 | docs/research/2026-11-speed/W09-workload.md:145 | 인용 |
| 인용: "cold start: 43.12s | 102.79 | s | 2026-01-31 | docs/research/2026-11-speed/W09-workload.md:145 | 인용 |
| 43.12s 102.79s warm start | 7.25 | s | 2026-01-31 | docs/research/2026-11-speed/W09-workload.md:145 | 인용 |
| 102.79s warm start: 7.25s | 66.34 | s | 2026-01-31 | docs/research/2026-11-speed/W09-workload.md:145 | 인용 |
| enables Kimi to handle | 75 | % | v5 | docs/research/2026-11-speed/W09-workload.md:147 | 인용 |
| reduces time-to-first-token (TTFT) by | 3.3 | x | TTFT | docs/research/2026-11-speed/W09-workload.md:149 | 인용 |
| the inference throughput by | 5 | x | TTFT | docs/research/2026-11-speed/W09-workload.md:149 | 인용 |
| JSON schema makes `fill_next_token_bitmask` | 300 | x | one fill per draft token | docs/research/2026-11-speed/W09-workload.md:151 | 인용 |
| 접근일: URL: https://github.com/mlc-ai/xgrammar/issues/852 인용 | 300 | x | one fill per draft token | docs/research/2026-11-speed/W09-workload.md:151 | 인용 |
| "the per-fill cost reaches | 55 | ms | one fill per draft token | docs/research/2026-11-speed/W09-workload.md:151 | 인용 |
| tokens/s", TTFT mean vs | 38533.1 | ms | 2024-12-03 | docs/research/2026-11-speed/W09-workload.md:153 | 인용 |

### docs/research/2026-11-speed/MATRIX.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| baseline(고정): **TTFT | 21300 | ms | 고정 | docs/research/2026-11-speed/MATRIX.md:5 | 불명 |
| ms 단일 스트림 약 | 60 | tok/s | 고정 | docs/research/2026-11-speed/MATRIX.md:5 | 불명 |
| 약 tok/s 5동시 합산 | 59.2 | tok/s | 고정 | docs/research/2026-11-speed/MATRIX.md:5 | 불명 |
| tok/s 5동시 24k 합산 | 34.9 | tok/s | 고정 | docs/research/2026-11-speed/MATRIX.md:5 | 불명 |
| 성립 불가인 행은 기대효과를 | 0 | % | 6행: 아래 「기대효과 0%·불가 행과 그 이유」 | docs/research/2026-11-speed/MATRIX.md:7 | 불명 |
| 칸에 적었다(6행: 아래 「기대효과 | 0 | % | 6행: 아래 「기대효과 0%·불가 행과 그 이유」 | docs/research/2026-11-speed/MATRIX.md:7 | 불명 |
| 난이도: 하 설정 1개· | 30 | 분 | 미상 | docs/research/2026-11-speed/MATRIX.md:9 | 인용 |
| 설정 1개·30분 이내, 중 | 2 | 시간 | 미상 | docs/research/2026-11-speed/MATRIX.md:9 | 인용 |
| req/s | 47 | % | 21.684→25.005 s | docs/research/2026-11-speed/MATRIX.md:18 | 실측 |
| req/s 5동시 | 88.2 | tok/s | 21.684→25.005 s | docs/research/2026-11-speed/MATRIX.md:18 | 실측 |
| req/s 5동시 tok/s(+29.0 | 47 | % | 21.684→25.005 s | docs/research/2026-11-speed/MATRIX.md:18 | 실측 |
| 그래프·컴파일이 전면 꺼진 상태 | 30 | 분 | 21.684→25.005 s | docs/research/2026-11-speed/MATRIX.md:18 | 실측 |
| 시작 | 15.3 | % | 21.684→25.005 s | docs/research/2026-11-speed/MATRIX.md:18 | 실측 |
| 시작 | 25.005 | s | 21.684→25.005 s | docs/research/2026-11-speed/MATRIX.md:18 | 실측 |
| s), 캡처 VRAM 증가로 | 16 | GB | 21.684→25.005 s | docs/research/2026-11-speed/MATRIX.md:18 | 실측 |
| req/s | 43 | % | +25.5, +43%, 계산 | docs/research/2026-11-speed/MATRIX.md:19 | 계산 |
| req/s 5동시 | 84.7 | tok/s | +25.5, +43%, 계산 | docs/research/2026-11-speed/MATRIX.md:19 | 계산 |
| req/s 5동시 tok/s(+25.5 | 43 | % | +25.5, +43%, 계산 | docs/research/2026-11-speed/MATRIX.md:19 | 계산 |
| FA2 full cudagraph 지원 | 30 | 분 | +25.5, +43%, 계산 | docs/research/2026-11-speed/MATRIX.md:19 | 계산 |
| req/s | 47 | % | +29.0, +47%, 계산 | docs/research/2026-11-speed/MATRIX.md:20 | 계산 |
| req/s | 88.2 | tok/s | +29.0, +47%, 계산 | docs/research/2026-11-speed/MATRIX.md:20 | 계산 |
| req/s tok/s(+29.0 | 47 | % | +29.0, +47%, 계산 | docs/research/2026-11-speed/MATRIX.md:20 | 계산 |
| eager 해제가 전제 | 30 | 분 | +29.0, +47%, 계산 | docs/research/2026-11-speed/MATRIX.md:20 | 계산 |
| 시작시간·VRAM 증가 | 16 | GB | +29.0, +47%, 계산 | docs/research/2026-11-speed/MATRIX.md:20 | 계산 |
| FULL 적용률 | 0 | % | -11.8, -20%, 계산 | docs/research/2026-11-speed/MATRIX.md:21 | 계산 |
| FULL 적용률 | 100 | % | -11.8, -20%, 계산 | docs/research/2026-11-speed/MATRIX.md:21 | 계산 |
| FULL 적용률 0%→100%(계산). ITL | 38 | % | -11.8, -20%, 계산 | docs/research/2026-11-speed/MATRIX.md:21 | 계산 |
| FULL 적용률 0%→100%(계산). ITL | 10.4 | ms | -11.8, -20%, 계산 | docs/research/2026-11-speed/MATRIX.md:21 | 계산 |
| 캡처목록 [1,2,4,8]에 5가 없음 | 30 | 분 | -11.8, -20%, 계산 | docs/research/2026-11-speed/MATRIX.md:21 | 계산 |
| 동시성 | 20 | % | -11.8, -20%, 계산 | docs/research/2026-11-speed/MATRIX.md:21 | 계산 |
| 동시성 5동시 합산 | 47.4 | tok/s | -11.8, -20%, 계산 | docs/research/2026-11-speed/MATRIX.md:21 | 계산 |
| 동시성 5동시 합산 tok/s(-11.8 | 20 | % | -11.8, -20%, 계산 | docs/research/2026-11-speed/MATRIX.md:21 | 계산 |
| 배치 적용률 | 0 | % | 측정치 없음 | docs/research/2026-11-speed/MATRIX.md:22 | 실측 |
| 배치 적용률 | 100 | % | 측정치 없음 | docs/research/2026-11-speed/MATRIX.md:22 | 실측 |
| 문자열 형식·이미지 허용 여부 | 2 | 시간 | 측정치 없음 | docs/research/2026-11-speed/MATRIX.md:22 | 실측 |
| TTFT | 5325 | ms | -15,975, -75%, 24k 청크 12→3 상한, 계산 | docs/research/2026-11-speed/MATRIX.md:23 | 계산 |
| TTFT ms(-15,975 | 75 | % | -15,975, -75%, 24k 청크 12→3 상한, 계산 | docs/research/2026-11-speed/MATRIX.md:23 | 계산 |
| 적용가능 단 VRAM 여유 | 61 | MiB | -15,975, -75%, 24k 청크 12→3 상한, 계산 | docs/research/2026-11-speed/MATRIX.md:23 | 계산 |
| 단 VRAM 여유 MiB | 30 | 분 | -15,975, -75%, 24k 청크 12→3 상한, 계산 | docs/research/2026-11-speed/MATRIX.md:23 | 계산 |
| TTFT | 10650 | ms | -10,650, -50%, 청크 12→6 상한, 계산 | docs/research/2026-11-speed/MATRIX.md:24 | 계산 |
| TTFT ms(-10,650 | 50 | % | -10,650, -50%, 청크 12→6 상한, 계산 | docs/research/2026-11-speed/MATRIX.md:24 | 계산 |
| 2단계 상향의 1단계 안전값 | 20 | 분 | -10,650, -50%, 청크 12→6 상한, 계산 | docs/research/2026-11-speed/MATRIX.md:24 | 계산 |
| 처리량 | 36 | % | 3053.03→2994.03 | docs/research/2026-11-speed/MATRIX.md:25 | 인용 |
| 처리량 +36%(A100 TP2 | 1438.49 | tok/s | 3053.03→2994.03 | docs/research/2026-11-speed/MATRIX.md:25 | 인용 |
| +36%(A100 TP2 tok/s). TTFT | 21300 | ms | 3053.03→2994.03 | docs/research/2026-11-speed/MATRIX.md:25 | 인용 |
| 현재값 API서버 기본값 | 0 | 분 | 3053.03→2994.03 | docs/research/2026-11-speed/MATRIX.md:25 | 인용 |
| TP4에서 | 2 | % | 3053.03→2994.03 | docs/research/2026-11-speed/MATRIX.md:25 | 인용 |
| tok/s | 15 | % | +1.8~9.0, 계산 | docs/research/2026-11-speed/MATRIX.md:26 | 계산 |
| output" 경고 실질 금지 | 1 | 시간 | +1.8~9.0, 계산 | docs/research/2026-11-speed/MATRIX.md:26 | 계산 |
| `--max-num-partial-prefills` | 1 | 초 | -27.8, -47%, 계산 | docs/research/2026-11-speed/MATRIX.md:27 | 계산 |
| req/s | 47 | % | -27.8, -47%, 계산 | docs/research/2026-11-speed/MATRIX.md:27 | 계산 |
| req/s 5동시 | 31.4 | tok/s | -27.8, -47%, 계산 | docs/research/2026-11-speed/MATRIX.md:27 | 계산 |
| req/s 5동시 tok/s(-27.8 | 47 | % | -27.8, -47%, 계산 | docs/research/2026-11-speed/MATRIX.md:27 | 계산 |
| 금지 권고 기본값 유지 | 10 | 분 | -27.8, -47%, 계산 | docs/research/2026-11-speed/MATRIX.md:27 | 계산 |
| KV 수용 | 100 | % | ×160, 계산 | docs/research/2026-11-speed/MATRIX.md:28 | 계산 |
| KV 수용 | 17.62 | GiB | ×160, 계산 | docs/research/2026-11-speed/MATRIX.md:28 | 계산 |
| 단 attention 백엔드가 바뀜 | 1 | 시간 | ×160, 계산 | docs/research/2026-11-speed/MATRIX.md:28 | 계산 |
| KV | 5.6 | % | 8.81→9.30 GiB, +0.49 GiB, 계산 | docs/research/2026-11-speed/MATRIX.md:29 | 계산 |
| KV | 9.3 | GiB | 8.81→9.30 GiB, +0.49 GiB, 계산 | docs/research/2026-11-speed/MATRIX.md:29 | 계산 |
| KV GiB | 0.49 | GiB | 8.81→9.30 GiB, +0.49 GiB, 계산 | docs/research/2026-11-speed/MATRIX.md:29 | 계산 |
| 적용가능 | 16 | GB | 8.81→9.30 GiB, +0.49 GiB, 계산 | docs/research/2026-11-speed/MATRIX.md:29 | 계산 |
| 적용가능 16GB 중 약 | 0.8 | GB | 8.81→9.30 GiB, +0.49 GiB, 계산 | docs/research/2026-11-speed/MATRIX.md:29 | 계산 |
| 중 약 GB 추가 | 10 | 분 | 8.81→9.30 GiB, +0.49 GiB, 계산 | docs/research/2026-11-speed/MATRIX.md:29 | 계산 |
| 호스트 | 4 | GiB | V1은 SWAP 미사용 | docs/research/2026-11-speed/MATRIX.md:30 | 인용 |
| 호스트 GiB 회수. tok/s | 0 | % | V1은 SWAP 미사용 | docs/research/2026-11-speed/MATRIX.md:30 | 인용 |
| 적용가능 | 10 | 분 | V1은 SWAP 미사용 | docs/research/2026-11-speed/MATRIX.md:30 | 인용 |
| KV 수용 | 100 | % | 슬롯 5→10, 계산 | docs/research/2026-11-speed/MATRIX.md:31 | 계산 |
| k 프롬프트 워크로드면 불가 | 10 | 분 | 슬롯 5→10, 계산 | docs/research/2026-11-speed/MATRIX.md:31 | 계산 |
| 블록 수 | 50 | % | 계산 불가 — 블록 총량 미측정 | docs/research/2026-11-speed/MATRIX.md:32 | 실측 |
| 미확인 커널·모델 제약 미검증 | 2 | 시간 | 계산 불가 — 블록 총량 미측정 | docs/research/2026-11-speed/MATRIX.md:32 | 실측 |
| TTFT | 91 | ms | 조회·해시 비용만 | docs/research/2026-11-speed/MATRIX.md:33 | 계산 |
| TTFT ms(-2,957 | 97 | % | 조회·해시 비용만 | docs/research/2026-11-speed/MATRIX.md:33 | 계산 |
| 시스템 프롬프트, 계산). S2(5×32k)는 | 0 | % | 조회·해시 비용만 | docs/research/2026-11-speed/MATRIX.md:33 | 계산 |
| ON S2 캐시 여유 | 0.63 | % | 조회·해시 비용만 | docs/research/2026-11-speed/MATRIX.md:33 | 계산 |
| ON S2 캐시 여유 | 0 | 분 | 조회·해시 비용만 | docs/research/2026-11-speed/MATRIX.md:33 | 계산 |
| 캐시 히트 극대화 (최대 | 1.7 | x | -8,771, -41%, 1/1.7 상한, 계산 | docs/research/2026-11-speed/MATRIX.md:34 | 실측 |
| TTFT | 12529 | ms | -8,771, -41%, 1/1.7 상한, 계산 | docs/research/2026-11-speed/MATRIX.md:34 | 실측 |
| TTFT ms(-8,771 | 41 | % | -8,771, -41%, 1/1.7 상한, 계산 | docs/research/2026-11-speed/MATRIX.md:34 | 실측 |
| TTFT | 100 | % | 21,300→42,600 ms, 전량 재계산, 계산 | docs/research/2026-11-speed/MATRIX.md:35 | 계산 |
| TTFT | 42600 | ms | 21,300→42,600 ms, 전량 재계산, 계산 | docs/research/2026-11-speed/MATRIX.md:35 | 계산 |
| 권장 안 함 | 10 | 분 | 21,300→42,600 ms, 전량 재계산, 계산 | docs/research/2026-11-speed/MATRIX.md:35 | 계산 |
| 조건부 정확도 회귀 미측정 | 2 | 시간 | 히트율 미측정 | docs/research/2026-11-speed/MATRIX.md:36 | 실측 |
| k 문맥당 | 2.9 | ms | 9.8 s 대비 +0.03%, 계산 | docs/research/2026-11-speed/MATRIX.md:37 | 계산 |
| k 문맥당 ms( | 9.8 | s | 9.8 s 대비 +0.03%, 계산 | docs/research/2026-11-speed/MATRIX.md:37 | 계산 |
| 문맥당 ms(9.8 s 대비 | 0.03 | % | 9.8 s 대비 +0.03%, 계산 | docs/research/2026-11-speed/MATRIX.md:37 | 계산 |
| 기본값 | 0 | 분 | 9.8 s 대비 +0.03%, 계산 | docs/research/2026-11-speed/MATRIX.md:37 | 계산 |
| tok/s | 4.9 | % | 17.08→16.57 ms | docs/research/2026-11-speed/MATRIX.md:38 | 실측 |
| tok/s TPOT | 3 | % | 17.08→16.57 ms | docs/research/2026-11-speed/MATRIX.md:38 | 실측 |
| tok/s TPOT | 16.57 | ms | 17.08→16.57 ms | docs/research/2026-11-speed/MATRIX.md:38 | 실측 |
| 기본 백엔드가 FLASH_ATTN 경로 | 2 | 시간 | 17.08→16.57 ms | docs/research/2026-11-speed/MATRIX.md:38 | 실측 |
| ITL | 69 | % | 16.7→5.2~11.9 ms, 계산 | docs/research/2026-11-speed/MATRIX.md:39 | 계산 |
| ITL | 11.9 | ms | 16.7→5.2~11.9 ms, 계산 | docs/research/2026-11-speed/MATRIX.md:39 | 계산 |
| 10.0이 아니라 FA 경로 | 3 | 시간 | 16.7→5.2~11.9 ms, 계산 | docs/research/2026-11-speed/MATRIX.md:39 | 계산 |
| 최대 | 2.8 | x | 60→168 tok/s, +108, +180% | docs/research/2026-11-speed/MATRIX.md:40 | 인용 |
| 최대 2.8x e2e(60→ | 168 | tok/s | 60→168 tok/s, +108, +180% | docs/research/2026-11-speed/MATRIX.md:40 | 인용 |
| 최대 2.8x e2e(60→168 tok/s | 180 | % | 60→168 tok/s, +108, +180% | docs/research/2026-11-speed/MATRIX.md:40 | 인용 |
| e2e(60→168 tok/s, 배치 16–32에서 | 4 | x | 60→168 tok/s, +108, +180% | docs/research/2026-11-speed/MATRIX.md:40 | 인용 |
| 자동 AWQ가 awq_marlin 경로 | 0 | 분 | 60→168 tok/s, +108, +180% | docs/research/2026-11-speed/MATRIX.md:40 | 인용 |
| CPU 런치 | 28 | ms | -28, -50% | docs/research/2026-11-speed/MATRIX.md:41 | 인용 |
| CPU 런치 ms(-28 | 50 | % | -28, -50% | docs/research/2026-11-speed/MATRIX.md:41 | 인용 |
| 필요 현 설정은 level | 2 | 시간 | -28, -50% | docs/research/2026-11-speed/MATRIX.md:41 | 인용 |
| 최초 컴파일 | 47.72 | s | -28, -50% | docs/research/2026-11-speed/MATRIX.md:41 | 인용 |
| ITL 변화 | 0 | % | 이미 FA 경로 | docs/research/2026-11-speed/MATRIX.md:42 | 인용 |
| 적용가능 | 10 | 분 | 이미 FA 경로 | docs/research/2026-11-speed/MATRIX.md:42 | 인용 |
| 디코드 | 2.4 | x | +84.0, +140%, 가중치 추가 0 | docs/research/2026-11-speed/MATRIX.md:43 | 인용 |
| x | 144 | tok/s | +84.0, +140%, 가중치 추가 0 | docs/research/2026-11-speed/MATRIX.md:43 | 인용 |
| x tok/s(+84.0 | 140 | % | +84.0, +140%, 가중치 추가 0 | docs/research/2026-11-speed/MATRIX.md:43 | 인용 |
| 적용가능 `method=ngram` | 1 | 시간 | +84.0, +140%, 가중치 추가 0 | docs/research/2026-11-speed/MATRIX.md:43 | 인용 |
| 미상 | 4.4 | x | +69.6, 계산 | docs/research/2026-11-speed/MATRIX.md:44 | 계산 |
| ~4.4x | 264 | tok/s | +69.6, 계산 | docs/research/2026-11-speed/MATRIX.md:44 | 계산 |
| tok/s(+72~204). 공개 acceptance 산출 | 2.16 | x | +69.6, 계산 | docs/research/2026-11-speed/MATRIX.md:44 | 계산 |
| VRAM | 0.4 | GB | +69.6, 계산 | docs/research/2026-11-speed/MATRIX.md:44 | 계산 |
| 미상 | 4.26 | x | +123~196 | docs/research/2026-11-speed/MATRIX.md:45 | 인용 |
| ~4.26x | 255.6 | tok/s | +123~196 | docs/research/2026-11-speed/MATRIX.md:45 | 인용 |
| 디코드 | 2.18 | x | +109.8 | docs/research/2026-11-speed/MATRIX.md:46 | 인용 |
| x Medusa-2 | 2.83 | x | +109.8 | docs/research/2026-11-speed/MATRIX.md:46 | 인용 |
| x Medusa-2 2.83x 코딩 | 3.29 | x | +109.8 | docs/research/2026-11-speed/MATRIX.md:46 | 인용 |
| 배치 64에서 | 1.38 | x | +22.8 | docs/research/2026-11-speed/MATRIX.md:47 | 실측 |
| 배치 64에서 1.38x | 82.8 | tok/s | +22.8 | docs/research/2026-11-speed/MATRIX.md:47 | 실측 |
| 1.38x tok/s(+22.8), batch1 지연 | 1.4 | x | +22.8 | docs/research/2026-11-speed/MATRIX.md:47 | 실측 |
| 동시 합산 | 127.8 | tok/s | -75% | docs/research/2026-11-speed/MATRIX.md:48 | 인용 |
| 동시 합산 tok/s(+68.6 | 116 | % | -75% | docs/research/2026-11-speed/MATRIX.md:48 | 인용 |
| 동시 합산 tok/s(+68.6 | 2.16 | x | -75% | docs/research/2026-11-speed/MATRIX.md:48 | 인용 |
| 합산 tok/s(+68.6, 2.16x). 단일은 | 20.2 | % | -75% | docs/research/2026-11-speed/MATRIX.md:48 | 인용 |
| np` 초과 시 합산 | 15.5 | tok/s | -75% | docs/research/2026-11-speed/MATRIX.md:48 | 인용 |
| 시 합산 tok/s로 붕괴( | 75 | % | -75% | docs/research/2026-11-speed/MATRIX.md:48 | 인용 |
| 요청 처리량 | 1.8 | x | 미확인 | docs/research/2026-11-speed/MATRIX.md:49 | 계산 |
| 요청 처리량 1.8x | 106.6 | tok/s | 미확인 | docs/research/2026-11-speed/MATRIX.md:49 | 계산 |
| 계산). 4bit이 FP16 대비 | 2.4 | x | 미확인 | docs/research/2026-11-speed/MATRIX.md:49 | 계산 |
| 엔진 | 0 | % | 미상 | docs/research/2026-11-speed/MATRIX.md:50 | 인용 |
| 7B의 vLLM 대비 이득 | 0 | % | 미상 | docs/research/2026-11-speed/MATRIX.md:50 | 인용 |
| 대비 이득 참고 수치 | 30 | x | 미상 | docs/research/2026-11-speed/MATRIX.md:50 | 인용 |
| 엔진 | 0 | % | Windows/WSL 폐기 | docs/research/2026-11-speed/MATRIX.md:51 | 인용 |
| v0.18.0에서 Windows/WSL 폐기· | 16 | GB | Windows/WSL 폐기 | docs/research/2026-11-speed/MATRIX.md:51 | 인용 |
| 없음. JIT 첫 기동 | 10 | 분 | Windows/WSL 폐기 | docs/research/2026-11-speed/MATRIX.md:51 | 인용 |
| 엔진 | 0 | % | 2025-07-13·2026-03-21 | docs/research/2026-11-speed/MATRIX.md:52 | 인용 |
| 미상 | 148 | tok/s | 18.2→10.8 | docs/research/2026-11-speed/MATRIX.md:53 | 인용 |
| tok/s(+88.0 | 147 | % | 18.2→10.8 | docs/research/2026-11-speed/MATRIX.md:53 | 인용 |
| tok/s(+88.0 | 2.46 | x | 18.2→10.8 | docs/research/2026-11-speed/MATRIX.md:53 | 인용 |
| tok/s(+88.0, 2.46x). HE | 4.3 | % | 18.2→10.8 | docs/research/2026-11-speed/MATRIX.md:53 | 인용 |
| ×32k KV | 5.63 | GiB | 18.2→10.8 | docs/research/2026-11-speed/MATRIX.md:53 | 인용 |
| ×32k KV GiB 가중치 | 7.3 | GiB | 18.2→10.8 | docs/research/2026-11-speed/MATRIX.md:53 | 인용 |
| LCB | 40.7 | % | 18.2→10.8 | docs/research/2026-11-speed/MATRIX.md:53 | 인용 |
| 미상 | 296.4 | tok/s | 18.2→6.1 | docs/research/2026-11-speed/MATRIX.md:54 | 인용 |
| tok/s(+236.4 | 394 | % | 18.2→6.1 | docs/research/2026-11-speed/MATRIX.md:54 | 인용 |
| tok/s(+236.4 | 4.94 | x | 18.2→6.1 | docs/research/2026-11-speed/MATRIX.md:54 | 인용 |
| tok/s(+236.4, 4.94x). HE | 20.9 | % | 18.2→6.1 | docs/research/2026-11-speed/MATRIX.md:54 | 인용 |
| ×32k | 5.2 | GiB | 18.2→6.1 | docs/research/2026-11-speed/MATRIX.md:54 | 인용 |
| LCB | 66.5 | % | 18.2→6.1 | docs/research/2026-11-speed/MATRIX.md:54 | 인용 |
| 미상 | 190 | tok/s | 커뮤니티만 | docs/research/2026-11-speed/MATRIX.md:55 | 계산 |
| tok/s 상한(+130 | 217 | % | 커뮤니티만 | docs/research/2026-11-speed/MATRIX.md:55 | 계산 |
| tok/s 상한(+130 | 3.17 | x | 커뮤니티만 | docs/research/2026-11-speed/MATRIX.md:55 | 계산 |
| 상한(+130, 3.17x, 계산). HE | 10.1 | % | 커뮤니티만 | docs/research/2026-11-speed/MATRIX.md:55 | 계산 |
| 상 | 13.2 | GiB | 커뮤니티만 | docs/research/2026-11-speed/MATRIX.md:55 | 계산 |
| GiB(예산 여유 | 1.2 | GiB | 커뮤니티만 | docs/research/2026-11-speed/MATRIX.md:55 | 계산 |
| 지연 | 19.6 | % | 5.68→7.26 | docs/research/2026-11-speed/MATRIX.md:56 | 인용 |
| 지연 | 251 | ms | 5.68→7.26 | docs/research/2026-11-speed/MATRIX.md:56 | 인용 |
| 지연 ms | 1.24 | x | 5.68→7.26 | docs/research/2026-11-speed/MATRIX.md:56 | 인용 |
| 지연 ms, 1.24x). ppl | 27.8 | % | 5.68→7.26 | docs/research/2026-11-speed/MATRIX.md:56 | 인용 |
| dense 저장량 불변 | 16 | GB | 5.68→7.26 | docs/research/2026-11-speed/MATRIX.md:56 | 인용 |
| 적재 문제 미해결, 2:4는 | 19.1 | % | 5.68→7.26 | docs/research/2026-11-speed/MATRIX.md:56 | 인용 |
| 모델 | 0 | % | +24.2% | docs/research/2026-11-speed/MATRIX.md:57 | 인용 |
| 불가 4bit | 11.7 | GiB | +24.2% | docs/research/2026-11-speed/MATRIX.md:57 | 인용 |
| bit | 11.7 | GiB | +24.2% | docs/research/2026-11-speed/MATRIX.md:57 | 인용 |
| 후보 자격 없음. LCB | 24.2 | % | +24.2% | docs/research/2026-11-speed/MATRIX.md:57 | 인용 |
| 양자화 | 0 | % | 여유 0.1 GB, 계산 | docs/research/2026-11-speed/MATRIX.md:58 | 실측 |
| 미상 | 0 | tok/s | 여유 0.1 GB, 계산 | docs/research/2026-11-speed/MATRIX.md:58 | 실측 |
| tok/s, 기준선 | 60 | tok/s | 여유 0.1 GB, 계산 | docs/research/2026-11-speed/MATRIX.md:58 | 실측 |
| 기준선 tok/s 동일). 총 | 14.3 | GB | 여유 0.1 GB, 계산 | docs/research/2026-11-speed/MATRIX.md:58 | 실측 |
| 동일). 총 GB 한도 | 14.4 | GB | 여유 0.1 GB, 계산 | docs/research/2026-11-speed/MATRIX.md:58 | 실측 |
| 총 GB 한도 GB(여유 | 0.1 | GB | 여유 0.1 GB, 계산 | docs/research/2026-11-speed/MATRIX.md:58 | 실측 |
| GB, 계산). 실측 VRAM | 16000 | MiB | 여유 0.1 GB, 계산 | docs/research/2026-11-speed/MATRIX.md:58 | 실측 |
| 유일하게 5×32k가 성립 | 0 | 분 | 여유 0.1 GB, 계산 | docs/research/2026-11-speed/MATRIX.md:58 | 실측 |
| 여유 | 0.2 | GB | 여유 0.1 GB, 계산 | docs/research/2026-11-speed/MATRIX.md:58 | 실측 |
| 가중치 | 8.7 | GiB | 17.5 GiB > 14.4 GiB | docs/research/2026-11-speed/MATRIX.md:59 | 계산 |
| 가중치 GiB 총 | 17.5 | GiB | 17.5 GiB > 14.4 GiB | docs/research/2026-11-speed/MATRIX.md:59 | 계산 |
| 총 GiB 한도 대비 | 3.1 | GiB | 17.5 GiB > 14.4 GiB | docs/research/2026-11-speed/MATRIX.md:59 | 계산 |
| 초과 5×32k 불가(계산). 논문 | 1.6 | x | 17.5 GiB > 14.4 GiB | docs/research/2026-11-speed/MATRIX.md:59 | 계산 |
| 불가( | 17.5 | GiB | 17.5 GiB > 14.4 GiB | docs/research/2026-11-speed/MATRIX.md:59 | 계산 |
| 불가(17.5 GiB | 14.4 | GiB | 17.5 GiB > 14.4 GiB | docs/research/2026-11-speed/MATRIX.md:59 | 계산 |
| 동일 | 17.5 | GiB | 17.5 GiB > 14.4 GiB | docs/research/2026-11-speed/MATRIX.md:60 | 계산 |
| 동일 GiB( | 3.1 | GiB | 17.5 GiB > 14.4 GiB | docs/research/2026-11-speed/MATRIX.md:60 | 계산 |
| GiB 초과) 불가(계산). 논문 | 1.56 | x | 17.5 GiB > 14.4 GiB | docs/research/2026-11-speed/MATRIX.md:60 | 계산 |
| 불가(계산). 논문 1.56x, 메모리 | 2 | x | 17.5 GiB > 14.4 GiB | docs/research/2026-11-speed/MATRIX.md:60 | 계산 |
| 불가( | 17.5 | GiB | 17.5 GiB > 14.4 GiB | docs/research/2026-11-speed/MATRIX.md:60 | 계산 |
| 불가(17.5 GiB | 14.4 | GiB | 17.5 GiB > 14.4 GiB | docs/research/2026-11-speed/MATRIX.md:60 | 계산 |
| bit (GGUF Q3_K_M | 3.81 | GB | E077 vs E080 | docs/research/2026-11-speed/MATRIX.md:61 | 계산 |
| VRAM | 31 | % | E077 vs E080 | docs/research/2026-11-speed/MATRIX.md:61 | 계산 |
| VRAM | 3.81 | GB | E077 vs E080 | docs/research/2026-11-speed/MATRIX.md:61 | 계산 |
| VRAM GB | 1.69 | GB | E077 vs E080 | docs/research/2026-11-speed/MATRIX.md:61 | 계산 |
| GB, GB, 계산) 여유 | 1.7 | GB | E077 vs E080 | docs/research/2026-11-speed/MATRIX.md:61 | 계산 |
| VRAM | 5.5 | GiB | 동급 | docs/research/2026-11-speed/MATRIX.md:62 | 인용 |
| VRAM GiB(AWQ 동급). 속도 | 1 | x | 동급 | docs/research/2026-11-speed/MATRIX.md:62 | 인용 |
| 동급). 속도 1.00x(동급) 이득 | 0 | % | 동급 | docs/research/2026-11-speed/MATRIX.md:62 | 인용 |
| 공식 카드 존재 | 1 | 시간 | 동급 | docs/research/2026-11-speed/MATRIX.md:62 | 인용 |
| TTFT | 1000 | ms | 엔진 내부 확정 | docs/research/2026-11-speed/MATRIX.md:63 | 실측 |
| TTFT ms( | 95 | % | 엔진 내부 확정 | docs/research/2026-11-speed/MATRIX.md:63 | 실측 |
| TTFT ms(-95%) 또는 | 20000 | ms | 엔진 내부 확정 | docs/research/2026-11-speed/MATRIX.md:63 | 실측 |
| bench 하위명령 존재 미확인 | 1 | 시간 | 엔진 내부 확정 | docs/research/2026-11-speed/MATRIX.md:63 | 실측 |
| 300→약 | 300 | ms | -98.6%, 70x | docs/research/2026-11-speed/MATRIX.md:64 | 실측 |
| 300→약 ms( | 98.6 | % | -98.6%, 70x | docs/research/2026-11-speed/MATRIX.md:64 | 실측 |
| 300→약 ms(-98.6% | 70 | x | -98.6%, 70x | docs/research/2026-11-speed/MATRIX.md:64 | 실측 |
| 적용가능 | 30 | 분 | -98.6%, 70x | docs/research/2026-11-speed/MATRIX.md:64 | 실측 |
| 디코드 | 26 | % | 21,300→20,950~21,280 ms, -20~-350 | docs/research/2026-11-speed/MATRIX.md:65 | 실측 |
| 디코드 | 75.6 | tok/s | 21,300→20,950~21,280 ms, -20~-350 | docs/research/2026-11-speed/MATRIX.md:65 | 실측 |
| 디코드 tok/s, TTFT | 1.9 | % | 21,300→20,950~21,280 ms, -20~-350 | docs/research/2026-11-speed/MATRIX.md:65 | 실측 |
| 디코드 tok/s, TTFT | 21280 | ms | 21,300→20,950~21,280 ms, -20~-350 | docs/research/2026-11-speed/MATRIX.md:65 | 실측 |
| TTFT | 350 | ms | -0.06~-1.6% | docs/research/2026-11-speed/MATRIX.md:66 | 인용 |
| TTFT ms(-0.06 | 1.6 | % | -0.06~-1.6% | docs/research/2026-11-speed/MATRIX.md:66 | 인용 |
| 내부 실행 가능성 미확인 | 30 | 분 | -0.06~-1.6% | docs/research/2026-11-speed/MATRIX.md:66 | 인용 |
| 미상 | 7 | % | 180 W 카드 | docs/research/2026-11-speed/MATRIX.md:67 | 인용 |
| 미상 | 1491 | ms | 180 W 카드 | docs/research/2026-11-speed/MATRIX.md:67 | 인용 |
| (0~-1,491ms). 전력 | 20 | % | 180 W 카드 | docs/research/2026-11-speed/MATRIX.md:67 | 인용 |
| 적용가능(180 W 카드) | 30 | 분 | 180 W 카드 | docs/research/2026-11-speed/MATRIX.md:67 | 인용 |
| 속도 | 1 | x | 200→300 tok | docs/research/2026-11-speed/MATRIX.md:68 | 인용 |
| 속도 1.00x( | 0 | % | 200→300 tok | docs/research/2026-11-speed/MATRIX.md:68 | 인용 |
| 병합 시 | 0 | % | 200→300 tok | docs/research/2026-11-speed/MATRIX.md:68 | 인용 |
| 시 미병합 시 악화 | 31 | 시간 | 200→300 tok | docs/research/2026-11-speed/MATRIX.md:68 | 인용 |
| 출력이 길어지면 후단 지연 | 30 | % | 200→300 tok | docs/research/2026-11-speed/MATRIX.md:68 | 인용 |
| 학습 | 0 | % | 논문 3편 명시 | docs/research/2026-11-speed/MATRIX.md:69 | 인용 |
| 미상 | 1 | x | 논문 3편 명시 | docs/research/2026-11-speed/MATRIX.md:69 | 인용 |
| %(1.00x). 피크 | 15.9 | GB | 논문 3편 명시 | docs/research/2026-11-speed/MATRIX.md:69 | 인용 |
| 서빙 중단 필요(0.90 util이 | 14.4 | GB | 논문 3편 명시 | docs/research/2026-11-speed/MATRIX.md:69 | 인용 |
| 필요(0.90 util이 GB 선점) | 31 | 시간 | 논문 3편 명시 | docs/research/2026-11-speed/MATRIX.md:69 | 인용 |
| 3편 명시) 속도 이득 | 16 | GB | 논문 3편 명시 | docs/research/2026-11-speed/MATRIX.md:69 | 인용 |
| 학습 | 0 | % | 1.00x | docs/research/2026-11-speed/MATRIX.md:70 | 인용 |
| 미상 | 1 | x | 1.00x | docs/research/2026-11-speed/MATRIX.md:70 | 인용 |
| OOM 위험 | 32 | 시간 | 1.00x | docs/research/2026-11-speed/MATRIX.md:70 | 인용 |
| 학습 | 0 | % | 284년 | docs/research/2026-11-speed/MATRIX.md:71 | 인용 |
| %(동일 아키텍처). h(9.82년)@MFU | 20 | % | 284년 | docs/research/2026-11-speed/MATRIX.md:71 | 인용 |
| 모델 상태 | 112 | GB | 284년 | docs/research/2026-11-speed/MATRIX.md:71 | 인용 |
| 모델 상태 GB | 16 | GB | 284년 | docs/research/2026-11-speed/MATRIX.md:71 | 인용 |
| 학습 | 0 | % | 교사 4,630 h 포함 | docs/research/2026-11-speed/MATRIX.md:72 | 인용 |
| APC | 45 | 초 | 연속 대화 | docs/research/2026-11-speed/MATRIX.md:73 | 인용 |
| e2e | 5.1 | s | 연속 대화 | docs/research/2026-11-speed/MATRIX.md:73 | 인용 |
| e2e s(-24.4 | 83 | % | 연속 대화 | docs/research/2026-11-speed/MATRIX.md:73 | 인용 |
| e2e s(-24.4, 콜드 응답 | 126 | ms | 연속 대화 | docs/research/2026-11-speed/MATRIX.md:73 | 인용 |
| s(-24.4, 콜드 응답 ms(-21,133 | 99.4 | % | 연속 대화 | docs/research/2026-11-speed/MATRIX.md:73 | 인용 |
| 적용가능 warmup.py 이미 존재 | 1 | 시간 | 연속 대화 | docs/research/2026-11-speed/MATRIX.md:73 | 인용 |
| TTFT | 4552 | ms | 백엔드 명시만으로 확보 | docs/research/2026-11-speed/MATRIX.md:74 | 인용 |
| TTFT ms(-33,981 | 87.4 | % | 백엔드 명시만으로 확보 | docs/research/2026-11-speed/MATRIX.md:74 | 인용 |
| TTFT ms(-33,981 | 8.5 | x | 백엔드 명시만으로 확보 | docs/research/2026-11-speed/MATRIX.md:74 | 인용 |
| ms(-33,981, 8.5x). 처리량 req/s( | 4.3 | x | 백엔드 명시만으로 확보 | docs/research/2026-11-speed/MATRIX.md:74 | 인용 |
| 적용가능 기본이 auto | 30 | 분 | 백엔드 명시만으로 확보 | docs/research/2026-11-speed/MATRIX.md:74 | 인용 |
| fill | 0.014 | ms | 스키마 편집 비용 0 | docs/research/2026-11-speed/MATRIX.md:75 | 인용 |
| fill ms( | 99.7 | % | 스키마 편집 비용 0 | docs/research/2026-11-speed/MATRIX.md:75 | 인용 |
| fill ms(-99.7%). | 273 | 토큰 | 스키마 편집 비용 0 | docs/research/2026-11-speed/MATRIX.md:75 | 인용 |
| fill ms(-99.7%). 273토큰 총 | 4 | ms | 스키마 편집 비용 0 | docs/research/2026-11-speed/MATRIX.md:75 | 인용 |
| 적용가능 | 30 | 분 | 스키마 편집 비용 0 | docs/research/2026-11-speed/MATRIX.md:75 | 인용 |
| fill | 55 | ms | 금지 항목 | docs/research/2026-11-speed/MATRIX.md:76 | 인용 |
| draft 토큰마다 곱해져 토큰당 | 55 | ms | 금지 항목 | docs/research/2026-11-speed/MATRIX.md:76 | 인용 |
| 토큰마다 곱해져 토큰당 ms( | 3.3 | 배 | 금지 항목 | docs/research/2026-11-speed/MATRIX.md:76 | 인용 |
| 출력 tok이면 후단 | 2333 | ms | -1,000, -30%, 계산 | docs/research/2026-11-speed/MATRIX.md:77 | 실측 |
| 출력 tok이면 후단 ms(-1,000 | 30 | % | -1,000, -30%, 계산 | docs/research/2026-11-speed/MATRIX.md:77 | 실측 |
| 서빙 기법 | 50 | % | -10,650ms | docs/research/2026-11-speed/MATRIX.md:78 | 실측 |
| 미상 | 10650 | ms | -10,650ms | docs/research/2026-11-speed/MATRIX.md:78 | 실측 |
| pinned memory 영향 미확인 | 1 | 시간 | -10,650ms | docs/research/2026-11-speed/MATRIX.md:78 | 실측 |
| 기대효과 | 0 | % | 6행 | docs/research/2026-11-speed/MATRIX.md:80 | 불명 |
| 1차 수치가 없다. 존재하는 | 30 | x | E046 | docs/research/2026-11-speed/MATRIX.md:84 | 인용 |
| 공식 성능표 최소 하드웨어가 | 48 | GB | E049 | docs/research/2026-11-speed/MATRIX.md:85 | 인용 |
| 성능표 최소 하드웨어가 48GB급이라 | 16 | GB | E049 | docs/research/2026-11-speed/MATRIX.md:85 | 인용 |
| FP8 W8A8 (양자화) | 17.5 | GiB | E088·E081 | docs/research/2026-11-speed/MATRIX.md:88 | 인용 |
| GiB | 14.4 | GiB | E088·E081 | docs/research/2026-11-speed/MATRIX.md:88 | 인용 |
| GiB 한도라 기동 불가. | 1.6 | x | E088·E081 | docs/research/2026-11-speed/MATRIX.md:88 | 인용 |
| 동일하게 메모리 초과. | 1.56 | x | E089·E078 | docs/research/2026-11-speed/MATRIX.md:89 | 인용 |
| 미상 | 47 | % | 미상 | docs/research/2026-11-speed/MATRIX.md:93 | 실측 |
| llama.cpp만 동일 GPU(5060 Ti | 16 | GB | E052 | docs/research/2026-11-speed/MATRIX.md:94 | 실측 |
| Ti 16GB) 실측(E052)이고, LMDeploy | 1.8 | x | E052 | docs/research/2026-11-speed/MATRIX.md:94 | 실측 |
| 16GB) 실측(E052)이고, LMDeploy 1.8x·EAGLE | 4.44 | x | E052 | docs/research/2026-11-speed/MATRIX.md:94 | 실측 |
| 실측(E052)이고, LMDeploy 1.8x·EAGLE 4.44x·Medusa | 2.83 | x | E052 | docs/research/2026-11-speed/MATRIX.md:94 | 실측 |
| baseline 4수치 중 5동시 | 59.2 | tok/s | 스케줄러·동시성 | docs/research/2026-11-speed/MATRIX.md:95 | 불명 |
| 강한 제약이다.** 단일 대비 | 1.3 | % | 스케줄러·동시성 | docs/research/2026-11-speed/MATRIX.md:95 | 불명 |
| 후보(스케줄러·동시성)는 이론상 상한이 이미 | 1 | x | 스케줄러·동시성 | docs/research/2026-11-speed/MATRIX.md:95 | 불명 |
| TTFT | 21300 | ms | H01·H03 | docs/research/2026-11-speed/MATRIX.md:96 | 불명 |
| 비용, W08은 플랫폼 상한 | 0.4 | 초 | H01·H03 | docs/research/2026-11-speed/MATRIX.md:96 | 불명 |
| 상한 0.02~0.4초, W03은 prefill | 1127 | tok/s | H01·H03 | docs/research/2026-11-speed/MATRIX.md:96 | 불명 |
| W03은 prefill tok/s 필요 | 12000 | tok/s | H01·H03 | docs/research/2026-11-speed/MATRIX.md:96 | 불명 |

### docs/research/2026-11-speed/EVIDENCE.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| throughput is imporved by | 5 | % | Wentao Ye 외 | docs/research/2026-11-speed/EVIDENCE.md:34 | 인용 |
| by for FA2 and | 2 | % | Wentao Ye 외 | docs/research/2026-11-speed/EVIDENCE.md:34 | 인용 |
| TPOT is reduced by | 2.9 | % | Wentao Ye 외 | docs/research/2026-11-speed/EVIDENCE.md:34 | 인용 |
| is reduced by and | 3.1 | % | Wentao Ye 외 | docs/research/2026-11-speed/EVIDENCE.md:34 | 인용 |
| scheduling increases throughput by | 15 | % | Woosuk Kwon | docs/research/2026-11-speed/EVIDENCE.md:35 | 인용 |
| "Llama 70B, TP=2 | 36 | % | -2% | docs/research/2026-11-speed/EVIDENCE.md:36 | 인용 |
| "Llama 70B, TP=2 "TP=4 | 2 | % | -2% | docs/research/2026-11-speed/EVIDENCE.md:36 | 인용 |
| improvement of up to | 10 | % | Kernel | docs/research/2026-11-speed/EVIDENCE.md:37 | 계산 |
| throughput by up to | 10 | x | v1 | docs/research/2026-11-speed/EVIDENCE.md:39 | 인용 |
| throughput by up to | 1.33 | x | v1 | docs/research/2026-11-speed/EVIDENCE.md:39 | 인용 |
| 미상 | 69 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:40 | 인용 |
| compared to compiler backends | 30 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:40 | 인용 |
| for long-context inference, and | 17 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:40 | 인용 |
| the default V2 runner | 12 | % | vllm-project/vllm | docs/research/2026-11-speed/EVIDENCE.md:48 | 인용 |
| "torch.compile takes | 2.05 | s | vllm-project/vllm | docs/research/2026-11-speed/EVIDENCE.md:49 | 인용 |
| in total" 첫 프롬프트 | 5.69 | s | vllm-project/vllm | docs/research/2026-11-speed/EVIDENCE.md:49 | 인용 |
| 첫 프롬프트 s, 둘째 | 0.96 | s | vllm-project/vllm | docs/research/2026-11-speed/EVIDENCE.md:49 | 인용 |
| s, 둘째 s, 셋째 | 0.5 | s | vllm-project/vllm | docs/research/2026-11-speed/EVIDENCE.md:49 | 인용 |
| out of seconds, almost | 20 | % | ignoring cudagraphs | docs/research/2026-11-speed/EVIDENCE.md:50 | 인용 |
| for dynamic shape takes | 41.4 | s | vllm-project/vllm | docs/research/2026-11-speed/EVIDENCE.md:55 | 인용 |
| takes s" "torch.compile takes | 47.72 | s | vllm-project/vllm | docs/research/2026-11-speed/EVIDENCE.md:55 | 인용 |
| "torch.compile took | 22.56 | s | ai-dynamo/dynamo | docs/research/2026-11-speed/EVIDENCE.md:56 | 인용 |
| do not fit VRAM | 12 | x | 릴리스 작성 Fridge003 | docs/research/2026-11-speed/EVIDENCE.md:59 | 인용 |
| fit VRAM (12x to | 30 | x | 릴리스 작성 Fridge003 | docs/research/2026-11-speed/EVIDENCE.md:59 | 인용 |
| than `--cpu-offload-gb` on a | 16 | GB | 릴리스 작성 Fridge003 | docs/research/2026-11-speed/EVIDENCE.md:59 | 인용 |
| n_parallel>=4 collapses decode throughput | 5 | x | 최종 갱신 2026-11-18 | docs/research/2026-11-speed/EVIDENCE.md:65 | 인용 |
| "EAGLE-2 achieving speedup ratios | 3.05 | x | v1 | docs/research/2026-11-speed/EVIDENCE.md:74 | 인용 |
| achieving speedup ratios 3.05x | 4.26 | x | v1 | docs/research/2026-11-speed/EVIDENCE.md:74 | 인용 |
| ratios 3.05x-4.26x, which is | 20 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:74 | 인용 |
| ratios 3.05x-4.26x, which is | 40 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:74 | 인용 |
| speedup ratio up to | 6.5 | x | v3 | docs/research/2026-11-speed/EVIDENCE.md:75 | 인용 |
| to 6.5x, with about | 1.4 | x | v3 | docs/research/2026-11-speed/EVIDENCE.md:75 | 인용 |
| results in significant speedups | 2 | x | 2x-4x | docs/research/2026-11-speed/EVIDENCE.md:77 | 인용 |
| in significant speedups (2x | 4 | x | 2x-4x | docs/research/2026-11-speed/EVIDENCE.md:77 | 인용 |
| "SGLang achieves up to | 6.4 | x | v2 | docs/research/2026-11-speed/EVIDENCE.md:78 | 인용 |
| mode default." (동일 노트에 | 8 | x | 동일 노트에 "8x spec decode overhead reduction (#24986 | docs/research/2026-11-speed/EVIDENCE.md:83 | 인용 |
| equally important. Protecting only | 1 | % | arXiv:2306.00978 | docs/research/2026-11-speed/EVIDENCE.md:84 | 인용 |
| "We demonstrate up to | 1.56 | x | arXiv:2211.10438 | docs/research/2026-11-speed/EVIDENCE.md:86 | 인용 |
| to 1.56x speedup and | 2 | x | arXiv:2211.10438 | docs/research/2026-11-speed/EVIDENCE.md:86 | 인용 |
| "4-bit Q4_0 | 4.43 | GB | HF 카드에 게시일 미표기 | docs/research/2026-11-speed/EVIDENCE.md:92 | 인용 |
| "4-bit Q4_0 GB Q4_K_M | 4.68 | GB | HF 카드에 게시일 미표기 | docs/research/2026-11-speed/EVIDENCE.md:92 | 인용 |
| Q4_K_M GB 3-bit Q3_K_M | 3.81 | GB | HF 카드에 게시일 미표기 | docs/research/2026-11-speed/EVIDENCE.md:92 | 인용 |
| evaluation to surpass an | 80 | % | arXiv:2409.12186 | docs/research/2026-11-speed/EVIDENCE.md:105 | 인용 |
| HumanEval+, achieving an impressive | 84.1 | % | arXiv:2409.12186 | docs/research/2026-11-speed/EVIDENCE.md:105 | 인용 |
| pruned to at least | 50 | % | GPT | docs/research/2026-11-speed/EVIDENCE.md:109 | 인용 |
| the pass@k by up-to | 28.9 | % | arXiv:2305.01210 | docs/research/2026-11-speed/EVIDENCE.md:110 | 인용 |
| docstrings, our model solves | 28.8 | % | arXiv:2107.03374 | docs/research/2026-11-speed/EVIDENCE.md:112 | 인용 |
| embedding models faster with | 70 | % | 홈 | docs/research/2026-11-speed/EVIDENCE.md:127 | 인용 |
| 미상 | 50 | % | ms.date | docs/research/2026-11-speed/EVIDENCE.md:136 | 인용 |
| "meanTTFT | 221.73 | ms | syv-ai/HyperQwen | docs/research/2026-11-speed/EVIDENCE.md:139 | 실측 |
| "The WSL2 column's | 20 | % | 미상 | docs/research/2026-11-speed/EVIDENCE.md:140 | 인용 |
| "significant power (up to | 20 | % | maximum up to 7% | docs/research/2026-11-speed/EVIDENCE.md:142 | 인용 |
| loss (maximum up to | 7 | % | maximum up to 7% | docs/research/2026-11-speed/EVIDENCE.md:142 | 인용 |
| "cold start | 43.12 | s | 2026-01-31 | docs/research/2026-11-speed/EVIDENCE.md:144 | 인용 |
| "cold start: 43.12s | 102.79 | s | 2026-01-31 | docs/research/2026-11-speed/EVIDENCE.md:144 | 인용 |
| 43.12s 102.79s warm start | 7.25 | s | 2026-01-31 | docs/research/2026-11-speed/EVIDENCE.md:144 | 인용 |
| 102.79s warm start: 7.25s | 66.34 | s | 2026-01-31 | docs/research/2026-11-speed/EVIDENCE.md:144 | 인용 |
| enables Kimi to handle | 75 | % | v5 | docs/research/2026-11-speed/EVIDENCE.md:145 | 인용 |
| reduces time-to-first-token (TTFT) by | 3.3 | x | TTFT | docs/research/2026-11-speed/EVIDENCE.md:146 | 인용 |
| the inference throughput by | 5 | x | TTFT | docs/research/2026-11-speed/EVIDENCE.md:146 | 인용 |
| JSON schema makes `fill_next_token_bitmask` | 300 | x | 같은 본문: "the per-fill cost reaches ~55ms" | docs/research/2026-11-speed/EVIDENCE.md:147 | 인용 |
| 미상 | 300 | x | 같은 본문: "the per-fill cost reaches ~55ms" | docs/research/2026-11-speed/EVIDENCE.md:147 | 인용 |
| "the per-fill cost reaches | 55 | ms | 같은 본문: "the per-fill cost reaches ~55ms" | docs/research/2026-11-speed/EVIDENCE.md:147 | 인용 |
| "acc_0 (1st draft token) | 61.8 | % | 카드에 acc_1 56.9%, acc_2 54.6%, 드래프트 ~300M | docs/research/2026-11-speed/EVIDENCE.md:152 | 인용 |
| draft token) (카드에 acc_1 | 56.9 | % | 카드에 acc_1 56.9%, acc_2 54.6%, 드래프트 ~300M | docs/research/2026-11-speed/EVIDENCE.md:152 | 인용 |
| token) (카드에 acc_1 acc_2 | 54.6 | % | 카드에 acc_1 56.9%, acc_2 54.6%, 드래프트 ~300M | docs/research/2026-11-speed/EVIDENCE.md:152 | 인용 |
| throughput by up to | 19 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:154 | 인용 |
| token by up to | 10 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:154 | 인용 |
| a perplexity cost of | 1.6 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:156 | 인용 |
| DSpark and DFlash by | 2.6 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:157 | 인용 |
| DSpark and DFlash by | 10.7 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:157 | 인용 |
| and DFlash by and | 23.6 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:157 | 인용 |
| "FOREST achieves up to | 5.5 | x | v1 | docs/research/2026-11-speed/EVIDENCE.md:158 | 인용 |
| to 5.5x end-to-end speedup | 11.46 | x | v1 | docs/research/2026-11-speed/EVIDENCE.md:158 | 인용 |
| achieves best-or-tied-best latency in | 74 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:159 | 인용 |
| in of prefill and | 87.5 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:159 | 인용 |
| the graded outcome of | 1.47 | % | 1.39 to 2.20 | docs/research/2026-11-speed/EVIDENCE.md:161 | 실측 |
| the graded outcome of | 95 | % | 1.39 to 2.20 | docs/research/2026-11-speed/EVIDENCE.md:161 | 실측 |
| of CI to to | 1.78 | % | 1.39 to 2.20 | docs/research/2026-11-speed/EVIDENCE.md:161 | 실측 |
| first token (TTFT) by | 89 | % | up to 8.9x | docs/research/2026-11-speed/EVIDENCE.md:162 | 인용 |
| (TTFT) by (up to | 8.9 | x | up to 8.9x | docs/research/2026-11-speed/EVIDENCE.md:162 | 인용 |
| downstream scoring path by | 4 | x | v1 | docs/research/2026-11-speed/EVIDENCE.md:163 | 인용 |
| scoring path by 4.0x | 4.5 | x | v1 | docs/research/2026-11-speed/EVIDENCE.md:163 | 인용 |
| "Parallel Prompting is | 3.7 | x | v1 | docs/research/2026-11-speed/EVIDENCE.md:164 | 인용 |
| hit rate falls from | 89 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:165 | 인용 |
| same model calls to | 65 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:165 | 인용 |
| unit (GPU) memory by | 49.9 | % | GPU | docs/research/2026-11-speed/EVIDENCE.md:166 | 인용 |
| (GPU) memory by to | 56.2 | % | GPU | docs/research/2026-11-speed/EVIDENCE.md:166 | 인용 |
| token by up to | 36 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:169 | 인용 |
| by up to and | 38 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:169 | 인용 |
| short requests fell from | 129.8 | s | v1 | docs/research/2026-11-speed/EVIDENCE.md:170 | 인용 |
| with native vLLM to | 512 | ms | v1 | docs/research/2026-11-speed/EVIDENCE.md:170 | 인용 |
| "tier mode delivers | 3.6 | x | TTFT | docs/research/2026-11-speed/EVIDENCE.md:171 | 인용 |
| 2.7-3.6x raw's goodput and | 3.1 | x | TTFT | docs/research/2026-11-speed/EVIDENCE.md:171 | 인용 |
| first token by approximately | 13 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:174 | 인용 |
| token usage by over | 11 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:174 | 인용 |
| "measured | 2.19 | GiB | vllm-project/vllm | docs/research/2026-11-speed/EVIDENCE.md:176 | 실측 |
| memory per rank and | 5.9 | % | vllm-project/vllm | docs/research/2026-11-speed/EVIDENCE.md:176 | 실측 |
| KV FP8 indexer cache) | 3.7 | % | 8k-in/1k-out, MTP3, FP8 KV + FP8 indexer cache | docs/research/2026-11-speed/EVIDENCE.md:177 | 인용 |
| "processor (before) | 394 | ms | before | docs/research/2026-11-speed/EVIDENCE.md:181 | 인용 |
| "`fast` L1, next turn | 4.6 | ms | before | docs/research/2026-11-speed/EVIDENCE.md:181 | 인용 |
| "`c1-in8192` | 3.81 | ms | sgl-project/sglang | docs/research/2026-11-speed/EVIDENCE.md:182 | 인용 |
| "`c1-in8192` ms` | 3.65 | ms | sgl-project/sglang | docs/research/2026-11-speed/EVIDENCE.md:182 | 인용 |
| "`c1-in8192` ms` ms` | 0.73 | ms | sgl-project/sglang | docs/research/2026-11-speed/EVIDENCE.md:182 | 인용 |
| speed, its throughput is | 62 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:185 | 인용 |
| its throughput is and | 81 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:185 | 인용 |
| "while achieving | 1.21 | x | v1 | docs/research/2026-11-speed/EVIDENCE.md:188 | 인용 |
| throughput by up to | 19 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:189 | 인용 |
| token by up to | 10 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:189 | 인용 |
| "SQ8 achieves | 27.4 | % | v2 | docs/research/2026-11-speed/EVIDENCE.md:191 | 인용 |
| batch-one prefill throughput and | 72.7 | % | v2 | docs/research/2026-11-speed/EVIDENCE.md:191 | 인용 |
| the optimal placement in | 441 | ms | v1 | docs/research/2026-11-speed/EVIDENCE.md:192 | 인용 |
| "pausing yields | 22 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:193 | 인용 |
| "PTPv2 delivers a | 2.96 | x | v1 | docs/research/2026-11-speed/EVIDENCE.md:194 | 인용 |
| speedup and up to | 2.36 | x | v1 | docs/research/2026-11-speed/EVIDENCE.md:194 | 인용 |
| "Mayfly finishes | 34 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:197 | 인용 |
| during LLM inference by | 33 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:198 | 인용 |
| "RAPID achieves a | 4.9 | x | TTFT | docs/research/2026-11-speed/EVIDENCE.md:200 | 인용 |
| improves decode throughput by | 2.3 | x | v1 | docs/research/2026-11-speed/EVIDENCE.md:202 | 인용 |
| 2.3x over HiSparse and | 2 | x | v1 | docs/research/2026-11-speed/EVIDENCE.md:202 | 인용 |
| "cuts the bill by | 14 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:203 | 인용 |
| "its representative configurations deliver | 1.3 | x | v1 | docs/research/2026-11-speed/EVIDENCE.md:204 | 인용 |
| first token decreases by | 36 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:205 | 인용 |
| average and up to | 59 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:205 | 인용 |
| "achieves | 1.17 | x | block selection | docs/research/2026-11-speed/EVIDENCE.md:206 | 인용 |
| "achieves 1.17x to | 1.8 | x | block selection | docs/research/2026-11-speed/EVIDENCE.md:206 | 인용 |
| concurrency, and correspondingly about | 60 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:207 | 인용 |
| a 1.27X speedup and | 38 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:208 | 인용 |
| multi-token GateWatch classifiers retain | 98 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:209 | 인용 |
| of baseline throughput and | 99.8 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:209 | 인용 |
| latency by up to | 85 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:212 | 인용 |
| "delivers | 1.95 | x | v1 | docs/research/2026-11-speed/EVIDENCE.md:213 | 실측 |
| "delivers 1.95x and | 1.55 | x | v1 | docs/research/2026-11-speed/EVIDENCE.md:213 | 실측 |
| achieves geometric-mean speedups of | 4.95 | x | v1 | docs/research/2026-11-speed/EVIDENCE.md:214 | 인용 |
| geometric-mean speedups of 4.95x | 2.57 | x | v1 | docs/research/2026-11-speed/EVIDENCE.md:214 | 인용 |
| of 4.95x, 2.57x, and | 1.68 | x | v1 | docs/research/2026-11-speed/EVIDENCE.md:214 | 인용 |
| "raises batched throughput by | 18 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:215 | 인용 |
| baseline by up to | 13.7 | % | v2 | docs/research/2026-11-speed/EVIDENCE.md:216 | 실측 |
| on regular benchmarks and | 34.7 | % | v2 | docs/research/2026-11-speed/EVIDENCE.md:216 | 실측 |
| "requiring | 4 | x | v1 | docs/research/2026-11-speed/EVIDENCE.md:218 | 인용 |
| cases, attaining up to | 7.5 | x | v1 | docs/research/2026-11-speed/EVIDENCE.md:219 | 인용 |
| agent model input by | 57 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:220 | 인용 |
| and end-to-end cost by | 28 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:220 | 인용 |
| 미상 | 1.49 | s | v1 | docs/research/2026-11-speed/EVIDENCE.md:221 | 인용 |
| s prove | 23.4 | ms | v1 | docs/research/2026-11-speed/EVIDENCE.md:221 | 인용 |
| peak KV-cache memory by | 32.08 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:225 | 인용 |
| by and achieves a | 1.38 | x | v1 | docs/research/2026-11-speed/EVIDENCE.md:225 | 인용 |
| throughput by up to | 170 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:226 | 인용 |
| by up to and | 341 | % | v1 | docs/research/2026-11-speed/EVIDENCE.md:226 | 인용 |
| "MINE achieves speedups of | 2.52 | x | v2 | docs/research/2026-11-speed/EVIDENCE.md:227 | 인용 |
| speedups of 2.52x and | 1.48 | x | v2 | docs/research/2026-11-speed/EVIDENCE.md:227 | 인용 |
| 이후: 130건 | 61.3 | % | 61.3% | docs/research/2026-11-speed/EVIDENCE.md:274 | 인용 |

### docs/research/2026-11-speed/CONFLICTS.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| vLLM 대비 요청 처리량 | 1.8 | x | E059 | docs/research/2026-11-speed/CONFLICTS.md:9 | 인용 |
| **1.8x**, 4bit이 FP16 대비 | 2.4 | x | E059 | docs/research/2026-11-speed/CONFLICTS.md:9 | 인용 |
| **4세대까지**, sm_120(Blackwell) **0건** (E059) | 1.8 | x | E059 | docs/research/2026-11-speed/CONFLICTS.md:9 | 인용 |
| x/ | 2.4 | x | E059 | docs/research/2026-11-speed/CONFLICTS.md:9 | 인용 |
| 믿는다** sm_120 성능은 미확인이며 | 1.8 | x | E059 | docs/research/2026-11-speed/CONFLICTS.md:9 | 인용 |
| B를 믿는다** config·가중치 크기(≈ | 4 | GB | ≈4GB | docs/research/2026-11-speed/CONFLICTS.md:11 | 인용 |
| 스트림 24k TTFT | 21.5 | 초 | 짧은 프롬프트·웜 상태 | docs/research/2026-11-speed/CONFLICTS.md:12 | 실측 |
| 스트림 24k TTFT p50 | 27301 | ms | 짧은 프롬프트·웜 상태 | docs/research/2026-11-speed/CONFLICTS.md:12 | 실측 |
| 미확인** 보수적인 | 27301 | ms | 짧은 프롬프트·웜 상태 | docs/research/2026-11-speed/CONFLICTS.md:12 | 실측 |
| VRAM 여유 | 570 | MiB | 피크 vs 평시 | docs/research/2026-11-speed/CONFLICTS.md:13 | 실측 |
| VRAM 여유 | 61 | MiB | 피크 vs 평시 | docs/research/2026-11-speed/CONFLICTS.md:13 | 실측 |
| 같은 실측(15,739/ | 16000 | MiB | 피크 vs 평시 | docs/research/2026-11-speed/CONFLICTS.md:13 | 실측 |
| 위험 판단에는 최소 여유 | 61 | MiB | 피크 vs 평시 | docs/research/2026-11-speed/CONFLICTS.md:13 | 실측 |
| Qwen2.5-7B 드래프트 존재(**~300M**, acc_0 | 61.8 | % | vLLM 내장 목록 vs HF 커뮤니티 카드 | docs/research/2026-11-speed/CONFLICTS.md:14 | 인용 |
| torch.compile 워밍업은 첫 요청만 | 5.69 | s | E008 | docs/research/2026-11-speed/CONFLICTS.md:15 | 실측 |
| 워밍업은 첫 요청만 **5.69s→ | 0.96 | s | E008 | docs/research/2026-11-speed/CONFLICTS.md:15 | 실측 |
| 워밍업은 첫 요청만 **5.69s→0.96s→ | 0.5 | s | E008 | docs/research/2026-11-speed/CONFLICTS.md:15 | 실측 |
| `--enforce-eager` 제거 시 | 47 | % | req/s | docs/research/2026-11-speed/CONFLICTS.md:16 | 실측 |
| full cudagraph+별도 attention은 | 4.9 | % | req/s | docs/research/2026-11-speed/CONFLICTS.md:16 | 실측 |
| cudagraph+별도 attention은 tok/s TPOT | 3 | % | req/s | docs/research/2026-11-speed/CONFLICTS.md:16 | 실측 |
| 2048→8192로 올리면 TTFT 상한 | 75 | % | E072 | docs/research/2026-11-speed/CONFLICTS.md:17 | 인용 |
| EAGLE-3 최대 | 6.5 | x | S-A | docs/research/2026-11-speed/CONFLICTS.md:18 | 실측 |
| 최대 **6.5x** (EAGLE-2 대비 | 1.4 | x | S-A | docs/research/2026-11-speed/CONFLICTS.md:18 | 실측 |
| Qwen2.5-7B 공개 acceptance(61.8/56.9/ | 54.6 | % | S-A | docs/research/2026-11-speed/CONFLICTS.md:18 | 실측 |
| 공개 acceptance(61.8/56.9/54.6%)로 산출한 EAGLE-3 | 2.16 | x | S-A | docs/research/2026-11-speed/CONFLICTS.md:18 | 실측 |
| KV 28층×4KV×128×**2×2B** KiB/token** | 8.75 | GiB | P3:16 | docs/research/2026-11-speed/CONFLICTS.md:19 | 실측 |
| vLLM 로그 실제 할당 | 164880 | 토큰 | P3:16 | docs/research/2026-11-speed/CONFLICTS.md:19 | 실측 |
| 로그 실제 할당 토큰 | 8.81 | GiB | P3:16 | docs/research/2026-11-speed/CONFLICTS.md:19 | 실측 |
| 계산이고 B는 블록 반올림·추가 | 1040 | 토큰 | P3:16 | docs/research/2026-11-speed/CONFLICTS.md:19 | 실측 |
| 1,040토큰을 포함한 실제 할당이라 | 0.06 | GiB | P3:16 | docs/research/2026-11-speed/CONFLICTS.md:19 | 실측 |
| A100 TP=2에서 작은 `max_num_batched_tokens`가 | 36 | % | TP1 | docs/research/2026-11-speed/CONFLICTS.md:20 | 인용 |
| 같은 PR의 A100 TP=4에서는 | 2 | % | TP1 | docs/research/2026-11-speed/CONFLICTS.md:20 | 인용 |

### docs/research/2026-11-speed/MASTER.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| 미상 | 21300 | ms | 미상 | docs/research/2026-11-speed/MASTER.md:15 | 불명 |
| 약 | 60 | tok/s | 미상 | docs/research/2026-11-speed/MASTER.md:16 | 불명 |
| 미상 | 59.2 | tok/s | 미상 | docs/research/2026-11-speed/MASTER.md:17 | 불명 |
| 미상 | 34.9 | tok/s | 미상 | docs/research/2026-11-speed/MASTER.md:18 | 불명 |
| ctx slots RTX Ti | 16 | GB | 미상 | docs/research/2026-11-speed/MASTER.md:20 | 불명 |
| 동시 단일 | 1.3 | % | −1.3% | docs/research/2026-11-speed/MASTER.md:24 | 불명 |
| 동시 단일 동시성을 | 5 | 배 | −1.3% | docs/research/2026-11-speed/MASTER.md:24 | 불명 |
| 계열 후보의 이론 상한이 | 1 | x | −1.3% | docs/research/2026-11-speed/MASTER.md:24 | 불명 |
| 프롬프트 길이에 비례하지 않는다.** | 512 | 토큰 | 미상 | docs/research/2026-11-speed/MASTER.md:25 | 실측 |
| 비례하지 않는다.** 512토큰도 24k도 | 21.3 | 초 | 미상 | docs/research/2026-11-speed/MASTER.md:25 | 실측 |
| 부근이다. 로그 prompt throughput | 186.5 | tok/s | 미상 | docs/research/2026-11-speed/MASTER.md:25 | 실측 |
| prompt throughput tok/s를 적용하면 | 512 | 토큰 | 미상 | docs/research/2026-11-speed/MASTER.md:25 | 실측 |
| throughput tok/s를 적용하면 512토큰은 | 2.7 | 초 | 미상 | docs/research/2026-11-speed/MASTER.md:25 | 실측 |
| 적용하면 512토큰은 2.7초, 24k는 | 129 | 초 | 미상 | docs/research/2026-11-speed/MASTER.md:25 | 실측 |
| 129초여야 하는데 둘 다 | 21.3 | 초 | 미상 | docs/research/2026-11-speed/MASTER.md:25 | 실측 |
| 하는데 둘 다 21.3초 | 21.3 | 초 | 미상 | docs/research/2026-11-speed/MASTER.md:25 | 실측 |
| 동시성 1과 8에서 TTFT가 | 22.3 | 초 | 미상 | docs/research/2026-11-speed/MASTER.md:26 | 불명 |
| 유효 prefill 약 | 1127 | tok/s | 현재의 10.6배 | docs/research/2026-11-speed/MASTER.md:27 | 불명 |
| prefill 약 tok/s(스트림당).** TTFT | 2 | 초 | 현재의 10.6배 | docs/research/2026-11-speed/MASTER.md:27 | 불명 |
| tok/s(스트림당).** TTFT 2초를 원하면 | 12000 | tok/s | 현재의 10.6배 | docs/research/2026-11-speed/MASTER.md:27 | 불명 |
| 2초를 원하면 tok/s가 필요하다(현재의 | 10.6 | 배 | 현재의 10.6배 | docs/research/2026-11-speed/MASTER.md:27 | 불명 |
| 필요하다(현재의 10.6배). 어떤 후보도 | 16 | GB | 현재의 10.6배 | docs/research/2026-11-speed/MASTER.md:27 | 불명 |
| KV 총량 | 164880 | 토큰 | 0.63% | docs/research/2026-11-speed/MASTER.md:28 | 불명 |
| KV 총량 토큰( | 8.81 | GiB | 0.63% | docs/research/2026-11-speed/MASTER.md:28 | 불명 |
| 총량 토큰(8.81 GiB), 여유 | 1040 | 토큰 | 0.63% | docs/research/2026-11-speed/MASTER.md:28 | 불명 |
| 토큰(8.81 GiB), 여유 토큰( | 0.63 | % | 0.63% | docs/research/2026-11-speed/MASTER.md:28 | 불명 |
| 예산 | 16 | GiB | 여유 61 MiB | docs/research/2026-11-speed/MASTER.md:29 | 실측 |
| 예산 GiB | 14.4 | GiB | 여유 61 MiB | docs/research/2026-11-speed/MASTER.md:29 | 실측 |
| GiB GiB.** AWQ 가중치( | 5.2 | GiB | 여유 61 MiB | docs/research/2026-11-speed/MASTER.md:29 | 실측 |
| AWQ 가중치(5.20 GiB) KV( | 8.81 | GiB | 여유 61 MiB | docs/research/2026-11-speed/MASTER.md:29 | 실측 |
| 가중치(5.20 GiB) KV(8.81 GiB) | 14.01 | GiB | 여유 61 MiB | docs/research/2026-11-speed/MASTER.md:29 | 실측 |
| KV(8.81 GiB) GiB로 여유가 | 0.4 | GiB | 여유 61 MiB | docs/research/2026-11-speed/MASTER.md:29 | 실측 |
| GiB 미만이고, 실측 VRAM은 | 16000 | MiB | 여유 61 MiB | docs/research/2026-11-speed/MASTER.md:29 | 실측 |
| 미만이고, 실측 VRAM은 MiB(여유 | 61 | MiB | 여유 61 MiB | docs/research/2026-11-speed/MASTER.md:29 | 실측 |
| TTFT | 1000 | ms | 원인 위치 확정 | docs/research/2026-11-speed/MASTER.md:39 | 실측 |
| TTFT ms(− | 95 | % | 원인 위치 확정 | docs/research/2026-11-speed/MASTER.md:39 | 실측 |
| TTFT ms(−95%) 또는 | 20000 | ms | 원인 위치 확정 | docs/research/2026-11-speed/MASTER.md:39 | 실측 |
| 또는 ms(원인 위치 확정). | 21.3 | 초 | 원인 위치 확정 | docs/research/2026-11-speed/MASTER.md:39 | 실측 |
| E038 E033 | 1.5 | 시간 | 원인 위치 확정 | docs/research/2026-11-speed/MASTER.md:39 | 실측 |
| req/s | 47 | % | 측정치 없음 | docs/research/2026-11-speed/MASTER.md:40 | 실측 |
| req/s 5동시 | 88.2 | tok/s | 측정치 없음 | docs/research/2026-11-speed/MASTER.md:40 | 실측 |
| req/s 5동시 tok/s( | 47 | % | 측정치 없음 | docs/research/2026-11-speed/MASTER.md:40 | 실측 |
| E016 E007 E008 | 30 | 분 | 측정치 없음 | docs/research/2026-11-speed/MASTER.md:40 | 실측 |
| TTFT 상한 | 75 | % | 21,300→5,325 ms | docs/research/2026-11-speed/MASTER.md:41 | 인용 |
| TTFT 상한 | 5325 | ms | 21,300→5,325 ms | docs/research/2026-11-speed/MASTER.md:41 | 인용 |
| E001 E045 | 30 | 분 | 21,300→5,325 ms | docs/research/2026-11-speed/MASTER.md:41 | 인용 |
| VRAM 여유 | 61 | MiB | 21,300→5,325 ms | docs/research/2026-11-speed/MASTER.md:41 | 인용 |
| TTFT | 4552 | ms | 8.5x | docs/research/2026-11-speed/MASTER.md:42 | 인용 |
| TTFT ms( | 8.5 | x | 8.5x | docs/research/2026-11-speed/MASTER.md:42 | 인용 |
| E150 E153 | 30 | 분 | 8.5x | docs/research/2026-11-speed/MASTER.md:42 | 인용 |
| fill | 0.014 | ms | −99.7% | docs/research/2026-11-speed/MASTER.md:43 | 인용 |
| fill ms(− | 99.7 | % | −99.7% | docs/research/2026-11-speed/MASTER.md:43 | 인용 |
| E149 | 30 | 분 | −99.7% | docs/research/2026-11-speed/MASTER.md:43 | 인용 |
| 유휴 워밍업 | 45 | 초 | −99.4% | docs/research/2026-11-speed/MASTER.md:44 | 인용 |
| e2e | 5.1 | s | −99.4% | docs/research/2026-11-speed/MASTER.md:44 | 인용 |
| e2e s(− | 83 | % | −99.4% | docs/research/2026-11-speed/MASTER.md:44 | 인용 |
| e2e s(−83%), 콜드 | 126 | ms | −99.4% | docs/research/2026-11-speed/MASTER.md:44 | 인용 |
| e2e s(−83%), 콜드 ms(− | 99.4 | % | −99.4% | docs/research/2026-11-speed/MASTER.md:44 | 인용 |
| E036 E005 | 1 | 시간 | −99.4% | docs/research/2026-11-speed/MASTER.md:44 | 인용 |
| ITL | 38 | % | 16.7→10.4 ms | docs/research/2026-11-speed/MASTER.md:45 | 인용 |
| ITL | 10.4 | ms | 16.7→10.4 ms | docs/research/2026-11-speed/MASTER.md:45 | 인용 |
| ITL ms), FULL 적용률 | 100 | % | 16.7→10.4 ms | docs/research/2026-11-speed/MASTER.md:45 | 인용 |
| E010 E008 E014 | 30 | 분 | 16.7→10.4 ms | docs/research/2026-11-speed/MASTER.md:45 | 인용 |
| KV | 5.6 | % | 8.81→9.30 GiB | docs/research/2026-11-speed/MASTER.md:46 | 인용 |
| KV | 9.3 | GiB | 8.81→9.30 GiB | docs/research/2026-11-speed/MASTER.md:46 | 인용 |
| E011 | 10 | 분 | 8.81→9.30 GiB | docs/research/2026-11-speed/MASTER.md:46 | 인용 |
| KV 수용 | 17.62 | GiB | 8.81→17.62 GiB 등가 | docs/research/2026-11-speed/MASTER.md:47 | 실측 |
| E073 E003 | 1 | 시간 | 8.81→17.62 GiB 등가 | docs/research/2026-11-speed/MASTER.md:47 | 실측 |
| 디코드 | 2.4 | x | 60→144 tok/s | docs/research/2026-11-speed/MASTER.md:48 | 인용 |
| x(60→ | 144 | tok/s | 60→144 tok/s | docs/research/2026-11-speed/MASTER.md:48 | 인용 |
| E064 | 1 | 시간 | 60→144 tok/s | docs/research/2026-11-speed/MASTER.md:48 | 인용 |
| 미상 | 4.4 | x | 60→132~264 tok/s | docs/research/2026-11-speed/MASTER.md:49 | 인용 |
| ~4.4x(60→132 | 264 | tok/s | 60→132~264 tok/s | docs/research/2026-11-speed/MASTER.md:49 | 인용 |
| 미상 | 148 | tok/s | 2.46x | docs/research/2026-11-speed/MASTER.md:50 | 인용 |
| tok/s( | 2.46 | x | 2.46x | docs/research/2026-11-speed/MASTER.md:50 | 인용 |
| tok/s(2.46x), HE+ | 4.3 | % | 2.46x | docs/research/2026-11-speed/MASTER.md:50 | 인용 |
| LCB | 40.7 | % | 2.46x | docs/research/2026-11-speed/MASTER.md:50 | 인용 |
| 동시 | 127.8 | tok/s | 2.16x | docs/research/2026-11-speed/MASTER.md:51 | 인용 |
| 동시 tok/s( | 2.16 | x | 2.16x | docs/research/2026-11-speed/MASTER.md:51 | 인용 |
| 엔진 | 1.8 | x | 59.2→106.6 tok/s | docs/research/2026-11-speed/MASTER.md:52 | 인용 |
| x(59.2→ | 106.6 | tok/s | 59.2→106.6 tok/s | docs/research/2026-11-speed/MASTER.md:52 | 인용 |
| 디코드 | 26 | % | 미상 | docs/research/2026-11-speed/MASTER.md:53 | 인용 |
| 디코드 TTFT | 1.9 | % | 미상 | docs/research/2026-11-speed/MASTER.md:53 | 인용 |
| 미상 | 15 | % | E075 | docs/research/2026-11-speed/MASTER.md:54 | 인용 |
| 불가( | 17.5 | GiB | 17.5 GiB > 14.4 | docs/research/2026-11-speed/MASTER.md:55 | 인용 |
| 학습 | 0 | % | 1.00x | docs/research/2026-11-speed/MASTER.md:56 | 인용 |
| 미상 | 1 | x | 1.00x | docs/research/2026-11-speed/MASTER.md:56 | 인용 |
| TTFT | 1000 | ms | 성격 확정 | docs/research/2026-11-speed/MASTER.md:70 | 실측 |
| TTFT ms 또는 | 20000 | ms | 성격 확정 | docs/research/2026-11-speed/MASTER.md:70 | 실측 |
| req/s | 47 | % | 4.07→5.98 | docs/research/2026-11-speed/MASTER.md:71 | 불명 |
| req/s 5동시 | 88.2 | tok/s | 4.07→5.98 | docs/research/2026-11-speed/MASTER.md:71 | 불명 |
| k TTFT | 75 | % | 21,300→5,325 ms | docs/research/2026-11-speed/MASTER.md:72 | 불명 |
| k TTFT | 5325 | ms | 21,300→5,325 ms | docs/research/2026-11-speed/MASTER.md:72 | 불명 |
| TTFT | 4552 | ms | 8.5x | docs/research/2026-11-speed/MASTER.md:73 | 인용 |
| TTFT ms( | 8.5 | x | 8.5x | docs/research/2026-11-speed/MASTER.md:73 | 인용 |
| fill | 0.014 | ms | −99.7% | docs/research/2026-11-speed/MASTER.md:74 | 불명 |
| fill ms(− | 99.7 | % | −99.7% | docs/research/2026-11-speed/MASTER.md:74 | 불명 |
| 유휴 워밍업 | 45 | s | −83% | docs/research/2026-11-speed/MASTER.md:75 | 불명 |
| e2e | 5.1 | s | −83% | docs/research/2026-11-speed/MASTER.md:75 | 불명 |
| e2e s(− | 83 | % | −83% | docs/research/2026-11-speed/MASTER.md:75 | 불명 |
| e2e s(−83%), 콜드 | 126 | ms | −83% | docs/research/2026-11-speed/MASTER.md:75 | 불명 |
| ITL | 38 | % | 16.7→10.4 ms | docs/research/2026-11-speed/MASTER.md:76 | 불명 |
| ITL | 10.4 | ms | 16.7→10.4 ms | docs/research/2026-11-speed/MASTER.md:76 | 불명 |
| ITL ms), FULL 적용률 | 100 | % | 16.7→10.4 ms | docs/research/2026-11-speed/MASTER.md:76 | 불명 |
| KV | 5.6 | % | 8.81→9.30 GiB | docs/research/2026-11-speed/MASTER.md:77 | 불명 |
| KV | 9.3 | GiB | 8.81→9.30 GiB | docs/research/2026-11-speed/MASTER.md:77 | 불명 |
| 실험 H01+H03 | 21.3 | 초 | 미상 | docs/research/2026-11-speed/MASTER.md:81 | 불명 |
| 이 실험이 1순위인 이유 | 21.3 | 초 | 미상 | docs/research/2026-11-speed/MASTER.md:83 | 실측 |
| 예상 소요** | 1 | 시간 | 측정 15분 + 해석·기록 45분 | docs/research/2026-11-speed/MASTER.md:99 | 실측 |
| 예상 소요**: 1시간 (측정 | 15 | 분 | 측정 15분 + 해석·기록 45분 | docs/research/2026-11-speed/MASTER.md:99 | 실측 |
| 1시간 (측정 15분 해석·기록 | 45 | 분 | 측정 15분 + 해석·기록 45분 | docs/research/2026-11-speed/MASTER.md:99 | 실측 |
| 내부 mean TTFT | 1000 | ms | 워크로드 | docs/research/2026-11-speed/MASTER.md:113 | 불명 |
| 내부 mean TTFT ms | 21.3 | 초 | 워크로드 | docs/research/2026-11-speed/MASTER.md:113 | 불명 |
| 내부 TTFT | 20000 | ms | 미상 | docs/research/2026-11-speed/MASTER.md:114 | 불명 |
| 스트리밍 첫 청크 | 1000 | ms | 총 시간을 TTFT로 기록 | docs/research/2026-11-speed/MASTER.md:115 | 실측 |
| 첫 청크 ms, 마지막 | 21000 | ms | 총 시간을 TTFT로 기록 | docs/research/2026-11-speed/MASTER.md:115 | 실측 |
| 판정값: `measure_5stream.py` 요약의 `ttft_ms_p50` | 21300 | ms | FAIL 0건 | docs/research/2026-11-speed/MASTER.md:124 | 실측 |
| 이고 `failed=0` 이면 baseline | 21.3 | 초 | FAIL 0건 | docs/research/2026-11-speed/MASTER.md:124 | 실측 |
| 내부·외부 차이가 | 500 | ms | 통계 로거 | docs/research/2026-11-speed/MASTER.md:128 | 불명 |
| ms 미만이고 양쪽 모두 | 20000 | ms | 통계 로거 | docs/research/2026-11-speed/MASTER.md:128 | 불명 |
| 를 먼저 읽는다. 여기서 | 5.03 | x | 미상 | docs/research/2026-11-speed/MASTER.md:129 | 불명 |
| 명령** (별도 컨테이너, 포인트 | 16 | GB | 미상 | docs/research/2026-11-speed/MASTER.md:137 | 불명 |
| 기동 성공 확인 (healthcheck | 300 | s | healthcheck 300s 여유 | docs/research/2026-11-speed/MASTER.md:144 | 불명 |
| 예상 소요** | 30 | 분 | 기동 5~10분 포함 | docs/research/2026-11-speed/MASTER.md:150 | 불명 |
| 예상 소요**: 30분 (기동 | 10 | 분 | 기동 5~10분 포함 | docs/research/2026-11-speed/MASTER.md:150 | 불명 |
| 미상 | 15 | % | +15% 이상 | docs/research/2026-11-speed/MASTER.md:164 | 불명 |
| 미상 | 15000 | ms | −30% 이상 | docs/research/2026-11-speed/MASTER.md:165 | 불명 |
| ms(− | 30 | % | −30% 이상 | docs/research/2026-11-speed/MASTER.md:165 | 불명 |
| 를 덧붙인다. 합격선은 `tok_per_s_total` | 68.1 | tok/s | 기준선 59.2 × 1.15 | docs/research/2026-11-speed/MASTER.md:175 | 불명 |
| tok/s**(기준선 이고 `failed=0`, `ttft_ms_p50` | 15000 | ms | 기준선 59.2 × 1.15 | docs/research/2026-11-speed/MASTER.md:175 | 불명 |
| `phase2_check.py` exit 표 기대값 | 88.2 | tok/s | 기준선 59.2 × 1.15 | docs/research/2026-11-speed/MASTER.md:175 | 불명 |
| 기동은 되는데 tok/s 변화 | 10 | % | 미상 | docs/research/2026-11-speed/MASTER.md:179 | 불명 |
| 변화 이고 TTFT 변화 | 10 | % | 미상 | docs/research/2026-11-speed/MASTER.md:179 | 불명 |
| ITL p95 가 이미 | 28.36 | ms | 2048은 ITL 우선값 | docs/research/2026-11-speed/MASTER.md:186 | 불명 |
| 가 이미 ms이고 한계가 | 50 | ms | 2048은 ITL 우선값 | docs/research/2026-11-speed/MASTER.md:186 | 불명 |
| ms이고 한계가 ms라 여유가 | 43 | % | 2048은 ITL 우선값 | docs/research/2026-11-speed/MASTER.md:186 | 불명 |
| 예상 소요** | 30 | 분 | 2단계 각 10분 + 측정 10분 | docs/research/2026-11-speed/MASTER.md:206 | 실측 |
| 소요**: 30분 (2단계 각 | 10 | 분 | 2단계 각 10분 + 측정 10분 | docs/research/2026-11-speed/MASTER.md:206 | 실측 |
| (2단계 각 10분 측정 | 10 | 분 | 2단계 각 10분 + 측정 10분 | docs/research/2026-11-speed/MASTER.md:206 | 실측 |
| 미상 | 10650 | ms | 길이 의존성 회복 | docs/research/2026-11-speed/MASTER.md:219 | 불명 |
| ms(− | 50 | % | 길이 의존성 회복 | docs/research/2026-11-speed/MASTER.md:219 | 불명 |
| ms(−50% 이상)** 이고 | 512 | 토큰 | 길이 의존성 회복 | docs/research/2026-11-speed/MASTER.md:219 | 불명 |
| 이상)** 이고 512토큰은 변화 | 10 | % | 길이 의존성 회복 | docs/research/2026-11-speed/MASTER.md:219 | 불명 |
| ·24k 모두 변화 | 5 | % | 길이 의존성 회복 | docs/research/2026-11-speed/MASTER.md:219 | 불명 |
| 미상 | 50 | ms | 미상 | docs/research/2026-11-speed/MASTER.md:220 | 불명 |
| ms** 유지 | 50 | ms | 미상 | docs/research/2026-11-speed/MASTER.md:220 | 불명 |
| 24k가 여전히 같은 값이면 | 21.3 | 초 | 미상 | docs/research/2026-11-speed/MASTER.md:223 | 불명 |
| --max-tokens 실행의 `ttft_ms_p50` 변화 | 10 | % | 미상 | docs/research/2026-11-speed/MASTER.md:231 | 불명 |
| 변화 24k 실행의 `ttft_ms_p50` | 10650 | ms | 미상 | docs/research/2026-11-speed/MASTER.md:231 | 불명 |
| 실행 모두 `failed=0`, `itl_ms_p95` | 50 | ms | 미상 | docs/research/2026-11-speed/MASTER.md:231 | 불명 |
| ITL 이 | 50 | ms | 실험 7번 | docs/research/2026-11-speed/MASTER.md:235 | 불명 |
| 의 TTFT 가 vs | 38533 | ms | E150 E153 | docs/research/2026-11-speed/MASTER.md:242 | 실측 |
| 가 vs ms 로 | 8.5 | 배 | E150 E153 | docs/research/2026-11-speed/MASTER.md:242 | 실측 |
| 로 고정하는 것만으로 그 | 8.5 | 배 | E150 E153 | docs/research/2026-11-speed/MASTER.md:242 | 실측 |
| 예상 소요** | 30 | 분 | 기동 10분 + S3 요청 30회 + 비교 | docs/research/2026-11-speed/MASTER.md:262 | 불명 |
| 예상 소요**: 30분 (기동 | 10 | 분 | 기동 10분 + S3 요청 30회 + 비교 | docs/research/2026-11-speed/MASTER.md:262 | 불명 |
| `auto` 대비 하락 | 4552 | ms | 8.5x, E150 | docs/research/2026-11-speed/MASTER.md:275 | 인용 |
| 대비 하락, ms 급**( | 8.5 | x | 8.5x, E150 | docs/research/2026-11-speed/MASTER.md:275 | 인용 |
| 급**(8.5x, E150) 이고 `failed=0` | 38533 | ms | 8.5x, E150 | docs/research/2026-11-speed/MASTER.md:275 | 인용 |
| `tok_per_s_total` | 59.2 | tok/s | baseline 이상 | docs/research/2026-11-speed/MASTER.md:276 | 불명 |
| 기준값이다. 두 값의 비가 | 8.5 | x | 미상 | docs/research/2026-11-speed/MASTER.md:279 | 불명 |
| 미상 | 4552 | ms | 미상 | docs/research/2026-11-speed/MASTER.md:283 | 불명 |
| 붙은 스키마는 fill 1회가 | 4.17 | ms | E149 | docs/research/2026-11-speed/MASTER.md:290 | 인용 |
| 스키마는 fill 1회가 ms | 0.014 | ms | E149 | docs/research/2026-11-speed/MASTER.md:290 | 인용 |
| 1회가 ms ms 로 | 300 | 배 | E149 | docs/research/2026-11-speed/MASTER.md:290 | 인용 |
| 예상 소요** | 30 | 분 | 스키마 수정 5분 + 30회 × 2 측정 25분 | docs/research/2026-11-speed/MASTER.md:301 | 실측 |
| 소요**: 30분 (스키마 수정 | 5 | 분 | 스키마 수정 5분 + 30회 × 2 측정 25분 | docs/research/2026-11-speed/MASTER.md:301 | 실측 |
| 수정 5분 30회 측정 | 25 | 분 | 스키마 수정 5분 + 30회 × 2 측정 25분 | docs/research/2026-11-speed/MASTER.md:301 | 실측 |
| 미상 | 0.014 | ms | −99.7% | docs/research/2026-11-speed/MASTER.md:313 | 불명 |
| ms 급**(− | 99.7 | % | −99.7% | docs/research/2026-11-speed/MASTER.md:313 | 불명 |
| `itl_ms_p95` | 50 | ms | 미상 | docs/research/2026-11-speed/MASTER.md:315 | 불명 |
| `itl_ms_p95` ms** 유지 | 50 | ms | 미상 | docs/research/2026-11-speed/MASTER.md:315 | 불명 |
| 에서 xgrammar fill 이 | 55 | ms | U9 | docs/research/2026-11-speed/MASTER.md:320 | 계산 |
| 실험 유휴 워밍업 | 45 | s | S1 | docs/research/2026-11-speed/MASTER.md:325 | 불명 |
| 호스트를 직접 적는다 약 | 1 | 분 | E036 E005 | docs/research/2026-11-speed/MASTER.md:327 | 인용 |
| 후 첫 요청이 약 | 21 | 초 | E036 E005 | docs/research/2026-11-speed/MASTER.md:327 | 인용 |
| 첫 요청이 약 21초 | 35 | 초 | E036 E005 | docs/research/2026-11-speed/MASTER.md:327 | 인용 |
| 5~35초 유휴 후 요청은 | 0.3 | 초 | E036 E005 | docs/research/2026-11-speed/MASTER.md:327 | 인용 |
| 후 요청은 0.1~0.3초. 즉 | 21.3 | 초 | E036 E005 | docs/research/2026-11-speed/MASTER.md:327 | 인용 |
| 미상 | 45 | s | 유휴 복귀 방지 | docs/research/2026-11-speed/MASTER.md:332 | 불명 |
| 예상 소요** | 1 | 시간 | 워밍업 45 s 주기 관찰 + 비교 측정 | docs/research/2026-11-speed/MASTER.md:339 | 실측 |
| 예상 소요**: 1시간 (워밍업 | 45 | s | 워밍업 45 s 주기 관찰 + 비교 측정 | docs/research/2026-11-speed/MASTER.md:339 | 실측 |
| 미상 | 21300 | ms | 콜드 21,259→126 ms, E036 | docs/research/2026-11-speed/MASTER.md:352 | 인용 |
| ms**, 워밍업 후 | 126 | ms | 콜드 21,259→126 ms, E036 | docs/research/2026-11-speed/MASTER.md:352 | 인용 |
| 워밍업 후 ms 급**(콜드 | 126 | ms | 콜드 21,259→126 ms, E036 | docs/research/2026-11-speed/MASTER.md:352 | 인용 |
| 워밍업 중에도 | 20000 | ms | 콜드 21,259→126 ms, E036 | docs/research/2026-11-speed/MASTER.md:352 | 인용 |
| `failed=0`, `tok_per_s_total` | 59.2 | tok/s | 미상 | docs/research/2026-11-speed/MASTER.md:353 | 불명 |
| 워밍업 중에도 TTFT 가 | 20 | 초 | 청크 | docs/research/2026-11-speed/MASTER.md:357 | 불명 |
| 미상 | 45 | s | 미상 | docs/research/2026-11-speed/MASTER.md:358 | 실측 |
| 동시성을 줄이는 대신 ITL | 38 | % | 16.7→10.4 ms | docs/research/2026-11-speed/MASTER.md:365 | 인용 |
| 동시성을 줄이는 대신 ITL | 10.4 | ms | 16.7→10.4 ms | docs/research/2026-11-speed/MASTER.md:365 | 인용 |
| 예상 소요** | 30 | 분 | 기동 10분 + 4동시·5동시 측정 20분 | docs/research/2026-11-speed/MASTER.md:381 | 실측 |
| 예상 소요**: 30분 (기동 | 10 | 분 | 기동 10분 + 4동시·5동시 측정 20분 | docs/research/2026-11-speed/MASTER.md:381 | 실측 |
| (기동 10분 4동시·5동시 측정 | 20 | 분 | 기동 10분 + 4동시·5동시 측정 20분 | docs/research/2026-11-speed/MASTER.md:381 | 실측 |
| 미상 | 10.4 | ms | −38%, 16.7→10.4 ms | docs/research/2026-11-speed/MASTER.md:394 | 불명 |
| ms 급**(− | 38 | % | −38%, 16.7→10.4 ms | docs/research/2026-11-speed/MASTER.md:394 | 불명 |
| ms 급**(−38% | 10.4 | ms | −38%, 16.7→10.4 ms | docs/research/2026-11-speed/MASTER.md:394 | 불명 |
| 에 배치 캡처가 보임(0→ | 100 | % | 0→100% | docs/research/2026-11-speed/MASTER.md:395 | 불명 |
| `failed=0`, `itl_ms_p95` | 50 | ms | 미상 | docs/research/2026-11-speed/MASTER.md:396 | 불명 |
| 배치 5를 캡처하는 쪽( | 2 | 시간 | 2시간, 미확인 | docs/research/2026-11-speed/MASTER.md:401 | 불명 |
| 동시성 | 20 | % | 미상 | docs/research/2026-11-speed/MASTER.md:402 | 불명 |
| swap 을 쓰지 않는다. | 4 | GiB | 청크 8192 | docs/research/2026-11-speed/MASTER.md:408 | 인용 |
| 로 올리면 KV 가 | 9.3 | GiB | 청크 8192 | docs/research/2026-11-speed/MASTER.md:408 | 인용 |
| 올리면 KV 가 GiB( | 5.6 | % | 청크 8192 | docs/research/2026-11-speed/MASTER.md:408 | 인용 |
| 예상 소요** | 10 | 분 | 기동 5분 + 측정 5분 | docs/research/2026-11-speed/MASTER.md:424 | 실측 |
| 예상 소요**: 10분 (기동 | 5 | 분 | 기동 5분 + 측정 5분 | docs/research/2026-11-speed/MASTER.md:424 | 실측 |
| 10분 (기동 5분 측정 | 5 | 분 | 기동 5분 + 측정 5분 | docs/research/2026-11-speed/MASTER.md:424 | 실측 |
| KV cache size` 가 | 9.3 | GiB | +5.6% | docs/research/2026-11-speed/MASTER.md:437 | 실측 |
| size` 가 GiB 급**( | 5.6 | % | +5.6% | docs/research/2026-11-speed/MASTER.md:437 | 실측 |
| `phase2_check.py` P10 `memory.used` | 16000 | MiB | 미상 | docs/research/2026-11-speed/MASTER.md:438 | 불명 |
| `phase2_check.py` P10 `memory.used` MiB** | 16000 | 초 | 미상 | docs/research/2026-11-speed/MASTER.md:438 | 불명 |
| `failed=0`, `tok_per_s_total` | 59.2 | tok/s | 미상 | docs/research/2026-11-speed/MASTER.md:439 | 불명 |
| 릴리스 노트가 직접 적는다. | 15 | % | 과 0.10.2 | docs/research/2026-11-speed/MASTER.md:455 | 인용 |
| 동시 합산이 단일의 | 0.987 | 배 | 0.63% | docs/research/2026-11-speed/MASTER.md:456 | 인용 |
| 0.987배다. 배칭 상한이 이미 | 1 | x | 0.63% | docs/research/2026-11-speed/MASTER.md:456 | 인용 |
| 이미 1.0x이고, KV 여유는 | 1040 | 토큰 | 0.63% | docs/research/2026-11-speed/MASTER.md:456 | 인용 |
| 1.0x이고, KV 여유는 토큰( | 0.63 | % | 0.63% | docs/research/2026-11-speed/MASTER.md:456 | 인용 |
| KV 여유는 토큰(0.63%)·VRAM 여유 | 61 | MiB | 0.63% | docs/research/2026-11-speed/MASTER.md:456 | 인용 |
| FP8/INT8 모델 양자화(W8A8)** | 17.5 | GiB | W8A8 | docs/research/2026-11-speed/MASTER.md:457 | 인용 |
| GiB | 14.4 | GiB | W8A8 | docs/research/2026-11-speed/MASTER.md:457 | 인용 |
| JSON 마스크 fill | 55 | ms | 3.3배 | docs/research/2026-11-speed/MASTER.md:460 | 인용 |
| 한 번씩 곱해져 토큰당 | 55 | ms | 3.3배 | docs/research/2026-11-speed/MASTER.md:460 | 인용 |
| 번씩 곱해져 토큰당 ms( | 3.3 | 배 | 3.3배 | docs/research/2026-11-speed/MASTER.md:460 | 인용 |
| fill 비용이 | 300 | 배 | 4.17→0.014 ms | docs/research/2026-11-speed/MASTER.md:461 | 인용 |
| fill 비용이 300배(4.17→ | 0.014 | ms | 4.17→0.014 ms | docs/research/2026-11-speed/MASTER.md:461 | 인용 |
| `--max-num-partial-prefills` | 1 | 초 | 5.98→4.07 | docs/research/2026-11-speed/MASTER.md:462 | 인용 |
| V1→V0 폴백으로 req/s | 47 | % | 5.98→4.07 | docs/research/2026-11-speed/MASTER.md:462 | 인용 |
| 플랫폼 기인 TTFT 상한이 | 0.4 | 초 | 0.1~1.9% | docs/research/2026-11-speed/MASTER.md:464 | 인용 |
| 기인 TTFT 상한이 0.02~0.4초(0.1 | 1.9 | % | 0.1~1.9% | docs/research/2026-11-speed/MASTER.md:464 | 인용 |
| 기인 TTFT 상한이 0.02~0.4초(0.1~1.9%)다. | 21.3 | 초 | 0.1~1.9% | docs/research/2026-11-speed/MASTER.md:464 | 인용 |
| 어떤 후보도 24k TTFT | 2 | 초 | TTFT ≤ 10,650 ms | docs/research/2026-11-speed/MASTER.md:465 | 인용 |
| 입증하지 못했다. V3 관문(TTFT | 10650 | ms | TTFT ≤ 10,650 ms | docs/research/2026-11-speed/MASTER.md:465 | 인용 |
| 지연 변화 없음"을 명시( | 1 | x | 1.00x | docs/research/2026-11-speed/MASTER.md:466 | 인용 |
| 모델 확대·컨텍스트 확대** | 5.03 | x | 미상 | docs/research/2026-11-speed/MASTER.md:467 | 인용 |
| 맞춰져 있고 VRAM 여유가 | 61 | MiB | 미상 | docs/research/2026-11-speed/MASTER.md:467 | 인용 |
| TTFT | 21300 | ms | H01·H03 | docs/research/2026-11-speed/MASTER.md:479 | 불명 |
| WSL2 decode | 12 | % | 실측은 v0.30.0 | docs/research/2026-11-speed/MASTER.md:483 | 실측 |
| 판정의 핵심. 상한 산술( | 0.63 | % | 0.63% | docs/research/2026-11-speed/MASTER.md:485 | 불명 |
| xgrammar `maxLength` | 55 | ms | 미상 | docs/research/2026-11-speed/MASTER.md:487 | 실측 |
| EAGLE-3 | 4.4 | x | 미상 | docs/research/2026-11-speed/MASTER.md:489 | 불명 |
| `--speculative-config '{"method":"eagle3",...}'` 로 | 30 | 분 | 미상 | docs/research/2026-11-speed/MASTER.md:489 | 불명 |
| `-c -np 는 | 15.5 | tok/s | 미상 | docs/research/2026-11-speed/MASTER.md:490 | 실측 |
| 합격 기준: 5동시 합산 | 88.8 | tok/s | 미상 | docs/research/2026-11-speed/MASTER.md:490 | 실측 |
| 5동시 합산 tok/s, VRAM | 15800 | MiB | 미상 | docs/research/2026-11-speed/MASTER.md:490 | 실측 |
| 내 불일치 2건**(24k TTFT | 21.5 | s | 27,301 ms, 61 MiB | docs/research/2026-11-speed/MASTER.md:493 | 실측 |
| 2건**(24k TTFT s vs | 27301 | ms | 27,301 ms, 61 MiB | docs/research/2026-11-speed/MASTER.md:493 | 실측 |
| ms VRAM 여유 vs | 61 | MiB | 27,301 ms, 61 MiB | docs/research/2026-11-speed/MASTER.md:493 | 실측 |
| 로그 재확인. 현재는 보수값( | 27301 | ms | 27,301 ms, 61 MiB | docs/research/2026-11-speed/MASTER.md:493 | 실측 |
| 재확인. 현재는 보수값(27,301 ms | 61 | MiB | 27,301 ms, 61 MiB | docs/research/2026-11-speed/MASTER.md:493 | 실측 |
| APC | 97 | % | 30회·+500 tok 은 가정 | docs/research/2026-11-speed/MASTER.md:494 | 계산 |

### docs/research/2026-11-speed/README.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| 미상 | 16 | GB | 미상 | docs/research/2026-11-speed/README.md:5 | 불명 |
| TTFT | 21.3 | 초 | 미상 | docs/research/2026-11-speed/README.md:14 | 불명 |
| 실행 플랫폼(WDDM·WSL2·네이티브 리눅스)이 TTFT | 21.3 | 초 | WDDM·WSL2·네이티브 리눅스 | docs/research/2026-11-speed/README.md:20 | 불명 |
| 건 | 61.3 | % | 61.3% | docs/research/2026-11-speed/README.md:34 | 불명 |
| `EVIDENCE.md` 말미 이후: 130건 | 61.3 | % | 61.3% | docs/research/2026-11-speed/README.md:34 | 불명 |
| 미상 | 21300 | ms | 미상 | docs/research/2026-11-speed/README.md:46 | 불명 |
| 약 | 60 | tok/s | 미상 | docs/research/2026-11-speed/README.md:47 | 불명 |
| 미상 | 59.2 | tok/s | 미상 | docs/research/2026-11-speed/README.md:48 | 불명 |
| 미상 | 34.9 | tok/s | 미상 | docs/research/2026-11-speed/README.md:49 | 불명 |
| 은 WSL2 세금을 디코드 | 26 | % | MASTER 실험 15의 "1번 결과가 플랫폼 원인일 때만" 조건 | docs/research/2026-11-speed/README.md:64 | 불명 |

### docs/research/2026-11-speed/REPORT.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| 첫째, 첫 토큰까지 | 21.3 | 초 | 1.5시간 | docs/research/2026-11-speed/REPORT.md:18 | 실측 |
| 토큰까지 21.3초가 걸린다.** 프롬프트가 | 512 | 토큰 | 1.5시간 | docs/research/2026-11-speed/REPORT.md:18 | 실측 |
| 21.3초가 걸린다.** 프롬프트가 512토큰이든 | 24000 | 토큰 | 1.5시간 | docs/research/2026-11-speed/REPORT.md:18 | 실측 |
| 않았다. 확인 실험 1개( | 1.5 | 시간 | 1.5시간 | docs/research/2026-11-speed/REPORT.md:18 | 실측 |
| 이미 한계다.** 단일 스트림이 | 60 | tok/s | 미상 | docs/research/2026-11-speed/REPORT.md:20 | 불명 |
| 5개를 동시에 돌려도 합산이 | 59.2 | tok/s | 미상 | docs/research/2026-11-speed/REPORT.md:20 | 불명 |
| 돌려도 합산이 tok/s다. 동시성을 | 5 | 배 | 미상 | docs/research/2026-11-speed/REPORT.md:20 | 불명 |
| 모든 후보의 이론 상한이 | 1 | 배 | 미상 | docs/research/2026-11-speed/REPORT.md:20 | 불명 |
| 출력 백엔드를 xgrammar로 고정( | 8.5 | 배 | 83% 단축 | docs/research/2026-11-speed/REPORT.md:22 | 불명 |
| JSON 스키마에서 `maxLength` 제거( | 300 | 배 | 83% 단축 | docs/research/2026-11-speed/REPORT.md:22 | 불명 |
| `maxLength` 제거(300배), 유휴 워밍업( | 83 | % | 83% 단축 | docs/research/2026-11-speed/REPORT.md:22 | 불명 |
| RTX Ti | 16 | GB | 16,311 MiB | docs/research/2026-11-speed/REPORT.md:32 | 불명 |
| RTX Ti 16GB | 16311 | MiB | 16,311 MiB | docs/research/2026-11-speed/REPORT.md:32 | 불명 |
| 컨텍스트 | 32768 | 토큰 | 미상 | docs/research/2026-11-speed/REPORT.md:35 | 불명 |
| `GPU_MEM_UTIL=0.90` | 14.4 | GiB | 미상 | docs/research/2026-11-speed/REPORT.md:41 | 불명 |
| 미상 | 21300 | ms | TTFT | docs/research/2026-11-speed/REPORT.md:49 | 불명 |
| 약 | 60 | tok/s | 미상 | docs/research/2026-11-speed/REPORT.md:50 | 불명 |
| 미상 | 59.2 | tok/s | 미상 | docs/research/2026-11-speed/REPORT.md:51 | 불명 |
| 미상 | 34.9 | tok/s | 미상 | docs/research/2026-11-speed/REPORT.md:52 | 불명 |
| 동시 단일 | 1.3 | % | −1.3% | docs/research/2026-11-speed/REPORT.md:58 | 불명 |
| 증설 계열의 이론 상한은 | 1 | 배 | −1.3% | docs/research/2026-11-speed/REPORT.md:58 | 불명 |
| 엔진 로그의 prompt throughput | 186.5 | tok/s | 미상 | docs/research/2026-11-speed/REPORT.md:59 | 실측 |
| prompt throughput tok/s를 적용하면 | 512 | 토큰 | 미상 | docs/research/2026-11-speed/REPORT.md:59 | 실측 |
| throughput tok/s를 적용하면 512토큰은 | 2.7 | 초 | 미상 | docs/research/2026-11-speed/REPORT.md:59 | 실측 |
| 적용하면 512토큰은 2.7초, 24k는 | 129 | 초 | 미상 | docs/research/2026-11-speed/REPORT.md:59 | 실측 |
| 한다. 실제는 둘 다 | 21.3 | 초 | 미상 | docs/research/2026-11-speed/REPORT.md:59 | 실측 |
| 동시성 1과 8에서 TTFT가 | 22.3 | 초 | 미상 | docs/research/2026-11-speed/REPORT.md:60 | 불명 |
| 유효 prefill | 21.3 | 초 | 스트림당 | docs/research/2026-11-speed/REPORT.md:61 | 불명 |
| 유효 prefill 21.3초 | 1127 | tok/s | 스트림당 | docs/research/2026-11-speed/REPORT.md:61 | 불명 |
| prefill 21.3초 tok/s(스트림당).** TTFT | 2 | 초 | 스트림당 | docs/research/2026-11-speed/REPORT.md:61 | 불명 |
| tok/s(스트림당).** TTFT 2초를 원하면 | 12000 | tok/s | 스트림당 | docs/research/2026-11-speed/REPORT.md:61 | 불명 |
| 원하면 tok/s가 필요하다. 현재의 | 10.6 | 배 | 스트림당 | docs/research/2026-11-speed/REPORT.md:61 | 불명 |
| 현재의 10.6배이며, 이 값을 | 16 | GB | 스트림당 | docs/research/2026-11-speed/REPORT.md:61 | 불명 |
| KV 캐시 | 164880 | 토큰 | 0.63% | docs/research/2026-11-speed/REPORT.md:62 | 불명 |
| KV 캐시 토큰( | 8.81 | GiB | 0.63% | docs/research/2026-11-speed/REPORT.md:62 | 불명 |
| 토큰(8.81 GiB).** 163,840이므로 여유가 | 1040 | 토큰 | 0.63% | docs/research/2026-11-speed/REPORT.md:62 | 불명 |
| GiB).** 163,840이므로 여유가 토큰( | 0.63 | % | 0.63% | docs/research/2026-11-speed/REPORT.md:62 | 불명 |
| 예산 | 16 | GiB | 미상 | docs/research/2026-11-speed/REPORT.md:63 | 실측 |
| 예산 GiB | 14.4 | GiB | 미상 | docs/research/2026-11-speed/REPORT.md:63 | 실측 |
| GiB GiB.** AWQ 가중치 | 5.2 | GiB | 미상 | docs/research/2026-11-speed/REPORT.md:63 | 실측 |
| AWQ 가중치 GiB KV | 8.81 | GiB | 미상 | docs/research/2026-11-speed/REPORT.md:63 | 실측 |
| 가중치 GiB KV GiB | 14.01 | GiB | 미상 | docs/research/2026-11-speed/REPORT.md:63 | 실측 |
| GiB GiB. 실측 VRAM은 | 16000 | MiB | 미상 | docs/research/2026-11-speed/REPORT.md:63 | 실측 |
| 실측 VRAM은 MiB로 **여유 | 61 | MiB | 미상 | docs/research/2026-11-speed/REPORT.md:63 | 실측 |
| TTFT | 21.3 | 초 | 미상 | docs/research/2026-11-speed/REPORT.md:74 | 불명 |
| 이후 자료 | 60 | % | 미상 | docs/research/2026-11-speed/REPORT.md:112 | 불명 |
| 인용문 원문 대조, 일치율 | 93 | % | 미상 | docs/research/2026-11-speed/REPORT.md:115 | 인용 |
| 측정 재현 문서 예상값과 | 20 | % | 미상 | docs/research/2026-11-speed/REPORT.md:125 | 실측 |
| 기대효과 칸: `속도 | 1 | x | 0% | docs/research/2026-11-speed/REPORT.md:140 | 불명 |
| 기대효과 칸: `속도 1.00x( | 0 | % | 0% | docs/research/2026-11-speed/REPORT.md:140 | 불명 |
| `출력이 길어지면 후단 지연 | 30 | % | 200→300 tok | docs/research/2026-11-speed/REPORT.md:141 | 불명 |
| 위험이고 "속도 이득이 왜 | 0 | % | 200→300 tok | docs/research/2026-11-speed/REPORT.md:141 | 불명 |
| TTFT | 21.3 | 초 | 미상 | docs/research/2026-11-speed/REPORT.md:150 | 불명 |
| 차 자료가 허용하는 상한이 | 0.4 | 초 | WDDM·WSL2·클럭 | docs/research/2026-11-speed/REPORT.md:155 | 불명 |
| 허용하는 상한이 **0.02~0.4초 전체의 | 1.9 | % | WDDM·WSL2·클럭 | docs/research/2026-11-speed/REPORT.md:155 | 불명 |
| prefill 처리량 부족 | 12000 | tok/s | 미상 | docs/research/2026-11-speed/REPORT.md:156 | 불명 |
| 아니다.** 리눅스 네이티브로 바꿔도 | 21.3 | 초 | 미상 | docs/research/2026-11-speed/REPORT.md:158 | 불명 |
| 네이티브로 바꿔도 21.3초 중 | 0.4 | 초 | 미상 | docs/research/2026-11-speed/REPORT.md:158 | 불명 |
| 단일 | 60 | tok/s | speculative decoding | docs/research/2026-11-speed/REPORT.md:172 | 계산 |
| 단일 tok/s, 5동시 합산 | 59.2 | tok/s | speculative decoding | docs/research/2026-11-speed/REPORT.md:172 | 계산 |
| 이미 자동 선택되어 있다(최대 | 2.8 | 배 | 최대 2.8배 이득이 이미 반영된 상태 | docs/research/2026-11-speed/REPORT.md:180 | 불명 |
| TTFT 기여 | 2 | % | 미상 | docs/research/2026-11-speed/REPORT.md:197 | 불명 |
| TTFT | 1000 | ms | 엔진 안 | docs/research/2026-11-speed/REPORT.md:204 | 실측 |
| TTFT ≤1,000ms(엔진 밖) 또는 | 20000 | ms | 엔진 안 | docs/research/2026-11-speed/REPORT.md:204 | 실측 |
| 또는 ≥20,000ms(엔진 안) 판정 | 1 | 시간 | 엔진 안 | docs/research/2026-11-speed/REPORT.md:204 | 실측 |
| 300→약 | 300 | ms | 미상 | docs/research/2026-11-speed/REPORT.md:205 | 실측 |
| 300→약 300ms 또는 유지 | 30 | 분 | 미상 | docs/research/2026-11-speed/REPORT.md:205 | 실측 |
| TTFT | 4552 | ms | 8.5배 | docs/research/2026-11-speed/REPORT.md:211 | 불명 |
| TTFT 38,533→4,552ms | 8.5 | 배 | 8.5배 | docs/research/2026-11-speed/REPORT.md:211 | 불명 |
| TTFT 38,533→4,552ms (8.5배), req/s | 30 | 분 | 8.5배 | docs/research/2026-11-speed/REPORT.md:211 | 불명 |
| fill | 0.014 | ms | −99.7% | docs/research/2026-11-speed/REPORT.md:212 | 불명 |
| fill 4.17→0.014ms | 99.7 | % | −99.7% | docs/research/2026-11-speed/REPORT.md:212 | 불명 |
| fill 4.17→0.014ms | 30 | 분 | −99.7% | docs/research/2026-11-speed/REPORT.md:212 | 불명 |
| APC | 45 | 초 | −83% | docs/research/2026-11-speed/REPORT.md:213 | 불명 |
| 전체 | 5.1 | 초 | −83% | docs/research/2026-11-speed/REPORT.md:213 | 불명 |
| 전체 29.5→5.1초 | 83 | % | −83% | docs/research/2026-11-speed/REPORT.md:213 | 불명 |
| 전체 29.5→5.1초 콜드 | 126 | ms | −83% | docs/research/2026-11-speed/REPORT.md:213 | 불명 |
| 전체 29.5→5.1초 콜드 21,259→126ms | 1 | 시간 | −83% | docs/research/2026-11-speed/REPORT.md:213 | 불명 |
| 후단 | 2333 | ms | −30% | docs/research/2026-11-speed/REPORT.md:214 | 불명 |
| 후단 3,333→2,333ms | 30 | % | −30% | docs/research/2026-11-speed/REPORT.md:214 | 불명 |
| 금지** 토큰당 | 55 | ms | 3.3배 악화 | docs/research/2026-11-speed/REPORT.md:215 | 불명 |
| 금지** 토큰당 16.7→55ms | 3.3 | 배 | 3.3배 악화 | docs/research/2026-11-speed/REPORT.md:215 | 불명 |
| req/s | 47 | % | 4.07→5.98 | docs/research/2026-11-speed/REPORT.md:223 | 불명 |
| req/s 5동시 | 88.2 | tok/s | 4.07→5.98 | docs/research/2026-11-speed/REPORT.md:223 | 불명 |
| req/s 5동시 tok/s | 30 | 분 | 4.07→5.98 | docs/research/2026-11-speed/REPORT.md:223 | 불명 |
| 시작시간 | 15.3 | % | 4.07→5.98 | docs/research/2026-11-speed/REPORT.md:223 | 불명 |
| `FULL_AND_PIECEWISE` 복원 | 47 | % | 미상 | docs/research/2026-11-speed/REPORT.md:224 | 불명 |
| 미상 | 88.2 | tok/s | 미상 | docs/research/2026-11-speed/REPORT.md:224 | 불명 |
| tok/s | 30 | 분 | 미상 | docs/research/2026-11-speed/REPORT.md:224 | 불명 |
| `-O.cudagraph_mode=FULL` | 43 | % | 미상 | docs/research/2026-11-speed/REPORT.md:225 | 불명 |
| 미상 | 84.7 | tok/s | 미상 | docs/research/2026-11-speed/REPORT.md:225 | 불명 |
| tok/s | 30 | 분 | 미상 | docs/research/2026-11-speed/REPORT.md:225 | 불명 |
| ITL | 10.4 | ms | −38% | docs/research/2026-11-speed/REPORT.md:226 | 불명 |
| ITL 16.7→10.4ms | 38 | % | −38% | docs/research/2026-11-speed/REPORT.md:226 | 불명 |
| ITL 16.7→10.4ms | 30 | 분 | −38% | docs/research/2026-11-speed/REPORT.md:226 | 불명 |
| 동시성 | 20 | % | −38% | docs/research/2026-11-speed/REPORT.md:226 | 불명 |
| 배치 적용률 | 100 | % | 1,2,4,5,8 | docs/research/2026-11-speed/REPORT.md:227 | 불명 |
| 배치 적용률 | 2 | 시간 | 1,2,4,5,8 | docs/research/2026-11-speed/REPORT.md:227 | 불명 |
| TTFT | 10650 | ms | −50% | docs/research/2026-11-speed/REPORT.md:233 | 불명 |
| TTFT 21,300→10,650ms | 50 | % | −50% | docs/research/2026-11-speed/REPORT.md:233 | 불명 |
| TTFT 21,300→10,650ms | 20 | 분 | −50% | docs/research/2026-11-speed/REPORT.md:233 | 불명 |
| TTFT | 5325 | ms | −75% | docs/research/2026-11-speed/REPORT.md:234 | 불명 |
| TTFT →5,325ms | 75 | % | −75% | docs/research/2026-11-speed/REPORT.md:234 | 불명 |
| TTFT →5,325ms | 30 | 분 | −75% | docs/research/2026-11-speed/REPORT.md:234 | 불명 |
| VRAM 여유 | 61 | MiB | −75% | docs/research/2026-11-speed/REPORT.md:234 | 불명 |
| KV | 9.3 | GiB | +5.6% | docs/research/2026-11-speed/REPORT.md:235 | 불명 |
| KV GiB | 5.6 | % | +5.6% | docs/research/2026-11-speed/REPORT.md:235 | 불명 |
| KV GiB | 10 | 분 | +5.6% | docs/research/2026-11-speed/REPORT.md:235 | 불명 |
| 호스트 | 4 | GiB | 미상 | docs/research/2026-11-speed/REPORT.md:236 | 불명 |
| 호스트 GiB 회수, tok/s | 0 | % | 미상 | docs/research/2026-11-speed/REPORT.md:236 | 불명 |
| 호스트 GiB 회수, tok/s | 10 | 분 | 미상 | docs/research/2026-11-speed/REPORT.md:236 | 불명 |
| 배치 그래프 적용 | 2 | 시간 | 미상 | docs/research/2026-11-speed/REPORT.md:237 | 불명 |
| 캐시 여유 | 165920 | 토큰 | ×160 | docs/research/2026-11-speed/REPORT.md:243 | 불명 |
| 캐시 여유 토큰 | 1 | 시간 | ×160 | docs/research/2026-11-speed/REPORT.md:243 | 불명 |
| KV 수용 (슬롯 | 10 | 분 | 슬롯 5→10 | docs/research/2026-11-speed/REPORT.md:244 | 불명 |
| 블록 수 | 50 | % | 미상 | docs/research/2026-11-speed/REPORT.md:245 | 불명 |
| 블록 수 | 2 | 시간 | 미상 | docs/research/2026-11-speed/REPORT.md:245 | 불명 |
| TTFT | 91 | ms | −97% | docs/research/2026-11-speed/REPORT.md:246 | 불명 |
| TTFT 3,048→91ms | 97 | % | −97% | docs/research/2026-11-speed/REPORT.md:246 | 불명 |
| TTFT 3,048→91ms S2는 | 0 | % | −97% | docs/research/2026-11-speed/REPORT.md:246 | 불명 |
| TTFT 3,048→91ms S2는 | 0 | 분 | −97% | docs/research/2026-11-speed/REPORT.md:246 | 불명 |
| TTFT | 12529 | ms | −41% | docs/research/2026-11-speed/REPORT.md:247 | 실측 |
| TTFT 21,300→12,529ms | 41 | % | −41% | docs/research/2026-11-speed/REPORT.md:247 | 실측 |
| 여유 S2에서도 APC 성립 | 2 | 시간 | 미상 | docs/research/2026-11-speed/REPORT.md:253 | 불명 |
| k당 | 2.9 | ms | +0.03% | docs/research/2026-11-speed/REPORT.md:254 | 불명 |
| k당 +2.9ms | 0.03 | % | +0.03% | docs/research/2026-11-speed/REPORT.md:254 | 불명 |
| k당 +2.9ms | 0 | 분 | +0.03% | docs/research/2026-11-speed/REPORT.md:254 | 불명 |
| TTFT | 100 | % | 역방향 | docs/research/2026-11-speed/REPORT.md:255 | 불명 |
| TTFT (역방향) | 10 | 분 | 역방향 | docs/research/2026-11-speed/REPORT.md:255 | 불명 |
| TTFT 악화 방치 | 0 | 분 | 현행 | docs/research/2026-11-speed/REPORT.md:256 | 불명 |
| 미상 | 15 | % | 미상 | docs/research/2026-11-speed/REPORT.md:257 | 불명 |
| `--max-num-partial-prefills` | 1 | 초 | 미상 | docs/research/2026-11-speed/REPORT.md:263 | 불명 |
| 금지** req/s | 47 | % | 미상 | docs/research/2026-11-speed/REPORT.md:263 | 불명 |
| tok/s | 4.9 | % | 미상 | docs/research/2026-11-speed/REPORT.md:264 | 실측 |
| tok/s TPOT | 3 | % | 미상 | docs/research/2026-11-speed/REPORT.md:264 | 실측 |
| tok/s TPOT | 2 | 시간 | 미상 | docs/research/2026-11-speed/REPORT.md:264 | 실측 |
| CPU 런치 | 28 | ms | −50% | docs/research/2026-11-speed/REPORT.md:265 | 불명 |
| CPU 런치 56→28ms | 50 | % | −50% | docs/research/2026-11-speed/REPORT.md:265 | 불명 |
| CPU 런치 56→28ms | 2 | 시간 | −50% | docs/research/2026-11-speed/REPORT.md:265 | 불명 |
| 최초 컴파일 | 48 | 초 | −50% | docs/research/2026-11-speed/REPORT.md:265 | 불명 |
| ITL | 69 | % | 미상 | docs/research/2026-11-speed/REPORT.md:266 | 불명 |
| ITL | 3 | 시간 | 미상 | docs/research/2026-11-speed/REPORT.md:266 | 불명 |
| 이득 | 0 | % | 미상 | docs/research/2026-11-speed/REPORT.md:267 | 인용 |
| 이득 재현성 확보 | 10 | 분 | 미상 | docs/research/2026-11-speed/REPORT.md:267 | 인용 |
| n-gram prompt lookup | 2.4 | 배 | 60→144 tok/s | docs/research/2026-11-speed/REPORT.md:273 | 불명 |
| 배 | 144 | tok/s | 60→144 tok/s | docs/research/2026-11-speed/REPORT.md:273 | 불명 |
| 배 tok/s), 추가 모델 | 1 | 시간 | 60→144 tok/s | docs/research/2026-11-speed/REPORT.md:273 | 불명 |
| TTFT | 50 | % | −10,650ms, X2 하한 | docs/research/2026-11-speed/REPORT.md:274 | 실측 |
| TTFT | 10650 | ms | −10,650ms, X2 하한 | docs/research/2026-11-speed/REPORT.md:274 | 실측 |
| TTFT (−10,650ms, X2 하한) | 1 | 시간 | −10,650ms, X2 하한 | docs/research/2026-11-speed/REPORT.md:274 | 실측 |
| 미상 | 4.4 | 배 | 미상 | docs/research/2026-11-speed/REPORT.md:275 | 실측 |
| ~4.4배, 실측 산출 | 2.16 | 배 | 미상 | docs/research/2026-11-speed/REPORT.md:275 | 실측 |
| ~4.4배, 실측 산출 2.16배 | 129.6 | tok/s | 미상 | docs/research/2026-11-speed/REPORT.md:275 | 실측 |
| 로드 | 30 | 분 | 미상 | docs/research/2026-11-speed/REPORT.md:275 | 실측 |
| 미상 | 4.26 | 배 | 미상 | docs/research/2026-11-speed/REPORT.md:276 | 인용 |
| ~4.26배 | 255.6 | tok/s | 미상 | docs/research/2026-11-speed/REPORT.md:276 | 인용 |
| 미상 | 2.83 | 배 | 미상 | docs/research/2026-11-speed/REPORT.md:277 | 불명 |
| ~2.83배, 코딩 | 3.29 | 배 | 미상 | docs/research/2026-11-speed/REPORT.md:277 | 불명 |
| ~2.83배, 코딩 3.29배 | 197.4 | tok/s | 미상 | docs/research/2026-11-speed/REPORT.md:277 | 불명 |
| 배치 64에서 | 1.38 | 배 | 미상 | docs/research/2026-11-speed/REPORT.md:278 | 실측 |
| VRAM | 3.81 | GB | −31% | docs/research/2026-11-speed/REPORT.md:284 | 불명 |
| VRAM 5.5→3.81GB | 31 | % | −31% | docs/research/2026-11-speed/REPORT.md:284 | 불명 |
| AWQ 유지 (현행) | 0 | % | 현행 | docs/research/2026-11-speed/REPORT.md:285 | 불명 |
| 유일하게 5×32k 성립 | 0 | 분 | 현행 | docs/research/2026-11-speed/REPORT.md:285 | 불명 |
| 여유 | 0.1 | GB | 현행 | docs/research/2026-11-speed/REPORT.md:285 | 불명 |
| GPTQ Int4 | 0 | % | AWQ 동급 | docs/research/2026-11-speed/REPORT.md:286 | 불명 |
| (AWQ 동급) | 1 | 시간 | AWQ 동급 | docs/research/2026-11-speed/REPORT.md:286 | 불명 |
| 지연 | 19.6 | % | 1.24배 | docs/research/2026-11-speed/REPORT.md:287 | 불명 |
| 지연 | 1.24 | 배 | 1.24배 | docs/research/2026-11-speed/REPORT.md:287 | 불명 |
| 지연 −19.6%(1.24배), ppl | 27.8 | % | 1.24배 | docs/research/2026-11-speed/REPORT.md:287 | 불명 |
| 불가** | 17.5 | GiB | 미상 | docs/research/2026-11-speed/REPORT.md:288 | 불명 |
| 불가** GiB | 14.4 | GiB | 미상 | docs/research/2026-11-speed/REPORT.md:288 | 불명 |
| 불가** 동일 | 17.5 | GiB | 미상 | docs/research/2026-11-speed/REPORT.md:289 | 불명 |
| Qwen2.5-Coder-3B-AWQ | 2.46 | 배 | 60→148 tok/s | docs/research/2026-11-speed/REPORT.md:295 | 실측 |
| 배 | 148 | tok/s | 60→148 tok/s | docs/research/2026-11-speed/REPORT.md:295 | 실측 |
| HE+ | 4.3 | % | 60→148 tok/s | docs/research/2026-11-speed/REPORT.md:295 | 실측 |
| HE+ **LiveCodeBench | 40.7 | % | 60→148 tok/s | docs/research/2026-11-speed/REPORT.md:295 | 실측 |
| DeepSeek-Coder-V2-Lite AWQ | 3.17 | 배 | →190 tok/s | docs/research/2026-11-speed/REPORT.md:296 | 인용 |
| 배 상한 | 190 | tok/s | →190 tok/s | docs/research/2026-11-speed/REPORT.md:296 | 인용 |
| HE+ | 10.1 | % | →190 tok/s | docs/research/2026-11-speed/REPORT.md:296 | 인용 |
| Qwen2.5-Coder-1.5B-AWQ | 4.94 | 배 | →296 tok/s | docs/research/2026-11-speed/REPORT.md:297 | 불명 |
| 배 | 296 | tok/s | →296 tok/s | docs/research/2026-11-speed/REPORT.md:297 | 불명 |
| LCB | 66.5 | % | →296 tok/s | docs/research/2026-11-speed/REPORT.md:297 | 불명 |
| 불가** 4bit | 11.7 | GiB | 미상 | docs/research/2026-11-speed/REPORT.md:298 | 불명 |
| 불가** 4bit GiB로 32k× | 5 | 초 | 미상 | docs/research/2026-11-speed/REPORT.md:298 | 불명 |
| 동시 | 127.8 | tok/s | 2.16배 | docs/research/2026-11-speed/REPORT.md:304 | 실측 |
| 동시 tok/s | 2.16 | 배 | 2.16배 | docs/research/2026-11-speed/REPORT.md:304 | 실측 |
| 동시 tok/s (2.16배), 단일 | 20 | % | 2.16배 | docs/research/2026-11-speed/REPORT.md:304 | 실측 |
| LMDeploy v0.18.0 | 1.8 | 배 | →106.6 tok/s | docs/research/2026-11-speed/REPORT.md:305 | 불명 |
| 배 | 106.6 | tok/s | →106.6 tok/s | docs/research/2026-11-speed/REPORT.md:305 | 불명 |
| SGLang v0.5.23 | 0 | % | 미상 | docs/research/2026-11-speed/REPORT.md:306 | 불명 |
| TensorRT-LLM v1.3.0 | 0 | % | 미상 | docs/research/2026-11-speed/REPORT.md:307 | 불명 |
| MLC-LLM ExLlamaV2 TGI | 0 | % | 미상 | docs/research/2026-11-speed/REPORT.md:308 | 불명 |
| TTFT | 350 | ms | −0.06~−1.6% | docs/research/2026-11-speed/REPORT.md:314 | 불명 |
| TTFT −13~−350ms | 1.6 | % | −0.06~−1.6% | docs/research/2026-11-speed/REPORT.md:314 | 불명 |
| TTFT −13~−350ms | 30 | 분 | −0.06~−1.6% | docs/research/2026-11-speed/REPORT.md:314 | 불명 |
| 미상 | 7 | % | `-pl 150~160` | docs/research/2026-11-speed/REPORT.md:315 | 불명 |
| 개선 근거 없음 | 30 | 분 | `-pl 150~160` | docs/research/2026-11-speed/REPORT.md:315 | 불명 |
| 디코드 | 26 | % | 미상 | docs/research/2026-11-speed/REPORT.md:316 | 불명 |
| 디코드 TTFT | 1.9 | % | 미상 | docs/research/2026-11-speed/REPORT.md:316 | 불명 |
| 미상 | 1 | 배 | 0% | docs/research/2026-11-speed/REPORT.md:322 | 인용 |
| 배 | 0 | % | 0% | docs/research/2026-11-speed/REPORT.md:322 | 인용 |
| 배 | 31 | 시간 | 0% | docs/research/2026-11-speed/REPORT.md:322 | 인용 |
| 미상 | 0 | % | 1.00배 | docs/research/2026-11-speed/REPORT.md:323 | 불명 |
| 미상 | 1 | 배 | 1.00배 | docs/research/2026-11-speed/REPORT.md:323 | 불명 |
| (1.00배)** | 31 | 시간 | 1.00배 | docs/research/2026-11-speed/REPORT.md:323 | 불명 |
| 피크 | 15.9 | GB | 1.00배 | docs/research/2026-11-speed/REPORT.md:323 | 불명 |
| 미상 | 0 | % | 1.00배 | docs/research/2026-11-speed/REPORT.md:324 | 불명 |
| 미상 | 1 | 배 | 1.00배 | docs/research/2026-11-speed/REPORT.md:324 | 불명 |
| (1.00배)** | 32 | 시간 | 1.00배 | docs/research/2026-11-speed/REPORT.md:324 | 불명 |
| 미상 | 0 | % | 219일 | docs/research/2026-11-speed/REPORT.md:325 | 불명 |
| 미상 | 5245 | 시간 | 219일 | docs/research/2026-11-speed/REPORT.md:325 | 불명 |
| 미상 | 0 | % | 9.8년 | docs/research/2026-11-speed/REPORT.md:326 | 불명 |
| 미상 | 86078 | 시간 | 9.8년 | docs/research/2026-11-speed/REPORT.md:326 | 불명 |
| 모델 상태 | 112 | GB | 9.8년 | docs/research/2026-11-speed/REPORT.md:326 | 불명 |
| 모델 상태 112GB | 16 | GB | 9.8년 | docs/research/2026-11-speed/REPORT.md:326 | 불명 |
| 토큰당 | 55 | ms | 3.3배 악화 | docs/research/2026-11-speed/REPORT.md:350 | 불명 |
| 토큰당 16.7→55ms | 3.3 | 배 | 3.3배 악화 | docs/research/2026-11-speed/REPORT.md:350 | 불명 |
| `max-num-partial-prefills` | 1 | 초 | 미상 | docs/research/2026-11-speed/REPORT.md:355 | 불명 |
| req/s | 47 | % | 미상 | docs/research/2026-11-speed/REPORT.md:355 | 불명 |
| ppl | 27.8 | % | 미상 | docs/research/2026-11-speed/REPORT.md:357 | 불명 |
| 불가 | 17.5 | GiB | 미상 | docs/research/2026-11-speed/REPORT.md:358 | 불명 |
| GiB | 14.4 | GiB | 미상 | docs/research/2026-11-speed/REPORT.md:358 | 불명 |
| 동일 | 17.5 | GiB | 미상 | docs/research/2026-11-speed/REPORT.md:359 | 불명 |
| bit | 11.7 | GiB | 미상 | docs/research/2026-11-speed/REPORT.md:360 | 불명 |
| bit GiB로 32k× | 5 | 초 | 미상 | docs/research/2026-11-speed/REPORT.md:360 | 불명 |
| 속도 | 1 | 배 | 미상 | docs/research/2026-11-speed/REPORT.md:365 | 불명 |
| 속도 | 0 | % | 미상 | docs/research/2026-11-speed/REPORT.md:366 | 불명 |
| 속도 | 0 | % | 미상 | docs/research/2026-11-speed/REPORT.md:367 | 불명 |
| ~284년, 모델 | 112 | GB | 미상 | docs/research/2026-11-speed/REPORT.md:369 | 불명 |
| TTFT | 1000 | ms | 성격 확정 | docs/research/2026-11-speed/REPORT.md:383 | 불명 |
| TTFT 21,300→≤1,000ms 또는 | 20000 | ms | 성격 확정 | docs/research/2026-11-speed/REPORT.md:383 | 불명 |
| 또는 ≥20,000ms (성격 확정) | 1.5 | 시간 | 성격 확정 | docs/research/2026-11-speed/REPORT.md:383 | 불명 |
| req/s | 47 | % | 미상 | docs/research/2026-11-speed/REPORT.md:384 | 불명 |
| req/s | 88.2 | tok/s | 미상 | docs/research/2026-11-speed/REPORT.md:384 | 불명 |
| req/s tok/s | 30 | 분 | 미상 | docs/research/2026-11-speed/REPORT.md:384 | 불명 |
| tok/s TTFT | 15000 | ms | 미상 | docs/research/2026-11-speed/REPORT.md:384 | 불명 |
| TTFT | 75 | % | 미상 | docs/research/2026-11-speed/REPORT.md:385 | 불명 |
| TTFT | 5325 | ms | 미상 | docs/research/2026-11-speed/REPORT.md:385 | 불명 |
| TTFT 5,325ms | 30 | 분 | 미상 | docs/research/2026-11-speed/REPORT.md:385 | 불명 |
| k TTFT | 10650 | ms | 미상 | docs/research/2026-11-speed/REPORT.md:385 | 불명 |
| TTFT ≤10,650ms, ITL p95 | 50 | ms | 미상 | docs/research/2026-11-speed/REPORT.md:385 | 불명 |
| TTFT | 8.5 | 배 | 미상 | docs/research/2026-11-speed/REPORT.md:386 | 불명 |
| TTFT 8.5배, req/s | 30 | 분 | 미상 | docs/research/2026-11-speed/REPORT.md:386 | 불명 |
| TTFT | 4552 | ms | 미상 | docs/research/2026-11-speed/REPORT.md:386 | 불명 |
| fill | 99.7 | % | 미상 | docs/research/2026-11-speed/REPORT.md:387 | 불명 |
| fill | 30 | 분 | 미상 | docs/research/2026-11-speed/REPORT.md:387 | 불명 |
| fill | 0.014 | ms | 미상 | docs/research/2026-11-speed/REPORT.md:387 | 불명 |
| 워밍업 | 45 | 초 | 미상 | docs/research/2026-11-speed/REPORT.md:388 | 불명 |
| e2e | 83 | % | 미상 | docs/research/2026-11-speed/REPORT.md:388 | 불명 |
| e2e 콜드 | 99.4 | % | 미상 | docs/research/2026-11-speed/REPORT.md:388 | 불명 |
| e2e 콜드 | 1 | 시간 | 미상 | docs/research/2026-11-speed/REPORT.md:388 | 불명 |
| TTFT p50 | 126 | ms | 미상 | docs/research/2026-11-speed/REPORT.md:388 | 불명 |
| ITL | 38 | % | 미상 | docs/research/2026-11-speed/REPORT.md:389 | 불명 |
| ITL | 30 | 분 | 미상 | docs/research/2026-11-speed/REPORT.md:389 | 불명 |
| ITL p50 | 10.4 | ms | 미상 | docs/research/2026-11-speed/REPORT.md:389 | 불명 |
| KV | 5.6 | % | 미상 | docs/research/2026-11-speed/REPORT.md:390 | 불명 |
| KV | 10 | 분 | 미상 | docs/research/2026-11-speed/REPORT.md:390 | 불명 |
| KV | 9.3 | GiB | 미상 | docs/research/2026-11-speed/REPORT.md:390 | 불명 |
| KV GiB 급, VRAM | 16000 | MiB | 미상 | docs/research/2026-11-speed/REPORT.md:390 | 불명 |
| 출력 오염("gibberish output")을 경고. | 15 | % | "gibberish output" | docs/research/2026-11-speed/REPORT.md:407 | 인용 |
| 동시 합산이 단일의 | 0.987 | 배 | 5→8 이상 | docs/research/2026-11-speed/REPORT.md:408 | 인용 |
| 0.987배. 배칭 상한이 이미 | 1 | 배 | 5→8 이상 | docs/research/2026-11-speed/REPORT.md:408 | 인용 |
| 이미 1.0배이고 KV 여유는 | 1040 | 토큰 | 5→8 이상 | docs/research/2026-11-speed/REPORT.md:408 | 인용 |
| FP8/INT8 모델 양자화 | 17.5 | GiB | 미상 | docs/research/2026-11-speed/REPORT.md:409 | 인용 |
| GiB | 14.4 | GiB | 미상 | docs/research/2026-11-speed/REPORT.md:409 | 인용 |
| JSON 마스크 fill | 55 | ms | 미상 | docs/research/2026-11-speed/REPORT.md:412 | 인용 |
| draft 토큰마다 곱해져 토큰당 | 55 | ms | 미상 | docs/research/2026-11-speed/REPORT.md:412 | 인용 |
| fill 비용 | 300 | 배 | 4.17→0.014ms | docs/research/2026-11-speed/REPORT.md:413 | 인용 |
| fill 비용 300배(4.17→ | 0.014 | ms | 4.17→0.014ms | docs/research/2026-11-speed/REPORT.md:413 | 인용 |
| `--max-num-partial-prefills` | 1 | 초 | 미상 | docs/research/2026-11-speed/REPORT.md:414 | 인용 |
| V1→V0 폴백으로 req/s | 47 | % | 미상 | docs/research/2026-11-speed/REPORT.md:414 | 인용 |
| 플랫폼 기인 TTFT 상한이 | 0.4 | 초 | 0.1~1.9% | docs/research/2026-11-speed/REPORT.md:416 | 인용 |
| 기인 TTFT 상한이 0.02~0.4초(0.1 | 1.9 | % | 0.1~1.9% | docs/research/2026-11-speed/REPORT.md:416 | 인용 |
| 어떤 후보도 24k TTFT | 2 | 초 | 미상 | docs/research/2026-11-speed/REPORT.md:417 | 인용 |
| "추론 지연 변화 없음"( | 1 | 배 | 1.00배 | docs/research/2026-11-speed/REPORT.md:418 | 인용 |
| 모델·컨텍스트 확대 | 5.03 | x | 미상 | docs/research/2026-11-speed/REPORT.md:419 | 인용 |
| 맞춰져 있고 VRAM 여유 | 61 | MiB | 미상 | docs/research/2026-11-speed/REPORT.md:419 | 인용 |
| LMDeploy가 vLLM 대비 | 1.8 | x | E059 | docs/research/2026-11-speed/REPORT.md:429 | 실측 |
| 1.8x, 4bit이 FP16 대비 | 2.4 | x | E059 | docs/research/2026-11-speed/REPORT.md:429 | 실측 |
| 4세대까지, sm_120 0건 (E059) | 1.8 | x | E059 | docs/research/2026-11-speed/REPORT.md:429 | 실측 |
| B** 가중치 | 4 | GB | E041 | docs/research/2026-11-speed/REPORT.md:431 | 인용 |
| 스트림 24k TTFT | 21.5 | 초 | P3:47 | docs/research/2026-11-speed/REPORT.md:432 | 실측 |
| 같은 조건 p50 | 27301 | ms | P3:47 | docs/research/2026-11-speed/REPORT.md:432 | 실측 |
| VRAM 여유 | 570 | MiB | P3:205 | docs/research/2026-11-speed/REPORT.md:433 | 불명 |
| VRAM 여유 MiB (P3:176) | 61 | MiB | P3:205 | docs/research/2026-11-speed/REPORT.md:433 | 불명 |
| compile 워밍업이 | 0.5 | s | E036 | docs/research/2026-11-speed/REPORT.md:435 | 실측 |
| enforce-eager 제거 | 47 | % | E017 | docs/research/2026-11-speed/REPORT.md:436 | 인용 |
| full cudagraph | 4.9 | % | E017 | docs/research/2026-11-speed/REPORT.md:436 | 인용 |
| 청크 2048→8192로 TTFT | 75 | % | E072 | docs/research/2026-11-speed/REPORT.md:437 | 인용 |
| EAGLE-3 최대 | 6.5 | x | S-A | docs/research/2026-11-speed/REPORT.md:438 | 실측 |
| 공개 acceptance 산출 | 2.16 | x | S-A | docs/research/2026-11-speed/REPORT.md:438 | 실측 |
| KV | 8.75 | GiB | P3:16 | docs/research/2026-11-speed/REPORT.md:439 | 실측 |
| 로그 실제 | 8.81 | GiB | P3:16 | docs/research/2026-11-speed/REPORT.md:439 | 실측 |
| A100 TP2에서 | 36 | % | E019 | docs/research/2026-11-speed/REPORT.md:440 | 인용 |
| 같은 PR TP4에서 | 2 | % | E019 | docs/research/2026-11-speed/REPORT.md:440 | 인용 |
| 건 | 61.3 | % | 61.3% | docs/research/2026-11-speed/REPORT.md:458 | 불명 |
| 무작위 15건 일치( | 100 | % | 100% | docs/research/2026-11-speed/REPORT.md:462 | 인용 |
| TTFT | 21.3 | 초 | prefill·큐 대기 포함 여부 | docs/research/2026-11-speed/REPORT.md:472 | 불명 |
| xgrammar fill | 55 | ms | 미상 | docs/research/2026-11-speed/REPORT.md:480 | 실측 |
| Qwen2.5 EAGLE-3 드래프트를 로드하는지 | 30 | 분 | 미상 | docs/research/2026-11-speed/REPORT.md:482 | 불명 |
| V1 기준 | 88.8 | tok/s | 미상 | docs/research/2026-11-speed/REPORT.md:483 | 불명 |
| "유휴 후 첫 요청 | 21259 | ms | 미상 | docs/research/2026-11-speed/REPORT.md:497 | 불명 |
| 적었으나, 연속 요청 3회에서도 | 21.36 | 초 | 미상 | docs/research/2026-11-speed/REPORT.md:498 | 불명 |
| C2 여유가 | 0.95 | % | 미상 | docs/research/2026-11-speed/REPORT.md:511 | 불명 |
| 0.95%p다.** 최신 자료 비율 | 60.95 | % | 미상 | docs/research/2026-11-speed/REPORT.md:511 | 불명 |
| 3행의 날짜 기준을 바꾸면 | 59.5 | % | 미상 | docs/research/2026-11-speed/REPORT.md:511 | 불명 |
| PASS FAIL(그중 7건은 | 5 | 분 | 그중 7건은 5분 타임아웃 | docs/research/2026-11-speed/REPORT.md:523 | 불명 |
| 소요 | 2 | 시간 | 2시간 | docs/research/2026-11-speed/REPORT.md:529 | 불명 |
| R1에서 7개 조건이 | 5 | 분 | 미상 | docs/research/2026-11-speed/REPORT.md:536 | 불명 |

### infra/README.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| 첫 요청은 약 | 21 | 초 | GPU 17 W | infra/README.md:6 | 인용 |
| 약 21초가 걸린다. 유휴 | 60 | 초 | GPU 17 W | infra/README.md:6 | 인용 |
| 추론 스택이다. 대상 하드웨어는 | 16 | GB | RTX 5060 Ti 16GB, sm_120 | infra/README.md:11 | 실측 |
| 단일 NVIDIA GPU(RTX Ti | 16 | GB | RTX 5060 Ti 16GB, sm_120 | infra/README.md:11 | 실측 |
| `vllm:8000/metrics` 스크레이프( | 15 | 초 | 15초 간격 | infra/README.md:25 | 인용 |
| WSL2 Ubuntu | 24.04 | 배 | 미상 | infra/README.md:34 | 인용 |
| `nvidia-smi` 가 GPU 이름과 | 16311 | MiB | vLLM 최소 요구 7.5 이상 | infra/README.md:44 | 인용 |
| 수 분이 걸린다(healthcheck `start_period` | 300 | 초 | healthcheck `start_period` 300초 | infra/README.md:116 | 실측 |
| `docs/research/16gb-agents/B02-capacity.md` 5×32k KV 가 | 8.75 | GiB | 대안 D | infra/README.md:187 | 인용 |
| 로, 7~8B GQA 중 | 14.65 | GiB | 대안 D | infra/README.md:187 | 인용 |
| 가 결정. `B02-capacity.md` 5×32k | 8.75 | GiB | 미상 | infra/README.md:190 | 인용 |
| `B02-capacity.md` 5×32k GiB 가중치 | 4.7 | GiB | 미상 | infra/README.md:190 | 인용 |
| 5×32k GiB 가중치 GiB | 13.45 | GiB | 미상 | infra/README.md:190 | 인용 |
| GiB GiB 로 예산 | 14.65 | GiB | 미상 | infra/README.md:190 | 인용 |
| 로 예산 GiB 대비 | 1.2 | GiB | 미상 | infra/README.md:190 | 인용 |
| `B08-policy.md` | 0.7 | 초 | 미상 | infra/README.md:192 | 인용 |
| 데스크톱과 VRAM 을 공유하므로 | 1.5 | GiB | 미상 | infra/README.md:192 | 인용 |
| V1 APC 는 적중률 | 0 | % | 엔진 기본값 | infra/README.md:195 | 인용 |
| 적중률 에서도 처리량 감소가 | 1 | % | 엔진 기본값 | infra/README.md:195 | 인용 |
| prefix 재사용 시 TTFT | 6.5 | 배 | 엔진 기본값 | infra/README.md:195 | 인용 |
| Prometheus `v3.0.0`, `/metrics` | 15 | 초 | 미상 | infra/README.md:197 | 인용 |
| 스트림당 출력 처리량 | 10 | tok/s | 마지막 토큰 시각 − 첫 토큰 시각 | infra/README.md:205 | 인용 |
| ITL p95 | 50 | ms | ≈100 ms 간격 | infra/README.md:206 | 계산 |
| 계산한다. 이 기준이 스트림당 | 10 | tok/s | ≈100 ms 간격 | infra/README.md:206 | 계산 |
| 이 기준이 스트림당 tok/s(≈ | 100 | ms | ≈100 ms 간격 | infra/README.md:206 | 계산 |
| 동시 성공률 | 100 | % | 미상 | infra/README.md:207 | 인용 |
| TTFT p95 (단일 스트림) | 800 | ms | 프롬프트 512 / 출력 256, 동시성 1, 워밍업 제외 | infra/README.md:208 | 실측 |
| VRAM headroom | 1024 | MiB | 미상 | infra/README.md:209 | 인용 |
| 부하 종료 | 10 | 초 | 미상 | infra/README.md:209 | 인용 |
| 큐 대기 p95 | 200 | ms | 동시성 16 기준 | infra/README.md:211 | 인용 |
| 미상 | 30 | 분 | 미상 | infra/README.md:282 | 실측 |
| KiB 로 7B 의 | 3.4 | 배 | 3.000 GiB/스트림 | infra/README.md:298 | 실측 |
| 의 3.4배다. 5×32k 면 | 30 | GiB | 3.000 GiB/스트림 | infra/README.md:298 | 실측 |
| 면 GiB 로 예산 | 14.65 | GiB | 3.000 GiB/스트림 | infra/README.md:298 | 실측 |
| 크게 넘고, 32k 1스트림만 | 6 | GiB | 3.000 GiB/스트림 | infra/README.md:298 | 실측 |
| 1스트림만 GiB 다(`B02-capacity.md`). 가중치 | 7.334 | GiB | 3.000 GiB/스트림 | infra/README.md:298 | 실측 |
| FP8 KV 로 절반( | 3 | GiB | 3.000 GiB/스트림 | infra/README.md:298 | 실측 |
| context·graph 를 빼면 여유가 | 0.5 | GiB | 3.000 GiB/스트림 | infra/README.md:298 | 실측 |

### infra/PHASE2-RUNBOOK.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| vLLM healthcheck 는 `start_period | 300 | s | 미상 | infra/PHASE2-RUNBOOK.md:85 | 불명 |
| 는 `start_period: 300s`, `interval | 30 | s | 미상 | infra/PHASE2-RUNBOOK.md:85 | 불명 |
| 스트림 전부 출력 처리량이 | 10 | tok/s | 5/5 성공 | infra/PHASE2-RUNBOOK.md:136 | 불명 |
| 판정에 쓰는 수치 기준( | 10 | tok/s | 10 tok/s, 5 동시 100% 성공, ITL p95 50 ms | infra/PHASE2-RUNBOOK.md:138 | 인용 |
| 수치 기준(10 tok/s, 동시 | 100 | % | 10 tok/s, 5 동시 100% 성공, ITL p95 50 ms | infra/PHASE2-RUNBOOK.md:138 | 인용 |
| 동시 성공, ITL p95 | 50 | ms | 10 tok/s, 5 동시 100% 성공, ITL p95 50 ms | infra/PHASE2-RUNBOOK.md:138 | 인용 |
| 첫 기동은 `start_period` | 300 | 초 | 미상 | infra/PHASE2-RUNBOOK.md:191 | 불명 |

### infra/PHASE3-RESULT.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| (WSL2 백엔드), RTX Ti | 16 | GB | 16311 MiB | infra/PHASE3-RESULT.md:4 | 실측 |
| 백엔드), RTX Ti 16GB( | 16311 | MiB | 16311 MiB | infra/PHASE3-RESULT.md:4 | 실측 |
| 모델 로딩 | 5.2036 | GiB | 미상 | infra/PHASE3-RESULT.md:13 | 실측 |
| KV 캐시 가용 | 8.81 | GiB | 미상 | infra/PHASE3-RESULT.md:14 | 실측 |
| 미상 | 32768 | 토큰 | 미상 | infra/PHASE3-RESULT.md:16 | 실측 |
| 토큰 동시성 | 5.03 | x | 미상 | infra/PHASE3-RESULT.md:16 | 실측 |
| 슬롯 설계가 실제로 | 5.03 | x | 미상 | infra/PHASE3-RESULT.md:21 | 실측 |
| PASS Ti | 16311 | MiB | 5060 Ti, 16311 MiB | infra/PHASE3-RESULT.md:31 | 실측 |
| PASS | 15739 | MiB | 15,739 MiB / 한도 15,800 | infra/PHASE3-RESULT.md:38 | 실측 |
| 미상 | 24000 | 토큰 | 미상 | infra/PHASE3-RESULT.md:42 | 실측 |
| TTFT p50 p95 | 27301 | ms | 미상 | infra/PHASE3-RESULT.md:47 | 실측 |
| ms | 27302 | ms | 미상 | infra/PHASE3-RESULT.md:47 | 실측 |
| ITL p50 p95 | 25.63 | ms | 미상 | infra/PHASE3-RESULT.md:48 | 실측 |
| ms | 27.48 | ms | 미상 | infra/PHASE3-RESULT.md:48 | 실측 |
| 미상 | 2000 | 토큰 | 미상 | infra/PHASE3-RESULT.md:52 | 실측 |
| TTFT p50 p95 | 21445 | ms | 미상 | infra/PHASE3-RESULT.md:57 | 실측 |
| ms | 21447 | ms | 미상 | infra/PHASE3-RESULT.md:57 | 실측 |
| ITL p50 p95 | 17.25 | ms | 미상 | infra/PHASE3-RESULT.md:58 | 실측 |
| ms | 19.83 | ms | 미상 | infra/PHASE3-RESULT.md:58 | 실측 |
| 미상 | 2000 | 토큰 | 미상 | infra/PHASE3-RESULT.md:62 | 실측 |
| TTFT | 21257 | ms | 미상 | infra/PHASE3-RESULT.md:66 | 실측 |
| ITL p50 p95 | 15.68 | ms | 미상 | infra/PHASE3-RESULT.md:67 | 실측 |
| ms | 16.32 | ms | 미상 | infra/PHASE3-RESULT.md:67 | 실측 |
| 동일한 요청 본문( | 2030 | 토큰 | 2,030 토큰 | infra/PHASE3-RESULT.md:71 | 실측 |
| 미상 | 21416 | ms | 미상 | infra/PHASE3-RESULT.md:75 | 실측 |
| 미상 | 90 | ms | 미상 | infra/PHASE3-RESULT.md:76 | 실측 |
| 미상 | 114 | ms | 미상 | infra/PHASE3-RESULT.md:77 | 실측 |
| 첫 요청만 | 21 | 초 | 미상 | infra/PHASE3-RESULT.md:79 | 실측 |
| 21초가 걸린다.** 두 번째부터는 | 114 | ms | 미상 | infra/PHASE3-RESULT.md:79 | 실측 |
| 프롬프트 | 530 | 토큰 | 미상 | infra/PHASE3-RESULT.md:82 | 실측 |
| 프롬프트 토큰, 첫 요청 | 21427 | ms | 미상 | infra/PHASE3-RESULT.md:82 | 실측 |
| 첫 요청 ms 이후 | 130 | 토큰 | 미상 | infra/PHASE3-RESULT.md:82 | 실측 |
| 요청 ms 이후 130토큰 | 90 | ms | 미상 | infra/PHASE3-RESULT.md:82 | 실측 |
| ms 이후 130토큰 ms | 530 | 토큰 | 미상 | infra/PHASE3-RESULT.md:82 | 실측 |
| 이후 130토큰 ms, 530토큰 | 102 | ms | 미상 | infra/PHASE3-RESULT.md:82 | 실측 |
| 처리 중 GPU 사용률 | 9 | % | 대기 상태 | infra/PHASE3-RESULT.md:83 | 실측 |
| GPU 연산 자체는 빠름 | 530 | 토큰 | 530 토큰 prefill ≈ 0.1초 | infra/PHASE3-RESULT.md:84 | 실측 |
| 자체는 빠름 토큰 prefill | 0.1 | 초 | 530 토큰 prefill ≈ 0.1초 | infra/PHASE3-RESULT.md:84 | 실측 |
| 즉 | 21 | 초 | WDDM/WSL2 GPU-PV | infra/PHASE3-RESULT.md:86 | 실측 |
| ITL p95 | 50 | ms | 미상 | infra/PHASE3-RESULT.md:92 | 실측 |
| 미상 | 27.5 | ms | 미상 | infra/PHASE3-RESULT.md:92 | 실측 |
| 동시 성공률 | 100 | % | 미상 | infra/PHASE3-RESULT.md:93 | 실측 |
| 미상 | 100 | % | 미상 | infra/PHASE3-RESULT.md:93 | 실측 |
| 미상 | 27 | 초 | 목표 없음 | infra/PHASE3-RESULT.md:95 | 실측 |
| 디코드가 느려서가 아니다. ITL | 27.5 | ms | 미상 | infra/PHASE3-RESULT.md:97 | 실측 |
| 아니다. ITL ms는 초당 | 64 | 토큰 | 미상 | infra/PHASE3-RESULT.md:97 | 실측 |
| 초당 토큰에 해당한다. TTFT | 27 | 초 | 미상 | infra/PHASE3-RESULT.md:97 | 실측 |
| 콜드 스타트 | 21 | 초 | 미상 | infra/PHASE3-RESULT.md:99 | 실측 |
| P05가 | 1 | 토큰 | 미상 | infra/PHASE3-RESULT.md:115 | 실측 |
| P10 한도 | 15360 | MiB | 실측 15,739 | infra/PHASE3-RESULT.md:116 | 실측 |
| P10 한도 MiB 초과(실측 | 15800 | MiB | 실측 15,739 | infra/PHASE3-RESULT.md:116 | 실측 |
| 콜드 스타트 | 21 | 초 | GPU 절전 vs vLLM 워밍업 | infra/PHASE3-RESULT.md:120 | 실측 |
| 동일한 짧은 요청( | 4 | 토큰 | 4토큰 출력 | infra/PHASE3-RESULT.md:130 | 실측 |
| 막 시작 | 21426 | ms | 미상 | infra/PHASE3-RESULT.md:134 | 실측 |
| 미상 | 5 | 초 | 미상 | infra/PHASE3-RESULT.md:135 | 실측 |
| 초 | 126 | ms | 미상 | infra/PHASE3-RESULT.md:135 | 실측 |
| 미상 | 35 | 초 | 미상 | infra/PHASE3-RESULT.md:136 | 실측 |
| 초 | 253 | ms | 미상 | infra/PHASE3-RESULT.md:136 | 실측 |
| 미상 | 125 | 초 | 미상 | infra/PHASE3-RESULT.md:137 | 실측 |
| 초 | 21259 | ms | 미상 | infra/PHASE3-RESULT.md:137 | 실측 |
| 임계값은 | 35 | 초 | 미상 | infra/PHASE3-RESULT.md:139 | 실측 |
| 임계값은 35초와 | 90 | 초 | 미상 | infra/PHASE3-RESULT.md:139 | 실측 |
| 영향이 없고, 넘으면 약 | 21 | 초 | 미상 | infra/PHASE3-RESULT.md:139 | 실측 |
| 미상 | 21590 | ms | 미상 | infra/PHASE3-RESULT.md:145 | 실측 |
| 미상 | 739 | ms | 미상 | infra/PHASE3-RESULT.md:146 | 실측 |
| 미상 | 3048 | ms | 미상 | infra/PHASE3-RESULT.md:147 | 실측 |
| 미상 | 6354 | ms | 미상 | infra/PHASE3-RESULT.md:148 | 실측 |
| 첫 요청만 | 21 | 초 | 미상 | infra/PHASE3-RESULT.md:150 | 실측 |
| 길이에 비례한다. 기울기는 약 | 0.4 | ms | 미상 | infra/PHASE3-RESULT.md:150 | 실측 |
| 약 ms/토큰 **prefill 약 | 2500 | tok/s | 미상 | infra/PHASE3-RESULT.md:150 | 실측 |
| 스트림 24k 측정의 TTFT | 21.5 | 초 | 미상 | infra/PHASE3-RESULT.md:154 | 실측 |
| 같은 프롬프트를 공유해도 약 | 1100 | tok/s | 미상 | infra/PHASE3-RESULT.md:154 | 실측 |
| 콜드 스타트: 유휴 | 60 | 초 | 미상 | infra/PHASE3-RESULT.md:158 | 실측 |
| 후 첫 요청, 약 | 21 | 초 | 미상 | infra/PHASE3-RESULT.md:158 | 실측 |
| prefill: 단독 약 | 2500 | tok/s | 미상 | infra/PHASE3-RESULT.md:159 | 실측 |
| 약 tok/s, 5동시 약 | 1100 | tok/s | 미상 | infra/PHASE3-RESULT.md:159 | 실측 |
| decode: ITL | 27 | ms | 미상 | infra/PHASE3-RESULT.md:160 | 실측 |
| decode: ITL ms 스트림당 | 63 | tok/s | 미상 | infra/PHASE3-RESULT.md:160 | 실측 |
| python infra\scripts\warmup.py | 45 | 초 | 미상 | infra/PHASE3-RESULT.md:168 | 실측 |
| `--once` 가 콜드 스타트 | 21 | 초 | 미상 | infra/PHASE3-RESULT.md:172 | 실측 |
| 흡수하고, 직후 다른 요청은 | 739 | ms | 미상 | infra/PHASE3-RESULT.md:172 | 실측 |
| 처리량 측정 (VRAM 여유 | 570 | MiB | VRAM 여유 570 MiB라 OOM 위험 있음 | infra/PHASE3-RESULT.md:176 | 실측 |
| 모델 로딩 | 5.2036 | GiB | 미상 | infra/PHASE3-RESULT.md:189 | 실측 |
| 로딩 GiB, KV 캐시 | 8.81 | GiB | 미상 | infra/PHASE3-RESULT.md:189 | 실측 |
| KV 캐시 GiB, VRAM | 15739 | MiB | 미상 | infra/PHASE3-RESULT.md:189 | 실측 |
| GiB, VRAM MiB 한도 | 15800 | MiB | 미상 | infra/PHASE3-RESULT.md:189 | 실측 |
| MiB 한도 MiB 로 | 16 | GB | 미상 | infra/PHASE3-RESULT.md:189 | 실측 |
| KV 캐시 tokens | 5.03 | x | 미상 | infra/PHASE3-RESULT.md:190 | 실측 |
| ITL p95 | 27.5 | ms | 기준 ≤ 50 ms | infra/PHASE3-RESULT.md:191 | 실측 |
| ITL p95 ms (기준 | 50 | ms | 기준 ≤ 50 ms | infra/PHASE3-RESULT.md:191 | 실측 |
| ms) 통과, 5동시 성공률 | 100 | % | 기준 ≤ 50 ms | infra/PHASE3-RESULT.md:191 | 실측 |
| 모델 로딩 | 5.2036 | GiB | 1절 | infra/PHASE3-RESULT.md:199 | 실측 |
| KV 캐시 가용 | 8.81 | GiB | 1절 | infra/PHASE3-RESULT.md:200 | 실측 |
| 미상 | 32768 | 토큰 | 1절, 21행 | infra/PHASE3-RESULT.md:201 | 실측 |
| 토큰 동시성 | 5.03 | x | 1절, 21행 | infra/PHASE3-RESULT.md:201 | 실측 |
| VRAM 실측 | 15739 | MiB | 2절 P10, 38행 | infra/PHASE3-RESULT.md:202 | 실측 |
| 실측 MiB 로 한도 | 15800 | MiB | 2절 P10, 38행 | infra/PHASE3-RESULT.md:202 | 실측 |
| GPU 총량 | 16311 | MiB | 4행 | infra/PHASE3-RESULT.md:203 | 실측 |
| 교체 근거가 없다. | 16 | GB | 15,800 MiB | infra/PHASE3-RESULT.md:205 | 실측 |
| GB 한도에서 5슬롯 동시성이 | 5.03 | x | 15,800 MiB | infra/PHASE3-RESULT.md:205 | 실측 |
| 로 나왔고 VRAM 여유가 | 61 | MiB | 15,800 MiB | infra/PHASE3-RESULT.md:205 | 실측 |
| 으로 바꾸면 P10 한도( | 15800 | MiB | 15,800 MiB | infra/PHASE3-RESULT.md:205 | 실측 |
| KV 캐시 tokens | 5.03 | x | 1절 | infra/PHASE3-RESULT.md:213 | 실측 |
| 동시 prefill 약 | 1100 | tok/s | 9.3절 | infra/PHASE3-RESULT.md:215 | 실측 |
| tok/s, 단독 prefill 약 | 2500 | tok/s | 9.3절 | infra/PHASE3-RESULT.md:215 | 실측 |
| 미상 | 16039 | 토큰 | 9.2절 | infra/PHASE3-RESULT.md:216 | 실측 |
| 토큰 프롬프트 응답 | 6354 | ms | 9.2절 | infra/PHASE3-RESULT.md:216 | 실측 |
| 응답 ms, 기울기 약 | 0.4 | ms | 9.2절 | infra/PHASE3-RESULT.md:216 | 실측 |
| tokens 를 로 나눈 | 5.03 | x | 9.5절 권장 1: 4096~8192, VRAM 여유 570 MiB 로 OOM 위험 있음 | infra/PHASE3-RESULT.md:218 | 실측 |
| 없다. prefill 병목(단독 5동시 | 1100 | tok/s | 9.5절 권장 1: 4096~8192, VRAM 여유 570 MiB 로 OOM 위험 있음 | infra/PHASE3-RESULT.md:218 | 실측 |
| 조정(9.5절 권장 VRAM 여유 | 570 | MiB | 9.5절 권장 1: 4096~8192, VRAM 여유 570 MiB 로 OOM 위험 있음 | infra/PHASE3-RESULT.md:218 | 실측 |
| ITL p95 | 27.5 | ms | 5절 | infra/PHASE3-RESULT.md:226 | 실측 |
| ITL p95 ms, 기준 | 50 | ms | 5절 | infra/PHASE3-RESULT.md:226 | 실측 |
| 동시 성공률 | 100 | % | 2절 P09, 3.1·3.2절 | infra/PHASE3-RESULT.md:227 | 실측 |
| decode 환산 ITL | 27 | ms | 9.3절 | infra/PHASE3-RESULT.md:230 | 계산 |
| 환산 ITL ms 스트림당 | 63 | tok/s | 9.3절 | infra/PHASE3-RESULT.md:230 | 계산 |
| decode 가 아니라 TTFT | 27 | 초 | 5절 | infra/PHASE3-RESULT.md:235 | 실측 |
| 아니라 TTFT 초다. ITL | 27.5 | ms | 5절 | infra/PHASE3-RESULT.md:235 | 실측 |
| ITL ms 는 초당 | 64 | 토큰 | 5절 | infra/PHASE3-RESULT.md:235 | 실측 |
| TTFT | 27 | 초 | 9.3절 | infra/PHASE3-RESULT.md:236 | 실측 |
| 두 가지로 분리된다: 유휴 | 60 | 초 | 9.3절 | infra/PHASE3-RESULT.md:236 | 실측 |
| 요청의 콜드 스타트 약 | 21 | 초 | 9.3절 | infra/PHASE3-RESULT.md:236 | 실측 |
| 5동시의 prefill 연산 약 | 21.5 | 초 | 9.3절 | infra/PHASE3-RESULT.md:236 | 실측 |
| --once` 후 다른 요청이 | 739 | ms | 9.4절 | infra/PHASE3-RESULT.md:237 | 실측 |
| 로딩 성공, VRAM | 15800 | MiB | 실측 15,739 MiB | infra/PHASE3-RESULT.md:247 | 실측 |
| 성공, VRAM MiB (실측 | 15739 | MiB | 실측 15,739 MiB | infra/PHASE3-RESULT.md:247 | 실측 |
| G02 컨텍스트 | 32768 | 토큰 | 실측 5.03x | infra/PHASE3-RESULT.md:248 | 실측 |
| 동시성 | 5 | x | 실측 5.03x | infra/PHASE3-RESULT.md:248 | 실측 |
| KV 캐시 tokens (실측 | 5.03 | x | 실측 5.03x | infra/PHASE3-RESULT.md:248 | 실측 |
| ITL p95 | 50 | ms | 콜드 스타트·prefill | infra/PHASE3-RESULT.md:249 | 실측 |
| ITL p95 ms, 성공률 | 100 | % | 콜드 스타트·prefill | infra/PHASE3-RESULT.md:249 | 실측 |
| P10 VRAM 한도 재조정 | 16000 | MiB | 16,000 MiB | infra/PHASE3-RESULT.md:255 | 실측 |
| GPU 총량은 | 16311 | MiB | `phase2_check.py:147` | infra/PHASE3-RESULT.md:257 | 실측 |
| 관측에서 VRAM 피크 값이 | 15859 | MiB | `phase2_check.py:147` | infra/PHASE3-RESULT.md:257 | 실측 |
| 원래 P10 조건은 | 15 | GiB | `phase2_check.py:147-148` | infra/PHASE3-RESULT.md:259 | 실측 |
| 원래 P10 조건은 GiB( | 15360 | MiB | `phase2_check.py:147-148` | infra/PHASE3-RESULT.md:259 | 실측 |
| 7절에 기록된 대로 실측 | 15739 | MiB | `phase2_check.py:147-148` | infra/PHASE3-RESULT.md:259 | 실측 |
| 가 이 한도를 넘어 | 15800 | MiB | `phase2_check.py:147-148` | infra/PHASE3-RESULT.md:259 | 실측 |
| 조정 후에도 관측 피크 | 15859 | MiB | `phase2_check.py:147-148` | infra/PHASE3-RESULT.md:259 | 실측 |
| 관측 피크 MiB 가 | 15800 | MiB | `phase2_check.py:147-148` | infra/PHASE3-RESULT.md:259 | 실측 |
| 그래서 최종 한도를 | 16000 | MiB | `phase2_check.py:24`, `:149`, `:167` | infra/PHASE3-RESULT.md:261 | 실측 |
| MiB 로 정했다. 총량 | 16311 | MiB | `phase2_check.py:24`, `:149`, `:167` | infra/PHASE3-RESULT.md:261 | 실측 |
| 정했다. 총량 MiB 대비 | 311 | MiB | `phase2_check.py:24`, `:149`, `:167` | infra/PHASE3-RESULT.md:261 | 실측 |
| 판정 기준 "at most | 16000 | MiB | `phase2_check.py:24`, `:149`, `:167` | infra/PHASE3-RESULT.md:261 | 실측 |
| 컨텍스트를 유지하려면 KV 캐시 | 164880 | 토큰 | 5행, 1절 | infra/PHASE3-RESULT.md:263 | 실측 |

### infra/INSTALL-OPTIONS.md

| 지표 | 값 | 단위 | 조건 | 파일:줄 | provenance |
|---|---|---|---|---|---|
| 확인** WSL2 기능과 Ubuntu | 24.04 | 배 | 미상 | infra/INSTALL-OPTIONS.md:19 | 인용 |
| 을 쓰지 않고, Ubuntu | 24.04 | 배 | CE | infra/INSTALL-OPTIONS.md:52 | 인용 |

## 파일별 클레임 개수 집계

| 파일 | 클레임 수 |
|---|---|
| docs/JOURNAL.md | 112 |
| docs/research/16gb-agents/INDEX.md | 190 |
| docs/research/16gb-agents/B01-workload.md | 399 |
| docs/research/16gb-agents/B02-capacity.md | 206 |
| docs/research/16gb-agents/B03-training.md | 300 |
| docs/research/16gb-agents/B04-quantization.md | 249 |
| docs/research/16gb-agents/B05-engines.md | 176 |
| docs/research/16gb-agents/B06-fork.md | 154 |
| docs/research/16gb-agents/B07-offload.md | 204 |
| docs/research/16gb-agents/B08-policy.md | 80 |
| docs/research/16gb-agents/B09-agent-opt.md | 197 |
| docs/research/16gb-agents/B10-eval.md | 107 |
| docs/research/16gb-agents/B11-ops.md | 83 |
| docs/research/16gb-agents/B12-security.md | 82 |
| docs/research/16gb-agents/B13-alternatives.md | 238 |
| docs/research/16gb-agents/B14-decision.md | 171 |
| docs/research/16gb-agents/calc/concurrency.md | 20 |
| docs/research/16gb-agents/calc/kv-budget.md | 44 |
| docs/research/16gb-agents/calc/quant-bytes.md | 68 |
| docs/research/2026-11-speed/W01-engine.md | 97 |
| docs/research/2026-11-speed/W02-ttft.md | 128 |
| docs/research/2026-11-speed/W03-engines.md | 99 |
| docs/research/2026-11-speed/W04-serving.md | 112 |
| docs/research/2026-11-speed/W05-quant.md | 127 |
| docs/research/2026-11-speed/W06-models.md | 143 |
| docs/research/2026-11-speed/W07-training.md | 85 |
| docs/research/2026-11-speed/W08-platform.md | 105 |
| docs/research/2026-11-speed/W09-workload.md | 187 |
| docs/research/2026-11-speed/MATRIX.md | 277 |
| docs/research/2026-11-speed/EVIDENCE.md | 152 |
| docs/research/2026-11-speed/CONFLICTS.md | 32 |
| docs/research/2026-11-speed/MASTER.md | 250 |
| docs/research/2026-11-speed/README.md | 10 |
| docs/research/2026-11-speed/REPORT.md | 310 |
| infra/README.md | 38 |
| infra/PHASE2-RUNBOOK.md | 7 |
| infra/PHASE3-RESULT.md | 145 |
| infra/INSTALL-OPTIONS.md | 2 |
| 합계 | 5386 |

## 정정 이력

- 2026-11-28: 최초 생성. 기존 측정 기록(JOURNAL.md, PHASE3-RESULT.md)은 덮어쓰지 않고 그대로 추출만 했다.
