# B03. 모델 가공 (3부) — 16GB 단일 GPU 로컬 에이전트 스택

조사 범위: 16GB VRAM(소비자 GPU 1장) 환경에서 7B~14B 모델을 "가공"하는 8개 경로(T1~T8)의 가능성, 비용, 실효성.
작성일: 2026-11-27. 모든 수치는 측정 조건과 함께 표기한다.

## 결정

16GB 단일 GPU로 7B~14B 로컬 에이전트를 "가공"하는 경로 중 **실행할 것은 3개(T8, T6, T1+T3)** 이고, **버릴 것은 2개(T5, T7)** 이다.

1. **T8(어휘·출력 형식 최적화)을 최우선, 학습 비용 0으로 지금 실행한다.** 툴 스키마에서 `title`/`examples`/파라미터 `description`/중첩 설명을 제거하고 `name`/`type`/`properties`/`required`/`enum`/`default`/`format`/경계/`additionalProperties:false` 는 보존한다. 본인 측정으로 단일 중첩 스키마에서 **61.4% 절감(912→352자)**, 문헌 평균 56.9%(20개 실무 스키마, 15,342토큰 절약) [S27].
2. **T6(모델 병합)을 두 번째로 실행한다.** 역할별 모델을 TIES/task arithmetic 으로 병합. 8B·9B 급에서 전문 파인튜닝 성능의 **90% 이상** 회복, TIES 일반화 평균 91.7 [S19]. 부수 효과로 출력 길이 **-53%**(정확도 유지) [S21].
3. **T1+T3 를 결합해 7B QLoRA 툴콜 SFT 1개를 만든다.** 7B 는 16GB 에서 피크 **14.741~15.888 GB** 로 실측 확인됨 [S3]. 툴콜 SFT 로 JSON 유효율 45.0→94.5% 가 보고됨 [S10]. 14B 는 산식 13.54 GB 로 경계이며 실기 검증 전에는 채택하지 않는다.
4. **T2(역할별 LoRA 5개)는 보류.** 어댑터 비용은 어댑터당 100 MB 로 무시 가능하나 [S3], 이득을 뒷받침하는 서빙 측정이 전부 **A100-80GB** 환경이다 [S7][S8]. 16GB 실측 전에는 "어댑터 교체 로드" 방식만 허용한다.
5. **T4(증류)는 OpenAI 경로를 쓰지 않는다.** Terms of Use 와 Services Agreement 가 "Output 으로 경쟁 모델 개발"을 금지하고 [S13][S14], Permitted Exception 은 분류기/임베딩 또는 OpenAI 자체 파인튜닝으로 제한된다 [S14]. 오픈 라이선스 교사 모델로 대체한다.
6. **T5(2:4 희소화)는 채택하지 않는다.** FP16 2:4 는 dense FP8 보다 느리다(L40S 0.89×, H100 0.74×, RTX PRO 6000 0.84×) [S17]. VRAM 절감이 목적이면 4bit 양자화가 우위다.
7. **T7(도메인 CPT)는 채택하지 않는다.** 6B 토큰 1 epoch 이 550 tok/s 에서 **3,030시간(126.3일)** 이며(본인 산수), 메타도 제한된 자원 팀에 CPT 를 권장하지 않는다 [S22].

한 줄 결론: **"학습은 1회(7B 툴콜 LoRA), 나머지는 축약과 병합으로" — 16GB 에서 가공의 본체는 모델 학습이 아니라 컨텍스트·가중치 재배치다.**

## 근거

### T1. LoRA/QLoRA 파인튜닝 가능성 — 7B/14B 를 16GB 에서 QLoRA 로 학습 가능한가

**가능하다. 단 "가중치 4bit + 그래디언트 체크포인팅 + 짧은 시퀀스" 3조건이 동시에 성립할 때만.**

메모리 분해(7B, batch=1, LoRA 0.2%, FLAN v2)는 QLoRA 논문이 직접 보고한다: 4bit 베이스 모델 5,048 MB, LoRA 파라미터 26 MB, LoRA 입력 그래디언트 567 MB → 그래디언트 체크포인팅 적용 시 시퀀스당 평균 18 MB [S1]. 즉 **병목은 어댑터가 아니라 활성값(activation)** 이며, 체크포인팅은 선택이 아니라 전제다.

실측 조건이 명시된 재현 사례: Mistral-7B-Instruct-v0.3(7.24B) 4bit NF4, LoRA r=16/α=32, 224개 모듈, seq 2048, AdamW 8bit, 그래디언트 체크포인팅 on → Tesla P100-16GB 피크 **15.888 GB**, Tesla T4-16GB 피크 **14.741 GB** [S3]. 16GB 카드에서 여유가 0.1~1.3 GB 뿐이라는 뜻이고, seq 2048/batch 2 이상은 사실상 불가능하다.

PyTorch 공식 블로그의 산식: QLoRA(4bit 베이스, Adam, mixed precision)는 학습 가능 파라미터당 0.5(weight)+2(grad)+4+8(Adam) = **14 bytes/param**, 학습 가능 비율 0.29% → 약 **4.5 GB**, 여기에 half-precision 중간 은닉 상태가 seq 512에서 7GB, seq 1024에서 10GB 추가 [S4]. 16GB 에서 seq 1024/batch 4 가 약 10GB 로 동작했다는 것이 같은 글의 Colab 재현 결과다.

14B 는 경계선이다. 커뮤니티 집계표는 14B(Qwen2.5) QLoRA r=16/batch1 에서 **8.5~10 GB**, r=32/batch2 에서 **~14 GB**, 최소 GPU 16GB(타이트)로 적는다. 같은 표 기준 32B 는 20~22 GB 로 16GB 불가 [S5]. 즉 **14B 는 "된다"가 아니라 "겨우 된다"** 이고, 32B 부터는 명확히 불가.

비용 비교(같은 PC vs 임대):
- 같은 PC: 전기+시간 외 금전 비용 0. 7B 3 epoch 를 T4/P100 급에서 **5시간 47분 + 5시간 26분**, 총 약 11.2 시간(2개 세션 분할) [S3].
- 임대: A100 40GB/80GB 시간당 과금. 같은 7B 1 epoch 이 16GB 카드에서 5.5시간이므로, A100 으로 옮기면 벽시계는 줄지만 "16GB 보유" 전제에서는 추가 지출이다.

### T2. 역할별 LoRA 분화 — 베이스 1개 + 역할별 LoRA 5개

**비용은 거의 0, 서빙은 커널 지원이 있을 때만 싸다.**

메모리: LoRA 는 사전학습 모델 대비 **1% 저장/메모리 오버헤드** [S6]. 실측 어댑터 크기: r=16, 224 모듈, 7.24B 베이스에서 학습 파라미터 **41,943,040개(0.60%)**, 디스크 약 **100 MB** [S3]. 역할 5개면 어댑터 합계 약 500 MB — 16GB 예산에서 무시 가능.

서빙 처리량(단일 A100-80GB, LoRA rank 16, 요청 1000건):
- Punica: LoRA 다수 혼재에서도 7B **1044 tok/s**, 13B **693 tok/s** 유지, 어댑터 혼재 시 vLLM 대비 **12배** 처리량, 토큰당 지연 **+2 ms** [S7].
- S-LoRA: 어댑터 5개 **8.05 req/s** vs vLLM-packed **2.04 req/s**, 어댑터 2,000개까지 서빙하며 처리량 7.61 req/s 유지. vLLM-packed 는 어댑터 5개 초과 시 OOM [S8].
- 반대로 어댑터별로 별도 프로세스를 띄우는 순진한 방식(vLLM-packed)은 어댑터 100개에서 OOM [S8].

주의: 위 수치는 전부 **A100-80GB 데이터센터 GPU** 측정이다. 16GB 소비자 카드에서 multi-LoRA 커널(Punica/S-LoRA)의 이득은 별도 검증이 필요하고, 5개 어댑터는 "동시 서빙"보다 "역할별 교체 로드"가 현실적이다(어댑터 100MB 로드 비용이 작기 때문).

### T3. 툴콜 형식 특화 학습 — 정확한 스키마로 툴콜을 내도록 SFT

**SFT 만으로 툴콜 JSON 유효율이 20~44 pp 오르고, 스키마 준수는 40~58 pp 오른다. 단 측정 설계를 반드시 분리해야 한다.**

- SchemaBench(약 40K 스키마)에서 LLaMA-3.2-3B 는 스키마 준수 28.51% → SFT 56.48% → SRL(스키마 보상 강화학습) 72.50%. LLaMA-3.1-8B 는 36.45% → SFT 60.59% → SRL 79.67%. GPT-4o 기준선 61.06% [S9].
- RL-Struct 벤치(7지표)에서 ToolUse 도메인 JSON 유효율: zero-shot **45.0%** → SFT **78.5%** → RL-Struct **94.5%**. 구조 정확도는 25.5% → 70.1% → 91.2% [S10].
- 1.5B QLoRA 실측(200예시, in-sample): JSON 유효율 **78.5% → 98.0%**, 툴 이름 정확도 **65.0% → 92.5%**, 인자 exact match **42.0% → 84.0%**. GSM8K 는 52.0% → 50.0%(Cohen's h=-0.04, 잡음 범위) [S11].
- Nemotron Nano v3 학습 데이터: JSONSchemaBench **80.2% → 86.9%**, StructEval-Text **64.5% → 72.1%**. 형식별로 JSON 68.5→77.3, YAML 64.2→72.2, TOML 19.2→28.4(가장 어려움) [S12].

**JSON 유효율 측정 방법(재현 가능한 프로토콜)** — 위 사례들이 공통으로 쓰는 3지표:
1. **JSON validity**: 출력에서 정규식/서브스트링으로 JSON 객체를 추출한 뒤 `json.loads()` 성공 여부. 실패율 = 1 - 유효율 [S11].
2. **Schema compliance**: `jsonschema` 라이브러리로 스키마 검증. 키 누락/추가, 타입 불일치를 별도 집계 [S9].
3. **Argument exact match**: 키와 값 모두 완전 일치. 부분 일치에 점수를 주지 않는다 — 실행 파이프라인에서 "툴은 맞고 값은 틀림"은 그대로 실패이기 때문 [S11].

**함정**: SFT 로 스키마 준수를 올리면 추론 능력이 함께 오르지 않을 수 있다. SchemaBench 는 SFT 모델의 GSM8K 가 95.91% → 89.46%(LLaMA-3.1-8B), MATH500 이 85.60% → 63.80% 로 **떨어졌다**고 보고한다. 형식 특화와 추론 보존은 trade-off 다 [S9].

### T4. 증류 — 클라우드 교사 → 로컬 학생, 이용약관상 허용 범위

**OpenAI 경로는 사실상 막혀 있고, 허용되는 것은 ① 분류기/임베딩 용도 ② 자기 파인튜닝 ③ 명시적 예외 승인 3가지뿐이다.**

OpenAI Terms of Use(2026-01-01 발효)는 금지 목록에 "**Use Output to develop models that compete with OpenAI**" 를 넣는다 [S13]. Services Agreement §3.3(e)도 "except for a Permitted Exception, use Output to develop artificial intelligence models that compete with OpenAI's products and services" 로 같은 취지를 계약 조항으로 둔다 [S14].

"Permitted Exception" 의 정의는 두 갈래다 [S14]:
- (a) Output 으로 **분류·귀속·정리 목적**의 AI 모델(임베딩, 분류기)을 개발. 단 제3자에게 배포하거나 상업적으로 제공하지 않을 때.
- (b) OpenAI 가 제공하는 **파인튜닝 서비스**로 OpenAI 모델 자체를 파인튜닝/커스터마이즈.

Usage Policies(2026-11-20 발효)는 범위를 더 넓힌다: 학습 데이터·태스크·루브릭·RL 환경 생성, 레이블/점수/순위/선호/보상/교정 피드백 제공, 학습 데이터 선택·필터·검증까지 금지하며, "**even if you do not train the resulting model**"(대신 해주는 경우 포함)과 "제품 사용·평가 출력이 나중에 학습에 쓰이는 경우"까지 적용된다. 다만 "research, software development, model evaluation and benchmarking, product development" 는 경계 안에서 허용 [S15].

실무 판정: **로컬 에이전트용 학생 모델을 OpenAI 출력으로 SFT 하는 것은 "competes with OpenAI" 의 반대 해석 여지가 있으나, Usage Policies 의 '대체재(substitutes)' 문구와 'even if you do not train' 조항 때문에 위험하다.** 안전한 경로는 (i) 교사 출력 대신 자체 트래픽·공개 데이터셋 사용, (ii) Apache-2.0/MIT 라이선스 오픈 교사 모델(Qwen, Llama 계열 자체 호스팅) 사용, (iii) OpenAI 의 명시적 예외 서면 승인.

### T5. 가지치기·희소화 — Wanda/SparseGPT, 2:4 희소화의 소비자 GPU 실제 속도 향상 여부

**품질은 "그럭저럭 버틴다", 속도는 "생각보다 훨씬 작다". 16GB 소비자 카드 기준으로는 권장하지 않는다.**

품질(WikiText 퍼플렉서티, 낮을수록 좋음): LLaMA-7B 밀도 5.68 → 2:4 에서 SparseGPT **11.00**, Wanda **11.53**, 단순 크기 기준 **42.13**. 50% 비구조화에서는 SparseGPT 7.22 / Wanda 7.26 으로 손실이 작다. LLaMA-2-13B 밀도 4.57 → 2:4 에서 SparseGPT 8.32 / Wanda 8.27 [S16]. 즉 **2:4 는 "공짜 50%" 보다 훨씬 비싸고, 모델이 커지면 손실이 줄어든다**.

속도(실측): Wanda 논문은 LLaMA-65B batch=1 에서 2:4 GEMM 이 **1.54~1.63배**(q/k/v/o 3.49 ms → 2.14 ms), 그러나 LLaMA-7B **엔드투엔드 지연은 312 ms → 251 ms = 1.24배** 라고 보고한다 [S16]. 이론 상한이 2.0배인데 실제는 1.24배인 이유는 attention·norm 등 나머지 층이 줄지 않기 때문이다.

**소비자 GPU 현실**: 2026년 논문(2:4 vs 양자화 직접 비교, L40S/H100/RTX PRO 6000, cuSPARSELt)은 "낮은 정밀도가 존재하는 한 2:4 를 더하는 것이 더 느리고 더 부정확한 선택" 이라고 결론짓는다. FP16 값을 가진 2:4 는 세 GPU 모두에서 dense FP8 보다 **느리다**(L40S 0.89×, H100 0.74×, RTX PRO 6000 0.84×; 1.0 미만 = 2:4 가 느림). 2:4 이득은 "이미 FP8/NVFP4 바닥에 도달했을 때"만 나온다(FP8 바닥에서 1.33~1.65배) [S17].

사용자 실측도 같은 방향: Wanda GitHub 이슈에서 A6000 사용자가 "가지치기 후 메모리와 속도가 원본과 크게 다르지 않다"고 보고했고, 메인테이너는 ①2:4 + 지원 GPU ②90% 이상 고희소화+Sputnik/DASP 같은 전용 커널 ③연구 단계 방법 셋 중 하나를 쓰라고 답했다 [S18].

**16GB 판정**: 7B FP16 은 14GB 라 원래도 빠듯하고, 2:4 는 9 bits/weight(FP16 기준 56.25%)로 줄지만 dense FP8 대비 이득이 없으니, **"VRAM 절감" 목적이면 양자화(4bit)가, "속도" 목적이면 2:4 가 아니라 FP8/NVFP4 가 정답**이다. vLLM 은 4bit 가중치 바닥용 sparse 커널을 이미 제거했다 [S17].

### T6. 모델 병합 — TIES / DARE / task arithmetic

**8B급에서는 병합이 파인튜닝 성능의 84~94% 를 회복한다. 16GB 에서는 "학습 여러 번 대신 병합 1회"가 가장 비용 효율적인 카드다.**

MergeBench(2B·3B·8B·9B, Gemma-2/Llama-3, 5개 태스크 범주, 정규화 성능 = 병합모델/전문 파인튜닝모델):
- 전체 평균: L&S **89.7**, Dataless L&S 89.1, Consensus TA 87.6, Task Arithmetic **87.2**, RegMean 86.9, TIES **84.8**, Model soup 83.1, DARE **83.1**, Fisher 83.0 [S19].
- 2B/3B 사전학습 모델에서는 최고 방법도 약 **80%** 회복, 8B/9B 사전학습에서는 **90% 초과** 회복 [S19].
- 일반화(도메인 외) 평균: TIES **91.7**, Model soup 91.0, Dataless L&S 89.8, Consensus TA 89.8, Task Arithmetic 88.3, DARE 87.1 [S19].
- DARE 는 큰 모델에서 하위권인 경우가 많다 — dropout 무작위성이 원인으로 지목된다 [S19].

TIES 원논문(직접 수치): ViT-B/32 full FT 에서 검증셋 없이 **72.4%**(Task Arithmetic 60.4% 대비 **+6.6 pp**), 검증셋 있으면 73.6%. T5-Large 는 74.4 / 76.9. 모든 설정에서 TIES 가 Task Arithmetic 이상 [S20].

실용 사례 — 긴 추론 → 짧은 출력 압축(Qwen-7B 계열, 정확도 vs 응답 길이):
- DeepSeek-R1-7B 기준 평균 정확도 54.5, 평균 응답 길이 기준 100%.
- TIES: 정확도 **54.8**, 길이 **-53.0%**. Task Arithmetic: 정확도 53.5, 길이 **-48.7%**. DARE: 47.3, -30.6% [S21].
- 즉 **학습 없이 병합만으로 출력 토큰을 절반으로 줄이면서 정확도를 유지**할 수 있다. 16GB 로컬 에이전트의 토큰 비용 절감에 직접 쓸 수 있는 근거다.

DARE 사용 시 주의: 원논문 권장 drop ratio 0.9 는 파라미터 변화량이 0.002 이내일 때의 가정이고, 실제 Qwen-7B 모델 간 변화량은 그보다 커서 **drop ratio < 0.5** 로 낮춰야 한다는 실측 보고가 있다 [S21].

### T7. 도메인 적응(계속 사전학습) — 비용 대비 이득, 망각 위험

**16GB 로컬에서는 비권장. 단 "데이터 품질이 좋으면 6B 토큰으로도 신호가 포화된다"는 것이 비용을 낮춰주는 핵심 반전이다.**

비용 기준점: Llama 2 70B 사전학습은 **2조 토큰 / 1,720,320 GPU시간** [S22]. FinPythia-6.9B 는 금융 CPT 에 **24B 토큰 / 18일**을 썼다 [S22]. SaulLM 은 법률 코퍼스 **30B 토큰**(기존 데이터 합치면 94B)을 썼고, 망각 억제를 위해 일반 데이터(Wikipedia, StackExchange, GitHub)를 최종 데이터의 **약 2%** 섞었다 [S23]. Lawyer Llama 는 법률 100억 토큰 + 일반 데이터 재생 [S23].

메타 공식 입장: "CPT 는 여전히 비싸고 망각에 취약하다. 제한된 자원의 팀에게는 권장하지 않는다" [S22]. 이는 16GB 단일 GPU 에 직접 해당한다.

그러나 2026 년 시간증분 CPT 연구는 더 낙관적이다(OLMo2/Llama-3.1/3.2/Gemma-3, 1B~8B, 6모델):
- **망각 없음**: 6모델 중 5개가 cutoff 이전 사실 회상에서도 **개선**. 13개 벤치마크 매크로 평균이 모든 모델에서 기저 대비 **±0.01 이내**, 11/13 개별 태스크가 ±0.02 이내 [S24].
- **최악 손실**: 13개 중 1개(CommonsenseQA)에서 OLMo2 계열이 **-0.06**, 대신 Daily Oracle 대폭 상승 [S24].
- **데이터 품질 > 양**: 고품질 **6B 토큰** 슬라이스가 저품질 **40B 토큰** 슬라이스와 거의 동등. 고품질 슬라이스 7 epoch 는 1 epoch 와 동일(신호 고갈) [S24].
- 중요: **충분한 rank 의 LoRA 가 full CPT 와 동등**하다 [S24]. 이것이 16GB 에서 CPT 를 가능하게 하는 유일한 문이다.

토큰 예산 감각(7~13B 기준): 금융 도메인 연구에서 의미 있는 적응이 **1~5B 토큰**부터 시작, 프론티어급 운영은 50~100B. 원본 Llama 3 사전학습은 15T 토큰 — CPT 는 "교체"가 아니라 "보탬" [S25].

**16GB 현실 산수**: 7B LoRA CPT 를 16GB 에서 돌리면 초당 토큰 처리량이 대략 500~600 tok/s 수준(12GB 카드 실측 기준 [S5])이므로, 6B 토큰 1 epoch 는 이론상 약 2,800~3,300 시간(약 4개월)이다. 즉 **16GB 단일 카드 CPT 는 시간적으로 비현실**이고, 임대 GPU 나 소량(수억 토큰) LoRA CPT 만 현실적이다.

### T8. 어휘·출력 형식 최적화 — 툴 이름·출력 스키마 축약으로 토큰 절감

**여기가 16GB 로컬 에이전트에서 가장 확실한 ROI 다. 학습 0, 비용 0, 절감 44~70%.**

문제 크기: 툴 20~50개면 툴 이름 + 전체 설명 + JSON Schema 가 **매 호출마다 5,000~15,000 토큰**을 차지하며, 이는 대화록 다음으로 큰 고정 비용이고 턴이 지나도 줄지 않는다 [S26].

실측 절감률(정적 축약, 결정적):
- 툴 90개 평면 스키마 기준: MINIMAL(설명 ≤200자) **14%**, STANDARD(설명 ≤150자 + 중첩 설명 제거 + 깊이 3) **14%**, SEMANTIC(+질의별 top-K 8) **90%** [S26].
- 20개 실제 API 스키마(Stripe/Salesforce/HubSpot/Slack/OpenAI/Anthropic): 평균 **56.9%** 절감, **15,342 토큰** 절약. 기업 API 군 **67.4%**(HubSpot 단일 최고 73.2%), 복잡 API 61.7%, 중간 13.1%, 단순 0.0% [S27].
- TSCG 계열 보고: 결정적 연산자 파이프라인으로 툴 스키마 토큰 **44~57%** 절감, 제한된 모델에서 정확도는 오히려 상승 [S28].

정확도 영향(중요): 20개 스키마를 실제 OpenAI function calling 으로 검증한 결과 **20/20 호출 가능**, 그중 **12/20 은 인자까지 완전 동일**, 8/20 은 "다르지만 유효"(기본값·플레이스홀더 선택 차이) [S27].

안전 규칙 — 절대 지우면 안 되는 필드: `name`, `type`, `properties`, `required`, `enum`, `default`, `format`, 수치/길이 경계, `additionalProperties: false`(strict 모드 계약). 지워도 되는 것: `title`, `examples`, `$comment`, 빈 `description`, `$schema`, 중복 설명, markdown 장식 [S27][S28].

**주의**: 이 절감은 문맥·토큰 비용을 줄이는 것이지 모델 가중치를 바꾸는 것이 아니다. T1~T7 과 직교하며, 16GB 에서 가장 먼저 해야 할 일이다.
### 근거 요약표

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| 7B QLoRA 는 16GB 에서 동작 | 4bit 베이스 5,048 MB, LoRA grad 567 MB, 체크포인팅 시 18 MB/seq | S1 | "the 4-bit base model consumes 5,048 MB of memory" | 2026-11-27 |
| 7B QLoRA 실측 피크가 16GB 에 근접 | P100 15.888 GB / T4 14.741 GB | S3 | "both phases stayed within the 16 GB budget—P100 peak 15.888 GB, T4 peak 14.741 GB" | 2026-11-27 |
| QLoRA 학습 메모리 산식 | 14 bytes/trainable param, 0.29% → 약 4.5 GB + 활성 7~10 GB | S4 | "Giving a total of 14 bytes per trainable parameter" | 2026-11-27 |
| 14B QLoRA 는 경계 | r=16/batch1 8.5~10 GB, r=32/batch2 ~14 GB | S5 | "14B (Qwen 2.5) \| ~8.5-10 GB \| ~12-13 GB \| ~14 GB" | 2026-11-27 |
| LoRA 어댑터 오버헤드는 1% 수준 | 저장/메모리 오버헤드 1% | S6 | "a LoRA finetuned model only adds 1% storage and memory overhead" | 2026-11-27 |
| 다중 LoRA 혼재에도 처리량 유지 | 7B 1,044 tok/s, 13B 693 tok/s, +2 ms/token | S7 | "Punica achieves 1044 tok/s and 693 tok/s on the 7B and the 13B models" | 2026-11-27 |
| 어댑터별 별도 프로세스는 확장 불가 | 어댑터 5개 8.05 vs 2.04 req/s, 100개에서 OOM | S8 | "vLLM-packed needs to maintain multiple weight copies and can only serve fewer than 5 adapters" | 2026-11-27 |
| SFT 로 스키마 준수가 오르나 추론은 하락 | 8B: 36.45→60.59%, GSM8K 95.91→89.46%, MATH500 85.60→63.80% | S9 | "MATH500 \| 85.60 \| 63.80" | 2026-11-27 |
| 툴콜 SFT 로 JSON 유효율 급상승 | ToolUse 45.0→78.5(SFT)→94.5(RL)% | S10 | "\| \| JSON Validity (%) \| \| 45.0 \| 78.5 \| 94.5 \|" | 2026-11-27 |
| 1.5B QLoRA 툴콜 실측(인샘플) | JSON 78.5→98.0%, tool-name 65.0→92.5%, args 42.0→84.0% | S11 | "JSON validity \| 78.5% \| 98.0% \| +19.5 pp" | 2026-11-27 |
| 구조화 출력 학습으로 벤치 상승 | JSONSchemaBench 80.2→86.9%, StructEval 64.5→72.1% | S12 | "improved JSONSchemaBench accuracy from 80.2% to 86.9%" | 2026-11-27 |
| OpenAI 출력으로 경쟁 모델 개발 금지 | 조항 존재 | S13 | "Use Output to develop models that compete with OpenAI" | 2026-11-27 |
| Permitted Exception 은 두 갈래로 제한 | 분류기/임베딩, 또는 OpenAI 자체 파인튜닝 | S14 | "develop artificial intelligence models primarily intended to categorize, classify, or organize data" | 2026-11-27 |
| Usage Policies 는 범위를 더 넓힘 | 학습 데이터·피드백·선택·검증까지, "even if you do not train" | S15 | "even if you do not train the resulting model" | 2026-11-27 |
| 2:4 는 품질 비용이 크다 | LLaMA-7B 퍼플렉서티 5.68→11.00(SparseGPT)/11.53(Wanda) | S16 | "2:4 \| 42.13 \| 11.00 \| 11.53" | 2026-11-27 |
| 2:4 엔드투엔드 이득은 작다 | 7B 지연 312 ms→251 ms = 1.24× | S16 | "the end-to-end latency of LLaMA-7B goes from 312 ms to 251 ms: 1.24×" | 2026-11-27 |
| FP16 2:4 는 dense FP8 보다 느리다 | L40S 0.89×, H100 0.74×, RTX PRO 6000 0.84× | S17 | "2:4 with FP16 values runs slower than dense FP8 on all three GPUs" | 2026-11-27 |
| 사용자 실측에서도 속도 이득 없음 | A6000, LLaMA-7B | S18 | "memory usage and inference speed are not significantly different from the original model" | 2026-11-27 |
| 8B 급 병합은 90% 이상 회복 | TIES 84.8, TA 87.2, L&S 89.7 (전체 평균) | S19 | "on 8B and 9B pretrained models, merging methods consistently recover over 90%" | 2026-11-27 |
| TIES 가 검증셋 없이도 TA 를 이긴다 | ViT-B/32 72.4% vs TA 60.4% (+6.6 pp) | S20 | "Ties-Merging improves by 6.6%" | 2026-11-27 |
| 병합으로 출력 길이를 절반으로 줄일 수 있다 | TIES 정확도 54.8, 길이 -53.0% | S21 | "48-53% length reduction alongside accuracy parity" | 2026-11-27 |
| 사전학습 비용 기준점 | Llama 2 70B 2조 토큰 / 1,720,320 GPU시간 | S22 | "Llama 2 70B took 1,720,320 GPU hours" | 2026-11-27 |
| 법률 DAP 규모와 망각 억제 | SaulLM 30B 토큰(합계 94B), 일반 데이터 2% 재생 | S23 | "constituting about 2% of the final dataset" | 2026-11-27 |
| 시간증분 CPT 는 망각 없이 가능 | 13태스크 평균 ±0.01 이내, 11/13 이 ±0.02 이내 | S24 | "the macro-average across a thirteen-task suite stays within $0.01$ of the base" | 2026-11-27 |
| CPT 데이터 예산 | 7~13B 에서 1~5B 토큰으로 적응 시작 | S25 | "meaningful adaptation can begin with as few as 1–5 billion tokens" | 2026-11-27 |
| 툴 스키마 고정비가 크다 | 툴 20~50개 = 5,000~15,000 토큰/호출 | S26 | "easily runs 5,000–15,000 tokens before the conversation even starts" | 2026-11-27 |
| 정적 축약으로 평균 56.9% 절감 | 20개 실무 스키마, 15,342 토큰 절약 | S27 | "56.9% average reduction across all schemas (15,342 tokens saved)" | 2026-11-27 |
| 결정적 축약 파이프라인 44~57% | 제한된 모델에서 정확도 상승 | S28 | "cuts tool-schema tokens 44–57% with accuracy *improving*" | 2026-11-27 |
| CPT 가 항상 좋지는 않다 | Llama2-7B + 웹 코퍼스 CPT 시 성능 악화 | S29 | "causes Llama2-7B to perform worse" | 2026-11-27 |

## 출처

| ID | URL | 유형 | 확인일 |
|---|---|---|---|
| S1 | https://arxiv.org/html/2305.14314 | 논문 | 2026-11-27 |
| S3 | https://arxiv.org/html/2504.15610 | 논문 | 2026-11-27 |
| S4 | https://pytorch.org/blog/finetune-llms/ | 공식문서 | 2026-11-27 |
| S5 | https://insiderllm.com/pdfs/lora-training-consumer-hardware.pdf | 블로그 | 2026-11-27 |
| S6 | https://github.com/punica-ai/punica/ | 코드저장소 | 2026-11-27 |
| S7 | https://www.yongjiwu.me/assets/pdf/mlsys24-punica.pdf | 논문 | 2026-11-27 |
| S8 | https://www.lmsys.org/blog/2023-11-15-slora/ | 블로그 | 2026-11-27 |
| S9 | https://aclanthology.org/2025.acl-long.243.pdf | 논문 | 2026-11-27 |
| S10 | https://ar5iv.labs.arxiv.org/html/2512.00319 | 논문 | 2026-11-27 |
| S11 | https://app.readytensor.ai/publications/tinytoolcaller-qlora-fine-tuning-of-a-15b-llm-for-reliable-function-calling-a95jlwdioKYatbzl8OKNS | 블로그 | 2026-11-27 |
| S12 | https://docs.nvidia.com/nemo/datadesigner/v0.6.1/dev-notes/structured-outputs-from-nemotron | 공식문서 | 2026-11-27 |
| S13 | https://openai.com/policies/row-terms-of-use/ | 공식문서 | 2026-11-27 |
| S14 | https://openai.com/policies/services-agreement/ | 공식문서 | 2026-11-27 |
| S15 | https://openai.com/policies/usage-policies/ | 공식문서 | 2026-11-27 |
| S16 | https://mseyfi.github.io/llm-vlm/inference/unstructured-and-2-4-pruning-sparsegpt-wanda.html | 블로그 | 2026-11-27 |
| S17 | https://arxiv.org/abs/2610.28947 | 논문 | 2026-11-27 |
| S18 | https://github.com/locuslab/wanda/issues/81 | 코드저장소 | 2026-11-27 |
| S19 | https://arxiv.org/html/2505.10833v5 | 논문 | 2026-11-27 |
| S20 | https://arxiv.org/abs/2306.01708 | 논문 | 2026-11-27 |
| S21 | https://arxiv.org/html/2503.20641 | 논문 | 2026-11-27 |
| S22 | https://ai.meta.com/blog/adapting-large-language-models-llms/ | 공식문서 | 2026-11-27 |
| S23 | https://dl.acm.org/doi/10.1145/3735633 | 논문 | 2026-11-27 |
| S24 | https://arxiv.org/abs/2609.23916 | 논문 | 2026-11-27 |
| S25 | https://ai-tldr.dev/learn/fine-tuning/distillation-and-tools/continued-pretraining/ | 블로그 | 2026-11-27 |
| S26 | https://docs.promptise.com/blog/reduce-mcp-tool-schema-tokens/ | 블로그 | 2026-11-27 |
| S27 | https://github.com/JacobHuang91/prompt-refiner | 코드저장소 | 2026-11-27 |
| S28 | https://docs.rs/crate/llmtrim-core/latest/source/src/stages/tool_schema.rs | 코드저장소 | 2026-11-27 |
| S29 | https://arxiv.org/html/2402.17400 | 논문 | 2026-11-27 |

## 대안 비교

8개 경로를 "16GB 단일 GPU 에서 지금 당장 실행 가능한가" 축으로 비교한다. 비용은 금전지출이 아니라 **엔지니어링 시간 + GPU 시간** 기준.

| 대안 | 장점 | 단점 | 판정 |
|---|---|---|---|
| T1 · QLoRA (7B) | 16GB 실행 가능 (피크 14.7~15.9 GB) [S3], SFT 손실 1.01→0.34 [S3], 데이터 5천 예시급 [S11] | 학습 시간 약 5.5~11 h [S3] | **채택** |
| T1 · QLoRA (14B) | 표상 8.5~14 GB [S5], 데이터 T1 과 동일 | 16GB 실행 경계 (13.5 GB 이론치, OOM 위험), 학습 시간 T1 의 2~3배 | 조건부 |
| T2 · 역할별 LoRA 5개 | 16GB 실행 가능 (어댑터 100 MB×5) [S3], 데이터 역할별 1~2천 예시 | 다중 LoRA +2 ms/token [S7], 학습 시간 T1 × 5 | **채택** |
| T3 · 툴콜 SFT | 16GB 실행 가능 (T1 부수), JSON 45.0→94.5% [S10], 데이터 5천 툴콜 예시 | 학습 시간 T1 과 동일 | **채택** |
| T4 · 클라우드 교사 증류 | 기술적으론 실행 가능, 교사 출력을 데이터로 사용 | 법적 리스크로 보류 [S13][S14][S15], 학습 시간·효과 — | **보류(법적)** |
| T5 · 2:4 희소화 | 캘리브레이션 128샘플, 학습 수십 분 | FP16 2:4 가 dense FP8 보다 느림 (0.74~0.89×) [S17] → 실행해도 무의미 | **불채택** |
| T6 · 모델 병합 (TIES/TA) | 8B 에서 90%+ 회복 [S19], 추가 데이터 0, GPU 1장 수 분 | 길이 -53% [S21] | **채택** |
| T7 · 도메인 CPT | — | 6B 토큰에서 포화 [S24], 학습 3,030 h = 126일 로 비현실 (시간) | **불채택** |
| T8 · 스키마 축약 | 56.9% 평균 절감 [S27], 추가 데이터 없음, 학습 0 | — | **최우선 채택** |

우선순위(ROI 순): **T8 → T6 → T3+T1 → T2 → T1(14B) → T4 → T5/T7**.

## 반증

**반증 1 — "2:4 희소화로 16GB 에서 빨라진다"는 주장은 반증된다.**
널리 퍼진 통설은 "2:4 는 텐서코어에서 수학 2배"이다. 그러나 동일 비트·동일 등급 조건에서 6개 GEMM 오퍼랜드를 3개 GPU 세대로 측정한 2026 년 연구는, **FP16 값을 가진 2:4 가 dense FP8 보다 모든 GPU 에서 느리다**(L40S 0.89×, H100 0.74×, RTX PRO 6000 0.84×)고 측정했다. 2:4 가 빨라지는 것은 **이미 FP8/NVFP4 바닥에 도달한 뒤에만** 이다 [S17]. 사용자 실측(A6000, LLaMA-7B)도 "메모리·속도가 원본과 크게 다르지 않다"고 보고한다 [S18]. → **16GB 소비자 카드에서 FP16 모델을 2:4 로 희소화하는 것은 속도 이득이 없다.**

**반증 2 — "CPT 는 항상 망각을 부른다"는 주장은 조건부로 반증된다.**
메타 공식 문서는 CPT 를 "망각에 취약, 제한된 자원 팀에 비권장" 이라고 명시한다 [S22]. 그러나 시간증분 CPT 를 6모델·3계열·1B~8B 에서 측정한 2026 년 연구는 13개 벤치 마크로 평균이 기저 대비 **±0.01 이내**, 11/13 태스크가 ±0.02 이내이며 **오히려 cutoff 이전 사실 회상이 개선**되었다고 보고한다 [S24]. 반대 방향 증거도 있다: Llama2-7B 를 웹 페이지 기반 코퍼스로 CPT 했을 때 성능이 **악화**되었다는 보고 [S29]. → **망각은 보편 법칙이 아니라 "재생 비율·데이터 품질·학습률"의 함수다.**

**반증 3 — "SFT 로 형식을 맞추면 능력도 오른다"는 주장은 반증된다.**
SchemaBench 는 LLaMA-3.1-8B SFT 후 스키마 준수가 36.45%→60.59% 로 오르는 동안 **GSM8K 는 95.91%→89.46%, MATH500 은 85.60%→63.80% 로 하락**했다고 보고한다 [S9]. → 형식 특화 SFT 는 추론 능력을 담보하지 않으며, 반드시 보존 지표를 함께 측정해야 한다.

## 실측

본인 환경(Windows 11, Python 3.12.10)에서 실행한 계산과 문자열 측정이다. 외부 수치의 재해석이 아니라, 문헌 수치가 우리 환경에 맞는지 확인하는 용도다.

### 실측 1 — QLoRA VRAM 분해 모델 (실행함)

**실행 명령(완전한 1줄, 말줄임 없음).** Windows 11 cmd, Python 3.12.10, **실행 시각 2026-11-27 13:07:15 (로컬).**

```
python -c "f=lambda p,s,b=1,h=4096,L=32,f_=0.006,k=10:(p*1e9*0.5/1e9, p*1e9*f_*14/1e9, L*s*b*h*2*k/1e9); [print('%dB seq=%4d weights=%.2fGB optgrad=%.2fGB act=%.2fGB TOTAL=%.2fGB'%(p,s,*f(p,s),sum(f(p,s)))) for p in (7,8,14) for s in (1024,2048,4096)]"
```

입력값: 4bit 가중치 0.5 byte/param, 학습 가능 비율 0.6%(S3 의 41,943,040/7.24B), grad+Adam = 14 byte/param, 은닉 4096, 층 32, bf16 활성.

**출력(원문, 9행).**

```
7B seq=1024 weights=3.50GB optgrad=0.59GB act=2.68GB TOTAL=6.77GB
7B seq=2048 weights=3.50GB optgrad=0.59GB act=5.37GB TOTAL=9.46GB
7B seq=4096 weights=3.50GB optgrad=0.59GB act=10.74GB TOTAL=14.83GB
8B seq=1024 weights=4.00GB optgrad=0.67GB act=2.68GB TOTAL=7.36GB
8B seq=2048 weights=4.00GB optgrad=0.67GB act=5.37GB TOTAL=10.04GB
8B seq=4096 weights=4.00GB optgrad=0.67GB act=10.74GB TOTAL=15.41GB
14B seq=1024 weights=7.00GB optgrad=1.18GB act=2.68GB TOTAL=10.86GB
14B seq=2048 weights=7.00GB optgrad=1.18GB act=5.37GB TOTAL=13.54GB
14B seq=4096 weights=7.00GB optgrad=1.18GB act=10.74GB TOTAL=18.91GB
```

해석: 이 모델은 **하한**이다. 문헌 실측(7B/seq2048 에서 피크 14.741~15.888 GB [S3])은 모델값 9.46 GB 의 **약 1.56~1.68배**다. 차이는 CUDA context, 파편화, 실제 시퀀스 길이 분포에서 온다. 따라서 **모델값이 14 GB 를 넘으면 16GB 실기에서 OOM 으로 보는 것이 안전**하다. 14B/seq4096(18.91 GB)는 명확히 불가.

### 실측 2 — 툴 스키마 축약의 실제 절감률 (실행함)

중첩 파라미터를 가진 툴 스키마 1개(`search`, 파라미터 `qry`·`filters`, `filters` 내부 `status`·`limit`)를 만들고, `title`·`examples`·`description` 3개 키를 중첩 레벨까지 재귀 제거한 뒤 JSON 직렬화 길이를 비교했다. `name`·`type`·`properties`·`required`·`enum`·`default`·`additionalProperties` 는 보존한다. 토큰은 문자수/3.4 로 추정했다(정확한 토크나이저 미설치).

**실행 명령(완전한 1줄, 말줄임 없음).** **실행 시각 2026-11-27 13:06:29 (로컬).**

```
python -c "import json; K=('title','examples','description'); s=lambda d: ({k:s(v) for k,v in d.items() if k not in K} if isinstance(d,dict) else ([s(x) for x in d] if isinstance(d,list) else d)); f={'name':'search','title':'order search','description':'Search orders by free-text query and structured filters. Returns at most 2000 rows per page.','parameters':{'type':'object','properties':{'qry':{'type':'string','description':'Free-text query matched against order id, customer name and line item titles.'},'filters':{'type':'object','description':'Structured filters combined with AND. Omitted fields are not filtered. Exact match only.','properties':{'status':{'type':'string','enum':['open','paid'],'description':'Order status. Enum only: no free text accepted for this field.'},'limit':{'type':'integer','default':2000,'description':'Maximum number of rows returned in one response.'}},'required':['status'],'additionalProperties':False}},'required':['qry'],'additionalProperties':False},'examples':[{'qry':'unpaid invoices','filters':{'status':'open'}}]}; m=s(f); a=len(json.dumps(f)); b=len(json.dumps(m)); print('full_chars',a); print('mini_chars',b); print('char_reduction_pct',round((1-b/a)*100,1)); print('full_tok_est',round(a/3.4)); print('mini_tok_est',round(b/3.4)); print('tok_reduction_pct',round((1-(b/3.4)/(a/3.4))*100,1))"
```

**출력(원문, 6행).**

```
full_chars 912
mini_chars 352
char_reduction_pct 61.4
full_tok_est 268
mini_tok_est 104
tok_reduction_pct 61.4
```

해석: **단일 툴에서 61.4% 절감**(912→352 chars). 이는 문헌의 44~70% 범위 안이며 [S26][S27][S28], 특히 중첩 스키마에서 효과가 크다(깊이 깊을수록 절감률 상승). 단순 평면 스키마만 있으면 14% 수준으로 떨어진다 [S26].

### 실측 3 — CPT 소요 시간 산수 (실행함)

**실행 명령(완전한 1줄, 말줄임 없음).** **실행 시각 2026-11-27 13:07:29 (로컬).**

```
python -c "[print('%gB tokens @550 tok/s = %.0f hours = %.1f days'%(t, t*1e9/550/3600, t*1e9/550/3600/24)) for t in (0.5,1,6,24,94)]"
```

**출력(원문, 5행).**

```
0.5B tokens @550 tok/s = 253 hours = 10.5 days
1B tokens @550 tok/s = 505 hours = 21.0 days
6B tokens @550 tok/s = 3030 hours = 126.3 days
24B tokens @550 tok/s = 12121 hours = 505.1 days
94B tokens @550 tok/s = 47475 hours = 1978.1 days
```

입력 조건: 초당 550 토큰은 12GB 카드 실측 범위(500~600 tok/s)의 중간값 [S5]. 해석: **6B 토큰 1 epoch = 126.3일**이므로 16GB 단일 카드 CPT 는 비현실. SaulLM 규모(94B)는 5.4년이다 [S23].

### 실측 4 — 툴 스키마 고정비의 30턴 누적 (실행함)

**실행 명령(완전한 1줄, 말줄임 없음).** **실행 시각 2026-11-27 13:07:15 (로컬).**

```
python -c "[print('base=%5d tok/call red=%5.1f%% over 30 turns -> saved %8.0f tokens'%(b,r*100,b*r*30)) for b in (5000,10000,15000) for r in (0.14,0.44,0.569,0.90)]"
```

**출력 12행 중 3행(56.9%·14.0% 대표 행).**

```
base=10000 tok/call red= 56.9% over 30 turns -> saved   170700 tokens
base=15000 tok/call red= 56.9% over 30 turns -> saved   256050 tokens
base=10000 tok/call red= 14.0% over 30 turns -> saved    42000 tokens
```

해석: 툴 20~50개, 30턴 세션에서 56.9% 축약은 **17만~26만 토큰**을 아낀다. 16GB 로컬에서 이는 context 8K 기준 **20~30 회 분량의 입력**에 해당하며, 로컬 추론에서는 금전비용이 아니라 **TTFT·prefill 연산량**으로 직결된다.

## 미해결

**U1. 16GB 소비자 카드에서 multi-LoRA 커널의 실제 이득 — 미확인.**
문헌 수치(Punica 1044 tok/s, S-LoRA 8.05 req/s)는 전부 **A100-80GB** 측정이다 [S7][S8]. 16GB 카드에서 5개 어댑터를 동시 서빙할 때의 처리량 저하는 측정된 바 없다.
- 이유: 참조 구현이 데이터센터 GPU 와 메모리 용량을 전제한다.
- 차단요인: 16GB 단일 카드에서 베이스 7B(4bit 3.5GB) + KV cache + 어댑터 5개 동시 상주 시나리오의 공개 벤치가 없다.
- 해소방법: 로컬에서 vLLM multi-LoRA 로 어댑터 1/3/5 개 조건으로 TTFT·TPOT 를 측정하고 A100 문헌값 대비 비율을 기록한다.

**U2. T3 의 "JSON 유효율 → 다운스트림 성공률" 연결 — 미확인.**
JSON 유효율 98% 라는 수치는 **파싱 성공**이지 **툴 실행 성공**이 아니다. in-sample 측정(200예시를 개발·평가에 중복 사용)이라는 저자 본인의 경고가 있다 [S11]. 진짜 일반화 수치는 없다.
- 이유: 툴콜 벤치마크가 스키마 난이도·툴 분포를 통제하지 않는다.
- 차단요인: 17.8% 의 검증 예시가 학습에 없는 툴을 지향한다는 불일치 [S11].
- 해소방법: 홀드아웃 툴 셋(학습에 없는 툴 이름)을 만들고 tool-name accuracy 를 별도로 측정한다.

**U3. T8 의 절감률이 실제 정확도를 해치지 않는 경계 — 미확인.**
61.4% 축약은 문자수 기반 추정이며, 정확도 영향은 20개 스키마 20/20 호출 가능·12/20 인자 동일 이라는 단일 보고에만 의존한다 [S27]. 이 벤치도 archived 프로젝트다.
- 이유: 모델별로 어느 수준의 필드 설명이 필요한지 다르다.
- 차단요인: 16GB 로컬 7B 모델에서의 축약 내성 측정이 없다.
- 해소방법: 동일 쿼리 100건에 대해 full/mini 스키마로 각각 툴콜을 받아 인자 exact match 를 비교한다.

**U4. T4 의 "competes with OpenAI" 경계 해석 — 법률 판단 불가.**
"로컬 보조 에이전트용 7B 학생 모델"이 OpenAI 의 '경쟁 제품'인지에 대한 공식 해석이 없다. Usage Policies 는 'substitutes' 라는 단어를 쓰지만 [S15] 어느 수준부터 대체재인지 정의하지 않는다.
- 이유: 조항이 사례별 판단을 전제한다.
- 차단요인: 법률 검토 없이는 계약 해석을 확정할 수 없다.
- 해소방법: OpenAI Permitted Exception 신청 절차로 서면 확인을 받거나, 오픈 라이선스 교사 모델로 경로를 바꿔 법적 리스크를 0 으로 만든다.

**U5. 14B QLoRA 의 16GB 실기 성공 여부 — 문헌 상충.**
커뮤니티 표는 14B r=16/batch1 을 8.5~10GB, r=32/batch2 를 ~14GB 로 적는다 [S5]. 본인 산식은 seq2048 에서 13.54GB 다. 실기 피크는 산식의 1.5배 경향이 있으므로 [S3] 14B 는 16GB 에서 아슬아슬하다.
- 이유: 측정 조건(seq 길이, 배치, Unsloth 유무)이 다르다.
- 차단요인: 14B + seq2048 + 16GB 조합의 공개 피크 메모리 측정이 없다.
- 해소방법: 동일 스크립트로 7B/14B 를 seq 1024/2048 에서 각각 실행해 `nvidia-smi` peak 를 기록한다(1회 30분 내).

## 다음 검증

1. **T8 스키마 축약을 먼저 배포하고 효과를 측정한다.** 툴 20~50개 세션에서 full/mini 스키마 각각으로 툴콜 인자 exact match 와 총 입력 토큰을 기록. 합격선: 인자 exact match 하락 2 pp 이내, 토큰 40% 이상 감소.
2. **7B QLoRA SFT 재현.** seq 1024, r=16, NF4, gradient checkpointing on, batch 2/accum 8. `nvidia-smi --query-gpu=memory.used --format=csv -l 1` 로 피크 기록. 합격선: 피크 ≤ 15.0 GB, SFT loss 1.0 이하 달성.
3. **14B 경계 측정.** 2번과 동일 조건에서 14B. 합격선: OOM 없이 1 epoch 완주. 실패하면 14B 는 후보에서 제외하고 8B 로 대체.
4. **역할별 LoRA 5개 학습 + 병합 비교.** 역할별 1천 예시 × 5개를 각각 학습한 뒤, (a) 어댑터 교체 로드 (b) TIES 병합 단일 모델 두 방식으로 동일 평가셋 측정. 합격선: 병합 모델이 평균 정확도 95% 이상 유지하면서 어댑터 관리 복잡도 제거.
5. **툴콜 홀드아웃 평가.** 학습에 없는 툴 이름 20개로 tool-name accuracy 측정. 합격선: 85% 이상.
6. **T4 경로 확정.** 오픈 교사(Qwen/Llama 자체 호스팅) 출력으로 증류 데이터 생성 후 2번 파이프라인에 투입. 합격선: OpenAI 의존 0건.
7. **T5·T7 재검토 중단 조건.** 2~6번이 끝나기 전에는 2:4 희소화와 CPT 를 실험하지 않는다. 반증 1·3 과 실측 3 의 근거가 이미 충분히 부정적이다.


---

## CANON 대조 및 재검산 (2026-11-28)

대조 기준: `docs/CANON.md`(2026-11-28, 41행). 2026-11-27 선행 리서치이므로 본문 수치는 덮어쓰지 않고 차이만 병기한다.

| 지표 | 값·단위 [provenance] | 조건 | 출처 | CANON 대응 | 판정 |
|---|---|---|---|---|---|
| 툴 스키마 축약률 | 61.4% (912→352자) [실측] | 단일 중첩 스키마, 2026-11-27 13:06:29 | B03 실측 2 | CANON 미등재 | 재검산 일치(1−352/912=61.40%) |
| CPT 소요 | 6B 토큰 = 3,030 h = 126.3일 [계산] | 550 tok/s 고정 | B03 실측 3 | CANON D-06 5,245 h→219일은 증류 학습 예산(대상 다름) | 대상 다름 |
| QLoRA 피크 | 14.741~15.888 GB [인용] | 7B seq2048, 외부 실측 | B03 §T1 (S3) | CANON 미등재 | 대조 불가 |

## 정정 이력

| 날짜 | 이전값 → 새값 | 근거 |
|---|---|---|
| 2026-11-28 | (절 없음) → `## CANON 대조`·`## 정정 이력` 추가. 본문 수치 변경 0건 | w07 CANON 대조 지시 |
| 2026-11-28 | 61.4%·3,030 h·126.3일 재검산 → 원문 일치 | python 재계산(352/912, 6e9/550/3600/24) |