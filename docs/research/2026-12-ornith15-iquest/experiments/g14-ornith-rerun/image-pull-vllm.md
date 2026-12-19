# G14 w1 · vLLM v0.20.2 이미지 pull 결과

- 작성: 2026-12-09 (KST), task **w1**, run `run_inst_af82cb368efc40538611_87`
- 범위: 이미지 pull만 수행. 컨테이너 run/start/stop/compose, 추론, 모델 다운로드, git 조작 없음. 프로덕션 컨테이너 미접촉.
- 대상 이미지 출처: `experiments/g07-ornith-vllm0202/metrics/blocked.json` (`images_required` 및 attempt A0/A1)

## 1. 결과 표

| 이미지 | pull 결과 | 로컬 YES/NO | 크기 | 근거 |
|---|---|---|---|---|
| `vllm/vllm-openai:v0.20.2` | **FAILED** (총 2회 시도: 최초 1회 + 지시에 따른 재시도 1회, 동일 오류) | **NO** | N/A (다운로드 없음) | 아래 §2 원문, `docker images` 출력 §3 |

참고: 같은 저장소의 기존 로컬 이미지는 있다.

| 이미지 | 로컬 존재 | 크기 |
|---|---|---|
| `vllm/vllm-openai:v0.19.1` | YES | 32.4GB |
| `vllm/vllm-openai:v0.11.0` | YES | 38.5GB |

## 2. pull 원문 (verbatim)

1차 (2026-12-09, `docker pull vllm/vllm-openai:v0.20.2`):

```
error getting credentials - err: exit status 1, out: `A specified logon session does not exist. It may already have been terminated.`
```

2차 (지시에 따른 **1회만** 재시도, 동일 명령):

```
error getting credentials - err: exit status 1, out: `A specified logon session does not exist. It may already have been terminated.`
```

## 3. 로컬 존재 확인 (`docker images vllm/vllm-openai`)

```
vllm/vllm-openai:v0.19.1 32.4GB 7 months ago
vllm/vllm-openai:v0.11.0 38.5GB 14 months ago
```

→ `v0.20.2` 태그는 로컬에 없다(NO).

## 4. 해석

- 원격 레지스트리에 이미지는 존재한다: g07 blocked.json attempt A0 `docker manifest inspect vllm/vllm-openai:v0.20.2` exit 0 (익명 inspect 성공).
- 실패 원인은 이미지/태그가 아니라 Windows credential helper 이다: g07 blocked.json A4 `docker-credential-desktop list` 도 동일 오류로 exit 1, A3 `hello-world` pull 도 동일 오류.
- 이번 세션에서 credential helper를 고치거나 docker 설정을 변경하는 것은 쓰기 범위 밖이므로 수행하지 않았다.

## 5. 에러 요약

`error getting credentials - err: exit status 1, out: A specified logon session does not exist. It may already have been terminated.` (2회 동일, 재시도 소진)
