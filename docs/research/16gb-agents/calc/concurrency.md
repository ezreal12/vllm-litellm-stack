# calc — 5 동시 스트림 예산 (16GB 단일 GPU)

작성일: 2026-11-27 · 대상: B06 (엔진 네이티브 커스터마이징) · 단위: MiB = 1,048,576 B, GB = 10^9 B

## 0. 입력값 (모두 출처 또는 실측)

| 기호 | 값 | 의미 | 출처 |
|---|---|---|---|
| `V_tot` | 16,311 MiB | GPU 총 VRAM (RTX 5060 Ti) | S30 `measured/w02/nvidia-smi.txt` |
| `V_used` | 1,047 MiB | 데스크톱·드라이버 점유 (유휴 시) | S30 |
| `V_free` | 15,004 MiB | 유휴 시 여유 | S30 |
| `W` | 5,027,784,512 B = 4,794.9 MiB | Qwen3-8B Q4_K_M 가중치 파일 크기 | S21 |
| `G` | 1,024 MiB | CUDA 컨텍스트 + CUDA graph/workspace 예약 (가정값) | 가정 |
| `k` | 147,456 B = 144 KiB/token | Qwen3-8B BF16 KV (2·36·8·128·2) | S22 |
| `B` | 16 token | vLLM 기본 block_size | S1 |
| `N` | 5 | 동시 스트림 수 (과업 상한) | 과업 |
| `BW` | 448 GB/s | RTX 5060 Ti 유효 메모리 대역 | S31 |

`G` 는 실측이 아니라 보수적 가정값이다. 근거: vLLM 문서가 "웜업 후 실제 여유 메모리에서 KV를 산정하고 transient 메모리 + 안전 여유를 남긴다"고만 서술하고 수치를 주지 않는다(S4). 이 값이 512 MiB 틀리면 KV 풀은 ±512 MiB, 스트림당 토큰은 ±3,640 token 만큼 움직인다(아래 식으로 계산).

## 1. KV 풀 크기

```
KV_pool = V_free − W − G
        = 15,004 − 4,794.9 − 1,024
        = 9,185.1 MiB
```

## 2. 토큰 슬롯 수 (block 정렬)

```
block_bytes = k × B = 147,456 B × 16 = 2,359,296 B = 2,304 KiB = 2.25 MiB
blocks      = floor(9,185.1 MiB / 2.25 MiB) = 4,082 block
slots_bf16  = 4,082 × 16 = 65,312 token
slots_fp8   = floor(9,185.1 MiB / (72 KiB × 16)) × 16 = 8,164 × 16 = 130,624 token
```

(스크립트 출력값은 반올림 전 65,316 / 130,633 이고, block floor 적용 후가 위 값이다.)

## 3. 스트림당 예산

```
per_stream = slots / N
per_stream_bf16 = 65,312 / 5 = 13,062 token
per_stream_fp8  = 130,624 / 5 = 26,124 token
```

(스크립트는 block 정렬 전 단계에서 65,316 / 130,633 을 반환하므로 per_stream 을 13,063 / 26,127 로 출력한다. 본 계산에는 block 정렬 후 값인 13,062 / 26,124 를 쓴다.)

프롬프트 `P` + 출력 상한 `O` 가 `per_stream` 이하이면 5개가 동시에 산다.

| P (프롬프트) | O 상한 (BF16 KV) | O 상한 (FP8 KV) |
|---|---|---|
| 4,096 token | 8,966 token | 22,028 token |
| 8,192 token | 4,870 token | 17,932 token |
| 12,288 token | 774 token | 13,836 token |

즉 **BF16 KV 에서 8K 프롬프트를 쓰는 에이전트 5개는 출력 4,870 token 까지만** 동시에 유지된다. 12K 프롬프트에서는 사실상 불가(774 token)다.

## 4. prefix cache 가 바꾸는 것

5개 스트림이 시스템 프롬프트 `S = 1,536 token` 을 공유하면, 그 블록은 refcount 로 공유되어 1회만 저장된다.

```
절감 = (N − 1) × S = 4 × 1,536 = 6,144 token  (전체 풀의 9.4 %)
per_stream 실효 = (65,312 + 6,144) / 5 = 14,291 token
```

전제: 5개 요청이 동시에 살아 있어 refcount 가 유지될 때만 유효하다. 한 스트림이 끝나 refcount 가 0 이 되면 그 블록은 free queue 로 가고, 다른 스트림이 아직 참조 중이면 유지된다(S1 "Touch" 절). 5개가 순차적으로 뜨고 지면 절감은 0 에 가까워진다.

## 5. 진짜 상한은 KV 가 아니라 대역폭이다

decode 1 token 당 읽는 바이트는 활성 가중치 ≈ 파일 전체(4,795 MiB, dense 8B)다.

```
decode_ceiling = BW / W = 448 GB/s / 5.0278 GB = 89.1 token/s (전 스트림 합계)
per_stream     = 89.1 / 5 = 17.8 token/s
```

측정 조건: dense 8B Q4, batch 로 묶인 단일 forward, 캐시 미스 0, 커널 오버헤드 0 가정의 상한. 실효는 보통 이 값의 55~75 %다(대역폭 상한 계산이라는 성격상 이 비율은 별도 실측이 필요 — `미해결` 참조).

**결론: 5 스트림에서 KV 는 8K 프롬프트까지 여유가 있지만, 디코드 속도는 스트림당 17.8 token/s 가 천장이다.** 5번째 스트림을 추가할 때 KV 보다 대역폭이 먼저 병목이 된다.

## 6. 5번째 요청 희생 규칙 (KV 고갈 시)

vLLM 은 KV 가 없으면 running 큐에서 선점한다. FCFS 는 마지막에 들어온 요청, priority 정책은 `(priority, arrival_time)` 최소 우선순위 요청을 고른다(S3, S7). 엔진은 "툴 대기 중"이라는 상태를 모르므로 **앱이 희생 순서를 정해 priority 로 넘겨야 한다.**

| 순위 | 희생 대상 | 이유 | 근거 |
|---|---|---|---|
| 1 | 툴 응답 대기로 멈춘 스트림 | 디코드 중이 아니므로 재개 비용이 재-prefill 뿐 | S3 (선점 = `num_computed_tokens=0` 후 재계산) |
| 2 | 공유 prefix 가 가장 긴 스트림 | 재개 시 prefix cache 적중으로 재계산 ≈ 0 | S1 "Touch"/eviction 절 |
| 3 | 출력이 가장 짧게 남은 스트림 | 재계산 손실이 작음 | 계산 |
| 4 | 가장 최근에 시작한 스트림 | FCFS 기본 동작과 일치, 상위 스트림 진행 보존 | S3 |
| 금지 | 첫 턴(프리필만 한) 스트림 | 재계산 비용 = 전체 프롬프트 | 계산 |

선점 1회의 비용은 최대 그 요청의 `num_computed_tokens` 재계산이다. P = 8,192 token 스트림을 선점하면 8,192 token 프리필을 다시 문다. 5스트림 예산(13,062)에서 이 재계산 1회는 풀의 62.7 %를 다시 쓰는 것과 같다.

## 7. 재현 명령

```
python -c "MiB=1048576;free=15004;w=5027784512/MiB;print(round(free-w-1024,1))"
python -c "MiB=1048576;kv=9185.1;print(int(kv*MiB/147456))"
```

출력: `9185.1` / `65316`


## 8. 인용한 출처 ID

본 파일의 S 번호는 같은 폴더의 `B06-fork.md` `## 출처` 표를 따른다. 본문에서 쓴 것만 다시 적는다.

| ID | URL | 유형 |
|---|---|---|
| S1 | https://docs.vllm.ai/en/stable/design/prefix_caching/ | 공식문서 |
| S3 | https://docs.vllm.ai/en/latest/design/arch_overview/ | 공식문서 |
| S4 | https://docs.vllm.ai/en/stable/configuration/optimization/ | 공식문서 |
| S7 | https://github.com/vllm-project/vllm/blob/main/vllm/v1/core/sched/scheduler.py | 코드저장소 |
| S21 | https://huggingface.co/Qwen/Qwen3-8B-GGUF/blob/main/Qwen3-8B-Q4_K_M.gguf | 코드저장소 |
| S22 | https://localllm.az-arte.com/en/guide/memory-calculation | 블로그 |
| S30 | docs/research/16gb-agents/measured/w02/nvidia-smi.txt | 실측 |
| S31 | https://tinker-ai.com/guides/llama-cpp-n-cpu-moe-hybrid-offload-16gb-24gb-vram-ddr5-vs-rtx-5080-super-24gb-5070-super-18gb/ | 블로그 |

---

## CANON 대조 및 재검산 (2026-11-28)

재검산(표준 라이브러리 산술, 2026-11-28): `KV_pool = 15,004 − 4,794.9 − 1,024 = 9,185.1 MiB`; block `147,456×16 = 2.25 MiB` → 4,082 blocks → 65,312 slots; per_stream 13,062; out@8k 4,870; ceiling `448 ÷ 5.0278 = 89.1`, `/5 = 17.8 tok/s` [계산]. **원문 값 확인.**

| 지표 | 값·단위 [provenance] | 조건 | 출처 | CANON 대응 | 판정 |
|---|---|---|---|---|---|
| KV 풀 크기 | 9,185.1 MiB [계산] | V_free 15,004 − W 4,794.9 − G 1,024 | §1 | CANON M-05 163,840 토큰 예산과 다른 산식 | 대상 다름 |
| fp8 슬롯 | 130,624 token, per_stream 26,124 [계산] | KV 72 KiB/token, 16토큰 block | §2·§3 | CANON M-03 fp8 배수 2.00배(8.81→17.62 GiB) | 방향 일치(정확히 2×) |
| 디코드 천장 | 89.1 tok/s 합계, 17.8 스트림당 [계산] | 448 GB/s, dense 8B Q4, 오버헤드 0 | §5 | CANON TP-06 27.31 tok/s [실측] 24k×5 | 상한 vs 실측 |
| VRAM 총량/사용/가용 | 16,311 / 1,047 / 15,004 MiB [실측] | 유휴, 2026-11-27 | measured/w02/nvidia-smi.txt | CANON M-01 16,311 / 806 MiB(2026-11-28) | 사용량 차 241 MiB, 시점 차이 |

## 정정 이력

| 날짜 | 이전값 → 새값 | 근거 |
|---|---|---|
| 2026-11-28 | (절 없음) → `## CANON 대조 및 재검산`·`## 정정 이력` 추가. 본문 수치 변경 0건 | w07 CANON 대조 지시 |
| 2026-11-28 | 65,316/13,063(스크립트) → 65,312/13,062(block 정렬) 재검산 일치 | 본문에 이미 병기됨 |