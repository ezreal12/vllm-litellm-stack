# E-repos — 외부 저장소 8개: commit·license·유지보수·sm_120 관련성

- 작성: 2026-12-02 (task w5, wave 1)
- 기준: vLLM **v0.11.0** 태그(`b8b302c`, 2025-10-10). main head 는 delta 로만 표기.
- 실행 금지: docker·서버 기동·벤치마크·프로파일링·양자화/학습/증류 실행 **0건**. 읽기·fetch·분석·문서 작성만 했다.
- 출처 표기: `[S-R#]`=저장소 메타 스냅샷, `[S-P#]`=논문 스냅샷, `[파일:줄]`=기존 리서치. 새 수치는 만들지 않았다.

## 1. 질문

외부 저장소 8개(vLLM, SGLang, TensorRT-LLM, lmdeploy, llama.cpp, LMCache, Mooncake, FlashInfer)가 **RTX 5060 Ti 16GB(sm_120) + 5동시·32k** 서빙에 어떤 관련이 있는가? 각 저장소의 commit SHA/날짜·license·유지보수를 확인하고, sm_120 관련성을 "확인됨/미확인"으로 구분한다. 목적은 우리 스택(vLLM 0.11.0)을 유지할지, 대안을 검토할지의 **근거 목록**을 만드는 것이다.

## 2. 방법

1. GitHub REST API 로 8개 저장소의 `license.spdx_id`, `pushed_at`, `stargazers_count`, `open_issues_count`, `default_branch` 를 받았다 [S-R01~S-R08].
2. 같은 API 의 `commits?per_page=1` 로 default branch 최신 commit SHA/날짜를 받았다. **릴리스 태그가 아니라 fetch 시점 head** 다.
3. vLLM 만 예외로 `sources/META.json` 의 v0.11.0 태그 sha/날짜를 기준으로 쓰고, main head 는 delta 로 적었다.
4. sm_120 관련성은 (a) 저장소 설명/역할, (b) 기존 `D-quant.md` 의 vLLM 0.11.0 문서 확인 결과, (c) `JOURNAL.md` 의 실증 기록으로만 판정했다. **저장소 코드를 빌드하거나 실행하지 않았다.**
5. 인용은 25단어 이내로 줄였다. 원문 스냅샷은 `sources/external/repos/` 에 있다.

## 3. 근거

### 3-1. 요약표

| 저장소 | commit SHA / 날짜(UTC) | license | 유지보수 (fetch 2026-12-02) | sm_120 관련성 | URL |
|---|---|---|---|---|---|
| **vLLM** | v0.11.0 `b8b302c` / 2025-10-10 (기준) · main `16463f0` / 2026-12-02 | Apache-2.0 | stars 98,000 · open 11,609 · push 2026-12-02 | **높음**: 우리 서빙 엔진. FP8 문서는 CC>8.9(Ada/Hopper)만 열거, sm_120 미열거 [D-quant:29,34]. AWQ 는 동일 카드에서 실증 [JOURNAL:370] | https://github.com/vllm-project/vllm |
| **SGLang** | `dd78cb2` / 2026-12-02 | Apache-2.0 | stars 39,279 · open 7,633 · push 2026-12-02 | **중간**: 대안 서빙 프레임워크. RadixAttention/구조화 출력 [S-P13]. sm_120 명시 확인 안 함 | https://github.com/sgl-project/sglang |
| **TensorRT-LLM** | `eb2c37e` / 2026-12-02 | **NOASSERTION**(GitHub) | stars 15,175 · open 2,060 · push 2026-12-02 | **중간**: NVIDIA GPU 전용 최적화 [S-R03]. Blackwell 최적화 가능성은 있으나 sm_120 개별 확인 안 함 | https://github.com/NVIDIA/TensorRT-LLM |
| **lmdeploy** | `00dbc41` / 2026-12-02 | Apache-2.0 | stars 8,167 · open 696 · push 2026-12-02 | **중간**: 압축·배포·서빙 툴킷 [S-R04]. sm_120 명시 확인 안 함 | https://github.com/InternLM/lmdeploy |
| **llama.cpp** | `58bd04a` / 2026-12-02 | MIT | stars 136,980 · open 2,741 · push 2026-12-02 | **중간**: C/C++ 추론 [S-R05]. vLLM 0.11.0 에서 GGUF 경로는 "highly experimental" [D-quant:32]. sm_120 확인 안 함 | https://github.com/ggml-org/llama.cpp |
| **LMCache** | `e3ef45f` / 2026-12-02 (dev) | Apache-2.0 | stars 12,550 · open 1,013 · push 2026-12-02 | **낮음~중간**: KV cache 계층 [S-R06]. 단일 GPU 5동시에서 이득은 미확인 | https://github.com/LMCache/LMCache |
| **Mooncake** | `e5bdbbc` / 2026-12-02 | Apache-2.0 | stars 7,176 · open 1,181 · push 2026-12-02 | **낮음**: prefill/decode 클러스터 분리 + 분산 KV cache [S-P04]. 단일 GPU와 직접 관련 없음 | https://github.com/kvcache-ai/Mooncake |
| **FlashInfer** | `7e4fb7f` / 2026-12-02 | Apache-2.0 | stars 7,050 · open 1,705 · push 2026-12-02 | **높음**: attention 커널 라이브러리, SGLang/vLLM/MLC 통합 [S-P12]. sm_120 빌드 확인 안 함 | https://github.com/flashinfer-ai/flashinfer |

- 표의 stars/open issues/push 날짜는 fetch 시점 API 값이다 [S-R01~S-R08]. 인기도 지표이지 성능 지표가 아니다.
- "sm_120 명시 확인 안 함"은 **지원하지 않는다는 뜻이 아니다.** 이 스냅샷에서 공식 문서에 sm_120 이 적힌 것을 확인하지 못했다는 뜻이다.

### 3-2. vLLM v0.11.0 vs main delta

- v0.11.0: `b8b302cde434df8c9289a2b465406b47ebab1c2d`, 2025-10-10 [sources/META.json].
- main: `16463f0f386fe6260fb6c0c037f28f687c8a122b`, 2026-12-02 [S-R01].
- 즉 **약 13개월 차이**(계산)다. 이 문서의 vLLM 관련 판정은 v0.11.0 기준이고, main 에서 바뀐 기능은 "delta"로만 쓴다.
- 기존 D-quant 는 v0.11.0 에 NVFP4 문서가 없고 main 에 NVFP4 경로가 있다고 기록했다 [D-quant:30,63]. 이 차이는 E-hardware 의 FP4 절에서 다시 다룬다.

### 3-3. 저장소별 관련성 판정 근거

- **vLLM**: 저장소 설명은 "A high-throughput and memory-efficient inference and serving engine for LLMs" [S-R01]. 우리가 이미 쓰는 엔진이고, AWQ 동작 기록이 있다 [JOURNAL:370]. 다만 vLLM 0.11.0 양자화 지원표에 sm_120 열이 없고, FP8 은 "compute capability > 8.9 (Ada, Hopper)"만 열거한다 [D-quant:29,34]. 따라서 "vLLM = sm_120 공식 지원"이라고 쓰면 안 된다.
- **SGLang**: 설명은 "high-performance serving framework for large language models and multimodal models" [S-R02]. 논문은 RadixAttention 으로 KV 재사용을 하고, 최대 6.4x 처리량을 보고한다 [S-P13]. 우리 환경에 대한 sm_120 커널 지원은 이 스냅샷에서 확인하지 않았다.
- **TensorRT-LLM**: 설명은 NVIDIA GPU 에서 효율적 추론을 위한 최적화를 표방한다 [S-R03]. GitHub license 가 `NOASSERTION` 이므로 "Apache-2.0" 이라고 단정하지 않는다. 저장소 LICENSE 원문을 별도로 읽어야 한다.
- **lmdeploy**: 설명은 "toolkit for compressing, deploying, and serving LLMs" [S-R04]. 압축과 서빙을 함께 제공하지만, sm_120 경로는 확인하지 않았다.
- **llama.cpp**: 설명은 "LLM inference in C/C++" [S-R05]. MIT license 다. vLLM 0.11.0 의 GGUF 경로는 실험적이고 최적화가 덜 됐다고 기존 문서가 기록했다 [D-quant:32].
- **LMCache / Mooncake**: 둘 다 KV cache 를 다룬다. LMCache 설명은 "Fastest KV Cache Layer" [S-R06], Mooncake 논문은 prefill/decode 클러스터를 분리하고 CPU/DRAM/SSD 를 캐시로 쓴다 [S-P04]. 단일 GPU 16GB 환경의 5동시·32k 문제와는 직접 연결되지 않는다.
- **FlashInfer**: 설명은 "Kernel Library for LLM Serving" [S-R08]. 논문은 vLLM/SGLang/MLC 통합을 명시한다 [S-P12]. attention 커널이므로 sm_120 지원 여부가 중요하지만, 이 스냅샷에서는 확인하지 못했다.

## 4. 우리 환경 적용

| 판단 | 내용 | 근거 |
|---|---|---|
| 서빙 엔진 유지 | vLLM 0.11.0 고정을 유지한다. 이미 AWQ 5동시·32k 구성이 있다 | [JOURNAL:370], [D-quant:26] |
| 대안 도입 보류 | SGLang/TensorRT-LLM/lmdeploy 는 **우리 GPU에서 실행 검증 전** 도입하지 않는다 | 실행 금지, sm_120 미확인 |
| 커널 라이브러리 추적 | FlashInfer 는 vLLM/SGLang 백엔드이므로 sm_120 빌드 지원을 후속 확인 대상으로 둔다 | [S-P12], [S-R08] |
| KV 계층 보류 | LMCache/Mooncake 는 단일 GPU 5동시에서 이득이 확인되지 않아 보류 | [S-P04], [S-R06] |
| GGUF fallback | llama.cpp 는 VRAM 초과 시 fallback 후보지만 vLLM 0.11.0 경로는 실험적 | [D-quant:32] |

- **즉시 결정: 엔진 교체 없음.** 근거는 성능이 아니라 "실행 금지 + sm_120 공식 확인 부족"이다.
- 대안 저장소의 실제 처리량/TTFT 비교는 이 Task 범위 밖이다(측정 금지).

## 5. 한계

1. **commit SHA 는 릴리스가 아니다.** default branch head 이므로 하루 뒤에도 바뀔 수 있다. vLLM 만 태그 고정이다.
2. **sm_120 지원을 실행으로 확인하지 않았다.** "미확인"은 문서 공백이지 동작 실패가 아니다.
3. **stars/open issues 는 유지보수 품질의 대리 지표**다. 코드 리뷰 속도·릴리스 주기를 측정하지 않았다.
4. **TensorRT-LLM license 를 자동 식별값으로만 적었다.** 실제 LICENSE 원문 확인은 별도 작업이다.
5. 저장소 8개만 봤다. vLLM ecosystem 의 다른 프로젝트(예: aphrodite, TGI)는 포함하지 않았다.

## 6. 반증

**반증 1: "스타가 많으면 sm_120 지원도 좋다."**
- stars 는 인기도다. vLLM 0.11.0 지원표에 sm_120 이 없고 FP8 은 Ada/Hopper 만 열거한다 [D-quant:29,34]. 인기와 아키텍처 지원은 별개다.

**반증 2: "Apache-2.0 이면 모두 상업 사용 가능하다."**
- TensorRT-LLM 은 GitHub 가 `NOASSERTION` 을 반환한다 [S-R03]. 저장소 LICENSE 원문을 읽기 전에는 단정할 수 없다. 모델 라이선스는 또 별개다(D-licenses 참조).

**반증 3: "vLLM main = vLLM 0.11.0."**
- main 은 `16463f0`(2026-12-02), 기준은 `b8b302c`(2025-10-10)다 [S-R01, sources/META.json]. main 문서 기능을 0.11.0 으로 쓰면 거짓이 된다.

**반증 4: "Mooncake/LMCache 를 쓰면 단일 GPU에서 KV가 줄어든다."**
- Mooncake 는 클러스터 분산 캐시 구조다 [S-P04]. 단일 GPU 16GB 에서 같은 효과를 주장할 근거가 이 스냅샷에는 없다.

## 7. 결정 영향

1. **vLLM 0.11.0 고정 유지.** 엔진 교체는 sm_120 실측과 대안 저장소의 우리 워크로드 검증 이후에만 검토한다.
2. **FlashInfer sm_120 빌드 지원을 후속 확인 항목으로 등록.** attention 커널이므로 vLLM/SGLang 성능에 직결된다 [S-P12].
3. **TensorRT-LLM 은 라이선스 원문 확인 전 도입 후보로 올리지 않는다.** `NOASSERTION` 은 법무 확인 항목이다.
4. **LMCache/Mooncake 는 단일 GPU 시나리오에서 보류.** 2 GPU 이상으로 바뀌면 재검토한다.
5. 이 문서는 "저장소 목록"이지 "성능 비교"가 아니다. 성능 수치는 E-papers 와 기존 JOURNAL 의 인용만 쓴다.
