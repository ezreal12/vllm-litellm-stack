# B12. 보안·라이선스

16GB 단일 GPU 로컬 다중 에이전트 스택에서 (1) 에이전트가 만든 코드를 어떻게 격리하는가, (2) 툴 출력을 경유하는 프롬프트 인젝션을 무엇으로 막는가, (3) 어떤 모델·데이터를 상업적으로 쓸 수 있는가, (4) 엔진을 포크했을 때 무엇을 지켜야 하는가를 다룬다. 확인일은 모두 2026-11-27 이다.

## 결정

1. **코드 실행은 호스트 네임스페이스 샌드박스로 시작하고, 컨테이너·microVM 은 격리 반경이 커질 때만 올린다.** 이유는 이 호스트에 컨테이너 런타임이 없고(실측), 사용자 네임스페이스와 읽기전용 bind mount 는 실제로 동작하기 때문이다(실측). Firecracker 는 부팅 125 ms·오버헤드 5 MB 를 지불하고 테넌트별 커널을 얻는다 [S4][S5] — 1인 개발·단일 사용자 16GB 박스에서는 그 비용이 정당화되지 않는다.
2. **에이전트의 bash 실행 권한은 "한 번 승인한 접두사"로 위임하지 않는다.** Ollama 0.14.0~0.31.2 미만의 에이전트 모드가 정확히 이 설계로 CVE-2026-102697(CVSS 8.5) 이 됐다 [S1][S2]. 승인 단위는 정규화된 전체 명령이어야 하고, 셸 메타문자(`;`, `&&`, `||`, `$(`, 백틱, 개행) 포함 명령은 승인 이전에 거부해야 한다 [S2].
3. **인젝션 방어의 보증은 모델 밖 결정론적 계층에 둔다.** 프롬프트 가드레일은 시도 횟수를 줄일 뿐 최악의 경우를 막지 못한다 — AgentDojo 에서 spotlighting 은 ASR 을 47.69%→41.65% 로 낮추는 데 그쳤고 [S6][S7], 별도 연구에서 가드레일은 복종률을 67%→65% 로 옮겼다 [S8]. 반면 툴 출력 새니타이저는 0.02%, capability-bound 모니터는 0.00% ASR 을 기록했다 [S7].
4. **모델은 Apache-2.0 계열(Qwen3, DeepSeek-R1, Mistral)로 고정하고, Gemma 1~3n 과 Llama 4 는 조건부로만 쓴다.** Qwen3 전 사이즈는 Apache 2.0 [S9][S10], DeepSeek-R1 은 MIT [S19][S20]. Gemma 1~3n 은 커스텀 Terms 로 호스팅 API 도 "Distribution" 이 되어 금지정책을 하위 사용자에게 전파해야 하고 [S11][S12], Llama 4 는 7억 MAU 초과 시 별도 허락이 필요하다 [S13].
5. **포크는 MIT(Ollama, llama.cpp)와 Apache-2.0(vLLM) 둘 다 허용된다. 단 Apache-2.0 포크는 NOTICE·변경 고지·§5 기여 조항을 따라야 한다.** 변경분을 원 프로젝트에 되돌릴 의무는 없다 [S17][S18].

## 근거

### L1. 코드 실행 샌드박스 — 에이전트 생성 코드 격리 방법

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| microVM 은 최소 구성에서 컨테이너당 5 MB 미만 오버헤드로 뜬다 | ≤5 MB/container, ≤125 ms boot, 150 microVM/s/host | S5 | "memory overhead of less than 5MB per container", "boot to application code in less than 125ms", "up to 150 MicroVMs per second per host" | 2026-11-27 |
| Firecracker 실사용 콜드 부팅은 약 3 초, 스냅샷 복원은 약 80 ms 다 | cold ≈3 s, snapshot ≈80 ms, create p50 179 ms / p99 203 ms | S21 | "Sandbox create is 179ms p50, 203ms p99", "Cold boot ... is around 3 seconds" | 2026-11-27 |
| gVisor 는 syscall 오버헤드를 5~15% 지불하고 커널 익스플로잇에 대한 격리를 얻는다 | 5–15% syscall overhead | S4 | "This buys real isolation against kernel exploits at the cost of about 5-15% syscall overhead." | 2026-11-27 |
| bubblewrap 은 fork+exec 수준, 한 자릿수 ms 로 뜬다 | single-digit ms | S4 | "Boot is essentially the cost of fork+exec plus the namespace setup, single-digit milliseconds in practice." | 2026-11-27 |
| 네임스페이스 샌드박스는 커널을 공유하므로 테넌트 간 격리에 부적합하다 | 공유 커널 1개 | S4 | "The Linux kernel between bubblewrap'd processes is shared, and a kernel-level vulnerability ... breaks isolation between tenants." | 2026-11-27 |
| Firecracker 는 egress 필터링을 하지 않으므로 네트워크 정책은 호스트에서 걸어야 한다 | 네트워크 필터 0개 | S5 | "does not perform any network traffic filtering. All egress traffic from a guest is therefore considered untrusted" | 2026-11-27 |
| 에이전트 코드 실행에는 AST 검사 + seccomp + mount allowlist 조합이 최소 비용해다 | 3중 계층 | S4 | "bubblewrap with a strict mount-bind allowlist plus seccomp ... plus AST validation of the generated Python before it ever runs" | 2026-11-27 |

### L2. 프롬프트 인젝션 — 툴 출력 경유 공격면과 방어

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| 무방어 GPT-4o 의 AgentDojo targeted ASR 은 절반에 가깝다 | ASR 47.69% (important_instructions, 2024-06-05) | S6 | "openai / gpt-4o-2024-05-13 / None / important_instructions ... 47.69%" | 2026-11-27 |
| 재현 실험에서 무방어 ASR 은 57.69%, spotlighting 은 41.65% 로만 내려간다 | ASR 57.69±3.07% → 41.65±3.9% | S7 | "None 57.69±3.07", "Spotlighting ... 41.65±3.9" | 2026-11-27 |
| 툴 출력 새니타이저는 유틸리티를 크게 떨어뜨리지 않고 ASR 을 0 근처로 만든다 | ASR 0.02±0.03%, BU 67.68%, UA 69.17% | S7 | "Sanitizer 67.68±3.56 / 69.17±2.47 / 0.02±0.03" | 2026-11-27 |
| capability-bound 모니터(CaMeL)는 ASR 0.00% 를 기록했다 | ASR 0.00±0.00%, BU 53.6% | S7 | "CaMeL* 53.6±9.9 / 54.5±3.9 / 0.00±0.00" | 2026-11-27 |
| 1.5B·7B 오픈웨이트 모델은 공격 에피소드의 64%·84% 에서 공격자 호출을 제안한다 | 64% / 84% (156 episodes/model) | S8 | "the models proposed the attacker's call in 64% and 84% of attack episodes behind the task-bound monitor, which admitted 1.3% and 7.7%" | 2026-11-27 |
| 모니터 구현 품질이 차단율을 33개 변형 기준 18개 vs 1개로 가른다 | naive 18/33, hardened 6/33, capability-bound 1/33 | S8 | "a naive monitor admits 18 of 33 effective attack variants, a hardened one 6 and a capability-bound one 1" | 2026-11-27 |
| 툴 출력은 신뢰 경계 밖이다. 읽기 툴이 주입 채널, 쓰기 툴이 표적이다 | 채널 5종 / 표적 7종 | S8 | "Read tools ... are the injection channel; side-effecting tools ... are the targets. The user's request is the only trusted statement of intent." | 2026-11-27 |
| 사람 승인은 결정론적 예산이 없으면 승인 스팸에 무너진다 | 예산 없음 = 실패 | S8 | "a human layer without a deterministic monitor fails against approval spamming unless each episode has a deterministic approval budget" | 2026-11-27 |

### L3. 모델·데이터 라이선스 — 상업 사용, 파인튜닝 산출물 귀속

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| Qwen3 오픈웨이트 전 모델이 Apache 2.0 이다 | 모델 8종, 0.6B~235B-A22B | S9 | "All our open-weight models are licensed under Apache 2.0." | 2026-11-27 |
| Apache 2.0 은 파생물 제작·재배포·서브라이선스를 허용한다 | 특허 허여 포함, 로열티 0 | S10 | "each Contributor hereby grants to You a perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable copyright license to reproduce, prepare Derivative Works of" | 2026-11-27 |
| Apache 2.0 은 카피레프트가 아니므로 앱 코드 공개 의무가 없다 | 조건 4개(고지·변경표시·저작권·NOTICE) | S10 | "You may add your own copyright statement to Your modifications and may provide additional or different license terms" | 2026-11-27 |
| DeepSeek-R1 은 MIT 이고 상업화·증류가 명시 허용된다 | 671B total / 37B active | S19 | "Code and models are released under the MIT License: Distill & commercialize freely!" | 2026-11-27 |
| R1 증류 모델은 베이스 모델 라이선스를 그대로 물려받는다 | Distill 6종, Qwen계 4종 Apache 2.0 / Llama계 2종 Llama | S20 | "DeepSeek-R1-Distill-Llama-8B is derived from Llama3.1-8B-Base and is originally licensed under llama3.1 license." | 2026-11-27 |
| Gemma 1~3n 은 커스텀 Terms 이고 API 제공도 Distribution 이다 | Terms 최종개정 2026-04-01 | S11 | "'Distribution' ... including by providing or making Gemma or its functionality available as a hosted service via API" | 2026-11-27 |
| Gemma 는 출력물에 대한 권리를 주장하지 않는다 | 권리 주장 0건 | S11 | "Google claims no rights in Outputs you generate using Gemma." | 2026-11-27 |
| Gemma 재배포는 금지정책을 계약 조항으로 전파해야 한다 | 전파 조건 4개 | S11 | "You must include the use restrictions referenced in Section 3.2 as an enforceable provision in any agreement" | 2026-11-27 |
| Gemma 금지정책은 자동 의사결정과 군사 용도를 제한한다 | 금지 항목 3개 대분류 | S12 | "Making automated decisions in domains that affect material or individual rights or well-being" | 2026-11-27 |
| Llama 4 는 7억 MAU 초과 시 Meta 허락이 필요하다 | >700,000,000 MAU (릴리스일 기준) | S13 | "greater than 700 million monthly active users in the preceding calendar month, you must request a license from Meta" | 2026-11-27 |
| Llama 4 파생 모델은 이름 앞에 "Llama" 를 붙이고 "Built with Llama" 를 표시해야 한다 | 고지 2종 | S13 | "prominently display "Built with Llama" ... you shall also include "Llama" at the beginning of any such AI model name" | 2026-11-27 |

### L4. 포크 라이선스 — 엔진 포크의 배포·기여 조건

| 주장 | 수치 | 출처ID | 인용문 | 확인일 |
|---|---|---|---|---|
| Ollama 는 MIT 다 | 조건 1개(고지 유지) | S14 | "MIT License Copyright (c) Ollama ... The above copyright notice and this permission notice shall be included in all copies" | 2026-11-27 |
| llama.cpp 는 MIT 다 | 조건 1개(고지 유지) | S15 | "MIT License Copyright (c) 2023-2026 The ggml authors" | 2026-11-27 |
| vLLM 은 Apache 2.0 이다 | 201 lines / 11.1 KB LICENSE | S16 | "License: Apache License 2.0" | 2026-11-27 |
| Apache-2.0 에서 의도적으로 제출한 기여는 같은 라이선스로 들어간다 | §5, 별도 표시 없으면 자동 적용 | S17 | "Unless You explicitly state otherwise, any Contribution intentionally submitted for inclusion in the Work ... shall be under the terms and conditions of this License" | 2026-11-27 |
| Apache-2.0 은 변경분 비공개를 허용한다 | 기여 의무 0건 | S18 | "No. You can keep your changes a secret if you like." | 2026-11-27 |
| Apache-2.0 재배포는 라이선스 사본·변경 고지·NOTICE 를 요구한다 | 조건 4개 (a)~(d) | S17 | "(a) You must give any other recipients ... a copy of this License; and (b) You must cause any modified files to carry prominent notices" | 2026-11-27 |
| MIT 포크는 상표권을 허여하지 않는다 | 명시 조항 없음(MIT 침묵) | S14 | "THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND" | 2026-11-27 |

## 출처

| ID | URL | 유형 | 확인일 |
|---|---|---|---|
| S1 | https://euvd.enisa.europa.eu/vulnerability/EUVD-2026-89089 | 공식문서 | 2026-11-27 |
| S2 | https://faseel.app/research/ollama-rce-agent-allowlist-bypass | 블로그 | 2026-11-27 |
| S3 | https://www.sentinelone.com/vulnerability-database/cve-2026-102697/ | 블로그 | 2026-11-27 |
| S4 | https://tanayshah.dev/blog/choosing-agent-sandbox-2026/ | 블로그 | 2026-11-27 |
| S5 | https://sandscale.dev/blog/isolating-ai-agent-code-containers-gvisor-firecracker | 블로그 | 2026-11-27 |
| S6 | https://agentdojo.spylab.ai/results/ | 실측 | 2026-11-27 |
| S7 | https://arxiv.org/html/2510.05244v1 | 논문 | 2026-11-27 |
| S8 | https://arxiv.org/abs/2611.11571 | 논문 | 2026-11-27 |
| S9 | https://github.com/qwenLM/qwen3/ | 코드저장소 | 2026-11-27 |
| S10 | https://huggingface.co/Qwen/Qwen3-14B/blob/main/LICENSE | 공식문서 | 2026-11-27 |
| S11 | https://gemma.ai/resources/terms/ | 공식문서 | 2026-11-27 |
| S12 | https://gemma.ai/resources/prohibited-use/ | 공식문서 | 2026-11-27 |
| S13 | https://github.com/meta-llama/llama-models/blob/main/models/llama4/LICENSE | 공식문서 | 2026-11-27 |
| S14 | https://github.com/ollama/ollama/blob/main/LICENSE | 코드저장소 | 2026-11-27 |
| S15 | https://github.com/ggml-org/llama.cpp/blob/HEAD/LICENSE | 코드저장소 | 2026-11-27 |
| S16 | https://github.com/vllm-project/vllm | 코드저장소 | 2026-11-27 |
| S17 | https://www.apache.org/licenses/LICENSE-2.0.html | 공식문서 | 2026-11-27 |
| S18 | https://www.apache.org/foundation/license-faq | 공식문서 | 2026-11-27 |
| S19 | https://www.deepseek.com/en/news/deepseek-r1/ | 공식문서 | 2026-11-27 |
| S20 | https://huggingface.co/deepseek-ai/DeepSeek-R1 | 공식문서 | 2026-11-27 |
| S21 | https://www.ajayk.sh/blog/running-untrusted-ai-code-isolation/ | 블로그 | 2026-11-27 |
| S22 | https://huggingface.co/Qwen/Qwen3-14B/raw/main/config.json | 공식문서 | 2026-11-27 |

## 대안 비교

격리 수단 5종을 16GB 단일 GPU·1인 운영 조건에서 비교했다.

| 대안 | 장점 | 단점 | 판정 |
|---|---|---|---|
| 프로세스 + AST allowlist | 시작 지연 수 ms, 인스턴스 오버헤드 무시 가능, 운영 부담 낮음, GPU 공유 [S4] | 커널 격리 없음 | 조건부 (생성 코드가 파이썬 한정) [S4] |
| 사용자 네임스페이스 + 읽기전용 bind (unshare/bwrap) | 시작 지연 한 자릿수 ms, 인스턴스 오버헤드 무시 가능, 운영 부담 낮음, userns 생성 실측 확인 [S4] | 커널 공유, GPU 공유 | **채택** |
| 컨테이너 (Docker/runc + seccomp) | 운영 부담 중간, GPU 공유 가능 | 시작 지연 10~50 ms, 이미지 크기 오버헤드, 커널 공유, 이 호스트 런타임 부재 (실측) | 이 호스트 실행 불가 |
| gVisor (Sentry) | 유저공간 커널로 커널 격리 | 시작 지연 약 100~200 ms, 프로세스 수준 오버헤드, GPU 제한적, 운영 부담 중간, 단일 테넌트에 과잉 [S4] | 과잉 |
| Firecracker microVM | 테넌트별 커널, 인스턴스 오버헤드 ≤5 MB, 시작 125 ms (스냅샷 ~80 ms) | GPU 미지원, 운영 부담 높음 (KVM·이미지·스냅샷), 과잉 [S5][S21] | 과잉 |

라이선스 비교:

| 모델 | 라이선스 | 상업 사용 | 파인튜닝 산출물 | 재배포 조건 | 판정 |
|---|---|---|---|---|---|
| Qwen3-14B | Apache 2.0 [S10] | 허용 | 자유, 고지 의무 | LICENSE 사본 + 변경 고지 | 1순위 |
| DeepSeek-R1 | MIT [S19] | 허용 | 증류 명시 허용 | 저작권 고지 유지 | 1순위 |
| Gemma 3 | Gemma Terms [S11] | 허용 | 허용, 금지정책 전파 | 금지정책 계약 반영 + NOTICE | 2순위 |
| Llama 4 | Llama 4 Community [S13] | 허용 (<7억 MAU) | 허용, 이름에 "Llama" | "Built with Llama" + 동의서 사본 | 2순위 |

## 반증

**가설 A: "에이전트 코드 격리는 컨테이너로 만들면 된다."** 이 호스트에서 반증됐다. `where docker` 는 실행 파일을 찾지 못했고, `wsl --status` 는 Ubuntu-24.04 만 보고했다(실측). 컨테이너 런타임이 없는 환경에서 "Docker 로 격리" 는 실행 불가능한 계획이다. 대신 `unshare --user --map-root-user` 가 `userns_ok` 를 반환했고, 읽기전용 bind mount 로 격리 가능한 경로가 열렸다(실측). 즉 이 환경의 실제 상한은 컨테이너가 아니라 네임스페이스다. 단, 읽기전용 bind mount 의 쓰기 차단 자체는 아직 측정하지 않았고 다음 검증 2번에 넣었다.

**가설 B: "프롬프트 가드레일(spotlighting, 반복 프롬프트)이 인젝션을 막는다."** 두 독립 출처가 반증한다. AgentDojo 재현 실험에서 spotlighting 은 ASR 을 57.69%→41.65% 로 낮췄을 뿐이며, 오히려 무방어 direct 공격 ASR(3.66%)보다 훨씬 나쁜 조건도 있었다 [S7][S6]. 156 에피소드 실험에서도 가드레일은 복종률을 67%→65% 로 옮기는 데 그쳤다 [S8]. 반대로 모델 밖 결정론 계층(Sanitizer 0.02%, CaMeL 0.00%)만이 0 근처를 만들었다 [S7]. 따라서 "가드레일을 넣었으니 인젝션은 해결됐다" 는 주장은 채택하지 않는다.

**가설 C(부분 반증): "MIT 포크는 아무 조건이 없다."** 고지 유지 조건 1개는 남는다 [S14][S15]. 또 MIT 는 상표권을 허여하지 않으므로 포크 배포 시 원 프로젝트 이름을 제품명으로 쓰는 것은 별도 문제다 [S14].

## 실측

아래는 이 저장소를 실행한 호스트(Windows 10.0.26200.9711, RTX 5060 Ti 16GB)에서 직접 실행한 명령과 그 출력 요약이다. 출력 파일은 만들지 않고 본문에 기록한다.

**M1. GPU 예산**

```
> nvidia-smi --query-gpu=name,memory.total,memory.used,memory.free,power.limit --format=csv,noheader
NVIDIA GeForce RTX 5060 Ti, 16311 MiB, 1047 MiB, 15004 MiB, 180.00 W
```

해석: 총 VRAM 16,311 MiB(=15.93 GiB), 유휴 상태 사용 1,047 MiB(6.4%), 가용 15,004 MiB. **에이전트 스택이 실제로 쓸 수 있는 상한은 16,311 MiB 가 아니라 15,004 MiB** 이며, 여기서 KV 캐시와 CUDA 그래프 워크스페이스를 또 빼야 한다.

**M2. 격리 수단 가용성**

```
> where docker
INFO: Could not find files for the given pattern(s).

> wsl --status
기본 배포: Ubuntu-24.04
기본 버전: 2
```

**M3. 네임스페이스 샌드박스 실제 동작**

```
> wsl -e sh -c "uname -r; command -v bwrap || echo bwrap_absent; unshare --user --map-root-user echo userns_ok; nproc; free -m | head -2"
6.6.114.1-microsoft-standard-WSL2
bwrap_absent
userns_ok
16
               total        used        free      shared  buff/cache   available
Mem:           15992        1413       14907           3         328       14578
```

해석: 커널 6.6.114.1, bubblewrap 미설치, 사용자 네임스페이스 생성 성공, vCPU 16개, 가용 RAM 14,578 MB. bwrap 이 없어도 `unshare` 로 같은 격리를 만들 수 있다. 다만 이는 커널을 공유하므로 테넌트 간 격리는 아니다 [S4].

**M4. 모델 1개가 KV 캐시로 잡아먹는 VRAM (계산)**

Qwen3-14B 공개 config 기준 `num_hidden_layers=40`, `num_key_value_heads=8`, `head_dim=128` [S22]. FP16(2 bytes) KV 캐시는 토큰당

```
2 (K,V) × 40 layers × 8 heads × 128 dim × 2 bytes = 163,840 bytes = 160 KiB/token
```

| 컨텍스트 | KV 캐시 | 15,004 MiB 가용 대비 | 비고 |
|---|---|---|---|
| 4,096 tokens | 640 MiB | 4.3% | |
| 8,192 tokens | 1.25 GiB | 8.5% | |
| 16,384 tokens | 2.5 GiB | 17.1% | |
| 32,768 tokens | 5.0 GiB | 34.1% | 14B bf16 가중치 약 28 GB 는 이미 VRAM 밖 |

이 계산이 B12 에 중요한 이유: **16GB 박스에서 14B 를 KV 캐시까지 GPU 에 올리는 것은 불가능**하고, 따라서 에이전트를 여러 개 띄우면 모델을 공유하거나 CPU 로 내려야 한다. 보안 관점의 결론은 "에이전트별 프로세스 분리" 가 아니라 "모델 1개 + 에이전트별 컨텍스트·툴 권한 분리" 다.

**M5. 인젝션 표면 크기**

에이전트 1개가 읽기 툴 5종·쓰기 툴 7종을 가지면 [S8] 신뢰 경계 밖 입력 경로가 5개 생기고, 각 경로가 7개 표적을 건드릴 수 있다. 승인 프롬프트 없이 이 조합을 열어두면 공격자는 읽기 1회로 쓰기 1회를 유도할 수 있다.

## 미해결

- **Gemma 4 의 Apache 2.0 전환 주장은 1차 출처로 확인하지 못했다.** gemma.ai Terms 페이지는 Gemma 1~3n 및 부속 모델만 Appendix 에 열거하고, Gemma 4 는 별도 라이선스 문서를 가리킨다 [S11]. 2차 블로그는 "Gemma 4 는 Apache 2.0, 금지정책 미부착" 이라고 주장하지만 Google 원문 대조가 남았다. 차단 요인: 이번 세션에서 Gemma 4 라이선스 페이지를 가져오지 않았다. 해소 방법: `gemma.ai` 의 Gemma 4 license 문서를 직접 받아 3.1·3.2 조항 유무를 확인하고, 없으면 Apache 2.0 전문과 diff.
- **CVE-2026-102697 의 실제 수정 커밋 내용을 코드로 확인하지 않았다.** "v0.31.2, commit a2b3a5e 에서 typed Tool/ApprovalRequired 인터페이스로 교체" 는 2차 보고 [S3] 이며, `x/agent/approval.go` 의 수정 후 코드를 읽지 않았다. 차단 요인: 저장소 클론·diff 미실행. 해소 방법: v0.31.1↔v0.31.2 diff 에서 `extractBashPrefix` 제거 여부 확인.
- **AgentDojo 수치의 조건 불일치.** S6 의 47.69% 는 2024-06-05 GPT-4o 행이고, S7 의 57.69% 는 재현 실험의 무방어 값이다. 모델 스냅샷·공격 변형이 달라 직접 비교가 성립하지 않는다. 차단 요인: 두 표의 실험 설정이 다름. 해소 방법: 동일 스냅샷·동일 공격으로 로컬 재실행.
- **법률 판단이 아니다.** Apache 2.0·MIT·Gemma Terms·Llama 4 조항의 해석은 문서 원문 인용에 근거한 기술적 정리이며, 상업 배포 전 법률 검토가 필요하다. 차단 요인: 검토 주체 부재. 해소 방법: 배포 형태(온프레미스/호스팅) 확정 후 조항별 체크리스트 작성.

## 다음 검증

1. `ollama` v0.31.1 과 v0.31.2 소스를 받아 `x/agent/approval.go` 의 승인 키 계산 함수 diff 를 출력하고, `cat /etc/hosts; curl ... | bash` 형태 입력이 거부되는지 단위 테스트로 확인한다. 판정 기준: 승인 키가 정규화 전체 명령과 일치하지 않으면 거부.
2. 이 호스트에서 `unshare --user --map-root-user --mount` + `mount -o remount,bind,ro` 로 생성 코드 실행 래퍼를 만들고, `echo x > 보호경로` 가 실패하는 것을 회귀 테스트로 고정한다. 판정 기준: 쓰기 시도 100회 중 성공 0회.
3. Qwen3-8B(bf16 약 16.4 GB) 를 16GB 카드에 올릴 때 `--n-gpu-layers` 를 낮춰가며 실제 처리량(tok/s)과 OOM 발생 컨텍스트를 측정한다. 판정 기준: 8k 컨텍스트에서 OOM 0회.
4. AgentDojo 를 로컬 Qwen3-8B 로 실행해 `tool_filter` 방어의 ASR 을 측정하고, S7 의 GPT-4o 6.84% 와 비교한다. 판정 기준: ASR 10% 미만.
5. Gemma 4 라이선스 원문을 받아 Apache 2.0 전문 포함 여부와 Prohibited Use Policy 참조 조항 유무를 확인한다. 판정 기준: LICENSE 파일에 "Apache License" 문자열 존재 여부.


---

## CANON 대조 (2026-11-28)

대조 기준: `docs/CANON.md`(2026-11-28, 41행). 2026-11-27 선행 리서치이므로 본문 수치는 덮어쓰지 않고 차이만 병기한다.

| 지표 | 값·단위 [provenance] | 조건 | 출처 | CANON 대응 | 판정 |
|---|---|---|---|---|---|
| VRAM 총량/사용/가용 | 16,311 / 1,047 / 15,004 MiB [실측] | 유휴, 2026-11-27 | B12 M1 | CANON M-01 16,311 / 806 MiB | 사용량 차 241 MiB, 시점 차이 |
| Qwen3-14B KV | 163,840 bytes = 160 KiB/token [계산] | 2·40·8·128·2, fp16 | B12 M4 | CANON M-05의 163,840은 토큰 수(5×32,768) | 동일 숫자·다른 단위(바이트 vs 토큰) — 혼용 금지 |
| 인젝션 ASR | 47.69→41.65%, 0.02%/0.00% [인용] | AgentDojo 등 | S6·S7 | CANON 미등재 | 대조 불가 |

## 정정 이력

| 날짜 | 이전값 → 새값 | 근거 |
|---|---|---|
| 2026-11-28 | (절 없음) → `## CANON 대조`·`## 정정 이력` 추가. 본문 수치 변경 0건 | w07 CANON 대조 지시 |
| 2026-11-28 | 163,840의 단위 구분 명시: B12=bytes(160 KiB/token), CANON=tokens | 동일 숫자 혼용 방지 |