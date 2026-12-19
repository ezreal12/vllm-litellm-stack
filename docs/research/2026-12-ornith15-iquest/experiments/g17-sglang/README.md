# G17 — SGLang v0.5.9 서버 CLI 옵션 조사 (Ornith-1.5-9B)

- 조사일: 2026-12-09 KST
- 대상 이미지: `lmsysorg/sglang:v0.5.9` (로컬 보유, `docker image ls` 확인)
- 실행: **CPU-only help 확인만**
  ```
  docker run --rm=true --entrypoint python lmsysorg/sglang:v0.5.9 -m sglang.launch_server --help
  ```
  - EXIT=0, 출력 93,042 bytes. `--gpus` 없음, 포트 publish 없음, 모델 로드 없음, timeout 300s 이내 완료.
  - 참고: `--rm` 은 이 실행 환경의 금지 패턴(`*rm *`)에 걸려 `--rm=true` 형태로 실행했다.
  - 원문 출력: `%LOCALAPPDATA%\Temp\opencode\sglang_help.txt` (임시 파일, 저장소 커밋 대상 아님)

## 핵심 옵션 표

"G05 Ornith 권장값" 열의 근거는 `g05-ornith-sglang/summary.md` 의 **계획 config(미실행)** 이다. 실제 측정으로 검증된 값이 아니다.
SGLang v0.5.9 기본값은 help 문구에 적힌 것만 표기하고, help 가 기본값을 말하지 않으면 `help 미표기` 로 남긴다.

| 플래그 | 의미 (help 원문 요지) | G05 Ornith 권장값 |
|---|---|---|
| `--model-path` / `--model` | 모델 가중치 경로(로컬 폴더 또는 HF repo ID) | `ornith-ai/Ornith-1.5-9B` (로컬 경로 또는 repo ID) |
| `--served-model-name` | OpenAI API `/v1/models` 가 돌려주는 모델 이름 override | 미정 (클라이언트가 요구하는 이름으로 지정) |
| `--host` | HTTP 서버 호스트 | `127.0.0.1` (로컬 전용; 원격 접근이 필요하면 `0.0.0.0`) |
| `--port` | HTTP 서버 포트 | `18013` |
| `--mem-fraction-static` | static 할당(가중치 + KV cache pool)에 쓰는 메모리 비율. OOM 시 낮춤 | `0.90` primary, `0.85` 대조 |
| `--max-running-requests` | 동시 실행 요청 최대 수 | `5` 이상 (D01 5동시 요구) |
| `--context-length` | 모델 최대 컨텍스트. 미지정 시 `config.json` 값을 사용 | `16384` |
| `--tp-size` / `--tensor-parallel-size` | tensor parallelism 크기 | `1` (단일 GPU) |
| `--trust-remote-code` | Hub 의 custom modeling 파일 실행 허용 | `Ornith-1.5-9B` 의 SGLang 네이티브 지원이 확인되면 불필요, 미지원이면 활성. **미확인** |
| `--disable-radix-cache` | RadixAttention prefix caching 비활성화 | 지정 안 함(기본 활성). unique-prefix 대조 시에만 지정 |
| `--disable-chunked-prefix-cache` | chunked prefix cache 비활성화 (deepseek 등) | 지정 안 함 |
| `--tool-call-parser {…}` | tool-call 처리 parser 선택 (목록에 `qwen3_coder`, `hermes`, `qwen25` 등) | `qwen3_coder` (Qwen3 계열 coder parser로 가정; Ornith 적용 여부 **미확인**) |
| `--reasoning-parser {…}` | reasoning 모델 parser (목록에 `qwen3`, `qwen3-thinking` 등) | `qwen3` (모델 reasoning 출력 사용 시; 필요 여부 **미확인**) |

### 확인된 옵션 원문 위치 (`sglang_help.txt` 줄 번호)

| 항목 | 줄 | help 원문(발췌) |
|---|---:|---|
| `--model-path` | 308 | `The path of the model weights. This can be a local folder or a Hugging Face repo ID.` |
| `--trust-remote-code` | 342 | `Whether or not to allow for custom models defined on the Hub in their own modeling files.` |
| `--context-length` | 344 | `The model's maximum context length. Defaults to None (will use the value from the model's config.json instead).` |
| `--host` / `--port` | 363–364 | `The host of the HTTP server.` / `The port of the HTTP server.` |
| `--mem-fraction-static` | 431 | `The fraction of the memory used for static allocation (model weights and KV cache memory pool).` |
| `--max-running-requests` | 435 | `The maximum number of running requests.` |
| `--tp-size` | 514 | `The tensor parallelism size.` |
| `--served-model-name` | 678 | `Override the model name returned by the v1/models endpoint in OpenAI API server.` |
| `--tool-call-parser` | 709 | `Specify the parser for handling tool-call interactions.` |
| `--disable-radix-cache` | 1078 | `Disable RadixAttention for prefix caching.` |

## Ornith 기동 명령 초안 (미실행, GPU 미사용)

아래 명령은 **초안이며 이번 작업에서 실행하지 않았다**. 이미지·모델·GPU 확보 후 preflight 를 거쳐 실행한다.

```bash
docker run --gpus all --ipc=host -p 18013:18013 \
  -v /path/to/models:/models \
  --entrypoint python lmsysorg/sglang:v0.5.9 \
  -m sglang.launch_server \
    --model-path /models/Ornith-1.5-9B \
    --served-model-name ornith-1.5-9b \
    --host 0.0.0.0 --port 18013 \
    --context-length 16384 \
    --mem-fraction-static 0.90 \
    --max-running-requests 5 \
    --tp-size 1 \
    --tool-call-parser qwen3_coder \
    --reasoning-parser qwen3
```

- `--trust-remote-code` 는 SGLang 이 `qwen3_5` 아키텍처를 네이티브로 지원하는지 확인된 뒤 넣을지 결정한다.
- `--mem-fraction-static 0.85` 는 OOM 시 대조 실행용.

## 미확인 / 확인 필요

1. SGLang v0.5.9 가 Ornith(`Qwen3_5ForConditionalGeneration`) 아키텍처를 지원하는지 (`--model-impl` help 에 나온 구현 목록은 일반 목록이며 모델별 지원 여부를 말하지 않는다).
2. `--tool-call-parser qwen3_coder` / `--reasoning-parser qwen3` 가 Ornith 출력에 맞는지.
3. bitsandbytes(NF4) 가중치를 SGLang 이 로딩하는 경로.
4. `--mem-fraction-static 0.90` 에서 KV pool 크기와 D01(5동시 × ~15k prompt) 수용 여부.
5. help 가 기본값을 표기하지 않은 옵션들의 실제 기본값.

## 제약 준수

- docker run 은 CPU-only help 확인 1회뿐: `--gpus` 없음, 포트 publish 없음, 모델 로드 없음, timeout 300s.
- 프로덕션 컨테이너(`local-llm-*`) 접촉 없음.
- git 조작 없음.
