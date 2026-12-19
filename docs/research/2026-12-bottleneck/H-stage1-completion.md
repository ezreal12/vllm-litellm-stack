# H — Stage 1 완료 판정

- run: `run_inst_af82cb368efc40538611_62` (Round 3 W4)
- 작성일: 2026-12-02
- 입력: `docs/research/2026-12-bottleneck/H-opencode-distribution.md`, `docs/research/2026-12-bottleneck/data/opencode_distribution.json`, `docs/research/2026-12-bottleneck/prefix-manifest.json`, `docs/prompt-policy.md`, `docs/product-requirements.md`, `docs/JOURNAL.md`
- 실행 금지 준수: 서버 재기동·설정 변경·docker·HTTP 호출·`opencode.db` 접근·비밀값 접근 **0건**. 읽기와 읽기 전용 검증 스크립트만 실행했다.
- TTFT 개선은 **주장하지 않는다.** APC의 TTFT 효과는 Stage 2 ID 4에서 측정하기 전이다.

## 1. Stage 1 항목 판정

| # | Stage 1 항목 | 산출물 경로 | 근거(이번 turn에서 확인) | 판정 | 이유 |
|---|---|---|---|---|---|
| 1 | D01 요구 고정 | `docs/product-requirements.md` (D01 절), `docs/JOURNAL.md` (§0, §5.1) | PRD 7행의 D01 한 줄과 9–13행의 5개 값. JOURNAL 19행·185행의 같은 5개 값. 이번 Task는 5개 값을 변경하지 않았다(§6에서 diff 확인). | **PASS** | 5동시·프롬프트 p95 15,360·출력 p95 1,024·TTFT p95 25초·5개 동시 생성이 두 문서에 고정되어 있다. 목표의 달성 여부는 별도 문제이며 §2의 측정 대조에 적었다. |
| 2 | 실제 opencode 프롬프트 분포 | `docs/research/2026-12-bottleneck/H-opencode-distribution.md`, `docs/research/2026-12-bottleneck/data/opencode_distribution.json` | JSON `status=ok`, `total_sessions=772`, `total_requests=22511`, `p50=1066.0`, `p95=16204.5`, `date_range=2026-11-28T11:06:52.115000+00:00 ~ 2026-12-02T11:52:31.874000+00:00`, `scope.mode=all_projects`. `--verify-json` 재실행: exit 0, `checks=29`, `mismatches=[]`(§3). | **CONDITIONAL** | 측정·검증은 완료됐지만 모집단이 `all_projects`(전체 DB)이고 `project_substring=null`이다. D01 제품 워크로드(`local_llm` 한정) p95는 아직 없다. **빠진 증거: `local_llm` 한정 프롬프트 p95(사용자 승인 1회 DB 추출 필요).** 따라서 16,204.5 대 15,360 비교는 방향성 근거로만 쓴다. |
| 3 | APC/shared prefix 계약 | `docs/research/2026-12-bottleneck/prefix-manifest.json`, `docs/prompt-policy.md` (§`APC/shared prefix 고정 바이트 계약`, 101행), `docs/research/2026-12-bottleneck/scripts/check_prefix_contract.py` | manifest의 `contract_doc`/`contract_section`이 101행 절과 일치. `canonical_bytes`의 SHA-256을 재계산한 값이 `fixed_region_sha256`과 일치(`8dcf37…4846`, match `True`). `check_prefix_contract.py --self-test` → `positive: match`, `negative: changed`, exit 0(§3). | **PASS** | 계약 문서·정본 manifest·검사기가 서로 정합한다. 단, 계약 **준수 측정**(`vllm:prefix_cache_hits` 증가, TTFT p95)은 하지 않았으므로 Stage 2 ID 4로 넘긴다. |

판정 요약: **PASS 2 · CONDITIONAL 1 · FAIL 0**. CONDITIONAL 1건의 빠진 증거는 위 표에 명시했다.

## 2. 측정 대조 (D01 vs 관측 분포)

| 항목 | 값 | 출처 |
|---|---:|---|
| D01 프롬프트 p95 목표 | 15,360 tokens | `docs/product-requirements.md:10`, `docs/JOURNAL.md:19` |
| 관측 프롬프트 p95 (`all_projects`) | **16,204.5 tokens** | JSON `p95`, `H-opencode-distribution.md:36`, `:142` |
| 차이 | **+844.5 tokens** | 16,204.5 − 15,360 = 844.5 (이번 turn 재계산) |
| 상대 차이 | **+5.5%** | 844.5 / 15,360 = 0.05498 → +5.5% |
| 비율 | 1.05498 | 16,204.5 / 15,360 |

- 관측 p95는 D01 목표 15,360을 **미달**한다: 16,204.5 − 15,360 = **+844.5 tokens(+5.5%) 초과**. 5×15k TTFT **21.3~21.4초**는 TTFT p95 25초 충족, 즉 25초를 **충족**한다. 따라서 C5 판정은 **프롬프트 p95 미달, TTFT 충족**이다.
- 이 초과는 **전체 DB·프롬프트 토큰** 기준이며, D01의 5동시 제품 워크로드와 같은 모집단이 아니다. 그래서 위 표는 "목표 달성/미달성" 판정이 아니라 **격차 수치의 고정**이다.
- TTFT·ITL·tok/s는 이 Task에서 측정하거나 주장하지 않는다.

## 3. 이번 turn의 검증 명령과 실제 출력

### 3-1. 분포 JSON 내부 정합

명령:

```
python docs/research/2026-12-bottleneck/scripts/opencode_distribution.py --verify-json docs/research/2026-12-bottleneck/data/opencode_distribution.json
```

실제 출력(요약):

```json
{
  "status": "ok",
  "checks": 29,
  "mismatches": [],
  "recomputed": {
    "total_sessions": 772,
    "total_requests": 22511,
    "p50": 1066.0,
    "p95": 16204.5,
    "buckets": [
      { "label": "<=2048", "count": 15722, "percentage": 69.84 },
      { "label": "2049-8191", "count": 4739, "percentage": 21.05 },
      { "label": "8192-15359", "count": 873, "percentage": 3.88 },
      { "label": "15360-32767", "count": 463, "percentage": 2.06 },
      { "label": ">=32768", "count": 714, "percentage": 3.17 }
    ]
  }
}
```

- exit code: **0**, `checks: 29`, `mismatches: []`.

### 3-2. APC 계약 무결성

명령 1:

```
python -c "import json,hashlib; d=json.load(open('docs/research/2026-12-bottleneck/prefix-manifest.json',encoding='utf-8')); print(hashlib.sha256(d['worked_example']['canonical_bytes'].encode('utf-8')).hexdigest()==d['fixed_region_sha256'])"
```

출력: `True`

명령 2:

```
python docs/research/2026-12-bottleneck/scripts/check_prefix_contract.py --self-test
```

출력:

```
positive: match
negative: changed
```

- exit code: **0**.

## 4. 가치 (누가 무엇을 바꾸는가)

| Stage 1 항목 | 누가 이득을 보는가 | 바뀌는 결정·행동 | 연결 Stage 2 ID |
|---|---|---|---|
| D01 요구 고정 | 제품 결정권자, 서버 용량 계획 담당 | "5동시·p95 15,360·출력 1,024·TTFT 25초"를 SLO 기준으로 유지한 채 5×15k 부하를 검증하는 순서로 바뀐다. 목표 5개 값은 그대로 둔다. | **6** (5×15k·util 0.70 확인), **7** (3B/4B 모델 평가 — 6이 실패할 때의 대안) |
| 실제 opencode 프롬프트 분포 | 서버 엔지니어, compaction/용량 설계 담당 | 관측 p95가 16,204.5로 목표보다 무겁다는 전제 아래, 긴 프롬프트를 줄이는 compaction 실험과 `local_llm` 한정 재측정을 먼저 한다. | **5** (compaction on/off), **6** (5×15k·util 0.70 확인) |
| APC/shared prefix 계약 | 서버 운영자, 클라이언트 통합 담당 | 세션마다 고정부(system prompt·tool definitions·fixed instructions)를 같은 바이트로 보내는 규칙을 유지하고, 적중률이 아니라 hits 절대 증가 + TTFT p95로 판정한다. | **4** (APC 적중률·TTFT 측정) |

Stage 2 ID 4–10의 원문 정의는 `docs/JOURNAL.md:192-200`이다: 4 APC 적중률·TTFT 측정, 5 compaction on/off, 6 5×15k·util 0.70 확인, 7 3B/4B 모델 평가, 8 FP8/NVFP4 커널 스모크, 9 KV 오프로드, 10 TP=2/GPU.

## 5. 사용자가 지금 결정할 것

| # | 결정 | 권고 | 비용·영향 | 연결 Stage 2 ID |
|---|---|---|---|---|
| 1 | D01 프롬프트 p95 목표(15,360)를 유지할지, 관측 p95(16,204.5)에 맞춰 조정할지 | **유지**하고, `local_llm` 한정 재측정 전까지 "관측 초과 +844.5(+5.5%)"를 한계와 함께 표기한다. | 목표를 바꾸면 PRD·JOURNAL의 5개 값 중 1개를 동시에 고쳐야 하고, 이미 고정된 제품 문장이 흔들린다. 재측정에는 DB 1회 실행 승인이 필요하다. | **6** (직접 검증), **7** (대안) |
| 2 | 분포 모집단을 `all_projects`로 둘지, `local_llm` 한정 재추출을 승인할지 | **`local_llm` 한정 재추출 승인**. 그래야 D01과 같은 모집단의 p95를 얻는다. | 사용자 1회 DB 실행 + 새 JSON 산출물 1개. 재추출 전까지 현 CONDITIONAL 판정은 유지된다. | **5**, **6** |
| 3 | APC/shared prefix 계약을 클라이언트 요구로 채택할지 | **채택**. 단 Stage 2 ID 4에서 hits 증가와 TTFT p95를 측정한 뒤 효능을 판정한다. | 클라이언트가 고정부 바이트를 유지해야 하며, 가변 필드(session_id·timestamp 등)가 고정부에 들어가면 적중이 깨진다. 서버 설정 변경은 없다. | **4** |

## 6. 범위 증거 (서버·게이트웨이 설정 무변경)

이번 Task에서 실행한 명령과 실제 출력:

```
git diff --name-only HEAD -- infra/docker-compose.yml opencode.jsonc
(출력 없음)
exit 0
```

- `infra/docker-compose.yml`: 저장소에 존재하고 git 추적 중이며, 위 diff가 비어 있다(변경 없음).
- `opencode.jsonc`: 저장소 루트에 **존재하지 않는다**(`MISSING`). 따라서 이 경로에는 diff가 발생할 수 없다.
- 추가 확인: `git status --porcelain -- infra/docker-compose.yml opencode.jsonc` → 출력 없음.
- 이 Task는 vLLM/LiteLLM 재기동, 설정 변경, HTTP 호출, `opencode.db` 읽기를 하지 않았다. 비밀값(`.env`, `auth.json`)도 읽거나 쓰지 않았다.
- 이 Task의 쓰기 범위는 `docs/research/2026-12-bottleneck/H-stage1-completion.md`, `docs/JOURNAL.md`, `docs/product-requirements.md` 세 파일뿐이다.

## 7. 남은 위험·한계

1. **모집단 불일치**: 분포는 `all_projects`이고 D01은 `local_llm` 제품 5동시 워크로드다. 16,204.5가 제품 p95라는 주장은 하지 않는다.
2. **단위 불일치**: 분포는 prompt/input tokens만 센다. 출력·KV 총량·TTFT는 포함하지 않는다.
3. **단일 스냅샷**: 2026-11-28~12-02 약 5일 창의 1회 추출이다.
4. **APC 효능 미측정**: 계약의 정합성만 확인했다. 실제 적중(hits)과 TTFT 개선은 Stage 2 ID 4 전까지 미확인이다.
5. **D01 달성 미판정**: 이 문서는 목표를 낮추지도, 달성했다고 주장하지도 않는다. 격차 수치와 판정 조건만 고정한다.

## 8. 반증 가능성

- 이 문서의 판정이 틀리려면: (a) `opencode_distribution.json`의 `p95`가 16,204.5가 아니거나, (b) D01 목표가 15,360이 아니거나, (c) `prefix-manifest.json`의 `fixed_region_sha256`이 재계산값과 다르거나, (d) `infra/docker-compose.yml`에 이번 Task가 만든 변경이 있어야 한다.
- (a)(b)(c)는 §3의 출력으로 반증할 수 있고, (d)는 §6의 빈 diff로 반증한다.
