# H — opencode 프롬프트 토큰 분포 (전체 DB)

- run: `run_inst_af82cb368efc40538611_62` (Round 3 W1)
- 작성일: 2026-12-02
- 이 문서의 모든 수치는 `docs/research/2026-12-bottleneck/data/opencode_distribution.json` 하나만 읽어 인용했다. 이 Task는 `opencode.db`를 읽지 않았고, 서버 재기동·설정 변경·HTTP 호출을 하지 않았다.

## 1. 질문

1. 실제 opencode 사용 이력에서 프롬프트(입력) 토큰은 어떤 분포를 보이는가?
2. 그 p95는 D01이 고정한 "프롬프트 p95 15,360 토큰" 목표와 얼마나 차이 나는가?

## 2. 데이터 출처와 범위

| 항목 | 값 | 근거 |
|---|---|---|
| 분석에 사용한 파일 | `docs/research/2026-12-bottleneck/data/opencode_distribution.json` (318,016 bytes) | 이 Task에서 직접 읽음 |
| artifact가 기록한 DB 경로 | `C:\Users\<user>\.local\share\opencode\opencode.db` | JSON `db_path` |
| 데이터 소스 표기 | `opencode.db (SQLite) opened read-only via ?mode=ro + PRAGMA query_only=ON` | JSON `data_source` |
| 범위 | **all_projects** — `entire opencode.db (all sessions/projects)` | JSON `scope.mode`, `scope.description` |
| 프로젝트 필터 | 없음 (`project_substring: null`) | JSON `scope.project_substring` |
| 날짜 범위 | `2026-11-28T11:06:52.115000+00:00` ~ `2026-12-02T11:52:31.874000+00:00` (UTC) | JSON `date_range.min`, `date_range.max` |
| artifact 생성 시각 | `2026-12-02T11:52:43.439173+00:00` | JSON `generated_at` |
| 상태 | `ok` | JSON `status` |

**범위 해석:** 이 분포는 `local_llm` 프로젝트 전용 워크로드가 아니라 **opencode.db 전체(모든 세션/프로젝트)** 이다. 따라서 D01의 제품 워크로드와 동일 모집단이 아니며, 아래 비교는 "관측된 전체 사용 분포의 모양"에 대한 점검이다.

## 3. 결과 (JSON 값 그대로)

### 3-1. 총계

| 지표 | 값 |
|---|---:|
| total_sessions | **772** |
| total_requests | **22,511** |
| p50 (prompt tokens) | **1,066.0** |
| p95 (prompt tokens) | **16,204.5** |

`recompute` 블록의 원자료도 같은 크기다: `request_values` 22,511개, `session_ids` 772개(중복 제거 후).

### 3-2. 5구간 분포

| 구간 (inclusive) | count | percentage | 구간 p50 | 구간 p95 |
|---|---:|---:|---:|---:|
| `<=2048` | **15,722** | **69.84%** | 711.0 | 1,781.0 |
| `2049-8191` | **4,739** | **21.05%** | 3,577.0 | 7,312.5 |
| `8192-15359` | **873** | **3.88%** | 10,502.0 | 14,694.6 |
| `15360-32767` | **463** | **2.06%** | 20,290.0 | 29,607.8 |
| `>=32768` | **714** | **3.17%** | 119,307.0 | 433,245.75 |
| 합계 | **22,511** | **100.00%** | — | — |

- 합계 검산: 15,722 + 4,739 + 873 + 463 + 714 = **22,511** (JSON count 합과 일치).
- 비율 검산: 69.84 + 21.05 + 3.88 + 2.06 + 3.17 = **100.00**.
- 목표(15,360) 이상 구간의 합: 463 + 714 = **1,177건 = 5.23%** (22,511 기준 산술). 이는 p95가 15,360을 넘는다는 사실과 정합한다.

## 4. D01 목표와의 격차 (핵심)

**관측 p95 = 16,204.5 tokens. D01 목표 = 15,360 tokens.**

- 차이: 16,204.5 − 15,360 = **+844.5 tokens**
- 상대 차이: 844.5 / 15,360 = 0.05498… → **+5.5%**
- 비율: 16,204.5 / 15,360 = **1.05498…**

즉 **p95 16,204.5는 D01 목표 15,360을 844.5 tokens(+5.5%) 초과한다.** 관측 분포를 그대로 모집단으로 보면, p95=15,360 SLO는 성립하지 않는다.

주의: 이 비교는 전체 DB·프롬프트 토큰 기준이고, D01은 제품의 5동시 워크로드 기준이다. §6의 한계를 함께 읽어야 한다.

## 5. 방법

JSON `method`·`schema`·`stats`가 기록한 방법:

| 항목 | 내용 |
|---|---|
| 단위(unit) | assistant 메시지의 prompt/input tokens — 중복 제거된 assistant 메시지 1건 = 요청 1건 |
| 중복 제거 키 | message id (없으면 rowid fallback) |
| 백분위 | 정렬 후 선형 보간 (numpy `linear` 방식) |
| 구간 정의 | 정수 inclusive: `<=2048`, `2049-8191`, `8192-15359`, `15360-32767`, `>=32768` |
| 스키마 | `message` 테이블, JSON `data` 컬럼에서 role/tokens 추출 (`schema.mode = json_data`, `role_field = null`, `token_field = null`) |

스캔 통계(`stats`):

| 항목 | 값 |
|---|---:|
| rows_scanned | 25,727 |
| duplicate_ids_skipped | 0 |
| excluded_no_token | 0 |
| zero_token_requests | 120 |
| json_parse_errors | 0 |
| unknown_role_counted | 0 |
| non_assistant_skipped | 3,216 |

검산: 22,511 + 3,216 = 25,727 (`rows_scanned`와 일치). 경고(`warnings`): "table has a JSON data column but no explicit role/token columns; role and tokens will be read from JSON."

## 6. 한계

1. **범위 불일치**: all_projects(전체 DB)이며 `local_llm` 제품 워크로드가 아니다. 다른 프로젝트·도구 세션이 섞여 있다.
2. **단위 불일치**: prompt/input tokens만 센다. 출력(decode) 토큰과 KV 총량은 포함하지 않는다.
3. **0 토큰 120건 포함**: `zero_token_requests = 120`이 total_requests와 `<=2048` 구간에 포함된다. 사용량 미보고/누락 행이면 p50을 낮추는 방향으로 작용할 수 있다.
4. **클라이언트 보고 의존**: 토큰 수는 opencode assistant 메시지 JSON의 `tokens.input`에서 읽는다. 클라이언트/프로바이더가 보고한 값이며 서버 측 재계산이 아니다.
5. **선형 보간 p95**: 이산 랭크 경계에 민감하다. p95=16,204.5는 `15360-32767` 구간(463건, 2.06%) 내부에 위치한다.
6. **단일 스냅샷**: 약 5일 창(2026-11-28~12-02)의 1회 추출이다. 사용 이력이 쌓이면 분포가 바뀐다.
7. **D01 비교의 성격**: 전체 DB p95와 제품 5동시 워크로드 p95의 직접 동치는 아니다. 이 문서는 "관측 분포가 목표보다 무겁다"는 방향성 근거로만 쓴다.
8. **중복 제거 무효**: `duplicate_ids_skipped = 0`이므로 중복 제거가 수치에 영향을 주지 않았다.

## 7. 사용자 1회 명령

사용자 승인 조건: **DB는 사용자가 1회만 실행**하고, 이후 Task는 `data/opencode_distribution.json`만 사용한다. 이 Task는 DB를 다시 열지 않았다.

- 1회 DB 추출을 재현하는 명령(artifact의 `db_path`·`--format json`·출력 경로로 재구성; 정확한 셸 문자열은 artifact에 저장되어 있지 않음):

```
python docs/research/2026-12-bottleneck/scripts/opencode_distribution.py \
  --db "C:\Users\<user>\.local\share\opencode\opencode.db" \
  --format json \
  > docs/research/2026-12-bottleneck/data/opencode_distribution.json
```

- 위 명령은 이 Task에서 **재실행하지 않았다.** `db_path`, `generated_at`, `data_source` 필드로 1회 실행 산출물임을 확인했다.

## 8. 검증 (이 Task에서 1회 실행)

명령(정확히 1회 실행):

```
python docs/research/2026-12-bottleneck/scripts/opencode_distribution.py --verify-json docs/research/2026-12-bottleneck/data/opencode_distribution.json
```

- 실행 환경: Python 3.12.10 (이번 turn `python --version` 출력).

실제 출력(이번 turn):

```json
{
  "status": "ok",
  "json_path": "C:\\Users\\<user>\\Desktop\\work\\<workspace>\\docs\\research\\2026-12-bottleneck\\data\\opencode_distribution.json",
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

- **exit code: 0**
- **checks: 29**, `mismatches: []`
- 재계산값이 저장값과 모두 일치: total_sessions 772, total_requests 22,511, p50 1,066.0, p95 16,204.5, 5개 구간 count/percentage.

## 9. 반증 가능성

- 이 결론이 틀리려면: (a) artifact의 `recompute.request_values`가 실제 DB와 다르거나, (b) D01 목표가 15,360이 아니거나, (c) 비교 모집단을 `local_llm` 제품 워크로드로 한정했을 때 p95가 15,360 이하로 내려가야 한다.
- (a)는 `--verify-json` 29개 체크로 내부 정합만 확인했다. DB 재대조는 사용자 1회 실행 제약 때문에 하지 않았다.
- (c)는 이 데이터로는 분리할 수 없다(`scope = all_projects`, 프로젝트 필터 없음). `local_llm` 한정 수치가 필요하면 별도 승인된 1회 추출이 필요하다.

## 10. 결정에 미치는 영향

- D01의 "프롬프트 p95 15,360"을 그대로 두면, 관측 전체 분포(16,204.5)는 **+844.5 tokens(+5.5%) 초과**다. 목표를 유지하려면 (i) 워크로드를 `local_llm`으로 한정해 재측정하거나, (ii) 목표를 관측 p95에 맞춰 조정하거나, (iii) 초과분을 전제로 용량·TTFT 설계 여유를 잡아야 한다.
- 이 문서는 목표를 임의로 낮추지 않는다. 결정은 사용자 몫이며, 여기서는 격차 수치와 그 한계만 고정한다.
