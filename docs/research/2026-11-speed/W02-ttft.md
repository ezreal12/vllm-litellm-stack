# W02 — TTFT 21.3초 현상(콜드+prefill 두 성분): 원인 가설 15개와 판별 실험

작성일: 2026-11-28
대상: `Qwen/Qwen2.5-7B-Instruct-AWQ` / vLLM 0.11.0 / 32k ctx / 5 slots / RTX 5060 Ti 16GB / Windows 11 + WSL2 / `GPU_MEM_UTIL=0.90`
근거 등급: 1차 자료만 인정(arXiv 원문, vLLM·GitHub, 공식 문서, HF model card). 확인하지 못한 것은 **미확인**으로 표시했다.

---

## 관측에서 유도되는 제약 (추측이 아니라 산수)

실험을 설계하기 전에, 이미 확정된 관측 5건이 후보 공간을 어디까지 잘라내는지 먼저 계산한다. 여기서 나오는 제약이 아래 가설 표의 우선순위를 정한다.

**제약 1 — 프롬프트 길이에 비례하는 항이 존재한다.**
웜 단일 요청 TTFT는 2,039토큰 739 ms / 8,039토큰 3,048 ms / 16,039토큰 6,354 ms로 길이에 비례한다(실측, CANON L-04, JOURNAL:186-191). 기울기 약 0.4 ms/토큰은 prefill 유효 처리량 2,500~2,760 tok/s에 해당한다(계산, CANON TP-04). 512토큰의 21,590 ms는 콜드 스타트가 포함된 값이고 웜 512 TTFT는 미측정이다(CANON L-05). 따라서 '길이 독립 고정 항' 서술은 폐기한다. 21.3초대 관측은 (a) 유휴 90초 이상 뒤 첫 요청의 콜드 성분 약 21.3초(CANON L-07, 실측)와 (b) 길이 비례 prefill 성분이 우연히 겹친 결과로 본다.

**제약 2 — 큐 대기 항은 확정되지 않았다.**
2k×5 TTFT p50/p95는 21,445/21,447 ms(CANON L-03, 인용), 24k×5는 27,301/27,302 ms(CANON L-02, 실측)다. 단일 2k의 TTFT는 직접 측정값이 없다(단일 2k는 end-to-end 5.2 tok/s만 있음, CANON TP-03). 따라서 동시성 1과 5의 TTFT를 같은 조건에서 비교할 수 없고, '큐 대기 없음'은 확정이 아니라 미확인이다. 다만 5동시에서 2k→24k TTFT 증가(약 5.9초)가 prefill 길이 증가와 같은 방향이라는 점만 기록한다.

**제약 3 — LiteLLM 홉은 이미 배제됐다.**
LiteLLM 우회 후 vLLM 직결(:18000)에서도 같은 21.3초대였다(이 문서의 기존 관측 기록, 조건 미표기). LiteLLM은 후보다.

**제약 4 — 배치 처리량 비교는 정의가 다르다.**
단일 스트림 '약 60 tok/s'는 문서 표기값으로 decode/end-to-end 구분과 조건이 없다(인용, CANON TP-01). 5동시 합산은 24k×5 27.31 tok/s, 2k×5 28.89 tok/s로 실측이다(CANON TP-06·TP-07). 두 값은 정의가 달라 직접 나눠 배치 이득을 계산할 수 없다. 문서에 있는 59.2 tok/s는 우리 측정이 아니고 조건도 없다(미측정, CANON TP-08). 따라서 '5동시가 단일과 같다'는 결론은 보류한다.

**제약 5 — 후보는 네 부류로 남는다.**
① 엔진 밖(클라이언트·전송·프록시·포트 포워딩)의 요청당 고정 지연
② 엔진 안의 요청당 고정 동작(캐시 조회, 통계 수집, admission, 동기화)
③ 측정 정의 자체의 오류(총 완료 시간을 TTFT로 기록)
④ 유휴 복귀(콜드) 성분 — 유휴 직후 21,426 ms / 5초 126 ms / 35초 253 ms / 125초 21,259 ms(실측, CANON L-07). 이미 관측으로 확인됐고 워밍업으로 흡수한다.

아래 가설 표는 이 네 부류를 먼저 가르는 순서로 배열했다. **H01을 가장 먼저 실행해야 한다.** H01 하나로 ①과 ②③④가 갈리고, 이후 실험의 절반이 불필요해진다.

---

## 가설 표

| 가설 | 판별 실험 명령 | 예상 관측값 | 반증 조건 |
|---|---|---|---|
| **H01** (분류기) 21.3초가 vLLM 엔진 **내부**인지 **외부**인지. 컨테이너 안에서 생성기를 돌려 Windows 클라이언트 경로를 통째로 제거한다. | `docker exec local-llm-vllm vllm bench serve --model Qwen/Qwen2.5-7B-Instruct-AWQ --base-url http://127.0.0.1:8000 --num-prompts 8 --max-concurrency 8 --random-input-len 512 --random-output-len 128`<br>(0.11.0에 `vllm bench serve` 하위명령 존재는 **미확인**. 없으면 `docker exec local-llm-vllm python -m vllm.benchmarks.benchmark_serving --model ... --base-url ...` 로 대체) | 내부 mean TTFT **≤ 1000 ms** 면 21.3초는 엔진 밖 → H02/H03/H04로 귀속 (21,300 → 1000, **-95%**). 내부도 **≥ 20,000 ms** 면 엔진 안 → H05~H13으로 귀속 | 내부·외부 TTFT 차이가 **500 ms 미만**이고 양쪽 모두 20,000 ms 이상이면 "엔진 밖"이라는 결론이 반증된다(그때는 엔진 안쪽으로 확정) |
| **H02** 클라이언트/전송 계층 고정 지연. Windows의 프록시 자동 구성(WPAD) 탐지 또는 WSL2 localhost 포워딩이 요청당 수십 초를 먹는다. (E038이 TTFT 논의에서 HTTP 연결 수립 지연을 지목) | `curl --noproxy "*" -sS -o NUL -w "conn=%{time_connect} first=%{time_starttransfer}\n" http://127.0.0.1:18000/v1/models -H "Authorization: Bearer %VLLM_API_KEY%"`<br>`wsl -e bash -lc "env -u HTTP_PROXY -u HTTPS_PROXY -u ALL_PROXY curl --noproxy '*' -sS -o /dev/null -w 'conn=%{time_connect} first=%{time_starttransfer}\n' http://127.0.0.1:18000/v1/models"` | Windows 쪽 `conn` 또는 `first` **≥ 20,000 ms**, WSL 쪽 **≤ 100 ms** → 전송 계층. 우회 시 TTFT **21,300 → 300 ms (-98%)** | 양쪽 `first` 모두 **≥ 20,000 ms**이고 `time_connect` **≤ 100 ms** 이면 전송 계층 가설 폐기 |
| **H03** TTFT 측정 정의 오류. 스트리밍이 아닌 요청의 총 완료 시간을 TTFT로 기록했다. 21,300 ms × 60 tok/s ≈ **1,278 토큰**이고, E033은 *"The overall request latency equals TTFT plus TPOT times the number of generated tokens"* 라고 정의한다. | `python -c "import time,requests;t0=time.time();r=requests.post('http://127.0.0.1:18000/v1/chat/completions',json={'model':'qwen','messages':[{'role':'user','content':'hi'}],'max_tokens':16,'stream':True},headers={'Authorization':'Bearer KEY'},stream=True);[print(int((time.time()-t0)*1000),l[:60]) for l in r.iter_lines() if l]"` | 첫 content 청크 **≤ 1000 ms**, 마지막 청크 **≈ 21,000 ms** → 기존 21.3초는 total이고 실제 TTFT는 300 ms 급(**70x** 차이) | 스트리밍 첫 content 청크가 실제로 **≥ 20,000 ms** 이면 측정 오류 아님 |
| **H04** 컨테이너 네트워크/포트 퍼블리시. Docker Desktop의 `com.docker.backend` 포워딩과 WSL2 NAT가 요청당 고정 지연을 만든다. | `docker exec local-llm-vllm python -c "import os,time,urllib.request as u;t=time.time();u.urlopen(u.Request('http://127.0.0.1:8000/v1/models',headers={'Authorization':'Bearer '+os.environ['VLLM_API_KEY']})).read();print(round((time.time()-t)*1000),'ms')"` | 컨테이너 내부 **≤ 200 ms**, 호스트 경유 21,300 ms → 차이 21,000 ms 이상이 네트워크 계층(**-99%**) | 내부도 **≥ 20,000 ms** 이면 폐기 |
| **H05** CPU 기아. Docker Desktop VM의 vCPU가 부족해 engine core busy loop가 굶는다. E026: *"The engine core process runs a busy loop and is particularly sensitive to CPU starvation."* 최소 `2+N` 물리 코어 필요. | `docker exec local-llm-vllm sh -lc "nproc; cat /sys/fs/cgroup/cpu.max"`<br>`type C:\Users\<user>\.wslconfig` | `nproc ≤ 4` 이고 vCPU를 6~8로 올리면 TTFT **21,300 → 8,500 ms (-60%)**, 5동시 합산 **59.2 → ≥ 120 tok/s (2x)** | `nproc ≥ 16` 이고 요청 중 engine 프로세스 CPU 사용률 **< 50%** 이면 폐기 |
| **H06** prefix cache 조회·해싱 경로. 관측된 hit 98.3%, v0.11 기본 해시는 `sha256`(E029: *"As of v0.11, the default hashing algorithm is sha256"*). E034는 prefix cache를 켜면 TTFT가 이상해지고 끄면 해결됐다고 기록한다. | `docker run --rm --gpus all -p 18002:8000 -e VLLM_API_KEY=KEY vllm/vllm-openai:v0.11.0 --model Qwen/Qwen2.5-7B-Instruct-AWQ --max-model-len 32768 --max-num-seqs 5 --max-num-batched-tokens 2048 --gpu-memory-utilization 0.90 --enforce-eager --disable-prefix-caching`<br>이 서버로 동일 프롬프트 3회 | TTFT **21,300 → ≤ 3,000 ms (-86%)** | 변화 **< 5%** 이면 prefix cache 무관 |
| **H07** `--enforce-eager`로 CUDA graph와 `torch.compile`이 전면 비활성. E027: *"This disables both `torch.compile` and CUDA graphs, and is equivalent to setting `-cc.mode=none -cc.cudagraph_mode=none`."* E026: *"Skips both compilation and CUDA-graph capture ... at the cost of steady-state decode performance."* | 위 `docker run`에서 `--enforce-eager`만 제거(포인트 18002 그대로, `infra/`는 건드리지 않음) | 단일 스트림 **60 → ≥ 90 tok/s (1.5x)**, TTFT **21,300 → ≤ 15,000 ms (-30%)**, 5동시 합산 **59.2 → ≥ 90 tok/s** | TTFT 변화 **< 10%** 이고 tok/s 변화도 **< 10%** 이면 폐기 |
| **H08** 스케줄러 토큰 예산. 현재 `--max-num-batched-tokens 2048`은 문서가 "작은 값"의 예로 드는 값이다. E026: *"Smaller values (e.g., 2048) achieve better ITL ... Higher values achieve better time to first token (TTFT)"*. | `... --max-num-batched-tokens 8192` 로 1회, `... --max-num-batched-tokens 32768` 로 1회 측정. 각각 512 토큰과 24k 프롬프트를 따로 잰다. | 24k 프롬프트 TTFT **-40% (21,000 → 12,600 ms)** 이되 512 토큰은 변화 **< 10%** → 길이 의존성이 회복되는지가 판별 신호 | 512와 24k **모두** 변화 **< 5%** 이면 예산 가설 폐기 |
| **H09** KV 캐시 용량 부족 → preemption/recompute. HF config 기준(E041) KV는 28층 × 4 KV head × 128 dim × 2(K,V) × 2 B = **56 KiB/token**. 5 × 32768 × 56 KiB = **8.75 GiB**. 16 GB × 0.90 = 14.4 GB에서 AWQ 가중치를 빼면 여유가 거의 없다. | `docker logs local-llm-vllm --tail 5000 > %TEMP%\vllm.log`<br>`rg -c "preempted" %TEMP%\vllm.log`<br>`... --max-model-len 8192` 로 재기동 후 동일 측정 | preemption **≥ 1건**, `--max-model-len 8192`에서 TTFT **-50% (21,300 → 10,600 ms)**, 5동시 합산 **59.2 → ≥ 100 tok/s** | preemption **0건**이고 `--max-model-len` 축소 시 변화 **< 10%** 이면 폐기 |
| **H10** GPU 클럭 램프(WDDM 전원 관리). 요청 사이 GPU가 idle P-state로 떨어지고 매 요청마다 boost까지 시간을 쓴다. | `nvidia-smi --query-gpu=clocks.sm,pstate,utilization.gpu --format=csv -lms 200 > %TEMP%\clk.csv` 를 요청 30초 전부터 켜 둔다 | 요청 전 `pstate P8` → `P0` 까지 **1,500~3,000 ms**. 그 구간은 TTFT의 **≤ 14%** (3,000/21,300) → 단독 원인 아님, 기여도만 확정 | 요청 직후 `clocks.sm`이 이미 최대이고 idle 구간이 **0 ms** 이면 폐기 |
| **H11** WSL2 host→device pageable 복사 + step당 `cudaStreamSynchronize`. E035: *"PyTorch finishes each blocking host-to-device copy with `cudaStreamSynchronize`, so preparing step N+1 waits for step N to finish, 16 times per step."* (GPU idle 1.32~1.46 ms/step, pinned 시 0.10 ms, step당 **-12%**) | `-e VLLM_WSL2_ENABLE_PIN_MEMORY=1` 로 재기동(0.11.0에서 이 변수 존재는 **미확인**). 동시에 torch profiler로 `cudaStreamSynchronize` 횟수 확인 | step당 **-12% (60 → 67 tok/s)**, `cudaStreamSynchronize` **16 → 0**. TTFT 기여는 **< 5% (≤ 1,000 ms)** | tok/s 변화 **< 3%** 이고 `cudaStreamSynchronize` 횟수 불변이면 폐기 |
| **H12** 통계 로거(NVML·`torch.cuda.memory_stats`)가 엔진 루프를 블로킹. WSL2에서 NVML 호출이 느리다. | `... --disable-log-stats` 로 재기동 후 동일 프롬프트 3회 | TTFT **21,300 → ≤ 10,000 ms (-53%)** | 변화 **< 5%** 이면 폐기 |
| **H13** 토크나이저·채팅 템플릿 CPU 경로. E026은 *"If your bottleneck is GPU prefill/decode, the tokenizer change is unlikely to be visible end-to-end."* 라고 못박는다. | `curl -sS -o NUL -w "tok=%{time_total}\n" -X POST http://127.0.0.1:18000/tokenize -H "Content-Type: application/json" -H "Authorization: Bearer KEY" -d "{\"model\":\"qwen\",\"prompt\":\"<512토큰 분량 텍스트>\"}"`<br>같은 토큰 수로 `/v1/completions`(템플릿 없음)과 `/v1/chat/completions` TTFT 비교 | `/tokenize` **≤ 50 ms**, 두 엔드포인트 TTFT 차이 **≤ 100 ms (<1%)** | chat 경로만 **≥ 20,000 ms** 이고 completions는 **≤ 1,000 ms** 이면 채택 |
| **H14** 엔진 재기동·모델 재로드 루프. OOM kill 후 restart가 매 요청 사이에 끼면 TTFT는 모델 로드 시간이 된다. | `docker inspect -f "{{.RestartCount}} {{.State.StartedAt}}" local-llm-vllm` 를 요청 3회 전후로 각각 실행 | `RestartCount` **0** 이고 `StartedAt` 불변 → 기여 **0 ms** (폐기 예상). 3회 사이 `StartedAt`이 바뀌면 기여는 **21,300 ms 중 최대 21,300 ms (100%)** | `RestartCount` **0** 이고 `StartedAt` 불변이면 폐기 |
| **H15** WSL2 메모리 ballooning/스왑. VM 메모리가 부족해 모델·KV 페이지가 스왑아웃되고 요청마다 스왑인한다. | `wsl -e bash -lc "free -m; rg -e pswpin -e pswpout /proc/vmstat"` 를 요청 전후로 실행<br>`type C:\Users\<user>\.wslconfig` | 요청 전후 `pswpin`/`pswpout` 증가 **> 0**, 21,300 ms 중 스왑 구간 **≥ 10,000 ms** | `pswpin`/`pswpout` 증가 **0** 이면 폐기 |
관점: 이론, 실측, 실패

---

## 우리 환경 적용성

우리 스택은 vLLM **0.11.0**이고, 아래 근거의 상당수는 그보다 뒤 버전 문서·실측이다. 버전 차이는 전부 **미확인**으로 남기고, 실험 설계에 그 사실을 반영했다.

**1. 현재 compose 설정이 이미 만든 제약 (읽기만 함, 수정하지 않음)**
`infra/docker-compose.yml:41`이 `--enforce-eager`를 켜고 있고, `:32`가 `--max-num-batched-tokens 2048`, `:30`이 `--max-num-seqs ${MAX_NUM_SEQS}`(5), `:34`가 `--gpu-memory-utilization ${GPU_MEM_UTIL}`(0.90)이다. `:42-44`는 모델을 named volume에 두므로 Windows 호스트 경로 I/O는 후보에서 빠진다. 즉 **H07과 H08은 "우리 구성이 실제로 그 상태인가"가 아니라 "그 상태를 벗어나면 값이 바뀌는가"를 묻는 실험**이다.

**2. H07의 전제는 우리 구성에서 자기모순일 수 있다**
E027의 주의문(*"This disables both `torch.compile` and CUDA graphs"*)은 현행 문서 기준 서술이다. **0.11.0의 `--enforce-eager`가 `torch.compile`까지 끄는지는 미확인**이다. 만약 0.11.0에서 compile이 살아 있었다면 "동적 shape 재컴파일"이 매 요청 발생하는 경로가 열리고, E036(*first prompt 5.69 s → 0.96 s → 0.50 s*)·E037·E042가 그 근거가 된다. 다만 동일 요청 3회 연속 관측은 21,416 / 90 / 114 ms로 1회차만 콜드이고 2·3회차는 웜이었다(실측, CANON L-01, JOURNAL:170). 이는 "첫 요청만 느리다"는 부류와는 방향이 다르므로, 재컴파일 가설은 H07 실험에서 로그로 직접 확인해야 한다. 확인 명령: `docker logs local-llm-vllm 2>&1 > %TEMP%\vllm.log` 후 `rg "Compiling a graph\|torch.compile takes" %TEMP%\vllm.log`.

**3. 16GB 카드에서 H07·H08은 서로를 죽인다**
H07(CUDA graph 켜기)은 graph capture 버퍼를 추가로 잡고, H08(예산 확대)은 prefill KV peak를 키운다. H09 계산대로 5 × 32k = **8.75 GiB**가 이미 KV 상한에 가깝다. 그래서 **H07/H08 실험은 `--max-model-len 8192` 또는 `--max-num-seqs 2`로 낮춘 별도 컨테이너에서 먼저** 해야 한다. 그러지 않으면 OOM과 preemption이 측정값을 오염시킨다.

**4. `GPU_MEM_UTIL=0.90`의 의미가 버전에 따라 다르다**
E026은 최신 버전에서 CUDA의 `gpu_memory_utilization` 기본이 1.0이고 *"an explicit value is a hard cap on everything the instance uses, and anything below 1.0 takes memory away from the KV cache"* 라고 적는다. **0.11.0에 확장 KV 캐시(`--enable-extensible-kv-cache`)가 있는지는 미확인**이며, 없다면 고전 방식(0.90 = 가중치+KV+activations 총량 상한)으로 동작한다. 이 차이는 H09의 preemption 기대값을 바꾸므로, H09 실행 전에 `docker logs local-llm-vllm`에서 `GPU KV cache size:` / `Maximum concurrency for 32768 tokens per request:` 줄을 먼저 읽어 실제 수용량을 확인한다.

**5. RTX 5060 Ti (Blackwell, sm_120) 커널 가용성은 별도 선행 확인 대상**
vLLM 0.11.0 이미지가 sm_120 커널을 포함하는지 **미확인**이다. 포함하지 않으면 attention backend가 느린 경로로 떨어져 모든 TTFT가 부풀 수 있고, 그러면 위 15개 가설이 전부 오염된다. 그래서 H01보다 먼저 아래를 한 번 실행할 것을 권한다(가설이 아니라 전제 조건 확인):
`docker exec local-llm-vllm python -c "import torch;print(torch.cuda.get_device_capability(), torch.cuda.get_arch_list())"`

**6. H11은 우리 버전에서 실행 불가일 수 있다**
`VLLM_WSL2_ENABLE_PIN_MEMORY`는 E035의 실측이 **v0.30.0** 기준이다. 0.11.0에 이 변수가 있는지는 **미확인**이다. 없으면 H11은 "실행 불가"로 기록하고 넘어간다. 대체 판별은 torch profiler로 `cudaStreamSynchronize` 횟수만 세는 것(`16회/step` 이상이면 WSL2 복사 경로가 살아 있다는 정황).

**7. H01의 도구가 우리 이미지에 없을 수 있다**
`vllm bench serve` 하위명령은 후기 버전 CLI다(E026이 `vllm bench startup`을 언급). 0.11.0에서는 `python -m vllm.benchmarks.benchmark_serving` 형태일 가능성이 높지만 **미확인**이다. 둘 다 실패하면 컨테이너 안에서 `aiohttp`나 `urllib`로 8동시 요청을 직접 쏘는 30줄 스크립트로 대체한다(이때도 `infra/`는 읽기만 한다).

**8. 모든 실험은 `infra/docker-compose.yml`을 고치지 않고 한다**
`docker run`으로 포인트 18002/18003에 별도 컨테이너를 띄우는 방식만 쓴다. 베이스라인 컨테이너(`local-llm-vllm`, :18000)는 그대로 두고 비교 대상으로 삼는다.

---

## 실패·역효과

각 개입이 무엇을 깨뜨리는지 먼저 적는다. 이 절을 읽지 않고 표만 실행하면 baseline을 잃는다.

**1. H07(`--enforce-eager` 제거) — 가장 위험한 개입**
- VRAM이 늘어난다. E026이 *"Skips both compilation and CUDA-graph capture"* 라고 한 것은 곧 켜면 capture 버퍼가 필요하다는 뜻이다. 16GB에서 5×32k KV(8.75 GiB)와 공존이 안 될 가능성이 높다.
- 실패 모드: 시작 단계 OOM, 또는 시작은 되지만 `--max-num-seqs`가 실질 2~3으로 줄어 5동시 측정이 불가능해진다.
- 완화: `--max-model-len 8192 --max-num-seqs 2`로 먼저 켜 보고, 값이 바뀌는지부터 확인한다. 값이 안 바뀌면 32k로 올릴 이유가 없다.
- 역효과: 개선폭이 decode에만 있고 TTFT는 그대로일 수 있다. 그 경우 "H07 기각"이 아니라 "H07은 TTFT 무관, 처리량만 개선"으로 기록해야 한다(두 지표를 분리해서 본다).

**2. H06(prefix cache 끄기) — 처리량을 직접 나쁘게 만든다**
- 현재 hit 98.3%를 버리는 실험이다. 24k 프롬프트에서 prefill이 매번 다시 돌면 5동시 24k 합산 27.31 tok/s(CANON TP-06, 실측)가 더 떨어질 수 있다.
- 그래서 H06은 **TTFT만 보고 판정하고, 처리량은 판정에 쓰지 않는다**. 처리량 악화는 예상된 부작용이지 반증 신호가 아니다.
- 실패 모드: 캐시를 끄면 KV 블록 재사용이 사라져 H09의 preemption이 늘고, TTFT 변화가 preemption 때문에 가려진다. H09를 먼저 하거나, H06 측정 중 preemption 카운터를 같이 본다. [E034]

**3. H08(예산 8192/32768) — ITL을 나쁘게 만든다**
- E026: *"Smaller values (e.g., 2048) achieve better ITL because there are fewer prefills slowing down decodes."* 즉 지금의 2048은 ITL을 위해 선택된 값이다. 예산을 올리면 TTFT는 좋아져도 체감 스트리밍이 나빠질 수 있다.
- 부작용이 이득보다 클 수 있으므로, H08은 "TTFT와 ITL을 동시에 기록"하고 둘의 교환비를 보고한다. 한쪽만 보고 채택하면 안 된다.
- 실패 모드: 32768 예산은 prefill KV peak를 키워 E026의 preemption 경고(*"not enough KV cache space"*)를 유발한다.

**4. H05(vCPU 증설) — 측정이 아니라 환경 변경이다**
- Docker Desktop 재시작이 필요하고, 그러면 엔진 콜드 스타트가 다시 돈다(compose healthcheck `start_period: 300s`, `infra/docker-compose.yml:58`). 콜드 스타트 직후 측정값은 H14·H10과 섞인다.
- 역효과: Windows 호스트 메모리를 잠식해 H15(스왑)를 새로 유발할 수 있다. vCPU를 올린 뒤에는 H15를 반드시 재측정한다.

**5. H12(통계 끄기) — 진단 도구를 잃는다**
- E026: preemption 누적 카운터는 `disable_log_stats=False`일 때만 로그에 나온다. H12를 하는 동안 H09의 증거가 사라진다.
- 순서 제약: **H09 → H12** 순으로 한다. 반대로 하면 H09를 다시 해야 한다.

**6. H03(측정 방식 교정) — 기존 baseline과 비교 불가**
- TTFT 21,300 ms(CANON L-06, 실측) · 단일 60 tok/s(CANON TP-01, 인용) · 5동시 합산 59.2 tok/s(CANON TP-08, 미측정/문서 인용) · 5동시 24k 합산 27.31 tok/s(CANON TP-06, 실측)라는 baseline은 측정 방식이 확정되기 전 값이다. H03이 "측정 오류였다"로 판정되면 **baseline 전체를 재측정**해야 하고, 그 전까지 다른 가설의 개선폭(%)은 의미가 없다.
- 그래서 H03은 H01과 함께 **1단계**에서 끝내야 한다. 2단계 이후 실험의 %는 H03 확정 후의 새 baseline 대비로 계산한다. [E033]

**7. 공통 — 반복 측정과 열 상태**
- Windows 데스크톱 GPU는 클럭·온도 상태가 실행마다 달라진다(H10). 각 arm은 **최소 3회, 교대 순서(A,B,A,B)** 로 돌리고 중앙값을 쓴다. E035의 실측도 *"runs alternated"* 방식을 쓴다.
- 첫 요청은 항상 버린다. E036이 *first 5.69 s → second 0.96 s → third 0.50 s* 를 기록했고, 우리 관측은 1회차 21,416 ms, 2·3회차 90/114 ms(CANON L-01)이므로 최소 3회 워밍업 후 측정한다.

**8. 실행하지 말아야 할 것**
- `infra/docker-compose.yml`·`.env` 수정(쓰기 범위 밖). 모든 변형은 `docker run` 오버라이드로만.
- `--gpu-memory-utilization`을 1.0으로 올리는 실험. Windows 데스크톱이 GPU 메모리를 선점하면 E035 사례처럼 호스트가 2.5GB를 잡고 있어 OOM이 난다.

---

## 출처

접근일은 모두 2026-11-28. 인용은 원문 그대로.

### E026
- 유형: 공식 문서 (vLLM)
- 제목: Optimization and Tuning
- 저자/소유자: vLLM project (vllm-project)
- 게시일/커밋: 페이지 하단 표기 `November 12, 2026`
- 접근일: 2026-11-28
- URL: https://docs.vllm.ai/en/stable/configuration/optimization/
- 인용: "Serve without CUDA graphs using `--enforce-eager`. Skips both compilation and CUDA-graph capture for the fastest possible startup, at the cost of steady-state decode performance."

### E027
- 유형: 공식 문서 (vLLM)
- 제목: Engine Arguments — `--enforce-eager`, `--enable-prefix-caching`, `--max-num-batched-tokens`
- 저자/소유자: vLLM project
- 게시일/커밋: 명시 없음
- 접근일: 2026-11-28
- URL: https://docs.vllm.ai/en/stable/configuration/engine_args/
- 인용: "NOTE: This disables both `torch.compile` and CUDA graphs, and is equivalent to setting `-cc.mode=none -cc.cudagraph_mode=none`."

### E028
- 유형: 공식 문서 (vLLM)
- 제목: CUDA Graphs (design)
- 저자/소유자: vLLM project
- 게시일/커밋: 명시 없음
- 접근일: 2026-11-28
- URL: https://docs.vllm.ai/en/stable/design/cuda_graphs/
- 인용: "`FULL_AND_PIECEWISE` — (default mode) full CUDA Graph for uniform decode, piecewise CUDA Graphs for others"

### E029
- 유형: 공식 문서 (vLLM)
- 제목: Automatic Prefix Caching (design)
- 저자/소유자: vLLM project
- 게시일/커밋: 명시 없음
- 접근일: 2026-11-28
- URL: https://docs.vllm.ai/en/stable/design/prefix_caching/
- 인용: "As of v0.11, the default hashing algorithm is `sha256`, which addresses collision risks."

### E030
- 유형: 공식 문서 (vLLM)
- 제목: Conserving Memory
- 저자/소유자: vLLM project
- 게시일/커밋: 명시 없음
- 접근일: 2026-11-28
- URL: https://docs.vllm.ai/en/latest/configuration/conserving_memory/
- 인용: "You can disable graph capturing completely via the `enforce_eager` flag"

### E031
- 유형: 논문 (arXiv, SOSP '23)
- 제목: Efficient Memory Management for Large Language Model Serving with PagedAttention
- 저자/소유자: Woosuk Kwon, Zhuohan Li, Siyuan Zhuang, Ying Sheng, Lianmin Zheng, Cody Hao Yu, Joseph E. Gonzalez, Hao Zhang, Ion Stoica
- 게시일/커밋: 2023-09-12 (arXiv 제출), DOI 10.1145/3600006.3613165
- 접근일: 2026-11-28
- URL: https://arxiv.org/abs/2309.06180
- 인용: "we propose PagedAttention, an attention algorithm inspired by the classical virtual memory and paging techniques in operating systems"

### E032
- 유형: 논문 (arXiv, OSDI '24)
- 제목: Taming Throughput-Latency Tradeoff in LLM Inference with Sarathi-Serve
- 저자/소유자: Amey Agrawal, Nitin Kedia, Ashish Panwar, Jayashree Mohan, Nipun Kwatra
- 게시일/커밋: 2024-06-17
- 접근일: 2026-11-28
- URL: https://arxiv.org/abs/2403.02310
- 인용: "Smaller values (e.g., 2048) achieve better ITL because there are fewer prefills slowing down decodes." — 해당 문장은 E026에 있고, 논문 쪽 대응 구절은 "if a prefill sequence is split into N chunks, then the first chunk's KV-cache is loaded N-1 times"

### E033
- 유형: 논문 (arXiv, OSDI '24)
- 제목: DistServe: Disaggregating Prefill and Decoding for Goodput-optimized Large Language Model Serving
- 저자/소유자: Yinmin Zhong, Shengyu Liu, Junda Chen, Jianbo Hu, Yibo Zhu, Xuanzhe Liu, Xin Jin, Hao Zhang
- 게시일/커밋: 2024-01-18
- 접근일: 2026-11-28
- URL: https://arxiv.org/abs/2401.09670
- 인용: "The overall request latency equals TTFT plus TPOT times the number of generated tokens in the decoding phase."

### E034
- 유형: GitHub issue (vllm-project/vllm)
- 제목: [Bug]: vllm 0.8.3 abnormal TTFT (too long) in the first serving
- 저자/소유자: spacecat2002 (vllm-project/vllm)
- 게시일/커밋: issue #16858, 개시 2025-04-18, 종료 2025-04-21
- 접근일: 2026-11-28
- URL: https://github.com/vllm-project/vllm/issues/16858
- 인용: "是因为开了prefix cache，关了就好了" (prefix cache를 켜서 그랬고, 끄니 해결됐다)

### E035
- 유형: GitHub issue (vllm-project/vllm)
- 제목: [Performance]: WSL2: `VLLM_WSL2_ENABLE_PIN_MEMORY=1` makes the default V2 runner ~12% faster per decode step
- 저자/소유자: joynerwk03 (vllm-project/vllm)
- 게시일/커밋: issue #58849, 개시 2026-09-26
- 접근일: 2026-11-28
- URL: https://github.com/vllm-project/vllm/issues/58849
- 인용: "PyTorch finishes each blocking host-to-device copy with `cudaStreamSynchronize`, so preparing step N+1 waits for step N to finish, 16 times per step."

### E036
- 유형: GitHub issue (vllm-project/vllm)
- 제목: [Bug]: Performance Analysis: Significant Latency on First Inference due to Engine Warm-up (torch.compile & Graph Capture)
- 저자/소유자: Flink-ddd (vllm-project/vllm)
- 게시일/커밋: issue #23787, 개시 2025-08-28
- 접근일: 2026-11-28
- URL: https://github.com/vllm-project/vllm/issues/23787
- 인용: "torch.compile takes 2.05 s in total" — 첫 프롬프트 5.69 s, 둘째 0.96 s, 셋째 0.50 s 표와 함께

### E037
- 유형: GitHub issue (vllm-project/vllm)
- 제목: [RFC]: vLLM-compile (minus cudagraphs) warm-start time should be close to zero
- 저자/소유자: zou3519 (vllm-project/vllm)
- 게시일/커밋: issue #20402, 개시 2025-07-02
- 접근일: 2026-11-28
- URL: https://github.com/vllm-project/vllm/issues/20402
- 인용: "In the warm start, compilation (ignoring cudagraphs) took 25 out of 132 seconds, almost 20% of the time."

### E038
- 유형: GitHub issue (vllm-project/vllm)
- 제목: [Performance]: TTFT
- 저자/소유자: handsome-chips (vllm-project/vllm)
- 게시일/커밋: issue #22161, 개시 2025-08-04, closed as not planned
- 접근일: 2026-11-28
- URL: https://github.com/vllm-project/vllm/issues/22161
- 인용: "the initial HTTP/HTTPS connection establishment process may introduce latency ranging from a few milliseconds to tens of milliseconds"

### E039
- 유형: GitHub issue (서드파티 repo)
- 제목: Engine core stalls on the first large chunked-prefill after boot (WSL2, KVarN + DFlash2)
- 저자/소유자: ApatheticMioz (syv-ai/HyperQwen)
- 게시일/커밋: issue #48, 개시 2026-08-29, 종료 2026-09-02
- 접근일: 2026-11-28
- URL: https://github.com/syv-ai/HyperQwen/issues/48
- 인용: "The stall was Triton/CuTeDSL JIT compilation inside the first serving request, not a scheduler or engine-core deadlock."

### E040
- 유형: GitHub PR (vllm-project/vllm)
- 제목: [Bug Fix] Allow pinned memory for WSL2
- 저자/소유자: vllm-project/vllm contributors
- 게시일/커밋: PR #41496
- 접근일: 2026-11-28
- URL: https://github.com/vllm-project/vllm/pull/41496
- 인용: "Therefore WSL's current restriction for pinned memory is preventing the use of `--cpu-offload-gb` in conjunction with cuda graph."

### E041
- 유형: HF model card (config.json)
- 제목: Qwen/Qwen2.5-7B-Instruct-AWQ — config.json
- 저자/소유자: Qwen (Alibaba)
- 게시일/커밋: main 브랜치 raw, 커밋 해시 명시 없음
- 접근일: 2026-11-28
- URL: https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-AWQ/raw/main/config.json
- 인용: `"num_hidden_layers": 28, "num_key_value_heads": 4, "num_attention_heads": 28, "hidden_size": 3584, "max_position_embeddings": 32768`

### E042
- 유형: GitHub issue (vllm-project/vllm)
- 제목: [Bug]: torch.compile startup time logging not correct
- 저자/소유자: zou3519 (vllm-project/vllm)
- 게시일/커밋: issue #27815, 개시 2025-10-30
- 접근일: 2026-11-28
- URL: https://github.com/vllm-project/vllm/issues/27815
- 인용: "Compiling a graph for dynamic shape takes 41.40 s" / "torch.compile takes 47.72 s in total"

### E043
- 유형: GitHub issue (서드파티 repo)
- 제목: [BUG]: Persistent vLLM cache not reused for torch.compile, causing slow startup
- 저자/소유자: treydock (ai-dynamo/dynamo)
- 게시일/커밋: issue #10695, 개시 2026-06-13
- 접근일: 2026-11-28
- URL: https://github.com/ai-dynamo/dynamo/issues/10695
- 인용: "torch.compile took 22.56 s in total" — 캐시 미재사용으로 매 기동 재컴파일

### E044
- 유형: GitHub repo
- 제목: microsoft/sarathi-serve
- 저자/소유자: Microsoft (microsoft)
- 게시일/커밋: 명시 없음 (README 기준 연구 프로토타입)
- 접근일: 2026-11-28
- URL: https://github.com/microsoft/sarathi-serve/
- 인용: "originally started as a fork of the vLLM project. Sarathi-Serve is a research prototype"

### E045
- 유형: 공식 문서 (vLLM API reference)
- 제목: scheduler — `max_num_batched_tokens`
- 저자/소유자: vLLM project
- 게시일/커밋: 명시 없음
- 접근일: 2026-11-28
- URL: https://docs.vllm.ai/en/stable/api/vllm/config/scheduler/
- 인용: "Maximum number of tokens that can be processed in a single iteration."

---

## 정정 이력

| 날짜 | 이전값 → 새값 | 근거 |
|---|---|---|
| 2026-11-28 | 제목/제약 1 "TTFT 21.3초 고정 현상·길이 독립 고정 항(계수≈0)" → "콜드+prefill 두 성분"으로 재작성. 웜 TTFT 739/3,048/6,354 ms(2,039/8,039/16,039토큰), 기울기 0.4 ms/토큰 = prefill 2,500~2,760 tok/s | CANON L-04·TP-04, JOURNAL:186-193 |
| 2026-11-28 | "3회 연속 동일 주장" → "21,416 / 90 / 114 ms (1회차 콜드, 2·3회차 웜)" | CANON L-01, JOURNAL:170 |
| 2026-11-28 | 유휴 의존 항 추가: 유휴 직후 21,426 / 5초 126 / 35초 253 / 125초 21,259 ms (임계 35~90초) | CANON L-07, JOURNAL:173-182 |
| 2026-11-28 | 제약 2 "큐 대기 없음 주장" → "미확인(단일 2k TTFT 미측정, 2k×5 21,445 ms와 직접 비교 불가)" | CANON L-03·TP-03 |
| 2026-11-28 | 제약 4 "단일 60 vs 5동시 59.2 → 배칭 이득 0" → "정의가 달라 직접 비교 불가". 60=TP-01 인용, 59.2=TP-08 미측정, 5동시 24k=27.31·2k=28.89 실측 | CANON TP-01·TP-06·TP-07·TP-08 |
| 2026-11-28 | 본문 baseline 59.2/60/29.6~34.9 정의 라벨 추가(위와 동일 ID) | CANON §1 |
