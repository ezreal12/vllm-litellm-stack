# w7b 로그 — SPOTCHECK·URL-STATUS 생성 (2026-12-02)

- Task: w7b (wave 1 · profile write)
- 범위: 문서 생성만. 측정·서버 기동·docker·벤치마크·프로파일링·양자화/학습/증류 실행 없음.
- 산출물: `SPOTCHECK.md`, `URL-STATUS.md`, `logs/w7b.md`, `.opencode/state/verifier-team-r9b/verify-01.md`~`verify-06.md`(0바이트).

## 1. 과정

1. `docs/research/2026-12-bottleneck/` 구조 확인: `SOURCES.md`(108항목), `sources/{vllm-core,vllm-features,models,baseline,external}`, `logs/w1~w6.md`.
2. `SOURCES.md` 전문과 `sources/manifest.json`, `sources/META.json` 을 읽어 ID·스냅샷 경로·버전(v0.11.0 `b8b302c`)을 확인.
3. 표본 추출: 스냅샷 보유 80개 ID를 UTF-8 MD5 16진수 오름차순 정렬. 상위 `P01, Q10, V03, L20, R03, V04, P04, Q05` 중 L20(스냅샷 없음) 제외 → **P01, Q10, V03, R03, V04**.
4. 각 표본의 인용을 스냅샷에서 `Select-String` 으로 대조(줄 번호·원문 확인).
5. URL 인벤토리: `SOURCES.md`+`sources/**/*.md` 에서 `https?://` 정규식 추출·중복 제거 → 고유 98개(실URL 97 + 템플릿 자리표시자 1). `.html` 내부 링크는 출처 URL이 아니므로 제외.
6. 상태 분류: 스냅샷 존재→200, 로그 404/401/403→해당 코드, 미확인→webfetch. `https://ai.google.dev/gemma/docs/function-calling` 1건만 webfetch(성공, 200).
7. 문서 3종 작성, 체크리스트 6개 0바이트 생성.

## 2. SPOTCHECK 대조 결과

| ID | 인용 | 스냅샷:줄 | 판정 | 메모 |
|---|---|---|---|---|
| P01 | "improves the throughput ... by 2-4x with the same level of latency" | `sources/external/papers/arxiv_abstracts.md:21` | PASS | `...` 는 명시적 생략 |
| Q10 | `"marlin \| the only usable path"` (#54150) | `sources/vllm-features/issues-2026-12-02.md:29` | PASS | 부분 문자열 일치 |
| V03 | "deque"; "(priority, arrival_time, request)" | `sources/vllm-core/vllm/v1/core/sched/request_queue.py:8,154` | PASS | `request.` 접두 생략(정규화) |
| R03 | "supports state-of-the-art optimizations to perform inference efficiently on NVIDIA GPUs" | `sources/external/repos/NVIDIA__TensorRT-LLM.meta.json` description | PASS | 부분 문자열 일치 |
| V04 | "max_cache_hit_length = num_tokens - 1" | `sources/vllm-core/vllm/v1/core/kv_cache_manager.py:180` | PASS | `request.` 접두 생략(정규화) |

**5/5 PASS.**

### 2-1. 표본 밖 관찰 (FAIL 아님)

- L20(`SOURCES.md:46`)의 `"17.52GB"` 는 `docs/research/2026-11-speed/W05-quant.md` 에 문자 그대로 없다(`5.45GB`는 `:76`에 있음). `17.52` 는 `8.71+8.81` 계산값이며 실제 서술은 `D-quant.md:44`(`[W05:77]` 인용)에 있다. L20은 스냅샷이 없어 표본에서 제외됐다. `SOURCES.md` 는 쓰기 범위 밖이라 수정하지 않았다.

## 3. URL-STATUS 조사 결과

- 고유 URL 98개(실URL 97 + 자리표시자 1).
  - 200 (스냅샷): 96
  - 200 (live): 1 — `https://ai.google.dev/gemma/docs/function-calling` (webfetch 2026-12-02 성공, 스냅샷 없음)
  - 해당없음: 1 — `https://arxiv.org/abs/{id` (템플릿 자리표시자)
  - 미확인: 0
- V01~V21 원문 URL 21개는 템플릿 `https://raw.githubusercontent.com/vllm-project/vllm/b8b302c.../<path>` 로 확장해 전부 200 (스냅샷)으로 기록.
- 로그에만 기록된 실패 URL 9건(부록): 404 5건(`nvfp4.html`, `cpu_offload.html`, `distributed_serving.html`, `docs.lmcache.ai/...`, HF `/api/models/datasets/…` 오경로), 401 3건(Gemma 원본 README/config, Llama-3.2-3B config), 403 1건(`export.arxiv.org/api/query`).
- 미확인 사유: 없음. A-2는 webfetch 로 해소했다.

## 4. 실행 금지 준수

- bash 는 읽기 전용 `dir`/`Select-String`/`Get-Content`/`Measure-Object` 와 상태 폴더 안 보조 스크립트(`extract_urls.ps1`, `url_lines.ps1`) 실행에만 사용했고 모두 `timeout` 을 지정했다.
- docker, 서버 기동, 벤치마크, 프로파일링, 양자화·학습·증류 실행 없음.
- `webfetch` 1회(A-2 URL 상태 확인)만 사용.

## 5. 쓰기 범위

- 쓴 파일: `SPOTCHECK.md`, `URL-STATUS.md`, `logs/w7b.md`, `.opencode/state/verifier-team-r9b/**`.
- 기존 문서 삭제·수정 없음.
