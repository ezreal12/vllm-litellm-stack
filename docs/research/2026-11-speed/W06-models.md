# W06 — 코딩 특화 모델 후보와 경량화(증류·프루닝) 조사

- 작성일: 2026-11-28
- 범위: 코딩 특화 모델 9종(Qwen2.5-Coder 7B/3B/1.5B, DeepSeek-Coder-V2-Lite, Codestral-22B, StarCoder2-15B, Gemma-2-9B, Phi-3.5-mini, Llama-3.2-3B) + 경량화(증류 1.5~3B, 프루닝 SparseGPT·Wanda)
- 우리 환경: vLLM 0.11.0 / Qwen2.5-7B-Instruct-AWQ / 32k ctx / 5 slots / RTX 5060 Ti 16GB / Windows 11 + WSL2 / `GPU_MEM_UTIL=0.90`(=14.4 GiB 예산)
- 우리 baseline: TTFT 21,300 ms(실측, CANON L-06), 단일 스트림 약 60 tok/s(인용, CANON TP-01; 정의·조건 미표기), 5동시 합산 59.2 tok/s(미측정, CANON TP-08), 5동시 24k 합산 27.31 tok/s(실측, CANON TP-06)·2k 28.89(CANON TP-07). 구 29.6~34.9는 V11 문서 기재값
- 근거: E091~E110 (20건). 1차 자료(arXiv 원문·HF model card·공식 config·HF Hub API·GitHub 원본)만 인용했다. 인용문은 원문 그대로 두었다. 확인하지 못한 값은 **미확인**으로 표시했다.

---

## 요약

**1. 코드 품질 대비 속도에서 이기는 후보는 Qwen2.5-Coder-3B-Instruct 하나다.** 7B 대비 HumanEval+ -4.3%(84.1→80.5), MBPP+ -13.0%(71.7→62.4)로 손실이 작은 반면, 파라미터가 2.46x 작아 디코드 상한이 약 2.5x다. 대신 LiveCodeBench는 -40.7%(18.2→10.8)로 무너진다(E098).

**2. 16GB에서 5슬롯×32k를 실제로 막는 것은 파라미터 수가 아니라 KV 캐시다.** Phi-3.5-mini는 3.82B인데 KV가 384 KiB/token(MHA 32 KV head)이라 5×32k에 60 GiB가 필요하고(E097 config), Gemma-2-9B는 8k 컨텍스트 모델이라 32k 자체가 불가능하다(E100). 반대로 Qwen2.5-Coder 3B/1.5B는 KV head가 2개뿐이어서 7.3/5.2 GiB로 넉넉히 들어간다(E092, E093).

**3. 증류·프루닝은 "같은 품질의 작은 모델"을 주지 않는다.** Llama-3.2-3B는 8B/70B 로짓 증류 + 프루닝 산물인데 HumanEval이 8B 대비 -28.1%다(E109, E110). Wanda 50% 프루닝은 LLaMA-7B 퍼플렉서티를 +27.8% 올리고 지연을 -19.6%(1.24x) 줄인다(E101) — 다만 이 1.24x는 논문 자체 sparse 커널 측정이고, 우리 vLLM 스택에서의 이득은 **미확인**이다.

---

## 모델 후보 표

벤치점수는 EvalPlus 계열 **HE+ / MBPP+** 와 **LiveCodeBench(v3 기준)** 를 우선 적었다. `HE`/`MBPP`만 있는 행은 그 벤치만 공개된 모델이다. 예상 tok/s는 **추정**이며 계산법은 §우리 환경 적용성 말미에 적었다.

| 모델 | 크기 | 벤치점수 | 4bit 변형 | 16GB | 예상 tok/s | 판정 |
|---|---|---|---|---|---|---|
| **Qwen2.5-Coder-7B-Instruct** | 7.61B (28L·4KV) | HE+ 84.1 / MBPP+ 71.7 / LCB 18.2 (E098) | ✅ 공식 AWQ (E106) | ✅ 12.8 GiB (우리 실측 기준선) | 60 (실측) | **기준선 유지** — 품질 최상, 속도 최하 |
| **Qwen2.5-Coder-3B-Instruct** | 3.09B (36L·2KV) | HE+ 80.5 / MBPP+ 62.4 / LCB 10.8 (E098) | ✅ 공식 AWQ (E107) | ✅ 7.3 GiB | ~148 (추정) | **교체 1순위** — 2.46x, HE+ -4.3% |
| **Qwen2.5-Coder-1.5B-Instruct** | 1.54B (28L·2KV) | HE+ 66.5 / MBPP+ 59.4 / LCB 6.1 (E098) | ✅ 공식 AWQ (E108) | ✅ 5.2 GiB | ~297 (추정) | **보조** — 4.94x, HE+ -20.9%, LCB -66.5% |
| **DeepSeek-Coder-V2-Lite-Instruct** | 16B 총/2.4B 활성 (27L·MLA) | HE+ 75.6 / MBPP+ 70.4 / LCB 16.3 (E098) | △ 커뮤니티 AWQ (E108) | △ 13.2 GiB (여유 1.2 GiB) | ~190 상한 (추정) | **조건부** — HE+ -10.1%에 3.17x 상한, 메모리 빠듯 |
| **Codestral-22B-v0.1** | 22B | HE+ 73.2 / MBPP+ 62.2 / LCB 22.6 (E098) | △ 커뮤니티 AWQ (E108) | ❌ 가중치 11.7 GiB + KV 여유 없음 | ~21 (추정) | **탈락** — 메모리, MNPL 라이선스(E095) |
| **StarCoder2-15B-Instruct-v0.1** | 15B (40L·4KV, sw 4,096) | HE+ 60.4 / MBPP+ 65.1 / LCB 12.1 (E098) | △ 커뮤니티 AWQ (E108) | △ 9.6 GiB이나 ctx 16,384 한계(E096) | ~30 (추정) | **탈락** — 32k 미지원, HE+ -28.2% |
| **Gemma-2-9B-IT** | 9.24B (42L·8KV·256) | HE 61.0 / MBPP 69.3 (MS 측정, E097) | △ 커뮤니티 AWQ (E108) | ❌ KV 5×32k ≈ 30 GiB, 8k 모델(E100) | ~49 (추정) | **탈락** — 컨텍스트·KV |
| **Phi-3.5-mini-instruct** | 3.82B (32L·32KV) | HE 62.8 / MBPP 69.6 (E097) | △ 커뮤니티 AWQ (E108) | ❌ KV 384 KiB/token → 60 GiB | ~120 (추정) | **탈락** — 작은데 KV 폭발 |
| **Llama-3.2-3B-Instruct** | 3.21B | HE 50.0 / HE+ 45.7 / MBPP 57.1 / LCB 13.2 (E110) | △ 커뮤니티 AWQ (E108) | △ 가중치 1.7 GiB, 32k×5 KV **미확인** | ~142 (추정) | **탈락** — 7B 대비 HE -43.4% |
관점: 실측, 워크로드, 경제성
행별 관점: Qwen2.5-Coder-7B(실측, 워크로드), Qwen2.5-Coder-3B(실측, 경제성), Qwen2.5-Coder-1.5B(실측, 경제성), DeepSeek-Coder-V2-Lite(구현, 경제성), Codestral-22B(실패, 경제성), StarCoder2-15B(실패, 워크로드), Gemma-2-9B(실패, 워크로드), Phi-3.5-mini(실패, 워크로드), Llama-3.2-3B(실패, 워크로드)

표 읽는 법:
- `✅` = 공식 배포 또는 우리 환경 실측, `△` = 커뮤니티 변형/계산상 간신히, `❌` = 불가.
- LCB는 **v3** 값이다. v1(2024-09)은 7B 37.6, DS-V2-Lite 24.3이었고 v3에서 18.2/16.3으로 바뀌었다(E098). 같은 표 안의 값끼리만 비교해야 한다.
- Gemma-2-9B와 Phi-3.5-mini의 HE/MBPP는 Microsoft가 자사 파이프라인으로 측정해 공개한 값이다(E097). Gemma 2 원 논문의 pretrained 9B는 HumanEval 40.2 / MBPP 52.4다(E100).

---

## 우리 환경 적용성

### 1) 16GB·5슬롯×32k를 가르는 것은 KV 캐시다

KV 바이트/토큰 = `L × H_kv × d_head × 2(K,V) × 2 B`. 5슬롯×32,768 = 163,840 토큰을 곱해 5슬롯 합계를 냈다. 4bit 가중치는 `params × 0.53 B`(AWQ 4bit + scale, 우리 7.61B 기준선이 약 4.0 GiB인 것과 일치)로 계산했다.

| 모델 | KV/token | 5×32k KV | 4bit 가중치 | 합계 | 판정 |
|---|---|---|---|---|---|
| Qwen2.5-Coder-7B | 56 KiB | 8.75 GiB | 4.0 GiB | 12.8 GiB | ✅ (우리 실측 8.81 GiB와 일치) |
| Qwen2.5-Coder-3B | 36 KiB | 5.63 GiB | 1.64 GiB | 7.3 GiB | ✅ |
| Qwen2.5-Coder-1.5B | 28 KiB | 4.38 GiB | 0.82 GiB | 5.2 GiB | ✅ |
| DeepSeek-Coder-V2-Lite (MLA) | 30.4 KiB | 4.75 GiB | 8.48 GiB | 13.2 GiB | △ (예산 14.4 GiB) |
| StarCoder2-15B (sw 4,096) | 80 KiB, 4,096에서 절단 | 1.60 GiB | 7.95 GiB | 9.6 GiB | ✅ 메모리, ❌ 컨텍스트 |
| Gemma-2-9B (global 21층) | 168 KiB(global)+국소 | ≈30 GiB | 4.90 GiB | ≈35 GiB | ❌ |
| Phi-3.5-mini (32 KV head) | 384 KiB | 60 GiB | 2.02 GiB | 62 GiB | ❌ |
| Llama-3.2-3B | **미확인**(config 게이트) | — | 1.70 GiB | — | △ |

이 표가 말하는 것: **작은 모델이 우리 스펙에 잘 맞는다는 보장이 없다.** Phi-3.5-mini는 3.82B지만 MHA(32 KV head)라 7B보다 KV가 6.9x 크다. 32k×5를 유지하려면 "KV head 수가 적은 모델"(Qwen2.5 계열 2~4개) 또는 "sliding window/MLA"가 필수다.

주의: TTFT 21,300 ms는 모델 교체로 줄지 않는다. W02 조사에서 이 값은 (a) 유휴 90초 이상 뒤 콜드 성분 약 21.3초(CANON L-07)와 (b) 길이 비례 prefill 0.4 ms/토큰(CANON TP-04)이 겹친 값으로 정리됐다. 아래 속도 논의는 **디코드 tok/s와 적재 가능성**에 대한 것이다.

### 2) 후보별 적용성

- **Qwen2.5-Coder-3B-Instruct — 유일한 실질 교체 후보.** 36층·KV 2 head(E092)라 7.3 GiB로 들어간다. 디코드 상한은 `60 × 7.61/3.09 = 148 tok/s`, 즉 2.46x. HumanEval+ 손실은 -4.3%뿐이지만 MBPP+ -13.0%, LCB -40.7%다(E098). **함수 단위 생성·자동완성은 3B, 다단계 코드 수정·경쟁형 문제는 7B**로 나누는 것이 근거에 맞다.
- **Qwen2.5-Coder-1.5B-Instruct — 처리량용.** 4.94x 상한이나 HE+ -20.9%, LCB -66.5%(E098). 분류·요약·짧은 스니펫에는 쓸 수 있고, 코드 생성 품질 대체는 아니다.
- **DeepSeek-Coder-V2-Lite — 이론상 가장 균형적.** 16B 총량이지만 활성 2.4B(E094)라 디코드 상한이 190 tok/s다. 다만 4bit 가중치가 8.48 GiB로 커서 KV 4.75 GiB와 합치면 13.2 GiB — CUDA graph·activations를 넣으면 14.4 GiB 예산을 넘길 수 있다. 공식 AWQ가 없고 커뮤니티 변형만 있다(E108). **1순위 아님, 2순위 실험 대상.**
- **Codestral-22B — 품질은 좋지만 우리 환경 밖.** LCB 22.6으로 7B(18.2)보다 +24.2% 높다(E098). 그러나 4bit 가중치만 11.7 GiB라 32k×5 KV를 넣을 공간이 없고, 라이선스가 MNPL-0.1(E095)이라 상업적 운영에도 제약이 있다.
- **StarCoder2-15B — 컨텍스트에서 탈락.** `max_position_embeddings 16384`, sliding window 4,096(E096). 우리 32k 요구를 만족하지 못하고 HE+도 60.4(-28.2%)다.
- **Gemma-2-9B / Phi-3.5-mini / Llama-3.2-3B — 품질 또는 구조에서 탈락.** Gemma 2는 8k 모델(E100), Phi-3.5는 KV 384 KiB/token(E097 config), Llama-3.2-3B는 HE 50.0(E110)이다.

### 3) 경량화 A — 증류 1.5~3B의 품질 손실과 속도 이득

증류의 실증 사례는 Llama 3.2다. Meta는 1B/3B 사전학습에 8B/70B 로짓을 넣고, 프루닝 후 증류로 성능을 복구했다고 밝힌다(E109). 그 결과는:

| 비교 | HumanEval | HumanEval+ | LiveCodeBench | 속도 |
|---|---|---|---|---|
| Llama-3.2-3B-Instruct | 50.0 | 45.7 | 13.2 | 2.49x (8B/3.21B) |
| Llama-3.1-8B-Instruct | 69.5 | 62.8 | 19.2 | 1.00x |
| 차이 | **-28.1%** | -27.2% | **-31.3%** | |

수치는 E110(Llama-3.2-3B), E110의 같은 표(Llama-3.1-8B)에서 가져왔다. 즉 **증류 3B는 "8B의 70% 품질을 2.5x 속도로"** 준다. 같은 방식으로 Qwen 7B→3B는 HE+의 95.7%를 2.46x로 준다(E098) — 이쪽이 증류 효율이 더 좋은 사례다.

실무 판단:
- 1.5B(4.94x)는 LCB -66.5%로 **에이전트형 코드 수정에는 부적합**하다.
- 3B(2.46x)는 HE+ 기준 -4.3%라 **생성 태스크 교체는 가능**, LCB 기준 -40.7%라 **추론형 태스크 교체는 위험**하다.
- 4bit 양자화 자체의 품질 손실은 작다. Qwen 공식 AWQ 평가(32B)에서 HE 92.7→92.1(-0.6%), MBPP+ 75.1→75.1(0%), LCB 31.4→31.7(+1.0%)이다(E099). 단 이 수치는 32B만 공개됐고 3B/7B AWQ의 공식 벤치는 **미확인**이다.

### 4) 경량화 B — 프루닝(SparseGPT, Wanda)의 7B 적용

- **Wanda (LLaMA-7B, 비구조 50%)**: WikiText 퍼플렉서티 5.68→7.26(**+27.8%**), zero-shot 평균 59.99→54.21(**-9.6%**), 동일 조건 magnitude 프루닝은 17.29로 붕괴(E101). 지연은 312 ms→251 ms(**-19.6%, 1.24x**)로 측정됐다(E101).
- **Wanda (2:4 구조 50%)**: zero-shot 48.53(**-19.1%**), LoRA 12시간 파인튜닝으로 54.46까지 복구(-9.2%)(E101).
- **SparseGPT**: 재학습 없이 50% 희소화를 "minimal loss of accuracy"로 달성했다고 보고한다(E102). 7B에서는 2:4 구조 희소화에서 Wanda보다 우수하다(E101: "On smaller models (e.g., 7B), SparseGPT outperforms Wanda on 2:4 sparsity.").
- **우리 환경 판정**: ① 비구조 희소화는 dense 가중치를 줄이지 않아 16GB 적재 문제를 풀지 못한다. ② 1.24x 지연 이득은 논문 자체 sparse 커널 측정이고, vLLM 0.11.0에서 sparse matmul 지원 여부는 1차 자료로 확인하지 못했다(**미확인**). ③ 7B에서 -9.6%(비구조)~-19.1%(2:4) 품질 손실은 3B로 내려가는 손실(-4.3% HE+)보다 크다. **따라서 프루닝은 이번 교체 후보가 아니다.**

### 5) 예상 tok/s 계산법 (추정)

디코드는 메모리 대역폭에 붙으므로, 같은 GPU·같은 4bit에서 `tok/s ≈ 60 × (7.61 / P_eff)`로 스케일했다. 60 tok/s는 문서 표기값이다(CANON TP-01, 인용; decode/end-to-end·조건 미표기).

| 모델 | P_eff | 계산 | 추정 |
|---|---|---|---|
| Qwen2.5-Coder-7B | 7.61B | 기준 | 60 (실측) |
| Qwen2.5-Coder-3B | 3.09B | 60×7.61/3.09 | ~148 |
| Qwen2.5-Coder-1.5B | 1.54B | 60×7.61/1.54 | ~297 |
| DeepSeek-Coder-V2-Lite | 2.4B 활성 | 60×7.61/2.4 | ~190 (MoE 오버헤드 미반영 상한) |
| Codestral-22B | 22B | 60×7.61/22 | ~21 |
| StarCoder2-15B | 15B | 60×7.61/15 | ~30 |
| Gemma-2-9B | 9.24B | 60×7.61/9.24 | ~49 |
| Phi-3.5-mini | 3.82B | 60×7.61/3.82 | ~120 |
| Llama-3.2-3B | 3.21B | 60×7.61/3.21 | ~142 |

이 값들은 **KV 읽기·스케줄러 오버헤드·MoE 라우팅을 뺀 상한**이다. 5동시 합산 처리량은 스케줄러·배치 구성에 좌우되므로 모델별로 제시하지 않는다(**미확인**).

---

## 실패·역효과

1. **HumanEval 계열 수치는 과대평가된다.** EvalPlus는 HumanEval+가 기존에 잡지 못한 오답을 잡아 pass@k를 최대 19.3~28.9% 떨어뜨린다고 보고한다(E103). 3B의 HE 84.1을 "7B의 95%"로 읽으면 안 되고, 같은 표의 HE+ 80.5와 LCB 10.8을 같이 봐야 한다(E098).

2. **LiveCodeBench는 버전에 따라 값이 크게 바뀐다.** Qwen 7B는 v1 37.6 → v3 18.2, DS-V2-Lite는 24.3 → 16.3이다(E098). 서로 다른 논문·다른 LCB 구간의 수치를 섞으면 순위가 뒤집힌다.

3. **작은 모델일수록 KV가 작다는 가정은 틀린다.** Phi-3.5-mini는 3.82B인데 KV 384 KiB/token(32 KV head)으로 7B(56 KiB)의 6.9x다(E097 config). 5×32k에 60 GiB가 필요해 16GB에서 불가능하다.

4. **"컨텍스트 128k" 표기는 우리 32k×5와 무관하다.** Gemma-2-9B는 논문 기준 8,192 토큰 설계(E100), StarCoder2-15B는 `max_position_embeddings 16384`(E096)다. 128k 표기는 YaRN 등 별도 설정이 필요하고, 그 설정은 짧은 입력 성능을 떨어뜨릴 수 있다(Qwen 7B 카드도 vLLM static YaRN의 부작용을 경고한다, E091).

5. **4bit 변형의 "존재"와 "공식 지원"은 다르다.** 공식 AWQ는 Qwen2.5-Coder 7B/3B/1.5B뿐이고(E106, E107, E108), DeepSeek-Coder-V2-Lite·Codestral·StarCoder2·Gemma-2·Phi-3.5·Llama-3.2는 커뮤니티 변형만 있다(E108). 커뮤니티 AWQ는 캘리브레이션 데이터·그룹 크기가 제각각이라 품질이 보증되지 않는다(**미확인**).

6. **프루닝은 적재 문제를 풀지 못한다.** 비구조 50%는 dense 저장량을 줄이지 않는다. 2:4는 -19.1% 품질 손실(E101)이고, 우리 스택에서의 커널 이득은 **미확인**이다. "7B를 3.5B처럼" 만들려는 시도는 3B 모델(HE+ 80.5)보다 품질이 낮을 가능성이 크다.

7. **증류 3B는 추론형 코드 태스크에서 무너진다.** Llama-3.2-3B는 LCB 13.2로 8B(19.2) 대비 -31.3%(E110), Qwen 3B는 7B 대비 -40.7%(E098). 자동수정·다단계 리팩터링을 3B로 내리면 실패율이 커진다.

8. **라이선스 역효과.** Codestral-22B는 MNPL-0.1(E095)로 상업 운영에 제약이 있고, Qwen2.5-Coder-3B는 Qwen Research 라이선스다(E092). 7B/1.5B는 Apache-2.0(E091, E093)이라 교체 시 라이선스 리스크가 오히려 줄어든다.

---

## 출처

**E091**
- 유형: HF model card + config.json
- 제목: Qwen/Qwen2.5-Coder-7B-Instruct
- 저자/소유자: Qwen Team (Alibaba Cloud)
- 게시일/commit: 2024-09-17 생성, commit `c03e6d3` (lastModified 2025-01-12)
- 접근일: 2026-11-28
- URL: https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct
- 인용문: "Number of Parameters: 7.61B ... Number of Attention Heads (GQA): 28 for Q and 4 for KV ... The current `config.json` is set for context length up to 32,768 tokens."

**E092**
- 유형: HF model card + config.json
- 제목: Qwen/Qwen2.5-Coder-3B-Instruct
- 저자/소유자: Qwen Team (Alibaba Cloud)
- 게시일/commit: 2024-11-06 생성, commit `488639f`
- 접근일: 2026-11-28
- URL: https://huggingface.co/Qwen/Qwen2.5-Coder-3B-Instruct
- 인용문: "Number of Parameters: 3.09B ... Number of Layers: 36 ... Number of Attention Heads (GQA): 16 for Q and 2 for KV ... Context Length: Full 32,768 tokens"; config.json `num_key_value_heads: 2`

**E093**
- 유형: HF model card + config.json
- 제목: Qwen/Qwen2.5-Coder-1.5B-Instruct
- 저자/소유자: Qwen Team (Alibaba Cloud)
- 게시일/commit: 2024-09-18 생성, commit `2e1fd39`
- 접근일: 2026-11-28
- URL: https://huggingface.co/Qwen/Qwen2.5-Coder-1.5B-Instruct
- 인용문: "Number of Parameters: 1.54B ... Number of Layers: 28 ... Number of Attention Heads (GQA): 12 for Q and 2 for KV ... Context Length: Full 32,768 tokens"

**E094**
- 유형: HF model card + config.json
- 제목: deepseek-ai/DeepSeek-Coder-V2-Lite-Instruct
- 저자/소유자: DeepSeek-AI
- 게시일/commit: 2024-06-14 생성, commit `e434a23`
- 접근일: 2026-11-28
- URL: https://huggingface.co/deepseek-ai/DeepSeek-Coder-V2-Lite-Instruct
- 인용문: "We release the DeepSeek-Coder-V2 with 16B and 236B parameters ... actived parameters of only 2.4B and 21B"; config.json `kv_lora_rank: 512`, `qk_rope_head_dim: 64`, `num_hidden_layers: 27`

**E095**
- 유형: HF model card
- 제목: mistralai/Codestral-22B-v0.1
- 저자/소유자: Mistral AI
- 게시일/commit: 2024-05-29 생성, commit `28b1c1a`
- 접근일: 2026-11-28
- URL: https://huggingface.co/mistralai/Codestral-22B-v0.1
- 인용문: "Codestral-22B-v0.1 is trained on a diverse dataset of 80+ programming languages ... Codestral-22B-v0.1 is released under the `MNLP-0.1` license."

**E096**
- 유형: HF model card (model-index + config.json)
- 제목: bigcode/starcoder2-15b
- 저자/소유자: BigCode Project
- 게시일/commit: 2024-02-20 생성, commit `46d4474`
- 접근일: 2026-11-28
- URL: https://huggingface.co/bigcode/starcoder2-15b
- 인용문: "HumanEval+ ... value: 37.8 ... HumanEval ... value: 46.3"; "a context window of 16,384 tokens with a sliding window attention of 4,096 tokens"; "load_in_4bit ... Memory footprint: 9224.60 MB"; config.json `max_position_embeddings: 16384`, `sliding_window: 4096`

**E097**
- 유형: HF model card + config.json
- 제목: microsoft/Phi-3.5-mini-instruct
- 저자/소유자: Microsoft
- 게시일/commit: 2024-08-16 생성, commit `2fe1924`
- 접근일: 2026-11-28
- URL: https://huggingface.co/microsoft/Phi-3.5-mini-instruct
- 인용문: "| Code Generation| HumanEval (0-shot) | 62.8 | ... | 61 |"; "MBPP (3-shot) | 69.6 | ... | 69.3"; config.json `num_hidden_layers: 32`, `num_key_value_heads: 32`, `hidden_size: 3072`

**E098**
- 유형: arXiv 논문 (v1·v3 모두 열람)
- 제목: Qwen2.5-Coder Technical Report
- 저자/소유자: Binyuan Hui, Jian Yang, Zeyu Cui, Jiaxi Yang, Dayiheng Liu, Lei Zhang, et al. (Qwen Team)
- 게시일/commit: v1 2024-09-18 (arXiv:2409.12186), v3 개정본 열람
- 접근일: 2026-11-28
- URL: https://arxiv.org/abs/2409.12186
- 인용문: "Qwen2.5-Coder-7B-Instruct was the only model in our evaluation to surpass an 80% accuracy rate on HumanEval+, achieving an impressive 84.1%."; v1 "achieved an impressive Pass@1 accuracy of 37.6%" → v3 Table 16 `18.2`

**E099**
- 유형: GitHub repo (공식 평가 스크립트 README)
- 제목: QwenLM/Qwen2.5-Coder — qwencoder-eval/instruct/README.md (Quantization Evaluation Results)
- 저자/소유자: QwenLM
- 게시일/commit: commit `350d78c` (2024-11-18, "update quantization evaluation")
- 접근일: 2026-11-28
- URL: https://github.com/QwenLM/Qwen2.5-Coder/blob/main/qwencoder-eval/instruct/README.md
- 인용문: "**Qwen2.5-Coder-32B-Instruct** | 92.7 | 87.2 | 90.2 | 75.1 | 49.6 | 27.0 | 31.4" / "**Qwen2.5-Coder-32B-AWQ** | 92.1 | 84.1 | 87.8 | 75.1 | 48.9 | 27.0 | 31.7"

**E100**
- 유형: arXiv 논문
- 제목: Gemma 2: Improving Open Language Models at a Practical Size
- 저자/소유자: Gemma Team (Google DeepMind)
- 게시일/commit: v1 2024-07-31 (arXiv:2408.00118), v3 열람
- 접근일: 2026-11-28
- URL: https://arxiv.org/abs/2408.00118
- 인용문: "Num KV heads 8 ... Head size 256 ... Global att. span 8192 ... Sliding window 4096"; "HumanEval pass@1 ... 40.2"; "a context length of 8192 tokens"

**E101**
- 유형: arXiv 논문 (ICLR 2024)
- 제목: A Simple and Effective Pruning Approach for Large Language Models
- 저자/소유자: Mingjie Sun, Zhuang Liu, Anna Bair, J. Zico Kolter
- 게시일/commit: v1 2023-06-20 (arXiv:2306.11695), v3 열람
- 접근일: 2026-11-28
- URL: https://arxiv.org/abs/2306.11695
- 인용문: "for LLaMA-7B, Wanda is able to find sparse networks with a perplexity of 7.26, significantly better than the magnitude pruning baseline 17.29"; "a speedup of 1.24 × on LLaMA-7B (251ms as compared to 312ms)"; "improves the zero-shot performance of structured 2:4 sparse LLaMA-7B from 48.53 % to 54.46 %"; "On smaller models (e.g., 7B), SparseGPT outperforms Wanda on 2:4 sparsity."

**E102**
- 유형: arXiv 논문
- 제목: SparseGPT: Massive Language Models Can Be Accurately Pruned in One-Shot
- 저자/소유자: Elias Frantar, Dan Alistarh
- 게시일/commit: v1 2023-01-02 (arXiv:2301.00774), v3 열람
- 접근일: 2026-11-28
- URL: https://arxiv.org/abs/2301.00774
- 인용문: "large-scale generative pretrained transformer (GPT) family models can be pruned to at least 50% sparsity in one-shot, without any retraining, at minimal loss of accuracy."

**E103**
- 유형: 벤치마크 원본 (arXiv 논문, EvalPlus)
- 제목: Is Your Code Generated by ChatGPT Really Correct? Rigorous Evaluation of Large Language Models for Code Generation
- 저자/소유자: Jiawei Liu, Chunqiu Steven Xia, Yuyao Wang, Lingming Zhang
- 게시일/commit: v1 2023-05-02 (arXiv:2305.01210), v3 열람
- 접근일: 2026-11-28
- URL: https://arxiv.org/abs/2305.01210
- 인용문: "HumanEval+ is able to catch significant amounts of previously undetected wrong code synthesized by LLMs, reducing the pass@k by up-to 19.3-28.9%."

**E104**
- 유형: 벤치마크 원본 (arXiv 논문, LiveCodeBench)
- 제목: LiveCodeBench: Holistic and Contamination Free Evaluation of Large Language Models for Code
- 저자/소유자: Naman Jain, King Han, Alex Gu, Wen-Ding Li, Fanjia Yan, Tianjun Zhang, Sida Wang, Armando Solar-Lezama, Koushik Sen, Ion Stoica
- 게시일/commit: v1 2024-03-12 (arXiv:2403.07974), v2 열람
- 접근일: 2026-11-28
- URL: https://arxiv.org/abs/2403.07974
- 인용문: "Currently, LiveCodeBench hosts four hundred high-quality coding problems that were published between May 2023 and May 2024."

**E105**
- 유형: 벤치마크 원본 (arXiv 논문, HumanEval)
- 제목: Evaluating Large Language Models Trained on Code
- 저자/소유자: Mark Chen, Jerry Tworek, Heewoo Jun, Qiming Yuan, et al. (OpenAI)
- 게시일/commit: v1 2021-07-07 (arXiv:2107.03374), v2 열람
- 접근일: 2026-11-28
- URL: https://arxiv.org/abs/2107.03374
- 인용문: "On HumanEval, a new evaluation set we release to measure functional correctness for synthesizing programs from docstrings, our model solves 28.8% of the problems"

**E106**
- 유형: HF Hub API (공식 모델 존재 확인)
- 제목: Qwen/Qwen2.5-Coder-7B-Instruct-AWQ
- 저자/소유자: Qwen Team (Alibaba Cloud)
- 게시일/commit: commit `8e8ed24` (2024-11-18 lastModified)
- 접근일: 2026-11-28
- URL: https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct-AWQ
- 인용문: "{"id":"Qwen/Qwen2.5-Coder-7B-Instruct-AWQ","downloads":687249,...,"tags":["4-bit","awq"]}"

**E107**
- 유형: HF Hub API (공식 모델 존재 확인)
- 제목: Qwen/Qwen2.5-Coder-3B-Instruct-AWQ
- 저자/소유자: Qwen Team (Alibaba Cloud)
- 게시일/commit: commit `5d26593` (2024-11-18 lastModified)
- 접근일: 2026-11-28
- URL: https://huggingface.co/Qwen/Qwen2.5-Coder-3B-Instruct-AWQ
- 인용문: "Qwen/Qwen2.5-Coder-3B-Instruct-AWQ 4148" (HF Hub 검색 API 응답)

**E108**
- 유형: HF Hub API (AWQ 변형 존재 확인, 공식/커뮤니티 구분)
- 제목: HF Hub `?search=*-AWQ` 조회 결과 (Qwen1.5B AWQ, DeepSeek-Coder-V2-Lite AWQ, Codestral AWQ, StarCoder2 AWQ, Phi-3.5 AWQ, Llama-3.2 AWQ, Gemma-2 AWQ)
- 저자/소유자: Qwen(공식) / TechxGenus, thesven, AMead10, solidrust(커뮤니티)
- 게시일/commit: 조회 시점 스냅샷
- 접근일: 2026-11-28
- URL: https://huggingface.co/api/models?search=Qwen2.5-Coder-1.5B-Instruct-AWQ
- 인용문: "Qwen/Qwen2.5-Coder-1.5B-Instruct-AWQ 1461"; "TechxGenus/DeepSeek-Coder-V2-Lite-Instruct-AWQ 4481"; "TechxGenus/Codestral-22B-v0.1-AWQ 44"; "TechxGenus/starcoder2-15b-AWQ 93"; "thesven/Phi-3.5-mini-instruct-awq 5663"; "AMead10/Llama-3.2-3B-Instruct-AWQ 2146"; "solidrust/gemma-2-9b-it-AWQ 273"

**E109**
- 유형: GitHub repo (공식 모델 카드 원본)
- 제목: meta-llama/llama-models — models/llama3_2/MODEL_CARD.md
- 저자/소유자: Meta
- 게시일/commit: commit `4a9ff6a` (2024-10-24)
- 접근일: 2026-11-28
- URL: https://github.com/meta-llama/llama-models/blob/main/models/llama3_2/MODEL_CARD.md
- 인용문: "For the 1B and 3B Llama 3.2 models, we incorporated logits from the Llama 3.1 8B and 70B models into the pretraining stage ... Knowledge distillation was used after pruning to recover performance."; "3B BF16 (baseline) | 7.6" / "3B SpinQuant | 19.7 (2.6x)"

**E110**
- 유형: arXiv 논문 (제3자 EvalPlus 하네스 측정표)
- 제목: OpenCodeInstruct: A Large-scale Instruction Tuning Dataset for Code LLMs
- 저자/소유자: Wasi Uddin Ahmad, Aleksander Ficek, Mehrzad Samadi, Jocelyn Huang, Vahid Noroozi, Somshubra Majumdar, Boris Ginsburg (NVIDIA)
- 게시일/commit: v1 2025-04-05 (arXiv:2504.04030), v2 열람
- 접근일: 2026-11-28
- URL: https://arxiv.org/abs/2504.04030
- 인용문: "Llama-3.2-3B-Instruct | 50.0 | 45.7 | 57.1 | 48.1 | 13.2 | 21.9"; "Llama-3.1-8B-Instruct | 69.5 | 62.8 | 68.3 | 60.6 | 19.2 | 33.6"

### 출처 하한 집계

| 유형 | 요구 | 확보 | ID |
|---|---|---|---|
| HF model card | ≥ 5 | **7** | E091, E092, E093, E094, E095, E096, E097 |
| 논문(arXiv) | ≥ 4 | **5** | E098, E100, E101, E102, E110 |
| 벤치마크 원본 | ≥ 3 | **3** | E103(EvalPlus), E104(LiveCodeBench), E105(HumanEval) |
| GitHub/API | (제한 없음) | **5** | E099, E106, E107, E108, E109 |
| 합계 | 20 (E091~E110) | **20** | E091~E110 |

**수치 사용 규칙 준수 메모**: 본문의 기대 효과는 모두 `%`(상대 변화), `x`(배수), `ms`(지연), `tok/s`(처리량) 중 하나로 표기했다. `tok/s` 기준값 60은 문서 표기(CANON TP-01, 인용)이며 나머지는 §우리 환경 적용성 5)의 식으로 계산한 **추정**임을 명시했다. 4bit 가중치·KV 용량은 공식 config.json(E091~E094, E096, E097, E100)과 우리 baseline 실측 KV 8.81 GiB로 계산했고, Llama-3.2-3B의 KV는 config가 게이트(401)되어 **미확인**으로 남겼다. `infra/` 및 `.env`는 읽지 않았고 수정하지 않았다.

---

## 정정 이력

| 날짜 | 이전값 → 새값 | 근거 |
|---|---|---|
| 2026-11-28 | baseline 라벨: 60=TP-01(인용), 59.2=TP-08(미측정), 24k=TP-06(27.31 실측). 구 29.6~34.9는 V11 문서 기재값 | CANON §1 |
| 2026-11-28 | "W02: prefill 아니라 요청 경로(클라이언트·네트워크) 지배" → "콜드(L-07)+길이 비례 prefill(TP-04) 두 성분" | CANON L-07·TP-04 |
| 2026-11-28 | "60 tok/s는 우리 7.61B AWQ 실측" → "문서 표기(TP-01, 인용)" | CANON TP-01 |
