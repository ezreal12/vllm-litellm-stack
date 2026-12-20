# 04. llama.cpp 및 기타 엔진으로 Qwen3.8-27B 서빙 (16GB GPU, CPU+GPU 하이브리드 포함)

조사일: 2026-12-11. 범위: 추론 서빙만. 이 문서의 명령은 **모두 실행하지 않았다(미검증)**.

표기: **계산** = 이 문서에서 직접 한 산술. **추정** = 출처로 확인하지 못한 판단.

## 핵심 결론

1. **llama.cpp는 이 모델을 지원한다. 같은 GPU에서 동작한 보고가 있다.** RTX 5060 Ti 16GB에서 `UD-IQ4_XS` + 전체 GPU 오프로드 + 8K 컨텍스트 + q8_0 KV가 MTP 없이 27.6 tok/s, 최대 VRAM 13.2 GiB였다(Linux, 1슬롯)([discussion #30328](https://github.com/ggml-org/llama.cpp/discussions/30328)). 목표 1은 Windows CUDA 사전 빌드로 바로 시도할 수 있다.
2. **5슬롯 x 16K를 GPU에 모두 올리려면 3비트급 양자화가 필요하다(계산).** `UD-IQ3_S`(12.04GB) + q8_0 KV가 여유 약 0.6 GiB, `UD-Q3_K_XL` + q4_0 KV가 여유 약 0.85 GiB이다. IQ4_XS 이상은 5슬롯에서 들어가지 않는다.
3. **D01의 TTFT p95 25초는 캐시가 없는 상태에서는 llama.cpp 단일 5060 Ti로 달성하기 어렵다(추정).** 필요한 프리필은 76,800 / 25 = 3,072 tok/s 이상이다(계산). 확인한 단일 5060 Ti 수치는 약 440~900 tok/s이다. 임계를 낮추지 말고 사용자에게 올려야 할 충돌이다.
4. **CPU+GPU 하이브리드 오프로드는 목표 2에 부적합하다(계산+추정).** `UD-Q4_K_M`은 약 3.9GB가 CPU로 간다. 단일 채널 DDR5-4800(이론 38.4 GB/s)에서는 디코드 스텝당 0.1초 이상이 CPU에서만 든다.
5. **하이브리드(Gated DeltaNet) 모델의 최대 함정은 프롬프트 캐시다.** 임의 위치로 되감을 수 없고 체크포인트만 복원한다. 클라이언트가 프롬프트 중간을 바꾸면 전체를 다시 처리한다. Claude Code는 `CLAUDE_CODE_ATTRIBUTION_HEADER=0`이 필요하다.
6. **슬롯이 가득 차면 llama-server는 429/503을 주지 않고 요청을 대기시킨다**(소스 확인). 백프레셔는 게이트웨이에서 걸어야 한다.
7. **대안 중 시험할 가치가 있는 것은 ExLlamaV3/TabbyAPI 하나다.** TensorRT-LLM은 dense 27B가 지원 표에 없고, KTransformers는 MoE 중심이다. Ollama와 LM Studio는 llama.cpp 계열이라 성능상 이점을 기대하기 어렵다(추정).

---

## 1. llama.cpp 지원 상태와 실행 형태

### 1.1 지원과 최소 빌드

Qwen3.8-27B는 `qwen35` 아키텍처(Qwen3_5)를 쓴다. 공식 "최소 빌드" 문구는 찾지 못했다. [unsloth GGUF 카드](https://huggingface.co/unsloth/Qwen3.8-27B-GGUF), [ggml-org GGUF 카드](https://huggingface.co/ggml-org/Qwen3.8-27B-GGUF), [Unsloth 문서](https://unsloth.ai/docs/models/qwen3.8)는 모두 "최신 버전"만 말한다.

| 시점 | 내용 | 근거 |
|---|---|---|
| b8233 (3월) | qwen35 dense + GATED_DELTA_NET CUDA 연산 추가. 로드 가능한 하한(추정) | [b8233](https://github.com/ggml-org/llama.cpp/releases/tag/b8233) |
| 2026-05-16 | MTP 추측 디코딩 병합 | [PR #22673](https://github.com/ggml-org/llama.cpp/pull/22673) |
| 2026-05-25 | 체크포인트 생성 위치를 마지막 user 메시지 직전으로 변경 | [PR #22929](https://github.com/ggml-org/llama.cpp/pull/22929) |
| 2026-08-25 | 도구가 많을 때 긴 응답이 느려지는 문제(Claude Code 139개 도구, Qwen3.8-27B에서 약 50 -> 13~20 tok/s) 종결. 병합된 수정은 Qwen3-Coder 계열 trigger 처리에 한정되며 근본 버퍼 동작은 남았다는 의견이 있다 | [#27615](https://github.com/ggml-org/llama.cpp/issues/27615) closed(completed, PR #27679) |
| b12676 (11월 24일) | GDN rollback을 replay로 교체. recurrent state 메모리 감소, 슬롯 교체 버그 수정 | [b12676](https://github.com/ggml-org/llama.cpp/releases/tag/b12676), [PR #31669](https://github.com/ggml-org/llama.cpp/pull/31669) merged |
| b13146 (12월 10일) | 조사 시점의 최신 Windows 릴리스 | [releases](https://github.com/ggml-org/llama.cpp/releases) |

**권장: b13146 이상.** b12676 이전 빌드는 쓰지 않는다.

### 1.2 Windows 사전 빌드 vs 공식 Docker 이미지

- Windows: `llama-b13146-bin-win-cuda-13.5-x64.zip` + `cudart-llama-bin-win-cuda-13.5-x64.zip`(CUDA 12.4 판도 있음)([releases](https://github.com/ggml-org/llama.cpp/releases)).
- Docker: `ghcr.io/ggml-org/llama.cpp:server-cuda`(CUDA 12), `:server-cuda13`(CUDA 13)([docker.md](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/docs/docker.md)). 빌드 고정 태그 형식은 `server-cuda13-b13151`([패키지 페이지](https://github.com/ggml-org/llama.cpp/pkgs/container/llama.cpp)). GPU 이미지는 CI에서 빌드만 하고 별도 시험은 하지 않는다고 문서에 적혀 있다.

### 1.3 llama-server 플래그

출처: [server README](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README.md).

| 목적 | 플래그 | 기본값 / 주의 |
|---|---|---|
| GPU 레이어 | `-ngl N\|auto\|all` | auto |
| 부분 오프로드 | `-ngl <N>` (N을 줄이면 나머지는 CPU) | `-fit on`이 기본이라 지정하지 않은 값을 VRAM에 맞춰 바꾼다. `--fit-target`, `--fit-ctx`로 조절 |
| 병렬 슬롯 | `-np N` | -1(auto) |
| 통합 KV | `-kvu` | 슬롯 수가 auto일 때만 기본 on. `-np 5`를 명시하면 직접 켜야 한다 |
| 컨텍스트 | `-c N` | 통합 KV가 아니면 슬롯당 `c/np`. 통합 KV면 공유 풀. `--kv-unified-per-slot`로 슬롯 상한 지정 |
| KV 양자화 | `-ctk q8_0 -ctv q8_0` | f16 |
| Flash attention | `-fa on\|off\|auto` | auto |
| Continuous batching | `--cont-batching` | 기본 on |
| 도구 호출 | `--jinja` | 기본 on |
| Thinking on/off | `--reasoning on\|off\|auto`, `--reasoning-budget N` | auto. 요청별로 `chat_template_kwargs: {"enable_thinking": false}` 또는 `reasoning_effort: "none"` |
| Thinking 보존 | `--reasoning-preserve` | 기본 on |
| 메트릭 | `--metrics` | 기본 off |
| API 키 | `--api-key`, `--api-key-file` | 없음. `/health`는 키 없이 접근 |
| 포트 | `--port` | **기본 9931**(8080이 아님). 명시할 것 |
| 모델 로딩 | `--load-mode auto\|none\|mmap\|mlock\|mmap+mlock\|dio` | auto(mmap) |
| RAM 프롬프트 캐시 | `--cache-ram MiB` | 8192 |
| 체크포인트 | `--ctx-checkpoints N`, `--checkpoint-min-step N` | 32 / 8192. 옛 가이드의 `--checkpoint-every-n-tokens`는 현재 README에 없다 |
| 비전 | `--no-mmproj` | `-hf`는 mmproj를 자동으로 받는다 |

- 모델 카드 기준 thinking은 기본 on이고 `reasoning_effort` 기본값은 `xhigh`이다([Qwen3.8-27B](https://huggingface.co/Qwen/Qwen3.8-27B)). 출력 p95 1,024 토큰인 D01에서는 off 또는 low를 검토해야 한다(추정).
- Claude Code용 Anthropic `/v1/messages`와 tool use를 지원한다([ggml-org 블로그](https://huggingface.co/blog/ggml-org/anthropic-messages-api-in-llamacpp)).

### 1.4 슬롯이 가득 찼을 때

[server-context.cpp](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/server-context.cpp)에서 확인했다.

```cpp
if (slot == nullptr) {
    // if no slot is available, we defer this task for processing later
    SRV_DBG("no slot is available, defer task, id_task = %d\n", id_task);
    queue_tasks.defer(std::move(task));
    break;
}
```

- 에러를 반환하지 않고 대기열에 넣는다. 429는 없다. 대기열 길이 상한 플래그는 확인한 README 범위에서 찾지 못했다.
- `/health`는 로딩 중 503, 준비 후 200이다.
- 관측 지표: `llamacpp:requests_processing`, `llamacpp:requests_deferred`, `llamacpp:prompt_tokens_seconds`, `llamacpp:predicted_tokens_seconds`, `llamacpp:n_busy_slots_per_decode` 등([README](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README.md)). 현재 Prometheus 대시보드의 vLLM 지표 이름과 다르다.

---

## 2. VRAM 예산 (5슬롯 x 16,384)

### 2.1 단위 크기 (계산)

[config.json](https://huggingface.co/Qwen/Qwen3.8-27B/raw/main/config.json): 64층 중 full attention 16층, KV head 4, head_dim 256. linear 층 48개(key head 16x128, value head 48x128, conv kernel 4).

- KV(f16): 16 x 4 x 256 x 2(K,V) x 2B = **64 KiB/토큰**. q8_0 약 34 KiB, q4_0 약 18 KiB. [Ollama 로그](https://github.com/ollama/ollama/issues/19757)의 "16,384셀 = 1,024 MiB"와 일치한다.
- Recurrent state: (48x128x128 + 3x(2x16x128 + 48x128)) x 48층 x 4B = **149.6 MiB/시퀀스**. [PR #31669](https://github.com/ggml-org/llama.cpp/pull/31669)의 598.5 MiB(상태 4벌)와, [Ollama 로그](https://github.com/ollama/ollama/issues/19757)의 체크포인트 149.646 MiB와 일치한다.
- 5슬롯: recurrent 748 MiB. 81,920 토큰 KV는 f16 5,120 / q8_0 2,720 / q4_0 1,440 MiB.

### 2.2 양자화별 적합성 (계산, 일부 가정 포함)

가용 VRAM = 16,311 - 570 = 15,741 MiB. 가정(추정): compute buffer + CUDA 오버헤드 800 MiB, 토큰 임베딩 약 650 MiB는 CPU에 남는다. 파일 크기는 [HF API 파일 목록](https://huggingface.co/api/models/unsloth/Qwen3.8-27B-GGUF/tree/main?recursive=true) 기준, mmproj 제외.

| unsloth 파일 | 크기 (GB) | GPU 가중치 추정 (MiB) | q8_0 KV 여유 (MiB) | q4_0 KV 여유 (MiB) |
|---|---|---|---|---|
| UD-IQ3_XXS | 10.93 | 9,778 | +1,695 | +2,975 |
| **UD-IQ3_S** | 12.04 | 10,833 | **+640** | +1,920 |
| UD-Q3_K_XL | 13.15 | 11,887 | -414 | **+866** |
| UD-IQ4_XS | 14.35 | 13,038 | -1,565 | -285 |
| UD-Q4_K_M | 16.56 | 15,147 | -3,674 | -2,394 |

- f16 KV로는 위 파일이 모두 들어가지 않는다.
- 검산: 같은 식으로 IQ4_XS 1슬롯 8K는 약 14,260 MiB인데 [실측](https://github.com/ggml-org/llama.cpp/discussions/30328)은 약 13,500 MiB였다. 이 표는 약 0.7 GiB 보수적이다.
- ggml-org 저장소의 Q4_K_M(19.4GB)은 unsloth의 것보다 크다([ggml-org](https://huggingface.co/ggml-org/Qwen3.8-27B-GGUF)). 16GB에서는 unsloth UD 계열을 쓴다.
- 3비트급은 품질 손실이 있다([블로그 평가](https://blog.margrop.net/en/post/qwen38-27b-local-deploy-5060ti-16g/), 단일 출처). 품질 판정은 이 조사 범위 밖이다.
- Windows에서는 VRAM이 넘치면 에러 없이 RAM으로 넘어가 디코드가 절반이 된 사례가 있다([qwen38-mtp](https://github.com/sudoingX/qwen38-mtp)). 로드 후 `nvidia-smi`와 tok/s를 함께 확인한다.

---

## 3. 하이브리드 모델의 함정

### 3.1 프롬프트 캐시와 전체 재처리

Gated DeltaNet 상태는 일반 KV처럼 중간 위치를 잘라 쓸 수 없다. 서버는 저장해 둔 체크포인트에서만 복원한다. 맞는 체크포인트가 없으면 `forcing full prompt re-processing due to lack of cache data`를 출력한다(조건 `reuse.n_past == 0 && !reuse.ckpt`, [소스](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/server-context.cpp)).

| 이슈/PR | 상태 | 내용 |
|---|---|---|
| [#20225](https://github.com/ggml-org/llama.cpp/issues/20225) | closed(completed), 3월 | Qwen3.5 매 턴 전체 재처리. 메인테이너: "버그 아님, OpenCode가 prefix를 바꾼다". 일부 사용자는 반박 |
| [#22384](https://github.com/ggml-org/llama.cpp/issues/22384) | closed(completed), 4월 | recurrent 체크포인트 복원 수정 제안. 메인테이너가 거절하고 preserve_thinking 사용 권고 |
| [#21831](https://github.com/ggml-org/llama.cpp/issues/21831) | closed(not planned) | 같은 증상. 확정된 근본 원인 없음. 8월까지 보고 이어짐 |
| [PR #22929](https://github.com/ggml-org/llama.cpp/pull/22929) | merged | user 메시지 직전에 체크포인트 생성. 병합 후에도 일부 재처리 보고 |
| [qwen-code #14203](https://github.com/QwenLM/qwen-code/issues/14203) | open | 클라이언트가 요청 끝에 매번 위치가 바뀌는 블록(약 512토큰 초과)을 붙이면 매 스텝 전체 재처리. 24,782토큰에 19.5초(정상 시 2.2초) |

Claude Code는 system prompt 앞에 변하는 attribution 블록을 넣는다. `CLAUDE_CODE_ATTRIBUTION_HEADER=0`으로 끈다([블로그](https://www.mykolaaleksandrov.dev/posts/2026/06/claude-code-llamacpp-prompt-cache-fix/), 단일 출처).

### 3.2 체크포인트와 RAM

- 체크포인트 1개가 약 150 MiB이다([Ollama #19757](https://github.com/ollama/ollama/issues/19757), open). Qwen3.6-27B에서는 159~197 MiB([#23371](https://github.com/ggml-org/llama.cpp/issues/23371), closed not planned).
- 기본값(32개/슬롯)이면 5슬롯 최악의 경우 5 x 32 x 150 MiB = **약 23 GiB**이다(계산). WSL 16GB 한도를 넘는다. `--ctx-checkpoints 8`이면 약 5.9 GiB, 여기에 `--cache-ram`이 더해진다. `--cache-ram`이 슬롯별 체크포인트까지 제한하는지는 확인하지 못했다.

### 3.3 Recurrent state 메모리 (슬롯당)

- 추측 디코딩이 없으면 슬롯당 149.6 MiB 고정(계산).
- 추측 디코딩이 있으면 b12676 전에는 draft 토큰 수만큼 상태를 복제했다. 이후는 replay 방식이다. n_rs_seq 3에서 598 -> 163 MiB, 15에서 2,394 -> 204 MiB([PR #31669](https://github.com/ggml-org/llama.cpp/pull/31669), [독립 정리](https://github.com/tmac1973/llama-toolchest/issues/752)). `-np 4`에서는 2,394 -> 653 MiB.

### 3.4 CUDA Gated DeltaNet 커널 성능

- CUDA 전용 커널이 있다. 자기회귀(AR) 커널 개선 [PR #20391](https://github.com/ggml-org/llama.cpp/pull/20391)이 병합됐다(대상은 중간 브랜치).
- 대형 ubatch 프리필용 chunked 커널 [RFC #22967](https://github.com/ggml-org/llama.cpp/issues/22967)은 **closed(not planned, 비활성 자동 종료)**. AR 커널은 배치의 토큰을 순서대로 돈다.
- 동시 시퀀스 확장성: 3월의 Vulkan iGPU 측정에서 배치 1 -> 32의 생성 처리량이 2.7배에 그쳤다(같은 장비의 Gemma 3은 7배)([#20006](https://github.com/ggml-org/llama.cpp/issues/20006), closed stale). 현재 CUDA의 5동시 수치는 찾지 못했다.
- 동시 요청 크래시: [#27835](https://github.com/ggml-org/llama.cpp/issues/27835)(closed not planned, Flash-Next)는 `ceil(슬롯 ctx/4) x 슬롯 수 > 65535`일 때 CUDA grid 한계를 넘는 문제였다. 5 x 16,384는 20,480이라 해당하지 않는다(계산).
- [#31656](https://github.com/ggml-org/llama.cpp/issues/31656)(페이지 상 open): Qwen3.8-27B, `--parallel 8 --kv-unified` + 추측 디코딩에서 abort. 개발자는 PR #31669로 해결될 것이라고 했다. 최신 빌드에서도 이상하면 `-kvu`를 빼고 비교한다.

### 3.5 MTP / 추측 디코딩

- **이 모델에서 사용 가능하다.** `--spec-type draft-mtp --spec-draft-n-max 2`, head 파일은 [`MTP/mtp-Qwen3.8-27B-Q4_0.gguf`](https://huggingface.co/unsloth/Qwen3.8-27B-GGUF/tree/main/MTP)(1.37GB)를 `-md`로 지정한다([speculative.md](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/docs/speculative.md), [실측 명령](https://github.com/ggml-org/llama.cpp/discussions/30328)).
- 5060 Ti 단일 스트림: 27.6 -> 45.8(n=1) -> 50.2 tok/s(n=2), VRAM 13.2 -> 14.8 GiB([#30328](https://github.com/ggml-org/llama.cpp/discussions/30328)). 다른 5060 Ti 보고: 26.3 -> 59.5 (n=4, 32K)([qwen38-mtp](https://github.com/sudoingX/qwen38-mtp)).
- **parallel > 1:** 초기 PR은 "지원하나 최적화 안 됨"이었고 `n_parallel=1`만 된다는 에러 보고가 있었다([PR #22673](https://github.com/ggml-org/llama.cpp/pull/22673)). 이후 빌드는 다중 슬롯 추측 디코딩을 4/16/32슬롯으로 시험했다([PR #31669](https://github.com/ggml-org/llama.cpp/pull/31669)). 동시 요청에서의 이득은 보고가 엇갈린다. [qwen38-mtp](https://github.com/sudoingX/qwen38-mtp) README는 "4동시면 이득이 사라진다"고 하고, 같은 문서의 기여자 1명은 3090 계열 다중 GPU `--parallel 4`에서 49.1 -> 81.1 tok/s를 보고했다(통제되지 않은 단일 보고).
- 결론: **목표 1(단일 사용자)에는 선택 사항, 목표 2(5동시)에는 끈다.** VRAM 1~1.5GB를 KV와 가중치에 쓰는 편이 낫다(추정).

### 3.6 도구 호출

- 빌드와 chat template에 따라 Qwen XML 도구 호출이 `content`로 새는 문제가 커뮤니티에서 보고됐다([템플릿 PR](https://huggingface.co/froggeric/Qwen-Fixed-Chat-Templates/discussions/45), ik_llama에서만 시험, 단일 출처). llama.cpp 최신 빌드 + 원본 템플릿에서 재현되는지는 확인하지 못했다. 배포 전에 `tool_calls` 반환을 직접 확인해야 한다.

---

## 4. Windows vs WSL2/Docker

- **GPU 성능 차이는 작아 보인다.** RTX 3060에서 WSL2는 네이티브 대비 프리필 동일, 생성 약 -1.7%([discussion #15013](https://github.com/ggml-org/llama.cpp/discussions/15013)). 빌드와 장비가 다른 비교이고 단일 데이터다. Windows 데스크톱이 GPU를 쓰고 있으면 WSL2 수치가 약 11% 더 낮았다(같은 글).
- **모델 파일 위치가 중요하다.** Docker는 `/mnt/c` bind mount를 피하고 Linux 파일시스템을 쓰라고 한다([Docker 문서](https://docs.docker.com/desktop/features/wsl/best-practices/)). GGUF는 named volume에 둔다. 기본 로딩이 mmap이므로 Windows 경로 mount는 로딩이 크게 느릴 수 있다(추정).
- **WSL 메모리.** 기본값은 호스트 RAM의 50%이고([Microsoft](https://learn.microsoft.com/en-us/windows/wsl/wsl-config)) 현재 16GB이다.
  - 전체 GPU 오프로드: RAM에는 임베딩(약 0.65GB) + 체크포인트 + 프롬프트 캐시가 남는다. `--ctx-checkpoints 8 --cache-ram 2048`이면 16GB 안에 든다(계산+추정).
  - 부분 오프로드(Q4_K_M): CPU 가중치 약 4GB가 추가된다. 부분 오프로드에서 CPU 가중치가 repack 사본과 함께 이중 상주한다는 가설도 있다([Ollama #19757](https://github.com/ollama/ollama/issues/19757), macOS, 미확정).
  - 5060 Ti 16GB + WSL2 사례에서 실행 중 RAM 11~13GB를 썼다([#28894](https://github.com/ggml-org/llama.cpp/discussions/28894), KVMem 포크라 일반 llama.cpp와 다름).
- Windows 네이티브는 WSL 한도가 없고 설치가 가장 짧다. Docker는 기존 compose, LiteLLM, Prometheus에 바로 붙는다.

---

## 5. CPU+GPU 하이브리드 오프로드 평가

- 2.2 표에서 `UD-Q4_K_M`(q8_0, 5슬롯)은 3,674 MiB 부족하다. 약 3.9GB가 CPU로 간다(계산).
- 하드웨어는 DDR5-4800 1채널로 이론 대역폭 38.4 GB/s이다(계산). 디코드 스텝마다 CPU 가중치를 한 번 읽으므로 **최소 0.1초/스텝**이다. GPU 시간을 0으로 봐도 단일 스트림은 10 tok/s를 넘지 못한다. 실제는 더 낮다(추정). 5개를 배치로 돌리면 읽기는 공유되지만 CPU 연산(6C P + 4C E)이 늘어 스트림당 수 tok/s로 예상한다(추정).
- 참고 실측: RTX 4090에서 30%가 CPU로 넘치자 96 -> 16.4 tok/s([computingforgeeks](https://computingforgeeks.com/run-qwen3-8-27b-locally/), Ollama).
- 판단: **품질 확인용 단일 요청에만** 쓴다. 두 번째 DIMM(듀얼 채널)을 추가해도 대역폭은 약 2배일 뿐 GPU(수백 GB/s)와 격차가 크다(추정).

---

## 6. 기타 엔진

| 엔진 | 이 모델 | CPU 오프로드 | 5동시 | 판단 |
|---|---|---|---|---|
| **ExLlamaV3 + TabbyAPI** | `Qwen3_5ForConditionalGeneration` 지원, Windows CUDA 지원([repo](https://github.com/turboderp-org/exllamav3)). EXL3 1.4~6.0 bpw 공개([turboderp](https://huggingface.co/turboderp/Qwen3.8-27B-exl3)) | MoE만 명시. dense 27B는 전체 GPU 전제(추정) | continuous batching, 2~8bit KV 지원 명시. 이 모델의 5동시 실측 없음 | **2순위 실험 후보.** [Prometheus 메트릭 포함 배포 예](https://github.com/anstaendig/Qwen3.8-27b-turboderp-exl3-exllamav3-tabby)는 32GB 기준이고 16GB 구성은 없다 |
| **Ollama** | `qwen3.8:27b` 실행 확인([#19757](https://github.com/ollama/ollama/issues/19757)) | 자동 | 과거 qwen35는 병렬 1로 강제([PR #17144](https://github.com/ollama/ollama/pull/17144), open). recurrent 모델 제한 해제 [PR #19545](https://github.com/ollama/ollama/pull/19545)가 11/05 병합 | llama-server 위 계층. 플래그 제어가 적어 비권장 |
| **LM Studio** | llama.cpp 엔진(GGUF) | 있음(추정) | Max Concurrent Predictions 기본 4, 초과분은 대기([문서](https://lmstudio.ai/docs/app/advanced/parallel-requests)) | GUI 확인용. 서버 운영에는 이점 없음 |
| **TensorRT-LLM** | dense `Qwen3_5ForCausalLM`/Qwen3.8-27B는 주 지원 표에 없음. `Qwen3_5ForConditionalGeneration`은 멀티모달 표에만 있고 KV 재사용 "No"([지원 목록](https://nvidia.github.io/TensorRT-LLM/models/supported-models.html)) | 해당 없음 | - | 제외 |
| **KTransformers** | dense 27B 지원 문서를 찾지 못함. MoE 중심, AVX2 백엔드는 있음([repo](https://github.com/kvcache-ai/ktransformers)) | MoE용 | 지원 | 제외 |
| **Lucebox**(신규) | Qwen3.8-27B, 동시 8까지([README](https://raw.githubusercontent.com/Luce-Org/lucebox/main/README.md)) | 제한적(KV 일부 RAM) | paged attention | 문서의 시작 조건이 Linux/ROCm이고 16GB NVIDIA 검증 없음. 지금은 제외 |
| KVMem 포크 | 5060 Ti에서 256K 단일 작업([#28894](https://github.com/ggml-org/llama.cpp/discussions/28894)) | 이력을 RAM에 보관 | 확인 못 함 | 긴 단일 세션용. D01과 목적이 다름 |

vLLM/SGLang은 다른 조사 담당 범위라 여기서 다루지 않는다.

---

## 7. D01에 대한 예상

### 7.1 TTFT

- 5개가 캐시 없이 동시에 오면 76,800토큰을 25초 안에 처리해야 한다 = 3,072 tok/s(계산).
- 확인한 프리필:
  - 단일 5060 Ti: 437~466 tok/s(긴 컨텍스트, KVMem 포크)([#28894](https://github.com/ggml-org/llama.cpp/discussions/28894)), 865~895 tok/s(약 600토큰, 다른 엔진), 400 tok/s(3비트, 엔진 미상)([llamaperf](https://llamaperf.com/gpu/rtx-5060-ti-16gb))
  - 5060 Ti **2장** llama.cpp: 32K에서 약 1,665 tok/s([글 1](https://dev.to/elcances/qwen3-8-27b-on-twin-rtx-5060-ti-25-toks-on-one-user-277-tokenss-for-16-4jl1), [글 2, Qwen3.6](https://dev.to/elcances/qwen36-27b-on-2-rtx-5060-ti-24-toks-per-second-3f4), 같은 저자)
- 600~1,000 tok/s로 가정하면 마지막 요청의 TTFT는 **77~128초**(계산, 가정 기반).
- 방증: 더 큰 GPU(R9700 32GB)에서도 15.7K x 5 + 출력 128의 llama.cpp 합산 처리량이 6.4 tok/s, 즉 전체 약 100초였다(640/6.4, 계산)([Lucebox 벤치](https://www.lucebox.com/blog/continuous-batching), 경쟁 제품 측 자료).
- 25초를 맞추려면 요청당 새로 처리할 토큰이 약 3~4.5K 이하, 즉 **캐시 적중률 약 70~80% 이상**이어야 한다(계산, 600~900 tok/s 가정). 에이전트의 후속 턴에서는 가능하지만 3.1의 조건이 지켜져야 한다.

### 7.2 디코드

- 단일 스트림 약 26~28 tok/s(IQ4_XS, MTP 없음, [#30328](https://github.com/ggml-org/llama.cpp/discussions/30328)).
- 5동시 합산은 실측이 없다. 합산 40~70, 스트림당 8~14 tok/s로 예상한다(추정). 다른 요청의 프리필이 끼면 ITL이 튄다(추정).
- 참고: 다른 세대(Qwen3.6, 5060 Ti 2장)의 고동시성 비교에서 vLLM 처리량이 llama.cpp의 3~4배였다([bake-off](https://dev.to/defilan/we-ran-qwen36-27b-on-800-of-consumer-gpus-day-one-llamacpp-vs-vllm-mg1), 동시 64, 양자화가 서로 다름).

---

## 8. 권장 경로 (명령은 모두 미검증)

사전 조건: GPU를 쓰는 기존 vLLM 컨테이너를 먼저 내려야 한다.

### 8.1 목표 1: 첫 추론 성공 (Windows 네이티브, 가장 짧음)

1. [releases](https://github.com/ggml-org/llama.cpp/releases)에서 `llama-b13146-bin-win-cuda-13.5-x64.zip`과 `cudart-llama-bin-win-cuda-13.5-x64.zip`을 받아 **같은 폴더**에 푼다.
2. 그 폴더에서 실행한다(약 14.4GB 다운로드).

```powershell
# 미검증
$env:LLAMA_KEY = "<임의의 키>"
.\llama-server.exe -hf unsloth/Qwen3.8-27B-GGUF:UD-IQ4_XS --no-mmproj `
  -ngl all -c 16384 -np 1 -fa on -ctk q8_0 -ctv q8_0 `
  --jinja --reasoning off --metrics `
  --api-key $env:LLAMA_KEY --host 127.0.0.1 --port 8080
```

3. 확인.

```powershell
# 미검증
$body = @{ messages = @(@{ role = "user"; content = "Write a Python function that reverses a string." }); max_tokens = 200 } | ConvertTo-Json -Depth 5
Invoke-RestMethod http://127.0.0.1:8080/v1/chat/completions -Method Post -ContentType "application/json" -Headers @{ Authorization = "Bearer $env:LLAMA_KEY" } -Body $body
```

- OOM이면 `UD-Q3_K_XL`로 바꾼다.
- 속도를 보려면(단일 사용자) `-c 8192`로 줄이고 `--spec-type draft-mtp --spec-draft-n-max 2 -md <MTP gguf 경로> --spec-draft-ngl all`을 추가한다. VRAM 여유가 약 1.5GB 더 필요하다.

### 8.2 목표 2: 5동시 (Docker, 기존 스택에 연결)

```bash
# 미검증. 볼륨 마운트 경로(/root/.cache)는 캐시 위치 가정이다.
docker run -d --name llama-qwen38 --gpus all -p 127.0.0.1:8080:8080 \
  -v llama-cache:/root/.cache \
  ghcr.io/ggml-org/llama.cpp:server-cuda13-b13151 \
  -hf unsloth/Qwen3.8-27B-GGUF:UD-IQ3_S --no-mmproj \
  -ngl all -fit off -fa on \
  -np 5 -kvu -c 81920 -ctk q8_0 -ctv q8_0 \
  --ctx-checkpoints 8 --cache-ram 2048 \
  --jinja --reasoning off --metrics \
  --api-key "$LLAMA_KEY" --host 0.0.0.0 --port 8080
```

- LiteLLM은 `http://<컨테이너>:8080/v1`을 OpenAI 호환 backend로 등록한다.
- **백프레셔:** llama-server가 429를 내지 않으므로 LiteLLM 쪽 동시 요청 상한(5)과 대기 타임아웃으로 구현한다. `llamacpp:requests_deferred`를 알림 지표로 쓴다.
- **클라이언트:** Claude Code에 `CLAUDE_CODE_ATTRIBUTION_HEADER=0`. 프롬프트 앞부분과 중간을 매 턴 바꾸는 기능은 끈다.
- 16K를 넘는 요청이 있을 수 있다. `-kvu`라 한 슬롯이 더 쓸 수 있지만 5개 합이 81,920을 넘으면 실패 가능성이 있다(추정). 여유가 필요하면 `UD-IQ3_XXS` + `-c 98304`.

조정 순서:
1. `UD-IQ3_S` + q8_0로 로드, `nvidia-smi` free 확인.
2. 5동시 15,360/1,024를 cold와 warm(공유 prefix)으로 나눠 TTFT p95, ITL p95, 스트림당 tok/s, VRAM free, 대기 p95를 측정.
3. `-kvu` on/off, `-ub 512/1024`, q8_0/q4_0 KV(+`Q3_K_XL`)를 하나씩 비교. `llama-batched-bench -npl 1,5`로 배치 확장성을 먼저 보면 빠르다.
4. cold TTFT가 요구를 못 맞추면 수치와 함께 사용자에게 올린다. 선택지는 ExLlamaV3 실험, vLLM/SGLang 담당 결과, 하드웨어 변경, D01의 캐시 전제 명시이다.

---

## 확인하지 못한 것

- Qwen3.8-27B의 llama.cpp **공식 최소 빌드 번호**와 최초 지원 PR.
- RTX 5060 Ti 단일 카드에서 **일반 llama.cpp의 15K급 프리필 속도**. 7.1의 판단은 이 값에 크게 의존한다.
- llama.cpp CUDA에서 이 모델의 **5동시 디코드 합산 처리량**과 ITL.
- Windows 네이티브에서의 IQ4_XS/IQ3_S 실제 VRAM. 2.2의 compute buffer 800 MiB와 임베딩 650 MiB는 가정이다.
- Docker Desktop(WSL2)과 Windows 네이티브의 직접 비교, `/mnt/c`에서의 GGUF 로딩 시간.
- `--cache-ram`이 슬롯별 컨텍스트 체크포인트도 제한하는지.
- llama-server 대기열에 상한이나 타임아웃이 있는지(README 뒷부분 약 48K자와 소스 일부는 읽지 못함).
- 최신 빌드에서 Qwen3.8 도구 호출(스트리밍 포함)의 OpenAI 호환성.
- [#31656](https://github.com/ggml-org/llama.cpp/issues/31656)이 b12676 이후 실제로 해결됐는지.
- Ollama의 recurrent 병렬 해제가 qwen35에 적용되는지와 포함 버전.
- ExLlamaV3의 16GB 구성, 5동시 성능, hybrid 모델의 프롬프트 캐시 동작.
- LiteLLM의 동시 요청 제한 설정 방법(이 조사에서 문서를 열지 않음).
- 웹 페이지는 요약 도구를 거쳐 읽었다. 수치는 도입 전에 원문 대조를 권한다. 릴리스 페이지의 일부 날짜에는 연도가 표시되지 않는다.

## 출처 (실제로 연 URL)

공식/1차
- https://github.com/ggml-org/llama.cpp/releases
- https://github.com/ggml-org/llama.cpp/releases/tag/b8233
- https://github.com/ggml-org/llama.cpp/releases/tag/b12676
- https://github.com/ggml-org/llama.cpp/pkgs/container/llama.cpp
- https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README.md
- https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README-dev.md
- https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/server-context.cpp
- https://raw.githubusercontent.com/ggml-org/llama.cpp/master/docs/speculative.md
- https://raw.githubusercontent.com/ggml-org/llama.cpp/master/docs/docker.md
- https://huggingface.co/blog/ggml-org/anthropic-messages-api-in-llamacpp
- https://huggingface.co/Qwen/Qwen3.8-27B
- https://huggingface.co/Qwen/Qwen3.8-27B/raw/main/config.json
- https://huggingface.co/unsloth/Qwen3.8-27B-GGUF
- https://huggingface.co/unsloth/Qwen3.8-27B-GGUF/tree/main/MTP
- https://huggingface.co/api/models/unsloth/Qwen3.8-27B-GGUF/tree/main?recursive=true
- https://huggingface.co/ggml-org/Qwen3.8-27B-GGUF
- https://unsloth.ai/docs/models/qwen3.8
- https://learn.microsoft.com/en-us/windows/wsl/wsl-config
- https://docs.docker.com/desktop/features/wsl/best-practices/

llama.cpp 이슈/PR/토론
- https://github.com/ggml-org/llama.cpp/pull/20391
- https://github.com/ggml-org/llama.cpp/pull/22673
- https://github.com/ggml-org/llama.cpp/pull/22929
- https://github.com/ggml-org/llama.cpp/pull/31669
- https://github.com/ggml-org/llama.cpp/issues/20006
- https://github.com/ggml-org/llama.cpp/issues/20225
- https://github.com/ggml-org/llama.cpp/issues/21831
- https://github.com/ggml-org/llama.cpp/issues/22384
- https://github.com/ggml-org/llama.cpp/issues/22967
- https://github.com/ggml-org/llama.cpp/issues/23371
- https://github.com/ggml-org/llama.cpp/issues/27615
- https://github.com/ggml-org/llama.cpp/issues/27835
- https://github.com/ggml-org/llama.cpp/issues/31656
- https://github.com/ggml-org/llama.cpp/issues/33274
- https://github.com/ggml-org/llama.cpp/issues?q=is%3Aissue%20Qwen3.8%2027B%20is%3Aopen
- https://github.com/ggml-org/llama.cpp/discussions/15013
- https://github.com/ggml-org/llama.cpp/discussions/28894
- https://github.com/ggml-org/llama.cpp/discussions/30328

대안 엔진
- https://github.com/turboderp-org/exllamav3
- https://huggingface.co/turboderp/Qwen3.8-27B-exl3
- https://github.com/anstaendig/Qwen3.8-27b-turboderp-exl3-exllamav3-tabby
- https://github.com/ollama/ollama/pull/17144
- https://github.com/ollama/ollama/pull/19545
- https://github.com/ollama/ollama/issues/19757
- https://lmstudio.ai/docs/app/advanced/parallel-requests
- https://nvidia.github.io/TensorRT-LLM/models/supported-models.html
- https://github.com/kvcache-ai/ktransformers
- https://raw.githubusercontent.com/Luce-Org/lucebox/main/README.md
- https://www.lucebox.com/blog/continuous-batching

커뮤니티/블로그(2차, 신뢰도 낮음)
- https://github.com/sudoingX/qwen38-mtp
- https://github.com/tmac1973/llama-toolchest/issues/752
- https://github.com/QwenLM/qwen-code/issues/14203
- https://huggingface.co/froggeric/Qwen-Fixed-Chat-Templates/discussions/45
- https://news.ycombinator.com/item?id=49745610
- https://llamaperf.com/gpu/rtx-5060-ti-16gb
- https://blog.margrop.net/en/post/qwen38-27b-local-deploy-5060ti-16g/
- https://computingforgeeks.com/run-qwen3-8-27b-locally/
- https://www.mykolaaleksandrov.dev/posts/2026/06/claude-code-llamacpp-prompt-cache-fix/
- https://dev.to/defilan/we-ran-qwen36-27b-on-800-of-consumer-gpus-day-one-llamacpp-vs-vllm-mg1
- https://dev.to/elcances/qwen3-8-27b-on-twin-rtx-5060-ti-25-toks-on-one-user-277-tokenss-for-16-4jl1
- https://dev.to/elcances/qwen36-27b-on-2-rtx-5060-ti-24-toks-per-second-3f4
- https://dev.to/dmitryame/inside-my-llamacpp-setup-tuning-qwen-38-27b-for-512k-context-o3c
