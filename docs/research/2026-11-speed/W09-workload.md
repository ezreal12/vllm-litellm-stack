# W09 · 우리 실제 워크로드 4종 정의와 최적화 유효성 판정

- 조사일 2026-11-28 · 접근일 2026-11-28 (모든 출처 동일)
- 증거 ID: **E141~E153** (공식 문서 6 · GitHub 4 · arXiv 3). 범위 E141~E155 중 13건 사용.
- 대상 스택: vLLM 0.11.0 · Qwen/Qwen2.5-7B-Instruct-AWQ · 32k ctx · 5 slots · RTX 5060 Ti 16GB · Windows 11 + WSL2 · GPU_MEM_UTIL 0.90 · `--max-num-batched-tokens 2048`
- baseline(부모 제공): TTFT 21,300 ms(실측, CANON L-06), 단일 스트림 약 60 tok/s(인용, CANON TP-01; 정의·조건 미표기), 5동시 합산 59.2 tok/s(미측정, CANON TP-08), 5동시 24k 합산 27.31 tok/s(실측, CANON TP-06)·2k 28.89(CANON TP-07). 구 29.6~34.9는 V11 문서 기재값
- 자체 실측 참조: `infra/PHASE3-RESULT.md`(이하 P3), `.opencode/state/verifier-team-p23-r3/verify-11.md`(V11), `verify-12.md`(V12). 인용은 `P3:행` 형식.

## 읽은 실측값 (이 문서가 쓰는 숫자의 출처)

| 값 | 수치 | 출처 |
|---|---|---|
| KV 캐시 총량 | 164,880 tokens (8.81 GiB) | P3:15-16 |
| 32,768 토큰 동시성 | 5.03x | P3:17 |
| 모델 로딩 | 5.2036 GiB | P3:13 |
| VRAM 실측 / P10 한도 | 15,739 MiB / 16,000 MiB | P3:38, P3:261 |
| prefill 단독 / 5동시 | 약 2,500 tok/s / 약 1,100 tok/s | P3:150, P3:159 |
| 프롬프트 길이별 응답 (2,039 / 8,039 / 16,039 tok) | 739 / 3,048 / 6,354 ms | P3:146-148 |
| 유휴 5s / 35s / 125s 후 응답 | 126 / 253 / 21,259 ms | P3:134-137 |
| 24k × 5스트림 TTFT p50 | 27,301 ms | P3:47 |
| 24k × 5스트림 ITL p50 / 합산 | 25.63 ms / 27.31 tok/s | P3:48-50 |
| 5스트림 합산 (2회) | 31.14 / 29.64 tok/s, 스트림 최소 4.73 / 5.36 tok/s | V11:20-21, V11:27-28 |
| 5스트림 ITL p95 (3회) | 27.75 / 28.36 / 27.88 ms | V12:20, V12:22, V12:34 |

**문서 내 불일치 2건 (사실로 쓰지 않고 표시).**
1. P3:154는 "5스트림 24k 측정의 TTFT 21.5초"라고 적지만 P3:47 표는 24k 5스트림 TTFT를 27,301 ms로 적는다. 어느 값이 24k인지 **미확인**. 이 문서는 표 값 27,301 ms와 P3:159의 1,100 tok/s만 쓴다.
2. P3:176은 "VRAM 여유 570 MiB", P3:205는 "VRAM 여유가 61 MiB"라고 적는다. 같은 실측(15,739 / 16,000)에서 나온 두 값이 다르다. **미확인**. 이 문서는 보수적인 61 MiB를 쓴다.

---

## 시나리오 4종 정의

| # | 시나리오 | 입력 | 출력 | 동시성 | 지배 비용 (우리 실측 기준) |
|---|---|---|---|---|---|
| S1 | 긴 시스템 프롬프트 + 짧은 호출 다수 | 8k 시스템 + 200 tok 사용자 | 300 tok | 1~2, 호출 간격 수 초~수 분 | 유휴 콜드 스타트 21.3 s 또는 prefill 3.0 s |
| S2 | 5개 에이전트 동시 장기 실행 | 각 24k, 계속 증가 | 1~2k tok 지속 | 5 | 합산 27.31 tok/s(CANON TP-06, 실측; V11 2회는 31.14/29.64), 스트림당 ITL 25.6 ms |
| S3 | 도구 호출·구조화 출력 반복 | 8k 시스템 + 누적 이력, 호출마다 +500 tok | 50~150 tok JSON | 1~3 | 호출당 prefill(이력 재계산) + JSON 마스크 |
| S4 | 24k 문맥 단일 대화 | 첫 턴 24k, 이후 +500 tok/턴 | 1~2k tok | 1 | 턴당 TTFT (prefill 9.6 s) |
관점: 워크로드, 실측, 운영
행별 관점: S1(워크로드, 실측), S2(워크로드, 실측), S3(워크로드, 운영), S4(워크로드, 실측)

S1·S3·S4는 "프롬프트는 길고 출력은 짧다", S2는 "출력이 길고 5개가 동시에 돈다"로 비용 구조가 정반대다. 아래 판정이 시나리오마다 갈리는 이유가 이것이다.

## 시나리오별 판정 표

| 시나리오 | 지배 지표 | 유효 기법 | 무효 기법 | 근거 |
|---|---|---|---|---|
| **S1** 긴 시스템 프롬프트 + 짧은 호출 다수 | 호출당 end-to-end 지연, 그중 TTFT 비중 72%(유휴 후)~37%(웜) | ① APC(자동 prefix 캐시)로 8k 시스템 프롬프트 재계산 제거 → TTFT 3.05 s → 0.08 s(−97%, 산술) ② 유휴 워밍업 45 s 주기 → 콜드 스타트 21.3 s 제거(−72% e2e) ③ 워밍업을 기동 절차(compose)에 포함 | ① spec decoding — 출력 300 tok는 전체의 37%이고 복사형이 아니다 ② `max-num-seqs` 증설 — 동시성이 1~2다 ③ FP8 KV — KV 압력이 없다(2×8.2k = 10%) ④ 모델 교체 — 근거 수치 없음, VRAM 여유 61 MiB | E141, E142, E152, E145, P3:146-148, P3:134-137 |
| **S2** 5개 에이전트 동시 장기 실행 | 합산 tok/s + 스트림당 ITL p95 | ① `max-num-batched-tokens` 2048→8192: 24k가 12청크→3청크, TTFT 상한 −75%(계산, 미검증; 실측 4096 vs 2048 유의차 없음 CANON L-09) ② FP8 KV: 같은 8.81 GiB가 329,760 tok를 담아 캐시 여유 1,040→165,920 tok(×159.54, 계산, CANON M-04) ③ n-gram spec decode(출력이 컨텍스트를 복사할 때만) | ① `max-num-seqs` 증설 — 단일 60은 문서 표기(TP-01), 5동시 59.2는 미측정(TP-08)이라 −1.3% 비교 성립 안 함. 실측 24k 27.31(TP-06) ② 현재 예산의 APC — 5×32,768 = 163,840/164,880 이라 여유 0.63% ③ 컨텍스트 확대·모델 확대 — 5.03x가 이미 정확히 맞고 VRAM 61 MiB ④ prefill/decode 분리 — GPU 1장 | E143, E151, E142, E147, P3:17, P3:38, V11:20-21 |
| **S3** 도구 호출·구조화 출력 반복 | 호출당 TTFT(누적 이력 prefill) + 토큰당 마스크 비용 | ① APC: 30회 호출의 이력 재계산 186 s → 6 s(−97%, 산술) ② xgrammar 백엔드 고정: outlines 대비 TTFT 4,552 vs 38,533 ms(8.5x), 처리량 0.94 vs 0.22 req/s(4.3x) ③ 스키마에서 `maxLength` 제거: fill 4.17 ms → 0.014 ms(−99.7%) | ① spec decoding — 마스크 fill이 draft 토큰마다 한 번씩 곱해진다 ② 출력 길이 상향 ③ guided decoding을 처리량 기법으로 기대 ④ `max-num-seqs` 증설 | E149, E150, E153, E141 |
| **S4** 24k 문맥 단일 대화 | 턴당 TTFT | ① APC: 턴당 새 500 tok만 prefill → 9.6 s → 0.2 s(−98%, 산술), KV 점유 14.9%라 블록 여유 충분 ② 첫 턴만 `max-num-batched-tokens` 8192: 12→3청크, 상한 −75%(계산, 미검증; 실측 4096 vs 2048 유의차 없음 CANON L-09) | ① spec decoding — 턴당 출력 1~2k는 비중이 있으나 n-gram 복사 조건 미확인 ② FP8 KV — 압력 없음 ③ 슬롯 증설 — 단일 대화 ④ 이 시나리오에 워밍업 상시화 — 대화 중에는 유휴가 없다 | E141, E142, E148, P3:159, P3:147 |

판정 표의 산술은 모두 본 문서 계산이며 출처 수치가 아니다. 근거는 `## 우리 환경 적용성`에 계산식으로 적었다.

---

## 우리 환경 적용성

### 1. 핵심 산술 — APC가 되는 조건과 안 되는 조건

APC는 **full block만** 캐시하고, free queue의 머리(LRU)를 밀어내는 방식으로 동작한다(E142). 즉 캐시는 "지금 어떤 요청도 쓰지 않는 블록"에만 존재할 수 있다. 우리 KV 총량 164,880 tokens(P3:16)에 대입하면:

| 동시 점유 | KV 사용 | 캐시 가능 여유 | APC 판정 |
|---|---|---|---|
| S1: 2 × 8.2k | 16,400 tok (9.9%) | 148,480 tok (90.1%) | **성립** |
| S4: 1 × 24k | 24,576 tok (14.9%) | 140,304 tok (85.1%) | **성립** |
| S2: 5 × 24k | 122,880 tok (74.5%) | 42,000 tok (25.5%) | 조건부 — 24k 이력 1개분(8.5k 여유)만 |
| S2: 5 × 32k | 163,840 tok (99.4%) | **1,040 tok (0.63%)** | **불성립** |
| S2 + FP8 KV: 5 × 32k | 163,840 / 329,760 (49.7%) | 165,920 tok (50.3%) | 성립 |

- FP8 KV 계산: KV 바이트/토큰이 절반이 되면 같은 8.81 GiB가 2배 토큰을 담는다. 164,880 × 2 = 329,760. 5×32,768 = 163,840을 빼면 165,920.
- **결론: APC의 성패는 "켰는가"가 아니라 "동시 요청이 KV를 몇 % 먹는가"로 갈린다.** 같은 APC 설정이 S1·S4에서는 −97~−98%를 만들고 S2(32k 포화)에서는 0에 가깝다.

### 2. 시나리오별 기대 효과 (우리 baseline 대입)

| 시나리오 | 현재 | 기법 적용 후 | 근거·계산 |
|---|---|---|---|
| S1 (유휴 후 1회) | 29.5 s = 콜드 21.3 + prefill 3.05 + decode 5.0 | 5.1 s (−83%) | 21,259 ms(P3:135), 8k prefill 3,048 ms(P3:147), 300/60 tok/s = 5.0 s |
| S1 (웜 상태) | 8.05 s | 5.08 s (−37%) | APC가 prefill 3.05 s 제거, 남는 것은 decode 5.0 s + 0.08 s |
| S2 (24k × 5) | 합산 27.31 tok/s(CANON TP-06, 실측), TTFT p50 27,301 ms(CANON L-02) | TTFT 상한 6.8 s (27.3 × 3/12) — **계산(미검증)** | 12청크 = ⌈24,576/2048⌉, 3청크 = ⌈24,576/8192⌉. 상한이며 실제 단축은 이보다 작고, 실측 4096 vs 2048 유의차 없음(CANON L-09) |
| S3 (30회 호출) | prefill 누적 186 s | 약 6 s (−97%) | 호출 i 이력 = 8,000 + 500i (i=1~30) → 평균 15,500 tok × 0.4 ms = 6.2 s/호출 → 186 s. APC 적용 시 호출당 새 500 tok × 0.4 ms = 0.2 s → 6 s |
| S4 (턴당) | TTFT 9.8 s | 0.2 s (−98%) | 24,576/2,500 tok/s = 9.8 s, 500 × 0.4 ms = 0.2 s |

S3의 186 s는 "호출 수 30회, 호출당 이력 +500 tok"이라는 **가정**에서 나온 값이다. 실제 호출 수·이력 증가율은 미확인이며, 호출이 10회뿐이면 62 s가 된다.

### 3. 왜 S2에서 배칭이 안 먹는가

단일 60 tok/s는 문서 표기(CANON TP-01, 인용), 5동시 59.2는 미측정(TP-08)이라 '−1.3%' 비교는 성립하지 않는다. 정의가 맞는 실측은 5동시 24k 27.31, 2k 28.89 tok/s(CANON TP-06·TP-07)다. decode가 연산이 아니라 메모리 대역폭에 붙어 있다는 가설은 유지하되, 단정하지 않는다 — Splitwise의 측정 결론과 같은 방향이다: "token generation phases do not require the compute capability of the latest GPUs"(E151). prefill은 배칭이 먹는다: 단독 2,500 → 5동시 1,100 tok/s는 요청당 2.3배 느려지지만 합산은 5,500 tok/s로 단독의 2.2배다(P3:150, P3:159).

따라서 S2의 지렛대는 "동시성을 더 올리기"가 아니라 **"prefill을 몇 라운드에 끝내기"**와 **"decode를 줄이기(spec decode)"** 두 개뿐이다. 전자는 `max-num-batched-tokens`(E143), 후자는 n-gram 계열이다.

### 4. 모델 변경 축 판정

| 변경 | 판정 | 이유 (숫자) |
|---|---|---|
| 더 작은 모델(3B급) | **무효(후보 불가)** | 우리 환경에서의 tok/s 근거 수치가 없다. 5동시 5.03x·15,739 MiB(P3:17, P3:38)는 7B AWQ 기준 측정이고, 교체 후 수치는 **미확인**. 수치 없는 후보는 채택하지 않는다 |
| 정밀도 상향(W4A16 → W8A8) | **무효(설계 붕괴)** | 가중치 5.2036 GiB(P3:13)가 약 2배면 KV 가용은 8.81 → 약 4.4 GiB, 32k 슬롯은 5.03x → 약 2.5x. 5슬롯 설계가 성립하지 않는다 |
| FP8 **KV**(모델 아님) | **조건부 유효** | 가중치는 그대로, KV만 절반. S2에서 캐시 여유 ×160. 단 정확도 회귀 미측정(P3에 골든셋 없음) |

### 5. 시나리오별 권고 순서

1. **S1·S3·S4 (짧은 출력, 긴 프롬프트)**: ① 유휴 워밍업 45 s 주기(P3:139의 "35초와 90초 사이" 임계값 근거, `infra/scripts/warmup.py` 이미 존재) → ② APC 유지·확인 → ③ S3은 스키마 `maxLength` 제거. 이 셋은 서로 독립이고 되돌리기 쉽다.
2. **S2 (긴 출력 5동시)**: ① `--max-num-batched-tokens` 4096 → 8192 두 단계(P3:176 권고, VRAM 여유 61 MiB라 OOM 위험 있음) → ② ITL p95를 매 단계 재측정(V12 기준 27.75~28.36 ms, 한계 50 ms) → ③ FP8 KV는 정확도 회귀 측정 후.
3. **공통 금지**: `max-num-seqs` 증설, 모델 확대, 컨텍스트 확대. 셋 다 이득 근거가 없고 VRAM 여유가 61 MiB뿐이다.

---

## 실패·역효과

1. **APC는 5슬롯 포화 상태에서 켜도 이득이 0에 가깝다.** 5×32,768 = 163,840 tokens가 164,880 중 99.4%를 먹어 캐시 여유가 1,040 tokens(0.63%)다. full block만 캐시되고(E142) free queue 머리를 LRU로 밀어내므로, 5개 요청이 번갈아 블록을 요구하면 캐시가 채워지기 전에 축출된다. **우리 환경 실측 히트율은 미확인**이지만 상한이 0.63%라는 산술은 피할 수 없다. "APC를 켰다"를 S2 개선 근거로 쓰면 안 된다.
2. **APC를 켜는 것 자체가 공짜가 아니다.** 캐시 조회·블록 해시 계산이 매 요청에 붙고, vLLM 문서는 SHA256 해시 사용 시 "about 100-200ns per token (~6ms for 50k tokens of context)"의 비용을 명시한다(E142). 24k 문맥이면 약 2.9 ms로 TTFT 9.8 s 대비 0.03%라 무시할 수 있지만, 캐시가 절대 히트하지 않는 S2 포화 상태에서는 순수 손실이다.
3. **동시에 들어온 같은 요청은 서로의 캐시를 못 쓴다.** Anthropic 문서가 명시한다 — "a cache entry only becomes available after the first response starts"(E152). 우리 S1에서 5개 호출이 동시에 뜨면 첫 응답 전까지는 전부 prefill을 다시 한다. "공유 시스템 프롬프트니까 캐시가 알아서 된다"는 가정은 요청이 시간적으로 순차일 때만 성립한다.
4. **`max-num-batched-tokens` 상향은 ITL을 담보로 TTFT를 산다.** 공식 문서가 "Smaller values (e.g., 2048) achieve better inter-token latency (ITL) because there are fewer prefills slowing down decodes"(E143)라고 못박는다. 우리 ITL p95는 27.75~28.36 ms(V12)로 한계 50 ms 대비 여유가 43%뿐이다. 8192로 올렸을 때 ITL이 1.8배만 나빠져도 50 ms를 넘는다. **두 지표를 같은 회차에 기록해야 한다.**
5. **speculative decoding + 구조화 출력은 곱해서 나빠진다.** xgrammar 이슈가 실측으로 적는다 — `maxLength`가 걸린 스키마에서 fill 1회가 55 ms까지 가고, "further multiplied by speculative decoding (one fill per draft token)"(E149). 우리 decode는 16.7 ms/token이므로 55 ms fill 하나만 붙어도 토큰당 3.3배가 된다. S3에서 spec decode를 먼저 켜는 순서는 금지다.
6. **JSON 스키마의 `maxLength` 하나가 마스크를 300배 느리게 만든다.** 같은 이슈 실측: `maxLength` 있을 때 273토큰 fill 총 1,130 ms(p50 4.17 ms), 없을 때 4 ms(p50 0.014 ms)(E149). 파일 쓰기 도구의 `content` 필드처럼 긴 문자열 인자에 `maxLength`를 다는 것이 흔한데, 우리 워크로드가 정확히 그 모양이다. 우리 CPU에서도 55 ms가 유지되는지는 **미확인**이나, 스키마에서 지우는 것은 비용 0이다.
7. **구조화 출력 백엔드 `auto`는 성능을 보장하지 않는다.** 기본값이 "`auto`, which will try to choose an appropriate backend based on the details of the request"(E153)다. 같은 vLLM에서 xgrammar와 outlines의 TTFT가 4,552 vs 38,533 ms로 8.5배 벌어진 실측이 있다(E150). 백엔드를 명시하지 않으면 8.5배를 운에 맡기는 셈이다.
8. **"vLLM 워밍업/재컴파일 때문"이라는 진단은 틀렸다.** 공식 문서가 "No requests will trigger new compilations"(E144)라고 보장한다. 즉 유휴 90초 후의 21.3초(P3:137)는 컴파일이 아니라 다른 원인이다. 워밍업 요청으로 회피되는 것은 맞지만(E145: 첫 추론 5.69 → 0.96 → 0.50 s, 워밍업 1회 4.06 s 후 실제 첫 요청 0.97 s), 원인을 컴파일로 오진하면 `--enforce-eager` 같은 잘못된 처방으로 간다. `--enforce-eager`는 "at the cost of steady-state decode performance"이므로 decode가 지배하는 S2에서 손해다.
9. **콜드 스타트 워밍업 주기를 잘못 잡으면 비용만 낸다.** 우리 임계값은 35초와 90초 사이(P3:139)다. 45초 주기는 안전하지만 120초 주기면 호출마다 21.3초를 다시 낸다. 반대로 S4(연속 대화)처럼 유휴가 없는 시나리오에서는 워밍업이 순수 낭비다.
10. **prefill 8192 상향의 OOM 위험은 문서로 해소되지 않는다.** P3:176은 여유 570 MiB, P3:205는 61 MiB라고 서로 다르게 적는다. 어느 쪽이든 activation 스파이크를 감당할 근거가 없다. 4096 → 8192 두 단계로 올리고 각 단계 기동 성공을 확인하는 것 외에 안전한 방법이 **미확인**이다.

### 확인하지 못한 것 (사실로 쓰지 않음)

- 유휴 후 21.3초의 정확한 원인(GPU 절전 진입 vs 그 외). P3:86이 "아직 분리하지 못했다"고 적는다. 컴파일이 아니라는 것만 E144로 배제된다.
- 우리 환경의 APC 실제 히트율·축출 빈도. 상한 산술(0.63%)만 확보.
- `max-num-batched-tokens 8192`에서의 실제 TTFT·ITL·OOM.
- FP8 KV의 우리 골든셋 정확도 영향.
- xgrammar `maxLength` 55 ms/fill이 우리 CPU에서도 유지되는지(마스크는 CPU 작업).
- S3의 실제 호출 수·이력 증가율. 30회·+500 tok은 가정이다.
- n-gram spec decode가 우리 출력에서 히트하는지(복사 비율 미측정).

## 출처

7필드 순서: 유형 · 제목 · 저자/소유자 · 게시일 또는 commit hash · 접근일 · URL · 인용 1줄.

**E141** · 유형: 공식 문서 (vLLM v0.11.0, Automatic Prefix Caching) · 제목: Automatic Prefix Caching — Introduction / Example workloads / Limits · 저자/소유자: vLLM project · 게시일: 2025-08-07 (페이지 표기) · 접근일: 2026-11-28 · URL: https://docs.vllm.ai/en/v0.11.0/features/automatic_prefix_caching.html · 인용: "APC only reduces the time of processing the queries (the prefilling phase) and does not reduce the time of generating new tokens (the decoding phase)."

**E142** · 유형: 공식 문서 (vLLM v0.11.0, 설계 문서) · 제목: Automatic Prefix Caching — Data Structure / Free / Eviction (LRU) · 저자/소유자: vLLM project · 게시일: 2025-07-30 (페이지 표기) · 접근일: 2026-11-28 · URL: https://docs.vllm.ai/en/v0.11.0/design/prefix_caching.html · 인용: "We only cache full blocks."

**E143** · 유형: 공식 문서 (vLLM v0.11.0, Optimization and Tuning) · 제목: Optimization and Tuning — Performance Tuning with Chunked Prefill · 저자/소유자: vLLM project · 게시일: 2025-09-26 (페이지 표기) · 접근일: 2026-11-28 · URL: https://docs.vllm.ai/en/v0.11.0/configuration/optimization.html · 인용: "Smaller values (e.g., 2048) achieve better inter-token latency (ITL) because there are fewer prefills slowing down decodes."

**E144** · 유형: 공식 문서 (vLLM, stable, torch.compile design) · 제목: torch.compile integration — Compilation Cache · 저자/소유자: vLLM project · 게시일: 페이지 표기 없음 (stable 브랜치, 2026-11-28 열람) · 접근일: 2026-11-28 · URL: https://docs.vllm.ai/en/stable/design/torch_compile/ · 인용: "No requests will trigger new compilations."

**E145** · 유형: GitHub issue · 제목: [Bug]: Performance Analysis: Significant Latency on First Inference due to Engine Warm-up (torch.compile & Graph Capture) (#23787) · 저자/소유자: Flink-ddd (vllm-project/vllm) · 게시일: 2025-08-28 (created) · 접근일: 2026-11-28 · URL: https://github.com/vllm-project/vllm/issues/23787 · 인용: "This experiment proves that the majority of the first-inference latency can be \"paid upfront\" by a warm-up call, which triggers the torch.compile and graph capture processes."

**E146** · 유형: GitHub PR (merged) · 제목: [fix][torch.compile] Fix cold-start compilation time increase by adding kv cache update to splitting ops (#33441) · 저자/소유자: ProExpertProg (vllm-project/vllm) · merge commit: 15f40b20aadf27af43bdae38bf4644b82e21634f (2026-01-31) · 접근일: 2026-11-28 · URL: https://github.com/vllm-project/vllm/pull/33441 · 인용: "cold start: 43.12s / 102.79s · warm start: 7.25s / 66.34s"

**E147** · 유형: arXiv preprint (FAST '25) · 제목: Mooncake: A KVCache-centric Disaggregated Architecture for LLM Serving · 저자: Ruoyu Qin, Zheming Li, Weiran He, Mingxing Zhang, Yongwei Wu, Weimin Zheng, Xinran Xu · 게시일: 2024-06-24 (v1) / 2026-10-08 (v5) · 접근일: 2026-11-28 · URL: https://arxiv.org/abs/2407.00079 · 인용: "Mooncake's innovative architecture enables Kimi to handle 75% more requests."

**E148** · 유형: arXiv preprint (EuroSys '25) · 제목: CacheBlend: Fast Large Language Model Serving for RAG with Cached Knowledge Fusion · 저자: Jiayi Yao, Hanchen Li, Yuhan Liu, Siddhant Ray, Yihua Cheng, Qizheng Zhang, Kuntai Du, Shan Lu, Junchen Jiang · 게시일: 2024-05-26 (v1) / 2025-04-03 (v3) · 접근일: 2026-11-28 · URL: https://arxiv.org/abs/2405.16444 · 인용: "CacheBlend reduces time-to-first-token (TTFT) by 2.2-3.3x and increases the inference throughput by 2.8-5x from full KV recompute"

**E149** · 유형: GitHub issue · 제목: [Bug] [Perf] String `maxLength` in a JSON schema makes `fill_next_token_bitmask` ~300x slower (#852) · 저자/소유자: izhuhaoran (mlc-ai/xgrammar) · 게시일: 2026-08-20 (created) · 접근일: 2026-11-28 · URL: https://github.com/mlc-ai/xgrammar/issues/852 · 인용: "~300x per fill with this minimal schema." (같은 본문: "the per-fill cost reaches ~55ms" / "further multiplied by speculative decoding (one fill per draft token)")

**E150** · 유형: GitHub PR (merged) · 제목: [Core][Performance] Add XGrammar support for guided decoding and set it as default (#10785) · 저자/소유자: aarnphm (vllm-project/vllm) · merge commit: 9323a3153b20d4a2ca7ac04a2784609d6ce656e0 (2024-12-03) · 접근일: 2026-11-28 · URL: https://github.com/vllm-project/vllm/pull/10785 · 인용: "Throughput: 0.94 requests/s, 1022.46 total tokens/s, 480.27 output tokens/s" (비교: outlines "Throughput: 0.22 requests/s, 241.22 total tokens/s", TTFT mean 4,552.2 vs 38,533.1 ms)

**E151** · 유형: arXiv preprint (ISCA '24) · 제목: Splitwise: Efficient generative LLM inference using phase splitting · 저자: Pratyush Patel, Esha Choukse, Chaojie Zhang, Aashaka Shah, Íñigo Goiri, Saeed Maleki, Ricardo Bianchini · 게시일: 2023-11-30 (v1) / 2024-05-20 (v2) · 접근일: 2026-11-28 · URL: https://arxiv.org/abs/2311.18677 · 인용: "token generation phases do not require the compute capability of the latest GPUs"

**E152** · 유형: 공식 문서 (Anthropic, Prompt caching) · 제목: Prompt caching — Cache limitations · 저자/소유자: Anthropic · 게시일: 페이지 표기 없음 (2026-11-28 열람, `anthropic-version: 2026-10-21` 예제 포함) · 접근일: 2026-11-28 · URL: https://platform.claude.com/docs/en/build-with-claude/prompt-caching · 인용: "For concurrent requests, note that a cache entry only becomes available after the first response starts."

**E153** · 유형: 공식 문서 (vLLM v0.11.0, Structured Outputs) · 제목: Structured Outputs — Online Serving (backend 선택) · 저자/소유자: vLLM project · 게시일: 2025-09-25 (페이지 표기) · 접근일: 2026-11-28 · URL: https://docs.vllm.ai/en/v0.11.0/features/structured_outputs.html · 인용: "The default backend is `auto`, which will try to choose an appropriate backend based on the details of the request."

---

## 정정 이력

| 날짜 | 이전값 → 새값 | 근거 |
|---|---|---|
| 2026-11-28 | baseline 라벨: 60=TP-01(인용), 59.2=TP-08(미측정), 24k=TP-06(27.31 실측). 구 29.6~34.9는 V11 문서 기재값(자체 표 22행의 31.14/29.64와도 불일치) | CANON §1, W09:21-22 |
| 2026-11-28 | S2 처리량 "29.6~34.9" → "27.31 tok/s(TP-06 실측)" | CANON TP-06 |
| 2026-11-28 | "5동시 59.2 vs 단일 60 = −1.3%" → "정의가 달라 비교 성립 안 함" | CANON TP-01·TP-06·TP-08 |
| 2026-11-28 | batched-tokens "−75%(산술)" → "계산(미검증)", 실측 4096 vs 2048 유의차 없음 병기 | CANON L-09, JOURNAL:215-223 |
| 2026-11-28 | "×160" → "×159.54" | CANON M-04 |
