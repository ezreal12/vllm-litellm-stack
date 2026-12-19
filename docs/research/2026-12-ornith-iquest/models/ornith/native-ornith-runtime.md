# Ornith-1.0-9B 1스트림 런타임과 16GB 적재 판정

- 작성일: 2026-12-04
- 상태: **레시피·산술 판정**. 이 서버에서 아직 기동하지 않았다.
- 전제: 16GB 단일 GPU(RTX 5060 Ti 16GB, `sm_120`, `nvidia-smi` 총량 16,311 MiB 급), Windows + Docker Desktop/WSL2.
- A안: **한 번에 한 모델만 GPU에 올린다.** Ornith와 IQuest를 동시에 상주시키지 않는다. vLLM 컨테이너 1개만 띄우고, 종료 후 `docker ps`와 `nvidia-smi`로 VRAM free를 확인한다.
- **프로덕션 `infra/docker-compose.yml`과 `infra/.env`는 수정하지 않는다.** 실험은 임시 project/override/compose 또는 일회성 `docker run`으로만 한다.

## 0. 결론

| 시나리오 | 판정 | 핵심 이유 |
|---|---|---|
| bf16, 1스트림 | **불가** | 가중치 18.82 GB(17.53 GiB) > GPU 총량 15.93 GiB |
| 4-bit, 1스트림 32k | **조건부 가능(추정)** | 가중치 ~7.2 GiB + KV 1.0 GiB + state 0.05 GiB + overhead 1.0–1.5 GiB ≈ 9.3–9.8 GiB |
| 4-bit, 1스트림 128k | **경계** | KV 4.0 GiB 추가 → ≈ 12.3–12.8 GiB |
| 4-bit, 1스트림 262k | **불가** | KV 8.0 GiB 추가 → ≈ 16.3–16.8 GiB |
| 4-bit, 5×15,360 | **산술상 가능** | KV+state 2.58 GiB + 가중치 ~7.2 GiB + overhead ≈ 10.8–11.3 GiB |
| 현재 vLLM v0.11.0 | **불가** | tag `v0.11.0`에 `qwen3_5.py` 없음 (HTTP 404) |

- 1스트림 권장 시작점: **4-bit 체크포인트 + `--max-model-len 32768` + `--max-num-seqs 1`**.
- `262144`는 모델 최대값일 뿐 16GB에서 쓸 수 있는 값이 아니다.

---

## 1. 현재 서버와의 차이

| 항목 | 현재 프로덕션 | Ornith 실험 |
|---|---|---|
| vLLM 이미지 | `vllm/vllm-openai:v0.11.0` (`infra/docker-compose.yml:14`) | `vllm/vllm-openai:v0.19.1` 이상(태그 존재는 `docker manifest inspect`로 확인) |
| 모델 | `Qwen/Qwen2.5-Coder-7B-Instruct-AWQ` (`infra/docker-compose.yml:24`) | Ornith-1.0-9B **4-bit** |
| 컨텍스트 | `.env`의 `MAX_MODEL_LEN` (파일 값은 읽지 않음) | 32,768부터 |
| 동시성 | `.env`의 `MAX_NUM_SEQS` (파일 값은 읽지 않음) | 1 |
| tool parser | `hermes` (`infra/docker-compose.yml:47`) | `qwen3_xml` (vLLM) / `qwen3_coder` (SGLang) |

- vLLM `v0.11.0`에는 Qwen3.5 모델 파일이 없다. raw.githubusercontent에서 `v0.11.0/vllm/model_executor/models/qwen3_5.py`는 **404**, `v0.19.1/...`는 **200**을 확인했다(2026-12-04).
- 따라서 엔진 업그레이드 없이 현재 컨테이너 설정만 바꿔서는 Ornith를 올릴 수 없다.

---

## 2. 16GB 예산 계산

### 2.1 사용 가능한 VRAM

- 총량: 16,311 MiB = **15.93 GiB** (`infra/README.md`의 16,311 MiB 급 표기).
- `--gpu-memory-utilization 0.90` → 14,680 MiB = **14.33 GiB**.
- WDDM은 데스크톱과 VRAM을 공유하므로 **1–1.5 GiB를 남긴다**(`infra/README.md` 설정값 표). 실사용 상한은 대략 **12.8–13.3 GiB**로 보는 것이 안전하다.

### 2.2 부품별 추정

| 부품 | 추정 | 근거 |
|---|---:|---|
| 4-bit 가중치 | 7.22 GiB (범위 4.38–8.0) | `native-ornith-arch.md` §4.2 |
| full attention KV, 32k 1스트림 | 1.00 GiB | 32,768 B/token × 32,768 tokens |
| GDN state, 1스트림 | 0.048 GiB | 49.125 MiB/seq |
| activation + CUDA graph | 1.0–1.5 GiB | 로컬 7B 기준 경험값(이 모델 실측 아님) |
| **합계(32k)** | **9.3–9.8 GiB** | |

- 128k면 KV가 4.00 GiB로 늘어 **12.3–12.8 GiB**다.
- 262k면 KV가 8.00 GiB로 늘어 **16.3–16.8 GiB**다. 이는 14.33 GiB util 예산을 넘고, WDDM 여유까지 생각하면 확실히 불가하다.
- 5×15,360이면 KV 2.34 GiB + state 0.24 GiB라 **10.8–11.3 GiB**다. 산술상 16GB에 들어간다.

> 위 표는 **추정**이다. 실제 값은 기동 로그의 `GPU KV cache size`, mamba pool 크기, `nvidia-smi`로 확정한다.

---

## 3. 1스트림 vLLM 레시피

### 3.1 사전 조건

1. 프로덕션 vLLM 컨테이너가 GPU를 쓰고 있으면 중지해 VRAM을 비운다. **compose 파일은 건드리지 않는다.**
   ```bat
   docker ps --format "table {{.Names}}\t{{.Image}}\t{{.Status}}"
   docker stop local-llm-vllm
   nvidia-smi --query-gpu=memory.total,memory.free,memory.used --format=csv
   ```
2. `nvidia-smi`의 free가 최소 14 GiB 이상인지 확인한다. 데스크톱 브라우저/앱이 VRAM을 잡고 있으면 닫는다.
3. 실험용 포트는 프로덕션(18000/14000/19090)과 겹치지 않게 **18001**을 쓴다.
   ```bat
   netstat -ano | findstr ":18001"
   ```

### 3.2 4-bit 체크포인트 준비

- bf16 원본(`ornith-ai/Ornith-1.0-9B`)은 16GB에 올릴 수 없다.
- HF에는 101개의 quantization 파생 모델이 있지만, **공식 4-bit 체크포인트가 무엇인지는 미확인**이다. 다음을 확인한 뒤 쓴다.
  - 해당 repo `config.json`에 `quantization_config`가 있는지
  - vLLM 0.19.1에서 `quantization`이 자동 인식되는지 (`gptq_marlin`, `awq_marlin`, `fp8` 등)
  - Qwen3.5 GDN 양자화 경로가 동작하는지 (v0.19.0 #37448, 열린 PR #62636)
- 아래 예시의 `<4BIT_REPO>`는 검증된 체크포인트로 치환한다.

### 3.3 실행

임시 named volume을 써서 프로덕션 `vllm-models` 볼륨과 섞지 않는다.

```bat
docker run --rm --gpus all ^
  --name ornith-w1 ^
  -p 18001:8000 ^
  -v ornith-hf:/root/.cache/huggingface ^
  -e HF_HOME=/root/.cache/huggingface ^
  vllm/vllm-openai:v0.19.1 ^
  --model <4BIT_REPO> ^
  --served-model-name Ornith-1.0-9B ^
  --max-model-len 32768 ^
  --max-num-seqs 1 ^
  --gpu-memory-utilization 0.90 ^
  --enable-prefix-caching ^
  --enable-auto-tool-choice ^
  --tool-call-parser qwen3_xml ^
  --reasoning-parser qwen3 ^
  --trust-remote-code
```

- `--quantization`은 체크포인트가 자동 인식되지 않을 때만 명시한다. 값을 추측해 넣지 말고 `config.json`의 `quantization_config`를 먼저 읽는다.
- OOM이면 순서대로: `--max-model-len 16384` → `--gpu-memory-utilization 0.85` → `--enforce-eager`.
- `--enforce-eager`는 CUDA graph 메모리를 줄이지만 처리량이 떨어진다.
- `--max-model-len 262144`는 16GB에서 쓰지 않는다(§2).

### 3.4 SGLang 대안

```bat
python -m sglang.launch_server ^
  --model-path <4BIT_REPO> ^
  --served-model-name Ornith-1.0-9B ^
  --host 0.0.0.0 --port 18001 ^
  --context-length 32768 ^
  --mem-fraction-static 0.85 ^
  --tool-call-parser qwen3_coder ^
  --reasoning-parser qwen3
```

- SGLang에서 동시 요청 수를 1로 제한하는 정확한 플래그 이름은 이 문서에서 확인하지 않았다. `python -m sglang.launch_server --help`로 확인한다.
- SGLang은 v0.5.9 이상이 필요하다. `v0.5.8`에는 `qwen3_5.py`가 없다(HTTP 404).

---

## 4. 기동·검증 절차

### 4.1 컨테이너/VRAM

```bat
docker ps --format "table {{.Names}}\t{{.Image}}\t{{.Status}}"
nvidia-smi --query-gpu=memory.total,memory.free,memory.used --format=csv
```

- vLLM 컨테이너가 **1개만** 떠 있어야 한다.
- 기동 로그에서 KV pool과 mamba pool을 확인한다.
  ```bat
  docker logs ornith-w1 2>&1 | findstr /i "KV cache mamba state"
  ```
- 로그의 KV 크기가 §2의 1.0 GiB(32k)와 크게 다르면 `--max-model-len`/`--gpu-memory-utilization`을 다시 본다.

### 4.2 API

```bat
curl -s http://127.0.0.1:18001/v1/models -H "Authorization: Bearer EMPTY"
```

```bat
curl -s http://127.0.0.1:18001/v1/chat/completions ^
  -H "Content-Type: application/json" ^
  -H "Authorization: Bearer EMPTY" ^
  -d "{\"model\":\"Ornith-1.0-9B\",\"messages\":[{\"role\":\"user\",\"content\":\"Reply with OK.\"}],\"max_tokens\":32}"
```

통과 조건:
- HTTP 200, `choices[0].message.content` 비어 있지 않음.
- `choices[0].message.reasoning_content`가 별도로 존재(빈 문자열 허용).
- `finish_reason`이 `stop`.

### 4.3 tool call

```bat
curl -s http://127.0.0.1:18001/v1/chat/completions ^
  -H "Content-Type: application/json" ^
  -H "Authorization: Bearer EMPTY" ^
  -d "{\"model\":\"Ornith-1.0-9B\",\"messages\":[{\"role\":\"user\",\"content\":\"What is the weather in Paris? Use the tool.\"}],\"tools\":[{\"type\":\"function\",\"function\":{\"name\":\"get_weather\",\"description\":\"Get weather\",\"parameters\":{\"type\":\"object\",\"properties\":{\"city\":{\"type\":\"string\"}},\"required\":[\"city\"]}}}],\"tool_choice\":\"auto\",\"max_tokens\":256}"
```

통과 조건:
- `choices[0].message.tool_calls[0].function.name == "get_weather"`
- `arguments`가 유효한 JSON
- `finish_reason == "tool_calls"`

### 4.4 종료와 원복

```bat
docker stop ornith-w1
docker ps
nvidia-smi --query-gpu=memory.total,memory.free,memory.used --format=csv
```

- `docker ps`에 Ornith 컨테이너가 없어야 한다.
- `nvidia-smi` free가 기동 전 수준으로 돌아와야 한다.
- 프로덕션을 다시 올릴 때는 파일을 수정하지 않고 `docker start local-llm-vllm`로 컨테이너만 재시작한다.

---

## 5. 16GB 판정 상세

| 시나리오 | 가중치 | KV | state | overhead | 합계 | util 14.33 GiB 대비 |
|---|---:|---:|---:|---:|---:|---|
| bf16 1×32k | 17.53 | 1.00 | 0.05 | 1.0–1.5 | 19.6–20.1 | **초과** |
| 4-bit 1×32k | 7.22 | 1.00 | 0.05 | 1.0–1.5 | 9.3–9.8 | **여유 4.5–5.0** |
| 4-bit 1×128k | 7.22 | 4.00 | 0.05 | 1.0–1.5 | 12.3–12.8 | **여유 1.5–2.0(경계)** |
| 4-bit 1×262k | 7.22 | 8.00 | 0.05 | 1.0–1.5 | 16.3–16.8 | **초과** |
| 4-bit 5×15,360 | 7.22 | 2.34 | 0.24 | 1.0–1.5 | 10.8–11.3 | **여유 3.0–3.5** |

- bf16은 가중치만으로 17.53 GiB라 GPU 총량 15.93 GiB를 넘는다. KV를 0으로 둬도 불가하다.
- 4-bit 32k는 **가능성이 가장 높은 시작점**이다. 단, 4-bit 체크포인트의 실제 크기와 vision tower 로드 여부에 따라 ±1 GiB 변동이 있다.
- 128k는 WDDM 여유(1–1.5 GiB)를 확보하면 경계다. 데스크톱 앱을 닫고 `nvidia-smi` free를 확인한 뒤 시도한다.
- 262k는 산술적으로 불가하다. 카드의 `--max-model-len 262144`를 그대로 쓰지 않는다.
- 5×15,360은 A안(직렬)에서는 동시에 다른 모델을 올리지 않으므로, Ornith 단독으로는 산술상 들어간다. 다만 5동시 스케줄링·preempt·state pool은 실측이 필요하다.

---

## 6. 리스크와 미확인

| 항목 | 내용 | 확인 방법 |
|---|---|---|
| 4-bit 체크포인트 | 공식 4-bit repo가 무엇인지 미확인. 파생 101개 존재 | HF 파일 목록, `quantization_config`, 로드 후 `nvidia-smi` |
| GDN 양자화 | v0.19.0 #37448, 열린 PR #62636. 임베딩 양자화 경로 변동 | vLLM 0.19.1 실제 로드/생성 |
| vision tower | 9.41B에 vision encoder 포함. 텍스트 전용에서 내려가는지 미확인 | 엔진 `--help`, 로드 후 VRAM |
| parser | vLLM `qwen3_xml` vs SGLang `qwen3_coder` | 두 엔진에서 `tool_calls`/`finish_reason` 비교 |
| Transformers 버전 | 카드 ≥5.8.1, vLLM 0.19.1 릴리스 노트는 Transformers 5.5.3 업그레이드 | `pip show transformers`, 기동 로그 |
| state dtype | temporal이 fp32인지 bf16인지 | 기동 로그 mamba pool 크기 |
| FP8 KV | `--kv-cache-dtype fp8`로 KV 절반 가능성. sm_120 품질/지원 미확인 | 별도 실험, 품질 비교 |
| MTP | `mtp_num_hidden_layers: 1`. speculative decoding 켜면 메모리 증가 | 기본 off 유지 |
| WDDM | 데스크톱과 VRAM 공유 | 실험 전 free 확인, 브라우저 종료 |

---

## 7. 출처

- 모델카드/레시피: https://huggingface.co/ornith-ai/Ornith-1.0-9B
- config: https://huggingface.co/ornith-ai/Ornith-1.0-9B/raw/main/config.json
- vLLM PR #34110: https://github.com/vllm-project/vllm/pull/34110
- vLLM v0.19.1: https://github.com/vllm-project/vllm/releases/tag/v0.19.1
- vLLM qwen3_5.py (v0.19.1): https://github.com/vllm-project/vllm/blob/v0.19.1/vllm/model_executor/models/qwen3_5.py
- SGLang PR #18489: https://github.com/sgl-project/sglang/pull/18489
- SGLang v0.5.9: https://github.com/sgl-project/sglang/releases/tag/v0.5.9
- 현재 구성: `infra/docker-compose.yml:14`, `:24`, `:47`
- 16GB/16,311 MiB, WDDM 1–1.5 GiB: `infra/README.md`
- KV/state 계산: `native-ornith-arch.md` §3
