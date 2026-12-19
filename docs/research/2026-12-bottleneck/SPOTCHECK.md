# SPOTCHECK — SOURCES 인용 ↔ sources/ 스냅샷 무작위 대조 (w7b)

- 작성: w7b · 2026-12-02
- 대상: `SOURCES.md` 108항목 중 `sources/` 스냅샷이 있는 항목
- 목적: 인용이 실제 스냅샷 원문과 일치하는지 무작위 표본 5건으로 확인한다. 결과는 **5/5 PASS**여야 한다.
- 실행 금지 준수: 측정·서버 기동·docker·벤치마크·프로파일링·양자화/학습/증류를 실행하지 않았다. 읽기(`Select-String`)와 `webfetch` 1회(URL 상태 확인)만 사용했다.

## 1. 질문

`SOURCES.md` 의 인용 문구가 `sources/` 스냅샷의 실제 원문과 일치하는가? 무작위 5건이 모두 일치하면 대장의 인용 신뢰도를 지지할 수 있는가?

## 2. 표본 추출 방법 (재현 가능)

- 모집단: 108개 ID 중 `스냅샷 경로`가 `sources/`로 시작하는 **80개**(L01~L28 제외 — L은 `로컬(스냅샷 없음)`).
- 무작위화: 각 ID 문자열의 UTF-8 MD5 16진수 오름차순 정렬. 시드 없는 해시 정렬이라 재실행 시 같은 결과가 나온다.
- 정렬 상위 8개: `P01, Q10, V03, L20, R03, V04, P04, Q05`.
- 이 중 L20은 스냅샷이 없어 모집단에서 제외 → **표본 5건 = P01, Q10, V03, R03, V04**.

검증 명령(예): `Select-String -Path <스냅샷> -Pattern <인용 조각>` 으로 줄 번호와 원문을 확인했다.

## 3. 대조 결과

| # | ID | SOURCES 위치 | SOURCES 인용 (≤25단어) | 스냅샷 경로:줄 | 원문(스냅샷) | 판정 |
|---|---|---|---|---|---|---|
| 1 | P01 | `SOURCES.md:138` | "improves the throughput ... by 2-4x with the same level of latency" | `sources/external/papers/arxiv_abstracts.md:21` | "vLLM improves the throughput of popular LLMs by 2-4x with the same level of latency compared to the state-of-the-art systems" | **PASS** |
| 2 | Q10 | `SOURCES.md:97` | `"marlin \| the only usable path"` (issue #54150) | `sources/vllm-features/issues-2026-12-02.md:29` | `\| 54150 \| open \| ModelOpt NVFP4 invalid UTF-8 on SM120 \| ... \| "marlin \| the only usable path" \|` | **PASS** |
| 3 | V03 | `SOURCES.md:64` | "deque"; "(priority, arrival_time, request)" | `sources/vllm-core/vllm/v1/core/sched/request_queue.py:8,154` | `from collections import deque` … `(request.priority, request.arrival_time, request))` | **PASS** |
| 4 | R03 | `SOURCES.md:127` | "supports state-of-the-art optimizations to perform inference efficiently on NVIDIA GPUs" | `sources/external/repos/NVIDIA__TensorRT-LLM.meta.json` (`description`) | "…supports state-of-the-art optimizations to perform inference efficiently on NVIDIA GPUs…" | **PASS** |
| 5 | V04 | `SOURCES.md:65` | "max_cache_hit_length = num_tokens - 1" | `sources/vllm-core/vllm/v1/core/kv_cache_manager.py:180` | `max_cache_hit_length = request.num_tokens - 1` | **PASS** |

**결과: 5/5 PASS.**

### 3-1. 표기 정규화 메모

- P01: `...` 는 SOURCES 에서 생략을 명시한 축약이다. 생략 구간을 제외한 앞뒤 어절이 원문과 일치한다.
- V03·V04: SOURCES 는 코드 접두어 `self.`/`request.` 를 생략했다. 변수명과 대입식의 의미는 동일하며 줄 번호로 추적 가능하다. (원문을 그대로 옮긴 것은 아니므로 "축자"가 아니라 "정규화 인용"으로 본다.)
- Q10·R03: 부분 문자열 그대로 일치.

## 4. 부수 관찰 (표본 5건 외, FAIL 아님)

- L20(`SOURCES.md:46`)의 두 번째 인용 `"17.52GB"` 는 `docs/research/2026-11-speed/W05-quant.md` 안에 **문자 그대로는 없다**(`5.45GB`는 `W05-quant.md:76`에 있음). `17.52GB`는 `8.71 + 8.81 = 17.52GB` 로 계산된 값이며, 실제 서술은 `docs/research/2026-12-bottleneck/D-quant.md:44`(`[W05:77]` 인용)에 있다. L20은 스냅샷이 없어 이번 표본에서 제외됐지만, 후속 작업에서 L20 인용에 "계산값" 표기를 추가하는 것이 안전하다.
- 이 관찰은 표본 5건의 판정에 영향을 주지 않는다.

## 5. 한계

- 표본 5건은 80개 스냅샷 항목의 6.25%다. 5/5 PASS 는 "표본에서 불일치가 없었다"는 뜻이지 "108항목 전부가 완벽하다"는 증명이 아니다.
- 코드 인용 2건(V03·V04)은 접두어 정규화가 있어 "축자 일치"보다 느슨한 기준으로 판정했다.
- 무작위화는 MD5 정렬 1회다. 다른 표본에서는 다른 결과가 나올 수 있다.

## 6. 반증

- 표본 5건 중 하나라도 원문과 의미가 다르면 이 문서의 "5/5 PASS"는 거짓이다. 위 표의 `스냅샷 경로:줄`을 다시 읽어 확인할 수 있다.
- L20 관찰을 "PASS"로 오독하면 안 된다. L20은 표본 밖이며, `17.52GB`는 계산값이다.

## 7. 결정 영향

- 이 표본 결과로 `SOURCES.md` 인용을 1차 근거로 계속 사용할 수 있다.
- L20 인용에는 "계산값(8.71+8.81)" 표기를 추가할 것을 G-decisions 후속 항목으로 남긴다. (이번 쓰기 범위 밖이므로 `SOURCES.md`는 수정하지 않았다.)
