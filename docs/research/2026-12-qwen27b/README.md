# Qwen3.8-27B 서빙 리서치 종합 (2026-12-11)

## 목표

1. 우리 서버에서 27B 모델을 구동해 추론에 성공한다.
2. 5개 요청 동시 추론을 가능한 한 빠르게 지원한다.

기준 부하는 D01이다: 5동시, 프롬프트 p95 15,360 토큰, 출력 p95 1,024 토큰, TTFT p95 25초, 5개 모두 동시 생성.

**이 문서의 수치는 모두 웹 자료와 계산이다. 이 서버에서 측정한 값은 없다.**

## 결론

| 질문 | 답 |
|---|---|
| 대상 모델 | `Qwen/Qwen3.8-27B` (HF 등록 2026-08-05, Apache-2.0, BF16 55.6GB) |
| 목표 1: 16GB에서 구동 | **가능해 보인다.** llama.cpp + GGUF 양자화 |
| 현재 vLLM 스택으로 가능한가 | **어렵다.** 4-bit도 가중치가 GPU에 들어가지 않는다 |
| 목표 2: 5동시 적재 | **계산상 가능.** 3-bit + q8_0 KV, 여유 약 1GiB |
| D01 TTFT 25초 (캐시 없음) | **불가능해 보인다.** 필요 3,072 tok/s, 보고된 값 약 950 tok/s |

## 하드웨어 (2026-12-11 확인)

RTX 5060 Ti 16GB(16,311 MiB) · i5-13400F · DDR5-4800 32GB **1장(싱글 채널)** · MSI PRO H610M-C EX · WSL 메모리 상한 16GB · C: 여유 381GB

## 모델 구조가 메모리에 주는 영향

64층 중 16층만 일반 어텐션이고 48층은 Gated DeltaNet(순환 상태)이다. (`config.json` 직접 확인)

| 항목 (5요청 × 16,384 토큰, 계산) | 크기 |
|---|---:|
| KV, f16 | 약 5.0 GiB |
| KV, q8_0 | 약 2.7 GiB |
| KV, q4_0 | 약 1.4~1.6 GiB |
| 순환 상태, llama.cpp (150 MiB × 5) | 약 0.73 GiB |

## 엔진 판정

| 엔진 | 판정 | 이유 | 상세 |
|---|---|---|---|
| llama.cpp | **1순위** | 3-bit GGUF로 전부 GPU 적재. 같은 GPU 동작 보고 있음 | `04` |
| vLLM / SGLang | 보류 | BF16·FP8·INT4·NVFP4가 16GB 초과. CPU 오프로드는 스트림당 2 tok/s 미만(추정) | `03` |
| vLLM + 3-bit (GGUF 플러그인, GSQ) | 2차 실험 | 새 버전·패치 필요, VRAM 빠듯, 미검증 | `02`, `03` |
| ExLlamaV3 / TabbyAPI | 2차 실험 | 16GB 5동시 실측 없음 | `04` |

## 추천 구성 (모두 미검증)

엔진은 llama.cpp **b13146** Windows CUDA 빌드(`llama-b13146-bin-win-cuda-13.5-x64.zip` + `cudart-llama-bin-win-cuda-13.5-x64.zip`). 파일 존재를 GitHub API로 확인했다. 태그는 prerelease다.

| | 목표 1 (첫 구동) | 목표 2 (5동시) |
|---|---|---|
| 모델 파일 (`byteshape/Qwen3.8-27B-GGUF`) | `IQ4_XS-3.84bpw` 13.08GB | `IQ3_S-3.23bpw` 11.04GB |
| 슬롯 / 컨텍스트 | `-np 1 -c 16384` | `-np 5 -c 81920` |
| KV | `-ctk q8_0 -ctv q8_0` | 같음 |
| 공통 | `-ngl all --no-mmproj --jinja --reasoning off --metrics`, MTP·추측 디코딩 끔 | 같음 + `--ctx-checkpoints 8 --cache-ram 2048` |
| 예상 VRAM 여유 (계산) | 약 2.0 GiB | 약 996 MiB |
| 배포자 자체 품질 평가 (BF16 대비) | 99.6% | 98.7% |

- 목표 2의 여유 996 MiB는 기존 실험의 free ≥ 1,024 MiB 기준에 약간 못 미친다. 실측에서 모자라면 `IQ3_XS`(10.35GB, 계산상 여유 약 1.6GiB, 97.3%)를 쓴다.
- 슬롯당 16,384는 15,360 + 1,024와 같아 채팅 템플릿 여유가 0이다. 이전 IQuest 실험에서 16,385 > 16,384로 HTTP 400이 난 적이 있다(JOURNAL §12.3). 실측 때 확인한다.

## 예상 성능

| 지표 | 값 | 근거 |
|---|---|---|
| 단일 요청 생성 | 약 27~33 tok/s | 5060 Ti 보고: [#30328](https://github.com/ggml-org/llama.cpp/discussions/30328) 27.6 (원문 확인), [gist](https://gist.github.com/felix021/858554341499087e9122a294f7b6cd68) 약 28 (원문 확인) |
| 단일 요청 + MTP | 약 45~64 tok/s | `05` §1.1. 5동시에서는 VRAM 때문에 못 쓸 가능성 |
| prefill | 약 900~980 tok/s (stock). 더 낮은 400~620 보고도 있음 | 위 gist (원문 확인), `04` §7.1, `05` §1.1 |
| 5동시 스트림당 생성 | **약 8~17 tok/s (추정)** | 이 GPU의 5동시 실측 자료 없음 |
| 5동시 cold, 5번째 요청 TTFT | 약 81초 이상 (계산, 950 tok/s) | `05` §4.1 |

## D01 충돌

캐시 없이 5개가 동시에 오면 76,800 토큰을 25초에 읽어야 한다(3,072 tok/s). 확인된 값의 3배 이상이다.

프롬프트의 약 70~75% 이상이 캐시에 있으면 계산상 맞출 수 있다. 그러나:

- llama-server는 **요청이 들어간 슬롯의 캐시만** 재사용한다. 서로 다른 세션이 같은 시스템 프롬프트를 써도 슬롯 간에 공유하지 않는다([#30664](https://github.com/ggml-org/llama.cpp/discussions/30664), 원문 확인). 공유 기능은 개인이 제안한 시제품이고 답글이 없다.
- 이 모델은 순환 상태 때문에 저장된 체크포인트에서만 재개한다. 프롬프트 중간이 바뀌면 전체를 다시 읽는다(`04` §3.1).
- 따라서 같은 대화의 후속 턴은 빠를 수 있지만, 새 세션 5개가 동시에 시작하면 25초를 넘는다.

임계는 낮추지 않았다. 실측 후 사용자가 정한다. 선택지: (a) D01에 캐시 전제를 명시, (b) 캐시 공유 패치·다른 엔진 실험, (c) GPU 교체(cold D01 달성 근거는 RTX 5090급, `05` §5), (d) D01 FAIL로 두고 최선 구성 채택.

## 구동 전에 알아둘 위험

| 위험 | 대응 | 근거 |
|---|---|---|
| 원본 chat template 때문에 Claude Code가 동작하지 않은 사례 | 수정 템플릿(`--chat-template-file`) 준비, 실제 클라이언트 요청으로 시험 | [#27107](https://github.com/ggml-org/llama.cpp/issues/27107) |
| thinking이 기본 on이라 출력 예산을 소진 | `--reasoning off`로 시작 | `01` §1.3 |
| Claude Code가 프롬프트 앞부분을 바꿔 캐시 무효화 | `CLAUDE_CODE_ATTRIBUTION_HEADER=0` (단일 출처) | `04` §3.1 |
| 슬롯이 가득 차도 429 없이 대기 | LiteLLM에서 동시 요청 상한·타임아웃 | `04` §1.4 |
| Windows에서 VRAM이 넘치면 에러 없이 느려짐 | 로드 후 `nvidia-smi`와 tok/s를 함께 확인 | `05` §2.1 |
| 추측 디코딩 + 병렬 슬롯 abort | 5동시는 추측 디코딩 없이 시작 | [#31656](https://github.com/ggml-org/llama.cpp/issues/31656) |
| Prometheus 지표 이름이 vLLM과 다름 | 대시보드 수정 필요 | `04` §1.4 |

## 다음 단계

1. llama.cpp와 `IQ4_XS`를 받아 단일 요청 추론 성공, `tool_calls` 형식 확인 (목표 1).
2. 15K 프롬프트 단일 요청의 prefill 속도 측정. D01 판단이 이 값에 달려 있다.
3. `IQ3_S` 5슬롯 적재, 5동시를 cold / warm으로 나눠 TTFT p95, ITL p95, 스트림당 tok/s, VRAM free, 큐 대기 p95 측정.
4. 한 번에 하나씩 조정: q8_0/q4_0 KV, `-ub`, `-kvu`.
5. 결과로 D01 선택지를 결정한 뒤 LiteLLM에 연결.

## 보고서 간 차이와 처리

| 차이 | 처리 |
|---|---|
| 5슬롯 KV: `05`는 q4_0, `02`·`04`는 q8_0 | 더 작은 파일(ByteShape IQ3_S)이면 q8_0이 들어가므로 q8_0 우선, q4_0은 대안 |
| 5슬롯 파일: `04`는 UD-IQ3_S(12.04GB), `02`는 ByteShape IQ3_S(11.04GB) | ByteShape 채택. `02` 계산에서 UD-IQ3_S는 여유 37 MiB. 단 ByteShape 품질은 자체 평가뿐 |
| prefill: `01` 437~888, `05` 780~980 | 측정 조건이 다르다. 실측으로 확정 |
| `-kvu`: `04`는 켜기, `02`는 끄기 | 실측 항목 |

## 확인하지 못한 것

- 5060 Ti 1장에서 이 모델의 5동시 처리량과 ITL.
- Windows 네이티브에서 추천 파일의 실제 VRAM 사용량.
- 3-bit GGUF의 tool call 품질(단독 평가 없음).
- 최신 빌드에서 OpenAI 호환 `tool_calls` 스트리밍.
- 개별 보고서의 출처 중 이 종합에서 다시 연 것은 `#30664`, felix021 gist, `#30328`, `#27107`, HF 파일 크기, llama.cpp 릴리스 목록이다. 나머지는 각 조사자가 연 것을 그대로 인용한다.

## 상세 보고서

| 파일 | 내용 |
|---|---|
| [01-model-memory.md](01-model-memory.md) | 모델 사양, 메모리 계산, 공식 서빙 안내 |
| [02-quantization.md](02-quantization.md) | 양자화 저장소, 크기, 품질 |
| [03-vllm-sglang.md](03-vllm-sglang.md) | vLLM·SGLang 지원과 한계 |
| [04-llamacpp-others.md](04-llamacpp-others.md) | llama.cpp 플래그, 함정, 대안 엔진 |
| [05-speed-concurrency.md](05-speed-concurrency.md) | 실측 사례, 가속 기법, D01 가능성 |
