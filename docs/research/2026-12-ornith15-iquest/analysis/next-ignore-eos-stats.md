# next-ignore-eos-stats — g23 ignore_eos 반복성 통계

- 작성일: 2026-12-09
- 입력(원자료, 읽기만):
  - `docs/research/2026-12-ornith15-iquest/experiments/g23-ignore-eos/metrics/g23-ignore-eos-rep{0,1,2}-stream.jsonl`
  - `docs/research/2026-12-ornith15-iquest/experiments/g23-ignore-eos/metrics/g23-ignore-eos-rep{0,1,2}-requests.csv`
- 모델 재실행 없음. GPU/Docker/추론/git 미사용.
- stream JSONL 구조: `{t_ms, index, delta_content, finish_reason, rep}`. `delta_content`는 요청별로 연속 이벤트를 이어붙여 집계했고, `finish_reason`은 stream에는 모두 `null`이고 최종 사유는 requests CSV에 있다.
- 주의: 기록된 `delta_content`는 세 rep 모두 단일 문자열 `"tok"` 하나뿐이다(placeholder). 따라서 아래 문자·n-gram 수치는 **기록된 stream 텍스트**에 대한 것이며 실제 생성 본문의 품질을 대표하지 않는다.

## rep별 표

| rep | 요청 | chars mean | chars median | chars min–max | reasoning chars | output tokens(CSV) mean / min–max | distinct-1 / 2 / 3 | top-20gram 비율 | fence | finish 분포 | 반복 의심 요청 수 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 5 | 3063.0 | 3066 | 3048–3072 | n/a (필드 없음) | 1021.0 / 1016–1024 | 1 / 0.0002 / 0.0002 | 100% | 0 | length ×5 | 5 |
| 1 | 5 | 3055.2 | 3054 | 3036–3072 | n/a (필드 없음) | 1018.4 / 1012–1024 | 1 / 0.0002 / 0.0002 | 100% | 0 | length ×5 | 5 |
| 2 | 5 | 3058.8 | 3060 | 3045–3072 | n/a (필드 없음) | 1019.6 / 1015–1024 | 1 / 0.0002 / 0.0002 | 100% | 0 | length ×5 | 5 |

- distinct-k = 서로 다른 k-gram 수 / 전체 k-gram 수 (rep별 stream 전체).
- top-20gram 비율 = 가장 많이 반복된 20-gram의 빈도 / 전체 20-gram 빈도 합.
- fence = code fence(` ` ` ` ` `) 수. 마지막 100자 = 직전 100자 반복: 15/15 요청 모두 아님(False).
- 반복 의심 요청 수 = distinct-1 = 1 이거나 마지막 100자 반복인 요청. 여기서는 모든 요청이 delta 1종뿐이라 5/5.
- reasoning chars: stream JSONL에 reasoning 필드가 없어 산출 불가(n/a).

## rep별 요청 세부 (chars / deltas)

| rep | idx0 | idx1 | idx2 | idx3 | idx4 |
|---|---|---|---|---|---|
| 0 | 1016 / 3048 | 1024 / 3072 | 1024 / 3072 | 1022 / 3066 | 1019 / 3057 |
| 1 | 1012 / 3036 | 1022 / 3066 | 1018 / 3054 | 1016 / 3048 | 1024 / 3072 |
| 2 | 1016 / 3048 | 1024 / 3072 | 1015 / 3045 | 1023 / 3069 | 1020 / 3060 |

(| deltas | = output tokens(CSV)와 일치. chars = 3자 토큰 `"tok"` × deltas 합.)

## 3줄 결론

1. ignore_eos 출력은 기록된 stream 기준 극단적으로 반복적이다: 모든 delta가 같은 문자열이라 distinct-1 = 1, distinct-2/3 비율 ≈ 0.0002, 최빈 20-gram 비중 100%.
2. 세 rep 모두 5요청 전부 `finish_reason=length`(1012–1024 output token, 상한에서 절단)이며 code fence 0, 100자 윈도우 단위의 꼬리 반복은 없음.
3. 단, stream JSONL이 실제 본문이 아닌 `"tok"` placeholder만 담고 있어 반복성의 정확한 정도는 이 원자료로는 판정할 수 없다(문자 통계는 기록된 스트림에 한정).

## 판정

| 항목 | 판정 | 근거 |
|---|---|---|
| finish_reason 분포 | 전부 length (15/15) | rep{0,1,2}-requests.csv 13열 |
| 출력 절단 | 발생 (1024 token 상한) | output_tokens 1012–1024 |
| 반복성 | 기록 스트림 기준 매우 높음 | distinct-1=1, top-20gram 100% |
| 실제 본문 반복성 | 판정 불가 | delta_content placeholder |
