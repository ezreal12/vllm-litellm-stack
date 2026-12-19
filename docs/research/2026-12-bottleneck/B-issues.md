# B-issues — GitHub Issues 요약 (vLLM, 검색 2026-12-02)

- 대상: vLLM 저장소 `vllm-project/vllm`의 issue. PR은 `is:issue`로 제외.
- 검색: GitHub Search API, sort=updated, 쿼리 `"SM120"`, `Blackwell`, `"long prefill"`, `"prefix cache" in:title`, `FP8 in:title`, `NVFP4 in:title`.
- 상태는 검색 시점. 링크와 인용은 `sources/vllm-features/issues-2026-12-02.md`에 원문 스냅샷으로 남겼다.
- 주의: 이슈 본문의 수치는 **보고자 환경의 값**이며 우리 환경 실측이 아니다.

## 1. 질문

1. sm_120/Blackwell에서 vLLM이 **막히는 지점**은 무엇인가?
2. **long prefill**과 **APC** 관련 알려진 실패·성능 문제는 무엇인가?
3. **FP8 / NVFP4** 관련 커널·로더·품질 이슈는 무엇인가?
4. 우리 5동시·32k·16GB 결정에 어떤 **위험 등록**이 필요한가?

## 2. 방법

- GitHub Search API로 6개 쿼리를 실행하고, 상위 항목의 `number`, `title`, `state`, `html_url`, 본문 인용을 기록했다.
- 관련성이 낮은 항목(예: 일반 종료 버그, 무관한 모델 로드 오류)은 표에서 제외하고, B2 범위(APC·양자화·커널·metrics·sm_120)에 직접 닿는 항목만 남겼다.
- 이슈 상태는 open/closed만 사용했다. "수정됨" 주장은 별도 PR/커밋 증거 없이는 인정하지 않았다.

## 3. 근거

### 3.1 SM120 / Blackwell

| # | 상태 | 제목 | 링크 | 인용/요지 |
|---|---|---|---|---|
| 65358 | open | DeepGEMM MegaMoE: support SM120 | https://github.com/vllm-project/vllm/issues/65358 | `"DeepGEMM MegaMoE requires SM100 GPUs."` → SM120에서 fused MoE 경로 차단 |
| 71222 | open | Step5 DSA backend rejects SM120 | https://github.com/vllm-project/vllm/issues/71222 | `"does not support GPU capability DeviceCapability(major=12, minor=0)"` → 모델별 화이트리스트가 SM120 거부 |
| 53787 | open | Qwen3.5 GDN long-prefill regression (2×5070 Ti, SM120) | https://github.com/vllm-project/vllm/issues/53787 | `"Long-prefill throughput regression ~1.9x."` → SM120 + FP8 KV + FLASHINFER 조합의 장문 prefill 회귀 보고 |
| 62574 | open | Long-prefill decode starvation (2×GB10, sm_121) | https://github.com/vllm-project/vllm/issues/62574 | `"Long-document ingestion ... starves concurrent short chat requests."` → 장문 prefill이 짧은 요청을 굶김 |

**해석**: SM120은 "전면 미지원"이 아니라 **모델·커널별 게이트**가 곳곳에 있다. DeepGEMM MegaMoE [S1]와 Step5 DSA [S2]는 명시적으로 SM100 전용/화이트리스트다. 반면 Qwen3.5 GDN 사례 [S3]는 SM120에서 서빙 자체는 되지만 장문 prefill 성능 회귀가 있다. long-prefill starvation [S4]은 하드웨어가 GB10(sm_121)이지만, 스케줄링 문제가 SM120 계열 전반에 시사하는 바가 크다.

### 3.2 APC / prefix cache

| # | 상태 | 제목 | 링크 | 인용/요지 |
|---|---|---|---|---|
| 54458 | open | Hybrid page alignment collapses concurrency and prefix caching (SM120) | https://github.com/vllm-project/vllm/issues/54458 | `"Prefix caching becomes near-useless."` → hybrid 모델에서 7808토큰 페이지 정렬이 캐시를 evict |
| 54504 | open | Prefix caching is a no-op for nemotron_h hybrids | https://github.com/vllm-project/vllm/issues/54504 | `"vllm:prefix_cache_hits_total stays at 0"` → hybrid에서 APC가 사실상 동작하지 않음 |
| 61604 | open | Waiting requests re-walk their prefix-cache hit every step | https://github.com/vllm-project/vllm/issues/61604 | `"find_longest_cache_hit runs again on every step"` → KV 압력 시 스케줄러 CPU 오버헤드 |

**해석**: APC는 **일반 full-attention 모델에서는 설계대로 동작**하지만, hybrid(Mamba/GDN) 모델에서는 no-op이거나 페이지 정렬 때문에 캐시가 붕괴할 수 있다 [S5], [S6]. 대기 요청이 많은 KV 압력 상황에서는 매 step 재조회 오버헤드가 있다 [S7]. 우리 Qwen2.5-7B-AWQ가 hybrid GDN/Mamba 구성이 아니라는 **전제**에서는 [S5], [S6]의 직접 적용 대상이 아니다. 모델 후보를 hybrid로 넓히면 APC 이득을 재검증해야 한다.

### 3.3 FP8 / NVFP4

| # | 상태 | 제목 | 링크 | 인용/요지 |
|---|---|---|---|---|
| 70766 | open | RFC: 4-bit KV (NVFP4) Hopper decode kernel | https://github.com/vllm-project/vllm/issues/70766 | `"UltraQuant is fast on AMD only."` → NVIDIA 4-bit KV는 Triton fallback이 느림 |
| 54150 | open | ModelOpt NVFP4 invalid UTF-8 on SM120 | https://github.com/vllm-project/vllm/issues/54150 | `"marlin | the only usable path"` → ModelOpt NVFP4 품질/백엔드 리스크 |
| 54666 | open | B12X in automatic NVFP4 MoE selection on SM120/SM121 | https://github.com/vllm-project/vllm/issues/54666 | `"Consider B12X in automatic NVFP4 MoE backend selection"` → NVFP4 MoE 백엔드 선택 개선 요청 |
| 52997 | open | Block-FP8 TP shards smaller than a block fail to load | https://github.com/vllm-project/vllm/issues/52997 | `"shards smaller than a quantization block fail to load"` → FP8 block 양자화 TP 경계 |
| 54690 | open | Speculative kv_cache_dtype=fp8 crashes on hybrid GDN | https://github.com/vllm-project/vllm/issues/54690 | `"native crash ... during attention init on SM89"` → fp8 KV + spec decode 조합의 취약성 |

**해석**: FP8/NVFP4는 **커널이 존재하는 것과 안정적으로 서빙되는 것이 다르다**. NVFP4는 SM120 전용 커널이 있지만 ModelOpt 체크포인트 품질 이슈가 있고 [S9], CUTLASS 계열 MoE 백엔드가 붕괴하며 Marlin만 정상이라는 보고가 있다 [S9]. 4-bit KV는 NVIDIA에서 Triton fallback이 느리다는 RFC도 있다 [S8]. FP8 block 양자화는 TP 샤딩 경계에서 로드 실패가 보고됐고 [S10], fp8 KV는 spec decode와 결합할 때 크래시 사례가 있다 [S11].

## 4. 우리 환경 적용

| 위험 | 우리 환경 해당 여부 | 대응 |
|---|---|---|
| DeepGEMM MegaMoE SM120 차단 [S1] | Qwen2.5-7B는 dense이므로 직접 해당 없음. MoE 후보 도입 시 해당 | MoE 후보는 MegaMoE 경로 확인 전 채택 보류 |
| Step5 DSA SM120 거부 [S2] | Step5 모델 미사용 | 모델 화이트리스트 확인 |
| SM120 long-prefill 회귀 [S3] | 32k 문맥·5동시와 직접 관련 | 장문 prefill TTFT를 별도 게이트로 측정 |
| long-prefill starvation [S4] | 5동시 중 한 요청이 24k면 재현 가능 | chunked prefill/스케줄링 설정과 TTFT p95 확인 |
| hybrid APC no-op/붕괴 [S5], [S6] | Qwen2.5-7B는 일반 attention이라 직접 아님 | hybrid 후보 도입 시 APC hit 재검증 |
| APC 재조회 오버헤드 [S7] | KV 압력이 높은 5동시에서 가능 | `prefix_cache_hits`와 스케줄러 지연 관찰 |
| NVFP4 품질 [S9] | 16GB에서 NVFP4는 매력적 | 품질 게이트 전 채택 금지. Marlin fallback 확인 |
| FP8 block TP 로드 [S10] | TP=1이면 직접 아님 | TP 확장 시 확인 |
| fp8 KV + spec decode [S11] | spec decode 미사용이면 직접 아님 | 도입 시 조합 테스트 |

## 5. 한계

- 검색 결과는 **전수 목록이 아니다**. GitHub Search API 상위 항목과 관련 쿼리만 봤다. 총 개수는 쿼리별로 다르고, 오래된/닫힌 이슈를 모두 검토하지 않았다.
- 이슈 본문의 환경은 **RTX PRO 6000, RTX 5070 Ti, GB10, H200** 등으로 제각각이다. 우리 RTX 5060 Ti 16GB와 같지 않다.
- 상태가 open이라고 해서 v0.11.0에 반드시 재현되는 것은 아니다. 이슈 버전은 0.21~0.35 등 다양하다 [S3], [S5].
- 이슈 작성자의 수치(예: 1.9x, 7808토큰)는 **그 환경의 보고**이며, 우리 측정값이 아니다.
- "수정됨" 주장은 PR/커밋 상태를 별도로 확인하지 않았다. open/closed 상태만 반영했다.

## 6. 반증

- **반증 1**: 우리 Qwen2.5-7B에서 APC hit가 정상적으로 증가한다. → hybrid no-op 이슈 [S5], [S6]를 우리 모델에 일반화하면 안 된다.
- **반증 2**: SM120에서 NVFP4가 한국어/코드에서 정상 출력을 낸다. → #54150 [S9]은 GLM-5.3-Flash 사례이므로, 우리 모델에서는 재현되지 않을 수 있다. 그러나 품질 게이트를 생략할 근거는 아니다.
- **반증 3**: 우리 환경에서 long-prefill starvation이 재현되지 않는다. → #62574 [S4]는 GB10 2노드·NVFP4 MLA 구성이라, 단일 16GB·dense 모델과 다르다.
- **반증 4**: DeepGEMM/Step5 이슈가 v0.11.0에서는 이미 고쳐졌다. → 이슈 상태(open)만으로 단정할 수 없다. PR/커밋 확인 전에는 "미해결"로 두되, 우리 모델에 해당할 때만 차단 사유로 쓴다.

## 7. 결정 영향

1. **SM120은 "지원"이 아니라 "경로별 지원"으로 관리한다.** DeepGEMM MegaMoE [S1], Step5 DSA [S2]처럼 명시적 게이트가 있으므로, 모델/커널별 체크리스트를 둔다.
2. **Qwen2.5-7B-AWQ 기준으로는 APC·FA2·KV fp8(Triton) 조합이 현실적이다.** hybrid APC 이슈 [S5], [S6]는 모델 교체 시 재검증 조건으로 등록한다.
3. **NVFP4는 "용량 이득"과 "품질 리스크"를 분리해 의사결정한다.** SM120 커널 존재 [B-quant]와 #54150 [S9]을 함께 본다.
4. **장문 prefill을 별도 SLO로 둔다.** long-prefill 회귀 [S3]와 starvation [S4]은 5동시·32k 워크로드에서 TTFT p95로 직접 나타날 수 있다.
5. **spec decode/TP 확장은 FP8 KV와 묶어서 테스트한다.** [S10], [S11]은 조합 의존 실패 사례다.

## 출처

- [S1] GitHub #65358 (open) — https://github.com/vllm-project/vllm/issues/65358
- [S2] GitHub #71222 (open) — https://github.com/vllm-project/vllm/issues/71222
- [S3] GitHub #53787 (open) — https://github.com/vllm-project/vllm/issues/53787
- [S4] GitHub #62574 (open) — https://github.com/vllm-project/vllm/issues/62574
- [S5] GitHub #54458 (open) — https://github.com/vllm-project/vllm/issues/54458
- [S6] GitHub #54504 (open) — https://github.com/vllm-project/vllm/issues/54504
- [S7] GitHub #61604 (open) — https://github.com/vllm-project/vllm/issues/61604
- [S8] GitHub #70766 (open) — https://github.com/vllm-project/vllm/issues/70766
- [S9] GitHub #54150 (open) — https://github.com/vllm-project/vllm/issues/54150
- [S10] GitHub #52997 (open) — https://github.com/vllm-project/vllm/issues/52997
- [S11] GitHub #54690 (open) — https://github.com/vllm-project/vllm/issues/54690
- 검색 스냅샷: `sources/vllm-features/issues-2026-12-02.md` (검색일 2026-12-02, GitHub Search API)
