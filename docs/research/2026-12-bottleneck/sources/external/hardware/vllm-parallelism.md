# vLLM tensor parallel 문서 스냅샷

- fetch일: 2026-12-02 (KST)
- 목적: TP=2 요구사항의 1차 근거.
- 주의: vLLM 기준은 **v0.11.0**. `v0.11.0/serving/distributed_serving.html` 은 404 였다. v0.11.0 `engine_args` 페이지와 stable `parallelism_scaling` 페이지를 함께 쓰고, stable 은 delta 로 표기한다.
- 실행 금지: 서버 기동/벤치마크 없음.

## 1. v0.11.0 engine args (기준)

- URL: https://docs.vllm.ai/en/v0.11.0/configuration/engine_args.html

발췌(verbatim):

- `--tensor-parallel-size`, `-tp` — "Number of tensor parallel groups." / "Default: `1`"
- `--distributed-executor-backend` — "Backend to use for distributed model workers, either "ray" or "mp" (multiprocessing)."
- "If the product of pipeline_parallel_size and tensor_parallel_size is less than or equal to the number of GPUs available, "mp" will be used to keep processing on a single host."

## 2. stable parallelism_scaling (delta)

- URL: https://docs.vllm.ai/en/stable/serving/parallelism_scaling/
- 버전: stable (2026-12-02 fetch). v0.11.0 이후 문서일 수 있으므로 **delta** 로만 쓴다.

발췌(verbatim):

- "if the GPUs on the node do not have NVLINK interconnect (e.g. L40S), leverage pipeline parallelism instead of tensor parallelism for higher throughput and lower communication overhead."
- "The implementation includes Megatron-LM's tensor parallel algorithm."
- "For multi-GPU inference, set `tensor_parallel_size` in the `LLM` class to the desired GPU count."

## 3. 우리 환경에 대한 의미

- TP=2 는 `--tensor-parallel-size 2` 로 켠다. 단일 노드면 기본 backend 는 `mp` 다(위 조건 충족 시).
- RTX 5060 Ti 는 NVLink 가 **없다**(`nvidia-rtx-5060-family.html:12015-12017`). stable 문서는 NVLink 가 없으면 TP 대신 PP 를 권한다. 이 문장은 v0.11.0 이후 문서이므로 v0.11.0 에 그대로 적용된다고 단정하지 않는다.
- 따라서 "TP=2 = 2배" 가 아니라 "GPU 2장에 가중치/KV를 나누지만 PCIe 통신 비용이 붙는다" 로 적는다.
