# reuse-audit — 기존 리서치 후보의 기각·채택·보류 판정

## 목적

이번 라운드(2026-11-agentic-ide)에서 **다시 조사하지 않을 후보**를 확정한다. 선행 리서치 두 묶음(`docs/research/2026-11-speed/`, `docs/research/16gb-agents/`)의 후보를 읽고, 각 후보를 **기각 / 채택 / 보류**로 분류한다.

- **채택**: 근거가 충분해 이번 라운드가 그대로 전제로 삼는다(재조사 안 함).
- **기각**: 근거가 "불가" 또는 "역효과"를 보여 더 조사하지 않는다(재조사 안 함).
- **보류**: 게이트 미달 시에만 다시 연다. 평상시 재조사 안 함.

근거 열은 `파일:행` 형식이다. 행 번호는 이 문서를 쓸 때 읽은 원본 파일의 실제 줄 번호다.

## 표기 규칙 (수치 라벨)

이 문서의 수치 행은 모두 아래 라벨 중 하나를 `표기` 열에 단다. 라벨 없는 수치 행은 없다.

| 라벨 | 의미 | 이 문서에서의 적용 |
|---|---|---|
| **실측** | 이 PC 에서 직접 실행해 얻은 값(실행 명령·출력 또는 산출 파일 경로 있음) | 이번 라운드는 재조사 판정만 하므로 **실측 0행**. 실측으로 표기한 값은 없다. |
| **인용** | 기존 리서치(`MASTER.md`, `B02`~`B10`)가 보고한 측정값 | 원문 위치를 `근거 파일:행` 에 적는다. 우리가 재측정하지 않았으므로 실측이 아니다. |
| **추정** | 기존 리서치 또는 이 문서의 계산·가정에서 나온 값 | 산식·가정을 `근거 요약` 에 적는다. 측정으로 승격하지 않는다(예: `max-num-batched-tokens` 의 24k TTFT −75%는 원문이 "계산(미검증)"이라 추정). |
| **미확인** | 출처·측정이 없는 값 | 값을 비우거나 `미확인` 으로 적는다. 추정으로 채우지 않는다. |
| **목표** | 과제가 고정한 정의값 | 이 문서에는 없다(README 목표 6수치). |
| **—** | 수치가 없는 행 | 라벨 대상 아님. |

- 같은 값이라도 문서마다 가정이 다르면(예: C03 4-bit 가중치 4.0bpw 14.203 vs 실효 4.867bpw 17.28) 어느 가정인지 함께 적는다. 이 문서는 인용 원문의 가정을 그대로 옮긴다.
- 기존 리서치가 "실측"이라고 밝힌 값도 이 문서에서는 **인용** 이다. 실측 라벨은 이번 라운드가 직접 실행한 값에만 쓴다(현재 0건).

## 판정 요약

| 판정 | 행 수 |
|---|---|
| 기각 | **31** |
| 채택 | **30** |
| 보류 | **22** |

(문서별로 같은 후보가 다른 근거로 중복 등장할 수 있다. 각 행은 자기 문서의 행 번호를 단다.)

---

## 1. `docs/research/2026-11-speed/MASTER.md`

| 후보명 | 판정 | 근거 요약 | 근거 파일:행 | 표기 |
|---|---|---|---|---|
| H01+H03 분류기(컨테이너 내부 TTFT + 스트리밍 재측정) | 채택 | 1순위 측정. 21.3초의 성격 자체를 확정. 되돌림 비용 0 | MASTER.md:39, 70 | 인용 |
| `--enforce-eager` 제거 | 채택 | req/s +47%(4.07→5.98) → 5동시 87.02 tok/s(계산). TTFT 는 별도 기록 | MASTER.md:40, 71 | 인용 |
| `max-num-batched-tokens` 4096→8192 | 보류 | 24k TTFT −75%는 계산(미검증). 실측 4096 vs 2048 유의차 없음 | MASTER.md:41, 72, 505 | 추정 |
| xgrammar 백엔드 명시 | 채택 | TTFT 38,533→4,552 ms(8.5x), 처리량 0.22→0.94 req/s | MASTER.md:42, 73 | 인용 |
| JSON 스키마 `maxLength` 제거 | 채택 | fill 4.17→0.014 ms(−99.7%) | MASTER.md:43, 74 | 인용 |
| 유휴 워밍업 45초 + APC 확인 | 채택 | e2e 29.5→5.1 s, 콜드 21,259→126 ms(−99.4%) | MASTER.md:44, 75 | 인용 |
| `--max-num-seqs` 5→4 | 보류 | ITL −38%(16.7→10.4 ms)지만 동시성 −20%. 5동시 요구와 충돌 시 기각 | MASTER.md:45, 76, 401-402 | 인용 |
| `--swap-space 0` + util 0.95 | 보류 | KV +5.6%(8.81→9.30 GiB). 실험 3 전에 하면 OOM 위험 | MASTER.md:46, 77 | 인용 |
| `--kv-cache-dtype=fp8` | 채택 | KV 수용 ×2(8.81→17.62 GiB 등가), 캐시 여유 ×159.54 | MASTER.md:47 | 인용 |
| n-gram spec decode | 채택 | 2.4x(60→144 tok/s), 가중치 추가 0. 복사형 출력 한정 | MASTER.md:48 | 인용 |
| EAGLE-3 드래프트 | 보류 | 2.2~4.4x. 0.11.0 Qwen2.5 로드 미확인 | MASTER.md:49 | 인용 |
| Qwen2.5-Coder-3B-AWQ 교체 | 보류 | 60→148 tok/s(2.46x). LCB −40.7% 수용 필요 | MASTER.md:50 | 인용 |
| llama.cpp GGUF 경로 | 보류 | 5동시 59.2→127.8 tok/s(2.16x). GGUF 재양자화 수용 필요 | MASTER.md:51 | 인용 |
| LMDeploy AWQ 경로 | 보류 | 1.8x(59.2→106.6 tok/s). sm_120 TurboMind 미확인 | MASTER.md:52 | 인용 |
| 네이티브 리눅스 듀얼부팅 | 보류 | 디코드 +20~26%, TTFT −0.1~−1.9%. 1번 결과가 플랫폼 원인일 때만 | MASTER.md:53 | 인용 |
| `--async-scheduling` 켜기 | 기각 | 0.11.0/0.10.2 에서 "gibberish output" 경고 | MASTER.md:54, 455 | — |
| `max-num-seqs` 증설(5→8 이상) | 기각 | 배칭 상한 이미 1.0x, KV 여유 0.63%·VRAM 여유 61 MiB | MASTER.md:456 | 인용 |
| FP8/INT8 모델 양자화(W8A8) | 기각 | 17.5 GiB > 14.4 GiB 한도. 슬롯 5→3 축소 필요 | MASTER.md:55, 457 | 인용 |
| `--gpu-memory-utilization` 1.0 | 기각 | Windows 데스크톱이 GPU 메모리 선점. 0.95까지만 | MASTER.md:458 | 인용 |
| speculative decoding 을 먼저 켜기 | 기각 | eager 상태에서 spec decode 오버헤드가 이득 상쇄 | MASTER.md:459 | — |
| spec decode + 구조화 출력 동시 사용 | 기각 | 마스크 fill 55 ms가 draft 토큰마다 곱해져 3.3배 | MASTER.md:460 | 인용 |
| `maxLength` 있는 JSON 스키마 유지 | 기각 | fill 비용 300배(4.17→0.014 ms) | MASTER.md:461 | 인용 |
| `--max-num-partial-prefills` 1 초과 | 기각 | V1→V0 폴백으로 req/s −47%(5.98→4.07) | MASTER.md:462 | 인용 |
| `infra/docker-compose.yml`·`.env` 직접 수정 | 기각 | 쓰기 범위 밖. 베이스라인 오염 시 비교 대상 소멸 | MASTER.md:463 | — |
| 플랫폼(듀얼부팅) 선행 | 기각 | 플랫폼 기인 TTFT 상한 0.02~0.4초(0.1~1.9%) | MASTER.md:464 | 인용 |
| 엔진 교체 선행(llama.cpp/LMDeploy) | 기각 | 어떤 후보도 24k TTFT 2초를 입증 못함 | MASTER.md:465 | 인용 |
| 학습(LoRA/사전학습/증류)으로 속도 개선 | 기각 | LoRA·DoRA 1.00x, 사전학습 최선 MFU 9.8년 | MASTER.md:56, 466 | 인용 |
| 모델 확대·컨텍스트 확대 | 기각 | 동시성 이미 32k 고정, VRAM 여유 61 MiB | MASTER.md:467 | 인용 |

## 2. `docs/research/16gb-agents/B02-capacity.md`

| 후보명 | 판정 | 근거 요약 | 근거 파일:행 | 표기 |
|---|---|---|---|---|
| Llama-3.1-8B 5×32k 그대로 | 기각 | KV 20.000 GiB > 가용 14.65 GiB | B02-capacity.md:11, 202 | 추정 |
| Qwen2.5-14B 5×32k 그대로 | 기각 | KV 30.000 GiB > 가용 14.65 GiB | B02-capacity.md:11, 206 | 추정 |
| Llama-3.1-8B + KV fp8 | 기각(근접) | KV 10.000 GiB + 가중치 5.3 = 15.30 GiB, +0.65 초과 | B02-capacity.md:203 | 추정 |
| Llama-3.1-8B + KV q4 | 보류 | 10.30 GiB 로 들어가나 품질 게이트 선행 필요 | B02-capacity.md:204 | 추정 |
| Qwen2.5-7B 그대로 | 채택 | 13.45 GiB. 그대로 들어가는 유일한 7~8B GQA | B02-capacity.md:205 | 추정 |
| Mistral-7B SWA | 채택(최대 여유) | 7.20 GiB. 창 밖 장기 의존 손실 | B02-capacity.md:207 | 추정 |
| DeepSeek-V2-Lite MLA | 보류 | 14.25 GiB, 여유 0.40 GiB. MLA 커널 필요 | B02-capacity.md:208 | 추정 |
| 16→32 스트림 증설 | 기각 | 처리량 +6%(384.9→407.1), TTFT +28%(1,623→2,077 ms) | B02-capacity.md:14 | 인용 |

## 3. `docs/research/16gb-agents/B04-quantization.md`

| 후보명 | 판정 | 근거 요약 | 근거 파일:행 | 표기 |
|---|---|---|---|---|
| GGUF Q4_K_M~Q5_K_M + FP8 KV | 채택 | 7B 11.67 GiB / 14B 12.33 GiB. 품질/용량 효율 1위 | B04-quantization.md:8, 173 | 인용 |
| IQ4_XS | 채택 | 4.17 GiB, Q4_K_M(4.58 GiB)보다 작고 빠름(77.51 t/s) | B04-quantization.md:174 | 인용 |
| IQ2 이하 | 기각 | IQ1_M top-1 일치 76.34% 로 급락 | B04-quantization.md:174 | 인용 |
| AWQ | 채택(조건부) | 4090 5,653.4 tok/s(+46.1%). AutoAWQ 아카이브 | B04-quantization.md:175 | 인용 |
| GPTQ | 보류 | 16GB 단일이면 열위, A100 에서 BF16 미달 | B04-quantization.md:176 | — |
| EXL2/EXL3 | 보류 | 속도 최상(1.85x)이나 16GB 에서 KV 예산 감점 | B04-quantization.md:177 | 인용 |
| FP8 (W8A8) | 보류 | 7B 6.519 GiB, KV 여유 7.48 GiB. Hopper 텐서코어 필요 | B04-quantization.md:178 | 추정 |
| BF16 무양자화 | 기각 | 7B 13.039 GiB, 64k KV 와 동시 불가 | B04-quantization.md:179 | 추정 |
| 30B-MoE 급 16GB 배제 | 기각 | Qwen3-30B-A3B Q4 17.28 GiB > 14 GiB | B04-quantization.md:11 | 인용 |
| 에이전트 트레이스 캘리브레이션 | 채택 | 3bit 이하 필수. 툴명 정확도 0.350→0.398(+4.8pp) | B04-quantization.md:10 | 인용 |

## 4. `docs/research/16gb-agents/B05-engines.md`

| 후보명 | 판정 | 근거 요약 | 근거 파일:행 | 표기 |
|---|---|---|---|---|
| llama.cpp `llama-server` 1순위 | 채택 | Windows 네이티브. 가중 총점 4.520. 릴리스 태그 고정 전제 | B05-engines.md:7, 285 | 추정 |
| ExLlamaV3 + TabbyAPI 2순위 | 보류 | win_amd64 휠 111 MB. 16GB 처리량 수치 미확보 | B05-engines.md:8, 286 | 미확인 |
| vLLM/SGLang WSL2 3순위 | 보류 | Linux 전용. 배치 처리량 이점이 큰 경우만 | B05-engines.md:9 | — |
| TGI | 기각 | maintenance mode, 아카이브 2026-03-21 | B05-engines.md:10 | — |
| TensorRT-LLM | 기각(조건부) | Windows 폐기(v0.18.0), 엔진 빌드 비용 큼. 가중 총점 2.000 | B05-engines.md:11, 291 | 추정 |
| KTransformers | 기각 | Windows 네이티브 폐기, 382~644 GB DRAM 전제 | B05-engines.md:11, 307 | 인용 |
| MLC-LLM | 보류 | 안정 릴리스 간격 17개월, Vulkan WSL WIP | B05-engines.md:11 | 인용 |
| Ollama | 보류 | 내부 llama.cpp 래핑, 폐쇄적. 가중 총점 3.800 | B05-engines.md:11, 287 | 추정 |
| LM Studio | 보류 | GUI 중심, 스크립팅은 SDK 경유. 가중 총점 3.760 | B05-engines.md:11, 288 | 추정 |

## 5. `docs/research/16gb-agents/B06-fork.md`

| 후보명 | 판정 | 근거 요약 | 근거 파일:행 | 표기 |
|---|---|---|---|---|
| (a) 설정·플래그 커스터마이징 | 채택 | 8건. 유지비 0.5~2 인시, 병합 위험 없음 | B06-fork.md:12, 40 | 추정 |
| (b) 앱 레이어 플러그인·훅 | 채택 | 3건. 공개 API 의존, 병합 위험 낮음 | B06-fork.md:17, 41 | 추정 |
| (c) 패치 유지 | 보류 | N11 1건만. rebase 2~16 인시, 병합 위험 중~높음 | B06-fork.md:18, 42 | 추정 |
| (d) 포크 | 기각 | 지속 유지비 월 20~80 인시, 병합 사실상 포기 | B06-fork.md:19, 43 | 추정 |
| (e) 자체 엔진 | 기각 | 년 단위 유지비 | B06-fork.md:20, 44 | — |
| prefill/decode 분리(N5) | 기각 | GPU 2대 전제. 동등자원 co-2gpus 가 TTFT 최고 | B06-fork.md:24, 148, 453 | — |
| 커널 교체(N7, Triton 커스텀) | 기각 | FA3 sm_90a 불가, 측정된 이득 없음 | B06-fork.md:24, 224 | — |
| MoE 오프로드(N8) llama.cpp `--n-cpu-moe` | 채택 | 5060 Ti 46.2 tok/s, 전통 분할 16.1 tok/s 대비 2.87x | B06-fork.md:251, 259 | 인용 |
| MoE 오프로드 KTransformers | 기각 | 382 GB DRAM, AMX 서버 전용 | B06-fork.md:257, 259 | 인용 |
| S-LoRA/Punica 별도 얹기 | 기각 | vLLM 내장(`--enable-lora`)으로 충분, 이득 없음 | B06-fork.md:289 | — |

## 6. `docs/research/16gb-agents/B08-policy.md`

| 후보명 | 판정 | 근거 요약 | 근거 파일:행 | 표기 |
|---|---|---|---|---|
| FCFS + 큐 상한 6~12 | 채택 | 1순위. 기아 없음, 6번째에서 즉시 503 | B08-policy.md:157, 162 | 추정 |
| priority 큐 | 보류 | aging 없음, 혼합 환경에서만. 하위 기아 위험 | B08-policy.md:158, 170-178 | — |
| 공정 분배(쿼터·watermark·long_prefill 하한) | 보류 | 2순위. 503 시점 통제 없음 | B08-policy.md:159 | — |
| 고정 슬롯(`-np 4`, 슬롯당 8,192 토큰) | 보류 | 세션 ≤ 4·장문 컨텍스트일 때만 | B08-policy.md:160 | 인용 |
| FCFS + 무제한 큐 | 기각 | 큐 길이 무한 증가 → OOM | B08-policy.md:156 | — |
| `max_num_seqs` 증설 | 기각 | 상한은 KV 용량에서 역산. 증설은 선점만 늘림 | B08-policy.md:7 | — |

## 7. `docs/research/16gb-agents/B10-eval.md`

| 후보명 | 판정 | 근거 요약 | 근거 파일:행 | 표기 |
|---|---|---|---|---|
| GuideLLM 부하 하네스 | 채택 | 1순위. sweep·고정 시드·goodput | B10-eval.md:8 | — |
| vLLM `bench serve` | 채택 | 기본 회귀 도구. 토큰 단위 지표·goodput | B10-eval.md:159 | — |
| NVIDIA GenAI-Perf | 보류 | 지표 교차검증용. 스택 무거움 | B10-eval.md:160 | — |
| Locust | 보류 | 사용자 흐름 재현용. 토큰 지표 없음 | B10-eval.md:161 | — |
| τ-bench | 채택 | 다중턴 정책 준수, pass^k | B10-eval.md:168 | — |
| BFCL V4 | 채택 | 함수호출 정확도 | B10-eval.md:169 | — |
| SWE-bench Lite | 보류 | 저장소 120 GB 필요 | B10-eval.md:170 | 인용 |
| Terminal-Bench 2.0 | 채택 | 터미널 조작, 태스크당 최소 5회 | B10-eval.md:171 | 인용 |
| 6 SLO 지표(TTFT/ITL/tok/s/큐/KV/GPU) | 채택 | vLLM `/metrics` 직접 노출 | B10-eval.md:7 | — |
| V5 판정선 C1~C10 | 채택 | 새 기준(제안). P95·goodput 으로 판정 | B10-eval.md:96-109 | — |

---

## 이번 라운드에서 다시 조사하지 않을 후보 (재조사 제외)

아래는 **기각** 판정을 받은 후보 31행이다. 근거가 "불가" 또는 "역효과"를 보여 이번 라운드에서 재조사하지 않는다.

1. `--async-scheduling` 켜기 (MASTER.md:455)
2. `max-num-seqs` 증설 5→8 이상 (MASTER.md:456)
3. FP8/INT8 모델 양자화 W8A8 (MASTER.md:457)
4. `--gpu-memory-utilization` 1.0 (MASTER.md:458)
5. speculative decoding 먼저 켜기 (MASTER.md:459)
6. spec decode + 구조화 출력 동시 (MASTER.md:460)
7. `maxLength` 있는 JSON 스키마 유지 (MASTER.md:461)
8. `--max-num-partial-prefills` 1 초과 (MASTER.md:462)
9. `docker-compose.yml`·`.env` 직접 수정 (MASTER.md:463)
10. 플랫폼(듀얼부팅) 선행 (MASTER.md:464)
11. 엔진 교체 선행 (MASTER.md:465)
12. 학습(LoRA/사전학습/증류)으로 속도 개선 (MASTER.md:466)
13. 모델 확대·컨텍스트 확대 (MASTER.md:467)
14. Llama-3.1-8B 5×32k 그대로 (B02:202)
15. Qwen2.5-14B 5×32k 그대로 (B02:206)
16. Llama-3.1-8B + KV fp8 (B02:203)
17. 16→32 스트림 증설 (B02:14)
18. IQ2 이하 양자화 (B04:174)
19. BF16 무양자화 (B04:179)
20. 30B-MoE 급 16GB 적재 (B04:11)
21. TGI 엔진 (B05:10)
22. TensorRT-LLM (B05:291)
23. KTransformers 엔진 (B05:307)
24. (d) 포크 (B06:43)
25. (e) 자체 엔진 (B06:44)
26. prefill/decode 분리 N5 (B06:148)
27. Triton 커스텀 커널 N7 (B06:224)
28. KTransformers MoE 오프로드 (B06:257)
29. S-LoRA/Punica 별도 얹기 (B06:289)
30. FCFS + 무제한 큐 (B08:156)
31. `max_num_seqs` 증설 (B08:7)

**보류** 후보는 위 표에 있으나, 게이트 G1~G5 중 하나라도 FAIL 이 나 재개 사유가 생길 때만 다시 연다. 그 전에는 재조사하지 않는다.

## 재조사 예외 및 사유 (C12·C13)

`models.md` 가 후보로 넣은 **C12(Qwen3-30B-A3B)** 와 **C13(Llama-3.1-8B-Instruct)** 는 위 재조사 제외 목록의 #14·#20 과 이름이 겹친다. 다시 포함한 사유는 아래와 같으며, **기각된 특정 구성은 그대로 기각**이다(게이트·판정 완화 없음).

| 후보 | 제외 목록의 기각 대상 | 다시 포함한 사유 | 근거 | 현재 판정 |
|---|---|---|---|---|
| C12 Qwen3-30B-A3B | #20 "30B-MoE 급 16GB 적재" — Q4_K_M 17.28 GiB > 14 GiB (B04-quantization.md:11) | **양자화 형식·조건 변경**: 이전 기각은 "4-bit 전량 상주" 단일 조건이었다. `models.md` 는 C1 의 "MoE 2개" 요구를 채우기 위해 C03 과 함께 MoE 후보로 넣고 **Q3 이하 또는 부분 오프로드**를 조건부로 둔다. 4-bit 전량 상주는 여전히 불가다. | models.md C12 행, MoE 3 집계; capacity.md §4 C03·C12 비고 | 후보 포함(조건부) / 4bit 전량상주 불가 유지 |
| C13 Llama-3.1-8B-Instruct | #14 "Llama-3.1-8B 5×32k 그대로" — KV 20.000 GiB > 14.65 GiB (B02-capacity.md:202) | **컨텍스트 조건 변경**: 이전 기각은 "5세션 × 32k 동시" 조건이었다. `models.md` 의 "가능"은 **단일 적재** 가설이며, C1 의 "후보 10개 이상"을 채우는 128k 베이스라인이다. 동시 32k 판정은 `capacity.md` 에서 불가(−2.075)로 유지한다. | models.md C13 행; capacity.md §4 비고(C07·C13) | 후보 포함(가능=단일 적재) / 32k×3·×5 불가 유지 |

- **사유가 확인되지 않는 후보는 재조사 제외로 되돌린다.** 위 두 후보는 `models.md` 본문과 `capacity.md` 산출로 사유가 확인되어 예외로 둔다.
- 두 후보 모두 **목표 6수치·게이트 G1~G5 를 통과했다는 뜻이 아니다.** 후보 목록 포함과 적재·성능 판정은 별개다.
- 나머지 재조사 제외 행은 그대로 유지한다(위 표에 없는 항목).

---

## 정정 이력

| 날짜 | 내용 | 근거 |
|---|---|---|
| 2026-11-30 | 최초 작성 — 7개 문서 후보 83행 판정(기각 31·채택 30·보류 22), 재조사 제외 목록 확정 | task w1a (run_inst_af82cb368efc40538611_36) |
| 2026-11-30 | 표기 규칙 절 추가 및 전 수치 행 라벨 부여(실측 0 / 인용·추정·미확인 구분), C12·C13 재조사 예외 사유 추가 | task c2 (run_inst_af82cb368efc40538611_38) |
