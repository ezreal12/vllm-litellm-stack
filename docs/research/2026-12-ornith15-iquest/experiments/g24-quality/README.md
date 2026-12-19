# G24 quality — ignore_eos D01 PASS 구성의 12문항 응답 품질 평가

- 입력: `quality-coding.json` (읽기 전용, 12문항: `py_fib`, `py_dedupe`, `py_regex_email`, `py_wordcount`, `py_retry`, `py_bst`, `js_debounce`, `ts_interface`, `go_http`, `rust_parse`, `sql_groupby`, `bugfix_offbyone`)
- 실행기: `run_quality.py`
- 원칙: **이 문서는 실행하지 않았다.** 아래 예시는 사용법이며, measured 결과가 아니다.

## 1. 목적

ignore_eos 를 켠 D01 PASS 구성(5동시·프롬프트 p95 15,360·출력 p95 1,024)이 실제로 내놓는 **응답 품질**을 12문항으로 평가한다. ignore_eos 는 모델의 조기 `stop` 을 무시하고 지정 길이까지 생성을 강제하므로, 성능(D01)이 통과해도 응답이 비거나, fence 가 깨지거나, 반복에 빠질 수 있다. 이 실험은 그런 **기계적 품질 신호**를 문항별로 수집한다.

## 2. 사용법

`--base-url` 은 실험 서버의 OpenAI 호환 endpoint, `--model` 은 서빙 이름이다. 아래 예시는 SGLang IQuest 구성(`127.0.0.1:18014`, model `iquest14`)이다. 정확한 flag 표기는 실행 전에 `python run_quality.py --help` 로 확인한다.

**dry-run (허용되는 유일한 모드):**

```bash
python run_quality.py --dry-run \
  --input quality-coding.json \
  --out g24-quality/out \
  --base-url http://127.0.0.1:18014/v1 \
  --model iquest14 \
  --ignore-eos
```

`--dry-run` 은 요청 payload·출력 경로·문항 목록만 출력하고 서버를 호출하지 않는다.

**실제 실행 예시 (A안 승인 필요):**

```bash
python run_quality.py \
  --input quality-coding.json \
  --out g24-quality/out \
  --base-url http://127.0.0.1:18014/v1 \
  --model iquest14 \
  --ignore-eos \
  --max-tokens 1024
```

> **A안 승인 필요**: 실제 실행은 동시 vLLM ≤1 불변 조건(A안)을 지키는 절차, 즉 프로덕션 stop → 실험 컨테이너 기동/health 확인 → 측정 → 실험 down → 프로덕션 start/health 확인의 **승인**을 받은 뒤에만 한다. 이 저장소의 이번 wave 는 GPU·Docker·실제 API 호출을 하지 않으며 `--dry-run` 만 허용된다.

## 3. 출력 트리

```
out/
├── response-01.json   # 문항 1 (quality-coding.json의 첫 키)
├── response-02.json
├── ...
├── response-12.json   # 문항 12
├── summary.json       # 문항별 rubric 결과 집계 (기계 판독)
└── summary.md         # 사람이 읽는 요약 표
```

`response-NN.json` 은 문항별 기록이다: prompt, HTTP status, finish_reason, content, elapsed_ms, 그리고 아래 rubric 항목별 check 와 error.
`summary.json` 은 12문항의 rubric 집계, `summary.md` 는 같은 내용의 표 요약이다.

## 4. Rubric

문항별 응답에 대해 다음 항목을 기계적으로 검사한다.

| 항목 | 판정 기준 |
|---|---|
| 비어 있지 않음 | `content` 가 공백 제거 후 비어 있지 않다. |
| code fence | 응답에 ` ``` ` 코드 fence 가 있다(코드 요구 문항 기준). |
| fence 닫힘 | 열린 fence 수와 닫힌 fence 수가 짝을 이룬다. |
| 반복 없음 | 같은 줄/구절이 비정상적으로 반복되지 않는다(반복 루프 탐지). |
| finish_reason | 응답의 `finish_reason`(`stop`/`length`/기타)을 기록한다. 값 자체를 PASS/FAIL 로 단정하지 않는다. |

rubric 결과는 문항별 check 로 남기며, 어떤 항목도 의미론적 정확성을 판정하지 않는다.

## 5. 해석 주의

- 이 rubric 은 **기계적 품질 신호**이며 **인간 리뷰를 대체하지 않는다.** fence 가 닫혔다는 사실은 코드가 실행된다거나 정답이라는 뜻이 아니다.
- `--ignore-eos` 에서는 모델이 원래 멈췄을 지점을 지나 계속 생성하므로 `finish_reason=length` 가 정상적으로 흔하다. `length` 를 곧 실패로 읽지 않는다.
- baseline(`local-7b`) 대비 우열은 API key 가 필요해 이 환경에서 **BLOCKED** 다. rubric PASS 수치를 "더 똑똑하다"로 확장하지 않는다.
- HTTP 200 과 rubric PASS 는 품질의 필요조건이지 충분조건이 아니다. 최종 판단은 사람이 원문 응답을 읽고 내린다.

## 6. 미실행 명시

**이 문서는 실행하지 않았다.** 이번 wave 는 `--dry-run` 만 허용되며, GPU 추론·Docker 기동·실제 API 호출은 0회다. 여기의 사용법·출력 트리·rubric 은 `run_quality.py` 와 `quality-coding.json` 을 기준으로 작성한 계약 설명이며, 측정값·응답 원문은 담지 않는다.
