# W07. 학습(파인튜닝·사전학습·증류)이 우리 속도 문제에 기여하는가

조사 범위: (a) LoRA/QLoRA/DoRA 코딩 데이터 파인튜닝의 **속도** 이득, (b) 7B from-scratch 사전학습의 FLOPs·GPU시간·비용, (c) 증류 학습 비용.
작성일: 2026-11-28. 증거 번호: E111~E125. 인용문은 원문 그대로, 본문은 한국어.

**대상 환경(고정)**: vLLM 0.11.0, `Qwen/Qwen2.5-7B-Instruct-AWQ`, 32k ctx, 5 slots, RTX 5060 Ti 16GB, Windows 11 + WSL2, GPU_MEM_UTIL 0.90.
**baseline(고정)**: TTFT 21,300 ms(실측, CANON L-06), 단일 스트림 약 60 tok/s(인용, CANON TP-01; 정의·조건 미표기), 5동시 합산 59.2 tok/s(미측정, CANON TP-08), 5동시 24k 합산 27.31 tok/s(실측, CANON TP-06)·2k 28.89(CANON TP-07). 구 29.6~34.9는 V11 문서 기재값.

---

## 한 줄 판정

**학습은 우리 속도 문제를 풀지 못한다.** LoRA/QLoRA/DoRA 세 방법 모두 1차 자료가 "추론 지연 변화 없음"을 명시하므로 **속도 이득 0%(1.00x)** 이고, from-scratch 7B 사전학습은 16GB 단일 카드에서 **최선 가정에서도 4.6년**, 현행 토큰 예산(4.05T)에서는 **132년**이며, 증류는 교사 토큰 생성에만 193일이 든다. 유일하게 살아 있는 속도 레버는 **출력 토큰 수**이고, 그 레버는 학습이 아니라 프롬프트·출력 형식·모델 크기가 움직인다.

---

## 비용 산정 표

GPU시간은 **RTX 5060 Ti 1장, BF16 dense 94.88 TFLOPS, MFU 20%** 기준(산출 근거는 아래 "계산 과정" 2·3절). 비용은 두 축으로 적는다 — 임대 `$2/GPU시간`(E114 의 H800 임대 가정)과 자가 전력 `180 W × $0.15/kWh`.

| 방법 | GPU시간 | 비용 | 품질 이득 | 속도 이득 | 판정 |
|---|---|---|---|---|---|
| LoRA SFT (7B, 코딩 50M 토큰) | 30.7 h | 임대 $61 / 전력 $0.83 | 코딩 정확도 이득은 본 조사 범위 밖(속도만 판정) | **1.00x (0%)** | **속도 이득 없음** |
| QLoRA SFT (7B, 동일 데이터) | 30.7 h (6ND 근사, 4bit 역양자화 오버헤드 미포함) | 임대 $61 / 전력 $0.83 | 위와 동일 | **1.00x (0%)** | **속도 이득 없음** |
| DoRA SFT (7B, 동일 데이터) | 30.7 h 초과 (역전파 추가 메모리, 증가분 미확인, E118) | 임대 $61 초과 / 전력 $0.83 초과 | 위와 동일 | **1.00x (0%)**, 병합 전 어댑터 로드 시 오히려 지연 추가(E119) | **속도 이득 없음** |
| from-scratch 7B, Chinchilla 예산 140B 토큰 | 86,078 h (9.8년) | 임대 $172,156 / 전력 $2,324 | 미확인(우리 태스크 기준 측정 없음) | **1.00x (0%)** — 동일 아키텍처면 서빙 속도 동일 | **불가(시간)** |
| from-scratch 7B, 현행 예산 4.05T 토큰(E115) | 2,490,119 h (284년) | 임대 $4,980,238 / 전력 $67,233 | 미확인 | **1.00x (0%)** | **불가(시간·비용)** |
| 증류 (교사 7B → 1B 토큰 생성 + 학생 7B 1 epoch) | 4,630 h + 615 h = 5,245 h | 임대 $10,490 / 전력 $142 | 미확인(교사 대비 회복률 미측정) | **1.00x (0%)** — 학생이 같은 7B 면 이득 0 | **불가(시간)** |
관점: 이론, 경제성, 실패
행별 관점: LoRA SFT(이론, 경제성, 실패), QLoRA SFT(이론, 경제성), DoRA SFT(이론, 경제성, 실패), from-scratch 140B(이론, 경제성), from-scratch 4.05T(이론, 경제성, 실패), 증류(이론, 경제성, 실패)

판정 기준: "속도 이득"은 **동일 모델·동일 요청에서 초당 토큰 또는 지연이 변하는가**만 본다. 품질 변화는 속도 판정에 쓰지 않는다.

---

## 계산 과정

### 1. FLOPs — `C ≈ 6ND` 를 1차 자료로 검증

Chinchilla 는 학습 연산량을 `FLOPs(N,D) ≈ 6ND` 제약으로 둔다(E111). 이 식을 그대로 쓰기 전에, 논문이 직접 보고한 값으로 역검증했다.

**실행 명령(완전한 1줄).** Windows 11 cmd, Python. 실행 시각 2026-11-28.

```
python -c "f=lambda N,D:6*N*D; print('A1 7B chinchilla140B  %.4e FLOPs'%f(7e9,1.4e11)); print('A2 7B olmo4.05T       %.4e FLOPs'%f(7e9,4.05e12)); print('A3 llama3-405B check   %.4e FLOPs (paper 3.8e25)'%f(405e9,15.6e12)); print('A4 llama3 gpu-hours    %.3e h'%(f(405e9,15.6e12)/430e12/3600))"
```

**출력(원문, 4행).**

```
A1 7B chinchilla140B  5.8800e+21 FLOPs
A2 7B olmo4.05T       1.7010e+23 FLOPs
A3 llama3-405B check   3.7908e+25 FLOPs (paper 3.8e25)
A4 llama3 gpu-hours    2.449e+07 h
```

검증: Llama 3 405B 는 15.6T 토큰, 405B 파라미터로 `6×405e9×15.6e12 = 3.79e25` 이고 논문 표기는 `3.8×10^25`(E113)다. **오차 0.24%** — 6ND 식을 우리 계산에 그대로 써도 된다.

- 7B × 140B 토큰 = **5.88e21 FLOPs**. 140B 는 Chinchilla 의 "파라미터당 20 토큰" 규칙이고, 논문 Table A3 의 실제 최적점은 1B→20.0B(20.0×), 10B→219.5B(21.95×) 토큰이라 7B 구간은 **140B~155B**(E112). 보수적으로 140B 를 쓴다.
- 7B × 4.05T 토큰 = **1.70e23 FLOPs**. OLMo 2 7B 가 실제로 쓴 토큰 수다(E115). 즉 **Chinchilla 최적점의 29배**를 태운다.

### 2. 5060 Ti 의 실효 FLOPS

공식 스펙은 CUDA 코어 4608개, 부스트 2.57 GHz, Tensor(AI) 759 AI TOPS, 16GB GDDR7, 180 W 다(E122). BF16 dense TFLOPS 는 공식 표에 없다. 두 경로로 교차 계산했다.

**실행 명령(완전한 1줄).**

```
python -c "print('B1 fp32 peak           %.2f TFLOPS'%(4608*2*2.57e9/1e12)); print('B2 bf16 dense (AI TOPS/8) %.2f TFLOPS'%(759/8)); print('B3 bf16 dense (4x fp32)   %.2f TFLOPS'%(4608*2*2.57e9*4/1e12))"
```

**출력(원문, 3행).**

```
B1 fp32 peak           23.69 TFLOPS
B2 bf16 dense (AI TOPS/8) 94.88 TFLOPS
B3 bf16 dense (4x fp32)   94.74 TFLOPS
```

- B1: `4608 × 2(FMA) × 2.57e9 = 23.69 TFLOPS` (FP32 벡터).
- B2: `759 AI TOPS ÷ 8`. 8 = FP4 4배 × 2:1 희소화 2배. **AI TOPS 가 어느 정밀도 기준인지는 공식 표에 명시가 없어 미확인**이나, 아래 B3 와 0.15% 이내로 일치한다.
- B3: `FP32 × 4`. Blackwell 소비자 카드의 dense BF16 = 4× FP32 라는 가정.

두 경로가 **94.88 vs 94.74 TFLOPS** 로 수렴하므로 **BF16 dense peak = 94.9 TFLOPS** 로 잡는다. 여기에 MFU 를 곱한다. 데이터센터 카드도 Llama 3 405B 에서 BF16 MFU 38~43%(430 TFLOPs/GPU, E113)이므로, 단일 소비자 카드의 20% 는 **낙관적**이다. 그래서 5/10/20/43% 를 모두 계산해 결론이 MFU 선택에 흔들리지 않는지 확인했다.

### 3. 시간·비용

**실행 명령(완전한 1줄).**

```
python -c "pk=759/8*1e12; [print('MFU %4.1f%% eff=%6.2f TFLOPS | 140B-tok %10.0f h (%7.2f y) | 4.05T-tok %10.0f h (%8.1f y)'%(m*100,pk*m/1e12,5.88e21/(pk*m)/3600,5.88e21/(pk*m)/3600/8766,1.701e23/(pk*m)/3600,1.701e23/(pk*m)/3600/8766)) for m in (0.05,0.10,0.20,0.43)]"
```

**출력(원문, 4행).**

```
MFU  5.0% eff=  4.74 TFLOPS | 140B-tok     344313 h (  39.28 y) | 4.05T-tok    9960474 h ( 1136.3 y)
MFU 10.0% eff=  9.49 TFLOPS | 140B-tok     172156 h (  19.64 y) | 4.05T-tok    4980237 h (  568.1 y)
MFU 20.0% eff= 18.98 TFLOPS | 140B-tok      86078 h (   9.82 y) | 4.05T-tok    2490119 h (  284.1 y)
MFU 43.0% eff= 40.80 TFLOPS | 140B-tok      40036 h (   4.57 y) | 4.05T-tok    1158195 h (  132.1 y)
```

**MFU 를 43%(데이터센터 최고치)로 올려도 4.6년, 20%면 9.8년이다. 결론은 MFU 가정에 의존하지 않는다.**

비용 환산(위 20% 행 기준, `86,078 h`):

```
python -c "h=[5.88e21/((759/8)*1e12*m)/3600 for m in (0.10,0.20,0.43)]; print('hours', [round(x) for x in h]); print('rent 2usd/h', [round(x*2) for x in h]); print('elec', [round(x*0.18*0.15,1) for x in h]); print('H100 400TF eff 140B hours %.0f'%(5.88e21/400e12/3600))"
```

```
hours [172156, 86078, 40036]
rent 2usd/h [344313, 172156, 80073]
elec [4648.2, 2324.1, 1081.0]
H100 400TF eff 140B hours 4083
```

- 자가 전력: `86,078 h × 0.18 kW × $0.15/kWh = $2,324`.
- 임대($2/GPU시간, E114): `$172,156`.
- 참고: 같은 5.88e21 FLOPs 를 **H100 1장(실효 400 TFLOPS)** 으로 돌리면 **4,083 시간(170일)**. 즉 "GPU 를 빌려도 1장으로는 안 되고", Llama 3 급은 16K 장을 쓴다(E113).

파인튜닝 비용(7B, 6ND 근사):

```
python -c "eff=(759/8)*1e12*0.20; print('eff %.2f TFLOPS'%(eff/1e12)); print('7B tok/s = %.0f'%(eff/(6*7e9))); [print('SFT %5.0fM tok -> %8.1f h'%(d/1e6,6*7e9*d/eff/3600)) for d in (1e7,5e7,2e8)]; print('distill gen 1B tok @60tok/s = %.0f h (%.0f d)'%(1e9/60/3600,1e9/60/86400)); print('student 1B tok = %.0f h'%(6*7e9*1e9/eff/3600))"
```

```
eff 18.98 TFLOPS
7B tok/s = 452
SFT    10M tok ->      6.1 h
SFT    50M tok ->     30.7 h
SFT   200M tok ->    123.0 h
distill gen 1B tok @60tok/s = 4630 h (193 d)
student 1B tok = 615 h
```

- SFT 50M 토큰 = **30.7 h**, 처리량 **452 tok/s**(7B 학습 기준).
- 증류: 교사 7B 가 1B 토큰을 **우리 baseline 60 tok/s** 로 생성하면 **4,630 h(193일)**. 학생 7B 1 epoch 는 615 h. 합계 5,245 h.

### 4. 학습 메모리 하한 — 16GB 에서 가능한가

```
python -c "[print('%-6s weights2 %5.1f + grads2 %5.1f + masterfp32 4 %5.1f + adam8 %5.1f = %6.1f GB'%(n,p*2/1e9,p*2/1e9,p*4/1e9,p*8/1e9,p*16/1e9)) for n,p in (('7B',7e9),('14B',14e9))]"
```

```
7B     weights2  14.0 + grads2  14.0 + masterfp32 4  28.0 + adam8  56.0 =  112.0 GB
14B    weights2  28.0 + grads2  28.0 + masterfp32 4  56.0 + adam8 112.0 =  224.0 GB
```

**7B 전체 학습(full pretraining, Adam mixed precision)의 모델 상태만 112 GB** 다. 16GB 카드의 7배다. QLoRA 가 5,048 MB 4bit 베이스 + 시퀀스당 18 MB 그래디언트로 65B 를 48GB 에 넣는 것(E117)은 **동결 베이스 + 어댑터만 학습**하는 경로이고, 사전학습에는 그 경로가 없다(모든 가중치가 학습 대상).

---

## 우리 환경 적용성

**1) 파인튜닝은 우리 baseline 네 숫자를 하나도 바꾸지 않는다.**
LoRA 는 "unlike adapters, no additional inference latency"(E116), DoRA 는 "do not introduce any extra latency during the inference compared to the original model"(E118), HF PEFT 공식 문서는 어댑터를 붙인 채 두면 "you may encounter latency issues during inference" 이므로 "merge_and_unload()" 로 병합해 지연을 없애라고 안내한다(E119). 즉 **어댑터를 병합하면 원본과 같아지고(0%), 병합하지 않으면 느려진다(음의 이득)**. `TTFT 21300 ms` 든 `60 tok/s` 든 변하지 않는다.

**2) 우리 워크로드에서 속도를 정하는 것은 토큰 수다.** baseline 을 분해하면:
- TTFT 21,300 ms 는 (a) 유휴 90초 이상 뒤 콜드 성분 약 21.3초(CANON L-07)와 (b) 길이 비례 prefill 0.4 ms/토큰(CANON TP-04)이 겹친 값이다. 학습은 prefill 커널도, KV cache 도, 배치 스케줄러도 건드리지 않는다.
- 단일 60 tok/s는 문서 표기(CANON TP-01, 인용), 5동시 59.2는 미측정(TP-08)이라 −1.3% 포화 계산은 성립하지 않는다. 우리 실측 5동시는 24k 27.31, 2k 28.89 tok/s(CANON TP-06·TP-07)다.
- 따라서 학습으로 얻을 수 있는 유일한 경로는 "같은 답을 더 적은 토큰으로 내게 만들기"뿐이고, 그 효과는 `총 지연 ≈ TTFT + 출력토큰/60 × 1000` 로 계산된다. 출력 200→140 토큰이면 후단이 3,333 ms→2,333 ms 로 **30% 감소**한다. 단 이 경로는 아래 "실패·역효과" 1항의 반대 위험과 맞물린다.

**3) 메모리: 학습과 서빙은 동시에 못 한다.** `GPU_MEM_UTIL 0.90` 이면 vLLM 이 16GB 중 약 14.4GB 를 선점한다. 7B QLoRA 실측 피크는 14.7~15.9GB(E117 의 분해: 4bit 베이스 5,048 MB + 시퀀스당 18 MB + 활성)이고, DoRA 는 "extra memory during backpropagation" 이 추가된다(E118). **즉 5 slots 서빙을 내린 뒤에만 학습이 가능**하고, 학습 중 서비스는 중단된다.

**4) AWQ 위에 LoRA 를 병합하는 등가성 — 미확인.** 우리 베이스는 `Qwen2.5-7B-Instruct-AWQ` 다. HF PEFT 의 병합(E119)은 로드된 가중치에 어댑터를 더하는 절차이고, 4bit 양자화 가중치에 그대로 더했을 때 FP16 병합 후 재양자화와 같은 결과가 나오는지는 **1차 자료에서 확인하지 못했다.** 이 등가성이 깨지면 (a) 경로는 "속도 이득 0" 이 아니라 "품질 손실" 이 된다.

**5) from-scratch·증류는 우리 환경에서 산술적으로 배제된다.** 112GB 모델 상태(4절)를 16GB 에 넣으려면 CPU offload 가 필수이고, offload 는 PCIe 대역으로 시간을 몇 배로 늘린다. 4.57년(최선 MFU)에 그 배수를 곱하면 논의할 가치가 없다.

---

## 실패·역효과

**1) 파인튜닝은 출력을 길게 만들어 TTFT 이후 구간을 악화시킬 수 있다.**
자동 평가가 긴 출력을 선호한다는 것은 측정된 사실이다 — "AlpacaEval is known to favor models that generate longer outputs"(E125). 선호 기반 튜닝이 이 편향을 학습하면 출력 토큰이 늘고, 우리 환경에서는 `토큰/60 tok/s` 만큼 지연이 **비례해 증가**한다. 속도 관점에서 파인튜닝은 **중립이 아니라 음(−)의 후보**다. 출력 길이 변화는 반드시 별도로 측정해야 한다.

**2) DoRA 는 학습 메모리를 더 쓴다.** DoRA 논문은 역전파에서 추가 메모리가 필요하다고 명시한다("This divergence necessitates extra memory during backpropagation", E118). 16GB 경계(피크 14.7~15.9GB, E117)에서 이 추가분은 **OOM 으로 직결**된다. 속도 이득은 0인데 실패 확률만 올라간다.

**3) 어댑터를 병합하지 않고 서빙하면 지연이 늘어난다.** HF PEFT 는 병합하지 않을 때의 지연 문제를 명시하고 `merge_and_unload()` 를 권한다(E119). vLLM 은 어댑터를 "minimal overhead" 로 서빙한다고 하지만(E120), 이는 **어댑터를 붙이는 비용이 작다**는 뜻이지 **원본보다 빨라진다**는 뜻이 아니다. 두 문서 어디에도 처리량 증가 주장은 없다.

**4) "2× 빠른 학습"을 서빙 속도로 오독하는 함정.** Unsloth 공식 문서의 "2× faster with 70% less VRAM"(E121)은 **학습** 지표다. 우리가 줄이려는 것은 TTFT 21300 ms 와 60 tok/s 이고, 이 수치들은 학습 프레임워크와 무관하다. LoRA 원논문의 "higher training throughput"(E116)도 같은 함정이다.

**5) from-scratch 는 Chinchilla 예산조차 9.8년이다.** 140B 토큰이 "최적"인데, 현행 7B 모델은 그 29배(4.05T, E115)를 쓴다. 즉 **최적점을 골라도 9.8년, 현실 관행을 따르면 284년**이다. 비용도 전력 $2,324 → $67,233 으로 29배가 된다.

**6) 증류는 "교사가 이미 있고 학생이 여럿"일 때만 이긴다.** 증류 스케일링 법칙 논문의 결론은 조건부다 — "if only one student is to be distilled and a teacher also requires training, supervised learning is generally preferable"(E124). 우리는 학생 1개, 교사도 직접 학습해야 하는 조건이므로 **증류가 지도학습보다 불리한 쪽**에 정확히 해당한다. 게다가 교사 토큰 1B 생성에 193일이 든다(3절).

**7) 원 논문의 전제가 우리와 다르다.** LoRA·QLoRA·DoRA 의 "추론 비용 없음"은 **FP16/BF16 베이스 + 병합** 전제다(E116·E118·E119). 우리는 AWQ 4bit 서빙이므로, 병합 등가성이 확인되기 전까지 이 보장을 우리 환경에 그대로 옮길 수 없다(위 "우리 환경 적용성" 4항).

---

## 미확인

**U1. 5060 Ti 의 BF16 dense TFLOPS 공식 수치 — 미확인.** NVIDIA 공식 표는 "759 AI TOPS" 만 주고 정밀도별 TFLOPS 를 적지 않는다(E122). 본 문서는 AI TOPS/8(94.88)과 FP32×4(94.74) 두 경로의 일치로 94.9 TFLOPS 를 채택했으나, **두 경로 모두 가정에 의존**한다(AI TOPS 의 정밀도 = FP4 가정, 소비자 Blackwell 의 dense BF16 = 4×FP32 가정). 해소: `torch.matmul` 마이크로벤치로 실측.

**U2. 단일 소비자 카드의 학습 MFU — 미확인.** 20% 는 데이터센터 38~43%(E113)에서 아래로 잡은 **가정**이다. 해소: 7B QLoRA 1시간 실행 후 `tokens/s × 6N` 으로 실효 FLOPS 역산.

**U3. AWQ 가중치 + LoRA 병합의 등가성 — 미확인.** 1차 자료에 4bit 양자화 가중치에 대한 병합 등가성 서술이 없다. 해소: 동일 데이터로 (i) FP16 병합→AWQ 재양자화, (ii) AWQ 위 직접 병합 두 경로의 로짓 차이를 측정.

**U4. 코딩 파인튜닝이 출력 토큰 수를 줄이는가 — 미확인.** 문헌은 "긴 출력 선호"(E125)라는 방향만 준다. 코딩 태스크에서 SFT 후 평균 출력 길이가 줄었다는 1차 측정을 찾지 못했다. 해소: SFT 전/후 동일 100 프롬프트의 평균 출력 토큰과 `tok/s` 를 기록.

**U5. 증류의 품질 회복률 — 미확인.** E124 는 "언제 이기는가"의 조건만 주고, 7B 교사 → 7B 학생 증류의 회복률 수치는 주지 않는다.

---

## 출처

| ID | 유형 | 제목 | 저자/소유자 | 게시일/commit | 접근일 | URL | 인용문 |
|---|---|---|---|---|---|---|---|
| E111 | 논문(arXiv) | Training Compute-Optimal Large Language Models | Jordan Hoffmann 외 21인 (DeepMind) | 2022-03-29 (v1) | 2026-11-28 | https://arxiv.org/abs/2203.15556 | "under the constraint FLOPs(N,D)≈6ND" |
| E112 | 논문(arXiv) | 동일 (Table A3 / Table 3) | 동일 | 2022-03-29 (v1) | 2026-11-28 | https://arxiv.org/html/2203.15556v1 | "Estimated optimal training FLOPs and training tokens for various model sizes." |
| E113 | 논문(arXiv) | The Llama 3 Herd of Models | Aaron Grattafiori 외 (Meta) | 2024-07-31 (v1) / 2024-11-23 (v3) | 2026-11-28 | https://arxiv.org/abs/2407.21783 | "pre-trained using 3.8×10^25 FLOPs, almost 50× more than the largest version of Llama 2" |
| E114 | 논문(arXiv) | DeepSeek-V3 Technical Report | DeepSeek-AI | 2024-12-27 (v1) / 2025-02-18 (v2) | 2026-11-28 | https://arxiv.org/abs/2412.19437 | "assuming the rental price of the H800 GPU is $2 per GPU hour, our total training costs amount to only $5.576M" |
| E115 | 논문(arXiv) | 2 OLMo 2 Furious | Team OLMo (Allen Institute for AI) | 2024-12-31 (v1) / 2025-10-08 (v3) | 2026-11-28 | https://arxiv.org/abs/2501.00656 | "OLMo 2 7B is trained on 4.05 trillion tokens" |
| E116 | 논문(arXiv) | LoRA: Low-Rank Adaptation of Large Language Models | Edward J. Hu 외 (Microsoft) | 2021-06-17 (v1) / 2021-10-16 (v2) | 2026-11-28 | https://arxiv.org/abs/2106.09685 | "despite having fewer trainable parameters, a higher training throughput, and, unlike adapters, no additional inference latency" |
| E117 | 논문(arXiv) | QLoRA: Efficient Finetuning of Quantized LLMs | Tim Dettmers 외 (UW) | 2023-05-23 (v1) | 2026-11-28 | https://arxiv.org/abs/2305.14314 | "the 4-bit base model consumes 5,048 MB of memory" |
| E118 | 논문(arXiv) | DoRA: Weight-Decomposed Low-Rank Adaptation | Shih-Yang Liu 외 (NVIDIA/HKUST) | 2024-02-14 (v1) / 2024-07-09 (v6) | 2026-11-28 | https://arxiv.org/abs/2402.09353 | "LoRA and its related variants do not introduce any extra latency during the inference compared to the original model" |
| E119 | 공식 문서 | PEFT — LoRA developer guide | Hugging Face | 2026-11-28 접근 시점 문서 | 2026-11-28 | https://huggingface.co/docs/peft/main/developer_guides/lora | "You could also merge the adapter weights with the base model to eliminate inference latency." |
| E120 | 공식 문서 | LoRA Adapters — vLLM v0.11.0 | vLLM project | v0.11.0 문서 | 2026-11-28 | https://docs.vllm.ai/en/v0.11.0/features/lora.html | "Adapters can be efficiently served on a per request basis with minimal overhead." |
| E121 | 공식 문서 | Unsloth Docs (홈) | Unsloth AI | 2026-11-28 접근 시점 문서 | 2026-11-28 | https://docs.unsloth.ai/ | "Train LLMs, diffusion, TTS, and embedding models 2× faster with 70% less VRAM with no accuracy loss" |
| E122 | 공식 문서(제품 스펙) | GeForce RTX 5060 Family — 사양표 | NVIDIA | 2026-11-28 접근 시점 | 2026-11-28 | https://www.nvidia.com/en-us/geforce/graphics-cards/50-series/rtx-5060-family/ | "NVIDIA CUDA Cores 4608 … Tensor Cores (AI) 5th Generation 759 AI TOPS … Boost Clock (GHz) 2.57" |
| E123 | 논문(arXiv) | Distilling the Knowledge in a Neural Network | Geoffrey Hinton, Oriol Vinyals, Jeff Dean (Google) | 2015-03-09 (v1) | 2026-11-28 | https://arxiv.org/abs/1503.02531 | "compress the knowledge in an ensemble into a single model which is much easier to deploy" |
| E124 | 논문(arXiv) | Distillation Scaling Laws | Dan Busbridge 외 (Apple) | 2025-02-12 (v1) / 2025-07-25 (v2) | 2026-11-28 | https://arxiv.org/abs/2502.08606 | "if only one student is to be distilled and a teacher also requires training, supervised learning is generally preferable" |
| E125 | 논문(arXiv) | Length-Controlled AlpacaEval | Yann Dubois 외 (Stanford) | 2024-04-06 (v1) / 2025-03-10 (v2) | 2026-11-28 | https://arxiv.org/abs/2404.04475 | "AlpacaEval is known to favor models that generate longer outputs" |

출처 하한 점검: 논문 10편 11항목(E111·E112 는 같은 논문, E113~E118, E123~E125), 공식 문서 4건(E119~E122). 요구 하한(논문 5건, 공식 문서 3건)을 넘는다.

---

## 정정 이력

| 날짜 | 이전값 → 새값 | 근거 |
|---|---|---|
| 2026-11-28 | baseline 라벨: 60=TP-01(인용), 59.2=TP-08(미측정), 24k=TP-06(27.31 실측). 구 29.6~34.9는 V11 문서 기재값 | CANON §1 |
| 2026-11-28 | "TTFT 21300 ms는 prefill 지배" → "콜드(L-07)+길이 비례 prefill(TP-04) 두 성분" | CANON L-07·TP-04 |
| 2026-11-28 | "단일 60→5동시 59.2 = 이미 포화(−1.3%)" → "정의가 달라 계산 불가, 실측 24k 27.31/2k 28.89" | CANON TP-01·TP-06·TP-07·TP-08 |
