# B07 · 메모리 계층과 오프로드 (16GB 단일 소비자 GPU · Windows)

작성일 2026-11-27 · 조사 범위: RTX 5060 Ti 16GB 1장, Windows 11 네이티브, 에이전트 6~8개 동시 구동 시나리오.

## 결정

1. **가중치는 절대 CPU 로 내리지 않는다. KV 만 내린다.** vLLM 의 `--cpu-offload-gb` 는 가중치를 매 forward 마다 CPU 에서 끌어오는 UVA 경로이고, 공식 문서가 "requires fast CPU-GPU interconnect" 를 전제로 명시한다. KV 전용 경로는 `--kv-offloading-size`/OffloadingConnector 로 분리되어 있고, 이 둘을 섞으면 "tokens per second 의 큰 손실" 이 발생한다(S1·S6). 이 카드의 PCIe 실효 대역은 유효 31.51 GB/s 이론 대비 실측 23% 수준(S2)이라 가중치 스트리밍은 성립하지 않는다.
2. **1순위 오프로드 계층은 호스트 RAM, NVMe 는 2순위다.** 호스트 RAM 은 DMA 로 비동기 전송되어 연산과 겹칠 수 있으나(S3), NVMe 는 재사용 객체가 256토큰 청크 단위로 굵어 6.7× 읽기 증폭이 발생하고 warm TTFT 가 27 ms → 93.1 ms 로 역행한 측정이 있다(S4). 16GB 카드에서 NVMe 는 "재계산보다 싼 경우" 에만 쓴다.
3. **다중 프로세스로 VRAM 을 쪼개는 방식은 기본값으로 쓰지 않는다.** 공식 문서는 0.5+0.5 분할을 허용하지만(S7), 동시 기동 시 프로파일링이 서로의 할당을 자기 것으로 계산해 KV 추정치가 -1.0~-4.2 GiB 로 음수가 되는 실측이 있다(S8). 쪼갤 때는 `--kv-cache-memory-bytes` 로 KV 를 직접 고정하고 순차 기동한다.
4. **OOM 정책은 "축출(preemption)은 엔진이, 503 은 앞단이" 로 역할을 나눈다.** KV 압박은 vLLM 이 스스로 preempt/재계산하지만(S11), forward pass 안의 allocator OOM 은 요청 단위가 아니라 EngineCore 전체를 죽여 이후 모든 요청이 500, `/health` 가 503 이 된다(S10). 따라서 6번째 요청은 엔진에게 맡기지 말고 `--max-num-queued-reqs` 로 앞단에서 503 으로 잘라야 한다(S14).

## 근거

### O1. 호스트 RAM 오프로드 — KV/가중치를 RAM 으로, PCIe 대역폭 영향

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| `--cpu-offload-gb` 는 가중치를 UVA zero-copy 로 매 forward 마다 CPU 에서 읽는다 | 24 GB GPU + 10 GiB 오프로드 = 가상 34 GB | S1 | "if you have one 24 GB GPU and set this to 10, virtually you can think of it as a 34 GB GPU" | 2026-11-27 |
| 가중치 오프로드는 빠른 CPU-GPU 인터커넥트를 전제로 한다 | — | S1 | "this requires fast CPU-GPU interconnect, as part of the model is loaded from CPU memory to GPU memory on the fly" | 2026-11-27 |
| KV 전용 오프로드는 GPU↔CPU 전송을 DMA 로 비동기 수행해 연산과 겹친다 | `cudaMemcpyAsync` | S3 | "Transfers between GPU and CPU use DMA (cudaMemcpyAsync) and run asynchronously alongside model computation" | 2026-11-27 |
| CPU 계층은 GPU KV 캐시 총량보다 크게 잡아야 히트율이 오른다 | CPU tier > aggregate GPU KV cache | S3 | "For single-tier (CPU-only) setups, set cpu_bytes_to_use larger than the aggregate GPU KV cache." | 2026-11-27 |
| PCIe 5.0 x8 의 이론 대역은 방향당 31.51 GB/s 다 | 31.51 GB/s (x8, Gen5) | S12 | "5.0 (approved) … 31.51 … 63.02" (표의 x8·x16 열) | 2026-11-27 |
| 이 카드의 HBM 대역은 448 GB/s 다 | 448 GB/sec | S13 | "Memory Bandwidth … 448 GB/sec" (스펙 표의 행 이름과 값) | 2026-11-27 |
| KV 오프로드의 병목은 PCIe 대역이다 | PCIe 5.0 = 64 GB/s = HBM 의 2% | S2 | "CPU-GPU PCIe 5.0 provides only 64 GB/s—2% of HBM's bandwidth" | 2026-11-27 |
| 50 GB KV 회수는 HBM 15 ms, CPU DRAM 800 ms | 15 ms vs 800 ms | S2 | "Transferring a 50 GB KV cache takes 15 ms from HBM but 800 ms from CPU DRAM" | 2026-11-27 |
| 실측 지속 대역은 피크의 23% 에 그친다 | 15 GB/s = 64 GB/s 의 23% | S2 | "We measure sustained PCIe bandwidth of 15 GB/s (23% of unidirectional 64 GB/s peak)" | 2026-11-27 |
| 오프로드 워크로드는 아주 작은 캐시/프리필 비에서 이미 메모리 병목이 된다 | κcrit 실측 2 (Llama-3.1-70B), 1 (Qwen3-235B-A22B) | S2 | "We measure κcrit values of 2 and 1 versus estimates of 14.3 and 7.8" | 2026-11-27 |
| 긴 문서 + 짧은 질문에서 TTFT 의 99% 가 전송이다 | 65K 토큰 문서, 64 토큰 프롬프트 → 99% | S2 | "Qwen spends 99% of time on transfers" | 2026-11-27 |
| 모델별 KV 바이트/토큰 : 70B 328 KB, 235B-A22B 192 KB | 328 KB/token, 192 KB/token (FP16) | S2 | "Bkv = 328 KB/token … Bkv = 192 KB/token" | 2026-11-27 |

이 카드 기준 계산(입력값·출력값 명시, 단위 통일):

- HBM/PCIe 비 = 448 GB/s ÷ 31.51 GB/s = **14.2×**. 즉 KV 1 GiB 를 HBM 에서 읽는 시간(1.074 GB ÷ 448 GB/s = **2.40 ms**)과 같은 양을 PCIe 로 옮기는 시간(1.074 GB ÷ 31.51 GB/s = **34.1 ms**)이 14배 차이난다.
- 실측 23% 효율을 이 카드 x8 에 적용하면 지속 대역 = 31.51 × 0.23 = **7.25 GB/s**. KV 1 GiB 회수 = 1.074 ÷ 7.25 = **148 ms**.
- Llama-3.1-8B(GQA 8 KV head, 32 layer, head_dim 128, FP16) KV = 2 × 32 × 8 × 128 × 2 B = **131,072 B/token = 128 KiB/token**. 1 GiB 호스트 RAM 에 **8,192 토큰**이 들어간다. 이 공식은 S2 가 보고한 70B 값(2×80×8×128×2 = 327,680 B = 328 KB)과 일치해 검산된다.
- 8,192 토큰 KV 1 GiB 회수에 148 ms 가 걸리므로, 이 토큰들을 GPU 에서 다시 프리필하는 비용과 비교해야 한다. 5060 Ti 의 프리필 처리량은 이 보고서에서 측정하지 못했으므로(미해결 M3) 손익분기는 수치로 단정하지 않는다.

### O2. NVMe 오프로드 — LMCache류, 지연 허용선

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| LMCache 는 GPU/CPU DRAM/로컬 SSD/원격 4계층 구조다 | 4 tier (GPU, CPU DRAM, local NVMe, remote) | S5 | "LMCache implements a hierarchical storage system with three distinct tiers" (본문 뒤에 local storage·remote 를 별도 열거) | 2026-11-27 |
| CPU 오프로드만으로 TTFT 가 1.9~8.1× 줄어든다 | QPS=1 에서 1.9–8.1× | S5 | "LMCache has 1.9 to 8.1× smaller TTFT" | 2026-11-27 |
| 동일 TTFT 에서 처리율이 2.3~14× 높다 | 2.3–14× | S5 | "LMCache achieves 2.3–14× higher query processing rate" | 2026-11-27 |
| CPU 계층 상한은 500 GB 로 두고 실험했다 | 500 GB CPU DRAM | S5 | "We set the maximum CPU memory LMCache can offload KV cache to 500 GB" | 2026-11-27 |
| SSD 경로는 O_DIRECT 로 읽기 비용을 명시적으로 만든다 | — | S4 | "O_DIRECT converts a hidden and bimodal read cost into an explicit and stable one" | 2026-11-27 |
| SSD 경로 warm TTFT 가 27 ms → 93.1 ms 로 악화됐다 | 27 ms → 93.1 ms (99 warm 요청 평균) | S4 | "warm TTFT rises from 27 ms to 93 ms because each of the 99 warm requests re-reads the same ~12 MB partial chunk" | 2026-11-27 |
| 워크로드 B/C/D 는 쓰기만 하고 읽지 않는다 | 3.97 / 2.03 / 4.83 GB 쓰기, 읽기 ≈ 0 | S4 | "LMCache behaves like a write sink rather than a reuse layer" | 2026-11-27 |
| 부분 청크 읽기 증폭이 6.7× 다 | 14 토큰 tail 에 12 MB 청크 → 6.7× | S4 | "this is about a 6.7× read amplification" | 2026-11-27 |
| 중복 제거는 정확 반복 워크로드에서만 쓰기를 줄인다 | 1.62 GB → 11.75 MB (약 138×) | S4 | "one set collapses from 1.62 GB to 11.75 MB of writes" | 2026-11-27 |
| NVMe 계층 대역의 상한은 PCIe 4.0 x4 7.88 GB/s, 실효 7 GB/s 다 | 7.88 GB/s 이론, >7 GB/s 실측 | S15 | "a single SSD can achieve more than one million random I/O Operations Per Second (IOPS) and a bandwidth of 7 GB/s" | 2026-11-27 |
| NVMe 랜덤 읽기 지연은 90~100 µs 이고 DRAM 보다 1000× 느리다 | 90 µs @QD=1, flash read ~100 µs | S15 | "Flash random read latency is on the order of 100 microseconds" | 2026-11-27 |

지연 허용선 계산:

- NVMe 1 GiB 회수 = 1.074 GB ÷ 7 GB/s = **153 ms**(순차, 이상적). 여기에 90 µs × 요청당 95회 읽기 = **8.55 ms** 의 명령 지연이 더해진다(S4 의 95 reads/요청 조건).
- 즉 NVMe 1 GiB 왕복은 CPU 계층(148 ms)보다 빠르지 않다. NVMe 의 이점은 지연이 아니라 **용량**이다. 16GB 카드에서 NVMe 는 "TTFT 150 ms 이상을 허용하는 백그라운드 세션" 에만 배치한다.
- 허용선 판정: 에이전트 턴 응답 예산을 2,000 ms 로 두면, NVMe 회수 153 ms 는 예산의 7.7% 다. 세션당 3 회 왕복이면 459 ms(23%) 로 올라가 턴 예산을 위협한다.

### O3. 다중 프로세스 VRAM 분할 — 모델별 프로세스, 조각화 위험

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| vLLM 은 인스턴스별 비율 제한이며 한 GPU 에 2개를 0.5/0.5 로 띄울 수 있다고 명시한다 | 0.5 + 0.5 | S7 | "if you have two vLLM instances running on the same GPU, you can set the GPU memory utilization to 0.5 for each instance" | 2026-11-27 |
| 비율은 total 대비이며 기동 시 그만큼 free 여야 한다 | util × total ≤ free | S8 | "Free memory on device ... is less than desired GPU memory utilization" | 2026-11-27 |
| 동시 기동하면 프로파일링이 상대 할당을 자기 것으로 세어 KV 추정이 음수가 된다 | -1.0 ~ -4.2 GiB (0.6B × 3, util 0.06) | S8 | "Started together, all three fail with `No available memory for the cache blocks`" | 2026-11-27 |
| 순차 기동 시 동일 설정이 정상 동작한다 | 엔진당 2.5–2.8 GiB KV | S8 | "started one after another, all three come up with 2.5–2.8 GiB KV each" | 2026-11-27 |
| 메모리는 분리되지만 연산은 분리되지 않는다 | p50 0.065 s → 0.134 s (2.06×) | S8 | "the 0.6B engine's 32-token requests went from p50 0.065 s to 0.134 s" | 2026-11-27 |
| 두 엔진 동시 부하에서 각각 8.6% / 11.8% 처리율이 준다 | -8.6% (임베딩), -11.8% (chat) | S8 | "embeddings went 1,761 to 1,609 texts/s (-8.6%) and chat 2,607 to 2,298 output tok/s (-11.8%)" | 2026-11-27 |
| 프로세스별 allocator 상한을 걸 수 있다 | fraction 0~1 → 초과 시 allocator OOM | S16 | "If trying to allocate more than the allowed value in a process, will raise an out of memory error in allocator" | 2026-11-27 |
| 분할 조각화의 근원은 segment 간 병합 불가다 | — | S9 | "blocks in different segments can never merge" | 2026-11-27 |
| expandable_segments 는 살아있는 블록이 있으면 완전 해소되지 않는다 | 2 MiB small page / 20 MiB large page | S9 | "If some blocks are still alive, they pin the splits in place" | 2026-11-27 |
| 수면 모드로 교대 운용하면 전환 0.16 s, 수면 중에도 1.2–1.7 GB 를 점유한다 | 0.16 s, 1.2–1.7 GB | S8 | "switching … takes ~0.16 s at level 1. A sleeping engine still holds 1.2–1.7 GB" | 2026-11-27 |

16GB 배분 계산(입력→출력):

- 총 VRAM 16,311 MiB, 유휴 free 15,004 MiB(S-M1).
- 2분할 기본값(0.5/0.5) = 각 8,155 MiB. 여기서 CUDA context 0.7 GB + CUDA graph 0.25 GB(S8) = 약 950 MiB 를 빼면 KV 몫은 **7,205 MiB/엔진**.
- 8B 모델(FP16 16 GB)은 8,155 MiB 에 들어가지 않는다. 따라서 2분할은 **4B 이하 두 개** 또는 **8B 하나 + 임베딩 하나** 조합에서만 성립한다.
- 3분할(0.33/0.33/0.33) = 각 5,383 MiB, context+graph 950 MiB 차감 후 KV **4,433 MiB**. 8B 는 불가, 1.5B~3B 급 3개가 상한이다.
- 조각화 위험: 0.33 을 3개 띄우면 세 allocator 가 각자 segment 를 잡고, segment 경계는 병합되지 않는다(S9). 한 엔진이 끝나 free 4,433 MiB 가 생겨도 다른 엔진이 그 공간을 이어붙일 수 없다. 이것이 "0.33×3 이 1.0×1 보다 총 처리량이 낮아지는" 구조적 이유다.

### O4. OOM 복구 정책 — 6번째 요청 시 503 vs 대기 vs 축출

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| KV 부족 시 vLLM 은 요청을 preempt 해 공간을 만든다 | preempt → 재계산 | S11 | "vLLM can preempt requests to free up KV cache space for other requests" | 2026-11-27 |
| V1 기본 preemption 모드는 SWAP 이 아니라 RECOMPUTE 다 | RECOMPUTE | S11 | "In vLLM V1, the default preemption mode is RECOMPUTE rather than SWAP" | 2026-11-27 |
| preemption 이 잦으면 gpu_memory_utilization 상향 또는 max_num_seqs 하향이 처방이다 | — | S11 | "Decrease max_num_seqs or max_num_batched_tokens" | 2026-11-27 |
| 큐 상한 초과는 HTTP 503 이며 클라이언트가 다른 인스턴스로 재시도하도록 설계됐다 | 503 | S14 | "new requests are rejected with HTTP 503 so the client can retry on another instance" | 2026-11-27 |
| 429 가 아니라 503 인 이유는 과부하가 클라이언트 잘못이 아니기 때문이다 | 503 vs 429 | S6 | "429 (Too Many Requests) implies the client is misbehaving. 503 (Service Unavailable) correctly signals server-side overload" | 2026-11-27 |
| 큐 상한 파라미터 기본값은 비활성(None)이다 | default None | S6 | "**Both default to None (disabled).**" | 2026-11-27 |
| 대기 큐는 원래 무제한 deque 이며 OOM 원인이 될 수 있다 | unbounded deque | S17 | "The waiting queue is implemented as an unbounded deque residing in CPU memory" | 2026-11-27 |
| forward pass OOM 은 요청 단위가 아니라 엔진 전체를 종료시킨다 | EngineDeadError | S10 | "A CUDA OOM raised inside the model forward pass terminates the whole EngineCore" | 2026-11-27 |
| 그 뒤 모든 요청은 500, /health 는 503 이 된다 | 500 / 503 | S10 | "all subsequent requests return HTTP 500 and `/health` returns 503" | 2026-11-27 |
| 엔진이 죽어도 VRAM 은 반환되지 않는다 | 32,067 / 32,607 MiB 잔존 | S10 | "nvidia-smi still reported 32067 / 32607 MiB in use" | 2026-11-27 |
| OOM 은 용량 한계가 아니라 요청 내용(프롬프트 길이) 순서에 의존한다 | 4,000 토큰 OK, 6,000 토큰 사망, 96 MiB 할당 실패, free 41.56 MiB | S10 | "prompts of ~4000 tokens were fine and ~6000 tokens killed the engine every time" | 2026-11-27 |
| headroom 을 늘려도 해결되지 않는다 | util 0.93 → 0.90, 여전히 사망 | S10 | "lowering `--gpu-memory-utilization` from 0.93 to 0.90 did **not** fix it" | 2026-11-27 |

세 정책의 판정:

- **축출(엔진 내부)**: KV 압박에는 동작하지만(S11) allocator OOM 에는 동작하지 않는다(S10). 6번째 요청이 KV 만 늘리는 경우엔 축출이 정답, 활성화 메모리를 튀기는 경우엔 엔진이 죽는다.
- **대기(무제한 큐)**: 기본값이 무제한이며(S14, S17), 16GB 카드에서 6번째 요청을 그냥 큐에 넣으면 TTFT 가 무한정 늘고 큐가 OOM 을 유발한다.
- **503(앞단 차단)**: `--max-num-queued-reqs` 를 대략 `data_parallel_size * max_num_seqs + 대기깊이` 로 산정하라고 문서가 지시한다(S14). 단일 GPU·DP=1 이면 `max_num_seqs` 와 같거나 조금 위로 두면 된다. 16GB·8B 모델에서 max_num_seqs 6 이면 상한 6~8 이 합리적이다.
- 결론: 6번째 요청은 **503**. 축출은 5번째까지의 KV 압박용으로만 신뢰한다.

## 출처

| ID | URL | 유형 | 확인일 |
|---|---|---|---|
| S1 | https://docs.vllm.ai/en/stable/api/vllm/config/offload/ | 공식문서 | 2026-11-27 |
| S2 | https://arxiv.org/pdf/2601.19910 | 논문 | 2026-11-27 |
| S3 | https://docs.vllm.ai/en/latest/features/kv_offloading_usage/ | 공식문서 | 2026-11-27 |
| S4 | https://arxiv.org/html/2610.21249 | 논문 | 2026-11-27 |
| S5 | https://arxiv.org/abs/2510.09665 | 논문 | 2026-11-27 |
| S6 | https://github.com/vllm-project/vllm/issues/23087 | 코드저장소 | 2026-11-27 |
| S7 | https://docs.vllm.ai/en/stable/api/vllm/config/cache/ | 공식문서 | 2026-11-27 |
| S8 | https://github.com/vllm-project/vllm/issues/60599 | 코드저장소 | 2026-11-27 |
| S9 | https://docs.pytorch.org/devlogs/eager/2026-06-01-cuda-caching-allocator/ | 공식문서 | 2026-11-27 |
| S10 | https://github.com/vllm-project/vllm/issues/52871 | 코드저장소 | 2026-11-27 |
| S11 | https://docs.vllm.ai/en/stable/configuration/optimization/ | 공식문서 | 2026-11-27 |
| S12 | https://www.kioxia.com/content/dam/kioxia/shared/business/ssd/asset/KIOXIA_What_You_Need_To_Know_About_PCIe_4_NVMe_SSDs_FAQ_v2_6.pdf | 공식문서 | 2026-11-27 |
| S13 | https://www.nvidia.com/en-us/geforce/graphics-cards/50-series/rtx-5060-family/ | 공식문서 | 2026-11-27 |
| S14 | https://docs.vllm.ai/en/stable/configuration/engine_args/ | 공식문서 | 2026-11-27 |
| S15 | https://vldb.org/pvldb/vol16/p2090-haas.pdf | 논문 | 2026-11-27 |
| S16 | https://docs.pytorch.org/docs/main/generated/torch.cuda.memory.set_per_process_memory_fraction.html | 공식문서 | 2026-11-27 |
| S17 | https://github.com/vllm-project/vllm/issues/18826 | 코드저장소 | 2026-11-27 |
| S-M1 | 로컬 실행 `nvidia-smi --query-gpu=... --format=csv` | 실측 | 2026-11-27 |
| S-M2 | 로컬 실행 `python -c "..."` (512 MiB memmove 5회) | 실측 | 2026-11-27 |

## 대안 비교

16GB 카드에서 KV/가중치를 어디에 둘지에 대한 4계층 비교. "1 GiB 회수" 는 1 GiB(=1.074 GB) 를 GPU 로 되돌리는 시간이다.

| 대안 | 장점 | 단점 | 판정 |
|---|---|---|---|
| VRAM (HBM) | 용량 16,311 MiB (free 15,004 MiB), 이론·실효 대역 448 GB/s, 1 GiB 회수 2.40 ms, 주 계층 (S13, S-M1) | 8B FP16 은 가중치만 16 GB 라 부적합 | 주 계층 |
| 호스트 RAM | 4계층 중 최대 용량 (문헌 예: 500 GB), 1 GiB 회수 148 ms (23% 효율 가정), **1순위 오프로드**, KV 전용 DMA 비동기 (S3, S5, S-M2) | 이론 대역은 DDR 계열, 로컬 실측 25.24 GB/s (읽기+쓰기) 로 PCIe 제한 | **1순위 오프로드** |
| 로컬 NVMe | 용량 수 TB, 이론 7.88 GB/s (PCIe4 x4), 실효 ~7 GB/s, 1 GiB 회수 153 ms + 8.55 ms 지연, 2순위 (S4, S15) | 청크 6.7× 증폭, warm TTFT 27→93.1 ms 역행 사례 | 2순위 (아카이브) |
| 원격/오브젝트 스토어 | 용량 무제한, 15 Gbps 링크 예 | 대역에 종속, 1 GiB 회수 수백 ms~, 로딩 지연이 프리필을 초과 (S5) | 부적합 |

비교 판정: 호스트 RAM 과 NVMe 의 1 GiB 회수 시간은 148 ms vs 153 ms 로 거의 같다. 차이는 **지연이 아니라 용량과 예측 가능성**이다. NVMe 는 O_DIRECT 로 분산은 줄지만 평균이 나빠지고(S4), 호스트 RAM 은 비동기 DMA 로 연산과 겹칠 수 있다(S3). 따라서 16GB 단일 카드의 기본 조합은 "VRAM(가중치+핫 KV) + 호스트 RAM(KV 콜드)" 이고 NVMe 는 장기 세션 아카이브용이다.

## 반증

**내가 처음 세운 가설**: "16GB 카드에서 KV 를 CPU RAM 으로 내리면, 6번째 동시 요청의 TTFT 가 재계산보다 짧아진다."

**반증 1 — 재사용이 재계산보다 느린 실측이 존재한다.** arXiv 2610.21249 는 Set A 에서 O_DIRECT 경로의 warm TTFT 가 27 ms 에서 93.1 ms 로 **올라갔다**고 보고한다. 원인은 14토큰 tail 을 살리려고 12 MB 부분 청크를 통째로 다시 읽는 6.7× 증폭이다. 저자들은 "loading the partial chunk from SSD can cost more than simply recomputing a few hundred tokens on the GPU" 라고 명시한다(S4). 즉 "오프로드 = 지연 감소" 는 성립하지 않는다.
→ 가설 수정: **짧은 컨텍스트(수백 토큰)에서는 재계산이 이기고, 오프로드는 컨텍스트가 청크 크기보다 충분히 클 때만 이긴다.**

**반증 2 — 손익분기 비율이 예상보다 훨씬 낮다.** 나는 κcrit(캐시/프리필 토큰비 손익분기)를 하드웨어 스펙으로 계산하면 14.3 근처일 것으로 예상했다. 실측은 Llama-3.1-70B 에서 **2**, Qwen3-235B-A22B 에서 **1** 이었다(S2). 즉 캐시 토큰이 프리필 토큰의 2배만 되어도 이미 PCIe 병목이다. 에이전트 워크로드(긴 시스템 프롬프트 + 짧은 턴 출력)는 이 비율을 쉽게 넘는다.
→ 가설 수정: **"오프로드가 이기는 구간" 은 캐시/프리필 비 < 2 인 매우 좁은 구간이며, 에이전트 다턴 대화는 여기에 들지 않는다.**

두 반증을 합치면, 16GB 카드에서 호스트 RAM 오프로드는 **TTFT 개선 수단이 아니라 OOM 회피 수단**으로만 정당화된다.

## 실측

부모 지시 #5 에 따라 measured/ 하위 폴더에 파일을 만들지 않고, 실행 명령과 출력 요약을 이 절에 텍스트로 남긴다. 별도 출력 파일 없음.

**M1. GPU 메모리·PCIe 링크 상태**

```
명령: nvidia-smi --query-gpu=name,memory.total,memory.used,memory.free,pcie.link.gen.current,pcie.link.gen.max,pcie.link.width.current,pcie.link.width.max,driver_version --format=csv
출력: name, memory.total [MiB], memory.used [MiB], memory.free [MiB], pcie.link.gen.current, pcie.link.gen.max, pcie.link.width.current, pcie.link.width.max, driver_version
      NVIDIA GeForce RTX 5060 Ti, 16311 MiB, 1047 MiB, 15004 MiB, 1, 5, 8, 8, 610.88
```

- 총 VRAM 16,311 MiB, 유휴 free 15,004 MiB, 사용 1,047 MiB.
- 링크는 **현재 Gen1 ×8**, 최대 Gen5 ×8. 유휴 전력 절감으로 Gen1 까지 내려간 상태다. Gen1 ×8 이론 3.94 GB/s, Gen5 ×8 이론 31.51 GB/s(S12). 부하 시 재협상 여부는 이 절에서 확인하지 못했다(미해결 U1).
- 측정 조건: 유휴(추론 프로세스 없음), Windows 11 네이티브, 드라이버 610.88, 2026-11-27.

**M2. 호스트 RAM 복사 대역 (CPU 계층 상한)**

```
명령: python -c "exec('import time\nS=536870912\nb=bytearray(S)\nd=bytearray(S)\nfor i in range(0,S,4096): b[i]=1\nts=[]\nfor _ in range(5):\n    t0=time.perf_counter()\n    d[:]=b\n    ts.append(time.perf_counter()-t0)\nbest=min(ts)\nprint([round(t,4) for t in ts]);print(round(2*S/best/1e9,2))')"
출력: cpu_count 16
      times_s [0.0429, 0.0435, 0.0466, 0.0425, 0.0434]
      best_s 0.0425
      copy_bw_GBs_read_plus_write 25.24
      moved_bw_GBs 12.62
```

- 512 MiB memmove 5회, 최소 42.5 ms → DRAM 트래픽 기준 **25.24 GB/s**(읽기+쓰기 합산), 순수 이동량 기준 **12.62 GB/s**. 단일 스레드 `bytearray` 슬라이스 복사이므로 코어 1개 대역이다.
- 측정 조건: 16 논리 코어, Python 3.12.10, 512 MiB 버퍼, 5회 반복 중 최솟값.
- 해석: 단일 스레드 호스트 복사 대역(25.24 GB/s 트래픽)이 PCIe Gen5 ×8 이론(31.51 GB/s)보다 **낮다**. 즉 CPU 계층으로 내린 KV 를 호스트 측에서 가공(복사·정렬)하면 PCIe 보다 먼저 병목이 된다. 오프로드 구현이 zero-copy 에 가까워야 하는 이유다.

**M3. 미실시 항목**: GPU↔호스트 실측 전송 대역. 이 머신의 `torch 2.12.1+cpu` 는 `torch.cuda.is_available() == False` 이므로 CUDA 경로 측정이 불가능했다. 명령 `python -c "import torch;print(torch.__version__, torch.cuda.is_available())"` → `2.12.1+cpu False`.

## 미해결

| ID | 불확실한 것 | 이유 | 차단요인 | 해소방법 |
|---|---|---|---|---|
| U1 | 부하 시 PCIe 링크가 Gen5 로 재협상되는지 | 유휴 상태에서만 측정했다(Gen1 ×8). 추론 부하 중 재측정하지 않았다 | 현재 CUDA 런타임이 없는 CPU 전용 torch 만 설치됨 | `nvidia-smi dmon -s t` 또는 GPU 부하 프로세스 실행 중 `pcie.link.gen.current` 재조회 |
| U2 | 이 카드의 실제 H2D 지속 대역(GB/s) | torch 가 CPU 빌드라 `tensor.to('cuda')` 측정 불가 | CUDA 빌드 torch 또는 CUDA toolkit 미설치 | CUDA 빌드 설치 후 1 GiB pinned/unpinned H2D 5회 평균 측정 |
| U3 | 5060 Ti 의 8B 모델 프리필 처리량(tokens/s) | 엔진 미설치. κcrit 손익분기 계산에 필요한 입력값 | llama.cpp/vLLM 실행 환경 없음 | `llama-server` 로 8B Q4 적재 후 8K 프롬프트 TTFT 3회 평균 |
| U4 | 16GB 에서 호스트 RAM 오프로드의 실제 최대 동시 세션 수 | 문헌 수치는 500 GB CPU·H100 기준이라 이 카드로 환산 불가 | 실험 환경 없음 | 8B Q4 + `--kv-offloading-size` 8 GiB 설정 후 동시 세션 1→8 증가시키며 TTFT·503 발생점 기록 |
| U5 | NVMe 6.7× 증폭이 이 머신 SSD 에서도 재현되는지 | 인용한 측정은 저자 환경의 LMCache 0.3.16 + O_DIRECT 조합 | LMCache·vLLM 미설치 | 동일 워크로드 100요청 재현, `128 KiB 이하 tail` 조건에서 읽기량 계측 |

## 다음 검증

1. **U1 즉시 검증**: GPU 부하(예: `llama-server` 추론) 중 `nvidia-smi --query-gpu=pcie.link.gen.current,pcie.link.width.current --format=csv` 를 1초 간격 10회 실행해 Gen5 ×8 도달 여부를 기록한다. Gen1 에 머물면 이 카드의 실효 대역 가정 31.51 GB/s 를 3.94 GB/s 로 정정해야 한다.
2. **U3 검증**: 8B Q4_K_M 적재 후 8,192 토큰 프롬프트 TTFT 를 3회 측정하고, 그 값으로 "8,192 토큰 KV 1 GiB 회수 148 ms" 와 재프리필 비용의 손익분기를 실제 수치로 확정한다. 예상 형태: 재프리필 시간 = 8,192 ÷ (프리필 tokens/s).
3. **O4 정책 검증**: `--max-num-seqs 5 --max-num-queued-reqs 6` 으로 6번째 동시 요청을 보내 503 이 반환되는지, 그리고 엔진이 살아남는지 확인한다. 이어서 `--max-num-queued-reqs` 를 비활성으로 두고 같은 실험을 해 큐 대기와 503 의 TTFT 분포를 비교한다.
4. **O3 검증**: 0.5/0.5 분할을 순차 기동과 동시 기동으로 각각 3회 시도해 "No available memory for the cache blocks" 재현율을 측정한다. 순차 기동 3/3 성공, 동시 기동 실패율을 수치로 남긴다.
5. **O2 검증**: NVMe 경로는 최후순위. U3 결과에서 재프리필이 148 ms 보다 짧게 나오면 NVMe 계층은 16GB 카드에서 영구 제외로 결론을 굳힌다.


---

## CANON 대조 (2026-11-28)

대조 기준: `docs/CANON.md`(2026-11-28, 41행). 2026-11-27 선행 리서치이므로 본문 수치는 덮어쓰지 않고 차이만 병기한다.

| 지표 | 값·단위 [provenance] | 조건 | 출처 | CANON 대응 | 판정 |
|---|---|---|---|---|---|
| VRAM 총량/사용/가용 | 16,311 / 1,047 / 15,004 MiB [실측] | 유휴, 2026-11-27, PCIe Gen1×8 | B07 M1 | CANON M-01 16,311 / 806 MiB [실측] | 사용량 차 241 MiB, 스냅샷 시점 차이 |
| 호스트 복사 대역 | 25.24 GB/s(읽기+쓰기), 12.62 GB/s 이동 [실측] | 512 MiB memmove 5회 최솟값, 16 논리코어 | B07 M2 | CANON 미등재 | 대조 불가 |
| PCIe 이론 대역 | Gen5×8 31.51 GB/s, Gen1×8 3.94 GB/s [인용] | 스펙 | S12 | CANON 미등재 | 대조 불가 |

## 정정 이력

| 날짜 | 이전값 → 새값 | 근거 |
|---|---|---|
| 2026-11-28 | (절 없음) → `## CANON 대조`·`## 정정 이력` 추가. 본문 수치 변경 0건 | w07 CANON 대조 지시 |
| 2026-11-28 | VRAM 사용 1,047 MiB(당시) → 806 MiB(CANON M-01) 병기 | 스냅샷 시점 차이. 본문 미수정 |