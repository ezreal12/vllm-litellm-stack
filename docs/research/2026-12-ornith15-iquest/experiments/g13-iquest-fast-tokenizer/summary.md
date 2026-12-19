# G13 — IQuest-14B int4 + fast tokenizer (`/tok/fast`), vLLM 0.19.1

- run: `run_inst_af82cb368efc40538611_70`, task `w4b` (wave 1, profile write)
- 측정일: 2026-12-07 KST (raw 타임스탬프 `16:55–16:58`), 문서 작성 2026-12-08 KST
- 모델: `IQuest-Coder-V1-14B-Instruct-int4` (compressed-tensors W4A16, MarlinLinearKernel)
- 엔진: `vllm/vllm-openai:v0.19.1`, A안(실험 vLLM 1개), `127.0.0.1:18012`
- config: `max-model-len 16384`, `max-num-seqs 5`, `max-num-batched-tokens 8192`, `gpu-memory-utilization 0.87`, `kv-cache-dtype fp8`, `--enable-prefix-caching`, `--enable-auto-tool-choice --tool-call-parser qwen3_coder`
- 변경점: `--tokenizer /tok/fast` + `--chat-template /models/IQuest-Coder-V1-14B-Instruct-int4/chat_template.jinja` (모델 원본 템플릿)
- 부하: 5동시 × recorded **15,350** × `max_tokens 1024`, shared prefix, cold=rep0, **3 reps**
- **재시도 1회 규칙 준수**: 1차 실패(원인 규명) → 2차 1회 재기동·3 reps 성공. 3차 없음.

## 1. 1차 실패 원인 (`raw/vllm-g13-iquest-fast.log`)

- compose가 `.../tok/fast:/tok`로 마운트했는데 `--tokenizer /tok/fast`를 넘겼다.
- 컨테이너 안에서 `/tok/fast`는 존재하지 않는 경로가 되어 HF Hub가 repo id로 해석했다.
- 로그 원문: `HFValidationError: Repo id must be in the form 'repo_name' or 'namespace/repo_name': '/tok/fast'`, 이어 `OSError: Repo id must be in the form ...`로 프로세스 exit.
- 즉 **health timeout은 기동 실패의 결과**다(프로세스가 죽어 `/health`가 200이 될 수 없었다). tokenizer/chat-template 지정 오류이며 모델·GPU 문제가 아니다.

**수정(2차)**: 마운트를 `.../tok:/tok`로 바꾸고 `--tokenizer /tok/fast`는 유지 → `/tok/fast/tokenizer.json`을 로컬 경로로 정상 로드. `raw/compose-g13-iquest-fast2.yml`에 스냅샷.

## 2. 토크나이저 실체 검증

| 항목 | 확인값 | 근거 |
|---|---|---|
| tokenizer_class | `PreTrainedTokenizerFast` | `.opencode/state/ornith15-iquest/tok/fast/tokenizer_config.json` |
| tokenizer.json | 존재(모델 vocab 변환본) | `.opencode/state/ornith15-iquest/tok/fast/tokenizer.json` |
| special tokens | bos `<s>`, eos `<|im_end|>`, unk `<unk>`, pad `<|endoftext|>` | `tok/fast/special_tokens_map.json` |
| chat template | 모델 원본 `chat_template.jinja` 사용(변경 없음) | fast2 로그 `non-default args ... 'chat_template': '.../chat_template.jinja'` |
| 로드 확인 | `EngineCore ... tokenizer='/tok/fast'` + `/tokenize` 200 다수 | `raw/vllm-g13-iquest-fast2.log` |
| 토큰 수 정합 | recorded prompt **15,350** (G02 baseline과 동일) | `raw/bench-g13-iquest-fast2.stdout.txt:1` |

한계: 이 검증은 **프롬프트 길이 정합**까지다. vocab 전체 ID 매핑의 의미론적 동일성이나 모델 출력 품질 동등성은 재측정하지 않았다.

## 3. 결과 (3 reps, 15/15)

| rep | state | success | TTFT p95 (ms) | ITL p95 (ms) | tok/s | prefill (tok/s) | KV peak | wait | preempt | free (MiB) | out p95 | D01 FAIL | d01 |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| 0 | cold | 5/5 | 11,774.1 | 28.81 | 79.58 | 2,745.0 | 0.2235 | 0 | 0 | 239 | 1,024 | free_mib | FAIL |
| 1 | warm | 5/5 | 520.9 | 28.83 | 98.25 | 84,521.2 | 0.2096 | 0 | 0 | 239 | 1,024 | free_mib | FAIL |
| 2 | warm | 5/5 | 305.0 | 28.88 | 120.40 | 143,076.0 | 0.2231 | 0 | 0 | 237 | 1,024 | free_mib | FAIL |

aggregate: `success=15/15`, `ttft_p95=304.99..11774.10`, `itl_p95=28.81..28.88`, `tok/s=79.58..120.40`, `free_min=237`, `d01_all_reps_pass=false`, `valid_reps=3`.

### D01 판정

| check | 기준 | rep0 | rep1 | rep2 | 판정 |
|---|---|---:|---:|---:|---|
| concurrency | ≥5 | 5 | 5 | 5 | PASS |
| prompt_tokens | ≥14,592 | 15,350 | 15,350 | 15,350 | PASS |
| output_tokens p95 | ≥972 | 1,024 | 1,024 | 1,024 | PASS |
| success | ≥0.999 | 1.0 | 1.0 | 1.0 | PASS |
| ttft p95 | ≤25,000 ms | 11,774 | 521 | 305 | PASS |
| free_mib | ≥1,024 | 239 | 239 | 237 | **FAIL** |

**D01 overall = FAIL — 실패 항목은 `free_mib` 하나뿐이다.** G02(기본 토크나이저)와 동일하게 util 0.87에서 부하 중 free가 237–239 MiB다.

## 4. G02 baseline 대비 (참고, 통제된 A/B 아님)

동일 모델·동일 config, 차이는 tokenizer 경로뿐. 단 실행 시각이 달라 엄밀한 A/B는 아니다.

| 지표 | G02 (기본) | G13 (fast) | 변화 |
|---|---:|---:|---:|
| TTFT p95 cold (ms) | 13,012.4 | 11,774.1 | −9.5% |
| TTFT p95 warm1 (ms) | 690.5 | 520.9 | −24.6% |
| TTFT p95 warm2 (ms) | 851.4 | 305.0 | −64.2% |
| ITL p95 (ms) | 28.76–28.90 | 28.16–28.88 | 동등 |
| tok/s | 46.86 / 95.74 / 83.29 | 79.58 / 98.25 / 120.40 | +69.8% / +2.6% / +44.6% |
| free min (MiB) | 282 | 237 | −45 |
| D01 | FAIL(free) | FAIL(free) | 동일 |

해석: fast tokenizer는 **클라이언트 TTFT/prefill 경로에서 개선 신호**를 보였으나, free_mib는 오히려 소폭 나빠졌고 3 reps 1회 측정이라 확정하려면 반복이 필요하다. G12 재실행 금지 지시에 따라 추가 반복은 하지 않았다.

## 5. 원자료 경로

- `raw/vllm-g13-iquest-fast.log` (1차 실패 원문), `raw/vllm-g13-iquest-fast2.log` (2차 기동·health 200·3 reps)
- `raw/compose-g13-iquest-fast.yml`, `raw/compose-g13-iquest-fast2.yml`
- `raw/container-inspect-g13-iquest-fast2.json`
- `raw/bench-g13-iquest-fast2.stdout.txt`, `raw/bench-g13-iquest-fast2.stderr.txt`(빈 파일)
- `raw/nvidia-smi-pre-g13-iquest-fast{,2}.csv`, `raw/nvidia-smi-up-g13-iquest-fast2.csv`
- `metrics/g13-iquest-fast2.json`, `-requests.csv`, `-summary.csv`, `-stream.jsonl`, `metrics/nvidia-smi.csv`
- fast tokenizer 자산: `.opencode/state/ornith15-iquest/tok/fast/{tokenizer.json,tokenizer_config.json,special_tokens_map.json}`

## 6. A안·프로덕션 복구

- 2차 측정 종료 후 실험 컨테이너 `down` → 프로덕션 `local-llm-vllm` `start`.
- 작성 시점 확인: vLLM 실행 컨테이너 `local-llm-vllm` **1개**(healthy), `127.0.0.1:18000/health` = **200**, `nvidia-smi` 14,992/16,311 MiB.
- `infra/*` 3파일 수정 없음, git 변경 없음.
