# next-auth-preflight (w2)

- 날짜: 2026-12-09
- 방식: 읽기 전용. 환경변수는 **이름별 SET/UNSET만** 확인했고 값은 출력·기록하지 않았다. `infra/.env` 등 비밀 파일은 읽지 않았다.
- 대상: `http://127.0.0.1:14000/v1/models` (LiteLLM 게이트웨이), `http://127.0.0.1:18000/v1/models` (프로덕션 vLLM)
- with-key 재시도: SET 상태인 key만, URL당 1회 (`Authorization: Bearer <key>`, key 값은 기록하지 않음).

## 결과

| 대상 | key 이름 | SET/UNSET | no-key code | with-key code | 판정 |
|---|---|---|---|---|---|
| 127.0.0.1:14000 | LITELLM_MASTER_KEY | UNSET | 401 | n/a (미시도) | key 없음 — 사용자 입력 필요 |
| 127.0.0.1:14000 | OPENAI_API_KEY | UNSET | 401 | n/a (미시도) | key 없음 — 사용자 입력 필요 |
| 127.0.0.1:14000 | MINIMAX_API_KEY | SET | 401 | 401 | 미해결 (인가 실패) |
| 127.0.0.1:18000 | LITELLM_MASTER_KEY | UNSET | 401 | n/a (미시도) | key 없음 — 사용자 입력 필요 |
| 127.0.0.1:18000 | OPENAI_API_KEY | UNSET | 401 | n/a (미시도) | key 없음 — 사용자 입력 필요 |
| 127.0.0.1:18000 | MINIMAX_API_KEY | SET | 401 | 401 | 미해결 (인가 실패) |

- 두 URL 모두 401을 반환했으므로 서버는 응답 중이며, 실패 원인은 인증(키)이다.
- 18000은 `/health`가 열려 있어도 `/v1/models`는 키를 요구한다 (과거 raw 기록과 동일).

## 401 해결 판정 (3줄)

- **현재 상태로 해결: 불가** — SET된 `MINIMAX_API_KEY`로는 14000·18000 모두 401이 유지된다.
- `LITELLM_MASTER_KEY`·`OPENAI_API_KEY`는 UNSET이므로, 해당 키를 **사용자가 제공해야** 재시도가 가능하다.
- 올바른 키가 주어지면 같은 URL에 Bearer 1회 재시도로 해결 가능/불가를 즉시 판정할 수 있다.
