# D-models — 16GB 단일 GPU 후보 모델 규격과 KV 비용

- 작성: 2026-12-02 (task w4, wave 1)
- 기준: vLLM **v0.11.0**, RTX 5060 Ti 16GB(sm_120), 5동시·32k 요구.
- 실행 금지: 모델 로드·서버 기동·벤치마크를 하지 않았다. 모든 수치는 1차 문서값 또는 우리 계산이다.
- 표기: `[S#]`=1차 출처, `[파일:줄]`=기존 리서치 재인용, `계산`=이 문서의 산술, `미확인`=근거 없음.

## 1. 질문

16GB 한 장에서 **5동시 × 32k 컨텍스트**를 유지하려면 어떤 3~8B 오픈웨이트 모델이 현실적인가? 특히 (a) 토큰당 KV 바이트, (b) 네이티브 컨텍스트, (c) 툴콜 지원 근거, (d) 라이선스 네 가지를 1차 출처로 확정한다.

## 2. 방법

1. 모델카드 원문과 `config.json`을 Hugging Face raw에서 fetch해 `sources/models/S01`~`S13`에 저장했다.
2. KV/token은 `2 × 층수 × KV헤드 수 × head_dim × 바이트`로 계산했다. head_dim이 config에 없으면 `hidden_size / attention_heads`로 유도하고 **유도값**이라고 표시했다.
3. 기존 측정값은 새로 만들지 않고 `docs/JOURNAL.md`, `docs/CANON.md`, `docs/research/16gb-agents/B02-capacity.md`의 file:line을 그대로 인용했다.
4. 5×32k 예산은 `KV/token × 163,840 토큰`으로 계산했다. 163,840 = 5 × 32,768.

## 3. 근거

### 3-1. 후보 표

| # | 모델 | 파라미터 | KV/token (bf16) | 컨텍스트 | 툴콜 근거 | 라이선스 | 출처 |
|---|---|---|---|---|---|---|---|
| M1 | Qwen2.5-Coder-3B-Instruct | 3.09B (비임베딩 2.77B, 36층) | **36 KiB** (계산: 2·36·2·128·2) | 32,768 | 카드에 tool-call 명시 없음 → **미확인** | Qwen Research (비상업) | [S01], [S11] |
| M2 | Qwen3-4B | 4.0B (비임베딩 3.6B, 36층) | **144 KiB** (2·36·8·128·2) | 32,768 / YaRN 131,072 | "Qwen3 excels in tool calling capabilities." [S02] | Apache-2.0 | [S02], [S11] |
| M3 | Phi-4-mini-instruct | 3.8B (32층) | **128 KiB** (2·32·8·128·2) | 128K | "Tool-enabled function-calling format" [S03] | MIT | [S03], [S11] |
| M4 | Gemma-3-4B-IT | 4.30B (text 34층) | **136 KiB** (full-attn 가정) / SWA 실효 **미확인** | 128K 입력·출력 | 카드에 tool-call 수치 없음 → **미확인** | Gemma Terms | [S04], [S12] |
| M5 | Llama-3.2-3B-Instruct | 3.21B | **미확인** (config 401) | 128k | chat template에 `tool_calls` 처리, "single tool-calls at once" [S05] | Llama 3.2 Community | [S05], [S12] |
| M6 | Qwen3-8B | 8.2B (36층) | **144 KiB** (2·36·8·128·2) | 32,768 / YaRN 131,072 | "Qwen3 excels in tool calling capabilities." [S06] | Apache-2.0 | [S06], [S11] |
| M7 | Qwen2.5-7B-Instruct (현 baseline 계열) | 7.61B (비임베딩 6.53B, 28층) | **56 KiB** (2·28·4·128·2) | 131,072 (config 32,768) | JSON·구조화 출력 강조, tool-call 명시 **미확인** | Apache-2.0 | [S13]; KV는 [B02:88] |

- M7의 56 KiB는 기존 `B02-capacity.md:88`의 config 인용(`num_hidden_layers:28`, `num_key_value_heads:4`)과 일치한다.
- **head_dim 유도:** M1(2048/16), M3(3072/24), M7(3584/28)은 config에 `head_dim`이 없어 `hidden_size / attention_heads`로 유도했다. M2·M6은 config에 `head_dim:128`이 명시돼 있다. M4는 `head_dim:256` 명시다.
- Gemma-3-4B의 34층·4 KV헤드·head_dim 256은 **비게이트 미러 config** [S04]에서 읽었다. 원본 HF는 401이라 확정이 아니다. 또한 `sliding_window_pattern:6` 때문에 5/6 층은 1024 토큰 창으로 상한된다. 따라서 136 KiB는 **전 구간 full attention을 가정한 상한**이며 실효값이 아니다.

### 3-2. 5×32k KV 예산 (계산)

| 모델 | KV/token | 5×32k = 163,840 토큰 | fp8 KV 시 | 14.4GB 예산 대비 |
|---|---|---|---|---|
| M1 Qwen2.5-Coder-3B | 36 KiB | **5.625 GiB** | 2.8125 GiB | 여유 큼 |
| M7 Qwen2.5-7B | 56 KiB | **8.75 GiB** | 4.375 GiB | 기존 baseline과 일치 |
| M3 Phi-4-mini | 128 KiB | **20.0 GiB** | 10.0 GiB | bf16 불가, fp8만 근접 |
| M4 Gemma-3-4B (full 가정) | 136 KiB | **21.25 GiB** | 10.625 GiB | bf16 불가, SWA 실효 미확인 |
| M2 Qwen3-4B | 144 KiB | **22.5 GiB** | 11.25 GiB | bf16 불가, fp8도 가중치 포함 시 빠듯 |
| M6 Qwen3-8B | 144 KiB | **22.5 GiB** | 11.25 GiB | 8B 가중치까지 더하면 불가 |
| M5 Llama-3.2-3B | 미확인 | 미확인 | 미확인 | 판정 불가 |

- 기준선: 현재 32k·5슬롯 구성의 KV는 **8.81 GiB = 164,880 토큰**이다 [JOURNAL:153]. 5×32,768=163,840 토큰과 1,040토큰 차이다 [CANON M-05].
- 14.4GB는 `gpu-memory-utilization 0.90 × 16GB`다 [W05:14, W05:76].
- **핵심:** M2~M4는 bf16 KV만으로 14.4GB 예산을 넘는다. 가중치를 0으로 놔도 안 들어간다. 3~4B라서 KV가 작을 것이라는 가정은 틀린다. M2(4.0B)의 KV/token은 M7(7.61B)의 **2.57배**다.

### 3-3. 확인된 사실과 확인하지 못한 것

- 확인: M1~M7의 파라미터·층수·KV헤드·컨텍스트·라이선스는 카드/config 원문에서 읽었다. [S01~S06, S13]
- 확인: M2·M6은 tool calling을 카드가 직접 명시한다. [S02], [S06]
- 확인: M3은 tool-enabled 형식을 카드가 명시하되 함수명/URL 환각 가능성을 함께 경고한다. [S03]
- 미확인: M1의 tool-call 성능. 카드의 "Code Agents" 문구는 기능 명세가 아니다. [S01]
- 미확인: M4의 tool-call 성능과 SWA 실효 KV. [S04]
- 미확인: M5의 KV/token. 원본 config가 401이고, Llama-3.1-8B 값(128 KiB, [B02:87])을 3B에 전용하지 않았다.

## 4. 우리 환경 적용

- **5×32k를 bf16 KV로 유지할 수 있는 후보는 M1(5.625 GiB)과 M7(8.75 GiB)뿐이다.** M7은 이미 baseline이다.
- M2/M3/M4로 가려면 다음 중 하나가 필요하다:
  1. **fp8 KV**: KV를 절반으로 줄인다. M2 11.25 GiB, M3 10.0 GiB, M4 10.625 GiB. 여기에 3~4B 가중치(대략 2.5~4GB)를 더하면 13~15GB로 **경계**다. 정확한 가중치 바이트는 모델별 계산이 필요하며 이 문서에서는 확정하지 않는다.
  2. **슬롯 축소**: 5→3이면 KV 예산이 0.6배가 된다. M2 13.5 GiB, M3 12.0 GiB로 내려간다. 대신 "5동시" 요구가 깨진다.
  3. **컨텍스트 축소**: 32k→24k면 0.75배. M2 16.875 GiB로 여전히 넘는다.
- **라이선스가 상업 사용을 전제하면 M1은 탈락한다.** Qwen Research License는 "FOR NON-COMMERCIAL PURPOSES ONLY"다 [S11]. M1을 쓰려면 별도 상업 라이선스가 필요하다.
- **M4는 메모리상 가장 매력적일 수 있으나 근거가 약하다.** SWA가 실효 KV를 크게 줄일 가능성이 있지만, 이번 조사에서 실효 KV·툴콜·품질을 확정하지 못했다. "가능성"을 채택 근거로 쓰지 않는다.
- **M5는 KV를 모르면 판정할 수 없다.** 128k 컨텍스트와 단일 툴콜 제약만 확인됐다. config 확보가 선행 조건이다.

## 5. 한계

1. **Llama-3.2-3B config 미확보.** 원본 HF가 gated(401)라 층수·KV헤드를 1차 출처로 확정하지 못했다.
2. **Gemma-3-4B config가 미러값.** 원본 401. 미러와 원본의 동일성을 보증하지 않는다.
3. **가중치 바이트를 확정하지 않았다.** 모델별 4bit 가중치 크기는 이 문서의 표에 넣지 않았다. KV와 가중치를 합친 최종 적재 판정은 별도 계산이 필요하다.
4. **툴콜 "지원"과 "성능"을 구분했다.** 카드가 형식·기능을 명시해도 성공률 수치는 없다.
5. **M4 SWA 실효 KV는 런타임 구현 의존.** vLLM 0.11.0이 Gemma 3의 hybrid cache를 어떻게 계산하는지는 이번 조사에서 확인하지 않았다.

## 6. 반증

**반증 대상: "파라미터가 작으면 KV도 작다."**

- M2 Qwen3-4B는 4.0B인데 KV/token이 144 KiB다. M7 Qwen2.5-7B는 7.61B인데 56 KiB다. **파라미터가 1.9배 작은 모델이 KV는 2.57배 크다.**
- 원인은 `num_key_value_heads`다. M2는 8, M7은 4다. [S02], [S13]
- 같은 이유로 M3 Phi-4-mini(3.8B, 8 KV헤드)는 128 KiB로 M7보다 크다. [S03]
- 따라서 "3B로 내리면 5×32k가 쉬워진다"는 기대는 **모델 계열에 따라 거짓**이다. KV는 파라미터 수가 아니라 층수·KV헤드·head_dim·SWA/MLA 구조가 결정한다. 기존 `B02-capacity.md:222-234`의 반증과 같은 결론이다.

**두 번째 반증: "컨텍스트 128K 표기 = 128K를 16GB에서 쓸 수 있다."**

- M3/M4/M5는 128K를 표기하지만, 5×32k KV만 20~22.5 GiB다. 표기 컨텍스트와 적재 가능 컨텍스트는 다르다.

## 7. 결정 영향

1. **5×32k·bf16 KV를 고정하면 후보는 M1(비상업)과 M7(현행)로 좁혀진다.** M2~M4는 fp8 KV 또는 슬롯 축소 없이는 불가하다.
2. **상업 사용이 전제면 M1을 기본 후보에서 제외**하고, M2(Qwen3-4B, Apache-2.0) + fp8 KV를 1순위 검증 대상으로 둔다. 단 fp8 KV의 sm_120 동작은 별도 확인이 필요하다(D-kv-compression).
3. **M3(Phi-4-mini, MIT)는 라이선스가 가장 단순**하지만 KV가 128 KiB다. fp8 KV 10.0 GiB + 가중치가 14.4GB 안에 들어오는지 계산이 선행 조건이다.
4. **M5(Llama-3.2-3B)는 config 확보 전 판정 보류.** 128k·단일 툴콜이라는 제약도 에이전트 워크로드에 불리할 수 있다.
5. **M4(Gemma-3-4B)는 SWA 실효 KV를 실측하기 전 채택 금지.** 메모리 이점이 확인되면 재검토한다.
6. 다음 작업: (a) Llama-3.2-3B config 확보, (b) M2/M3의 4bit 가중치 바이트 계산, (c) fp8 KV 포함 적재 시뮬레이션. **실행은 별도 승인 후.**
