# 외부 저장소 메타 스냅샷 (E-repos)

- fetch일: 2026-12-02 (KST)
- 방법: GitHub REST API `GET /repos/{owner}/{repo}` 와 `GET /repos/{owner}/{repo}/commits?per_page=1`.
- 저장 파일: `{owner}__{repo}.meta.json`, `{owner}__{repo}.commit.json` (같은 폴더).
- 주의: `commit sha` 는 fetch 시점 **default branch head** 다. vLLM 만 예외로 `v0.11.0` 태그 고정값을 `../META.json` 에서 함께 쓴다.
- 라이선스 값은 GitHub API `license.spdx_id` 그대로다. TensorRT-LLM 은 GitHub 가 `NOASSERTION` 으로 반환한다(저장소 LICENSE 파일에 추가 조항이 있어 자동 식별 실패).

## 1. 요약표

| 저장소 | default branch | 최신 commit SHA | commit 날짜(UTC) | license(API) | stars | open issues | pushed_at(UTC) |
|---|---|---|---|---|---|---|---|
| vllm-project/vllm | main | `16463f0f386fe6260fb6c0c037f28f687c8a122b` | 2026-12-02T06:22:14Z | Apache-2.0 | 98000 | 11609 | 2026-12-02T06:24:51Z |
| sgl-project/sglang | main | `dd78cb222d12ab5e62bc5bf19769662777967dff` | 2026-12-02T06:53:47Z | Apache-2.0 | 39279 | 7633 | 2026-12-02T06:53:48Z |
| NVIDIA/TensorRT-LLM | main | `eb2c37eb653d65a549f2638b32651551ba206aff` | 2026-12-02T05:33:31Z | NOASSERTION | 15175 | 2060 | 2026-12-02T06:53:44Z |
| InternLM/lmdeploy | main | `00dbc4199caae42b1d1e5185154728311e2791aa` | 2026-12-02T06:43:43Z | Apache-2.0 | 8167 | 696 | 2026-12-02T06:43:44Z |
| ggml-org/llama.cpp | master | `58bd04a058809625c626f84ca2b0158481fa8006` | 2026-12-02T06:29:25Z | MIT | 136980 | 2741 | 2026-12-02T06:29:26Z |
| LMCache/LMCache | dev | `e3ef45f38134cba663052fb02d7a30d3883d85a5` | 2026-12-02T05:06:08Z | Apache-2.0 | 12550 | 1013 | 2026-12-02T05:06:09Z |
| kvcache-ai/Mooncake | main | `e5bdbbc54e99ab89ce97695f61539900a3c1717e` | 2026-12-02T06:06:51Z | Apache-2.0 | 7176 | 1181 | 2026-12-02T06:06:52Z |
| flashinfer-ai/flashinfer | main | `7e4fb7f359347283670380fcd6b6d01a6d33f3cf` | 2026-12-02T06:38:30Z | Apache-2.0 | 7050 | 1705 | 2026-12-02T06:38:31Z |

## 2. vLLM v0.11.0 고정값

`../META.json`:

- repo: `vllm-project/vllm`
- tag: `v0.11.0`
- sha: `b8b302cde434df8c9289a2b465406b47ebab1c2d`
- commit_date: `2025-10-10T18:15:45Z`

따라서 본 리서치의 vLLM 기준은 위 태그이고, 위 요약표의 main head 는 **delta 확인용**이다.

## 3. 저장소 설명(API `description`)

| 저장소 | description (원문) |
|---|---|
| vllm-project/vllm | A high-throughput and memory-efficient inference and serving engine for LLMs |
| sgl-project/sglang | SGLang is a high-performance serving framework for large language models and multimodal models. |
| NVIDIA/TensorRT-LLM | TensorRT LLM provides users with an easy-to-use Python API to define Large Language Models (LLMs) and supports state-of-the-art optimizations to perform inference efficiently on NVIDIA GPUs. |
| InternLM/lmdeploy | LMDeploy is a toolkit for compressing, deploying, and serving LLMs. |
| ggml-org/llama.cpp | LLM inference in C/C++ |
| LMCache/LMCache | LMCache: Supercharge Your LLM with the Fastest KV Cache Layer |
| kvcache-ai/Mooncake | Mooncake is the serving platform for Kimi, a leading LLM service provided by Moonshot AI. |
| flashinfer-ai/flashinfer | FlashInfer: Kernel Library for LLM Serving |

## 4. 원본 URL

- https://github.com/vllm-project/vllm
- https://github.com/sgl-project/sglang
- https://github.com/NVIDIA/TensorRT-LLM
- https://github.com/InternLM/lmdeploy
- https://github.com/ggml-org/llama.cpp
- https://github.com/LMCache/LMCache
- https://github.com/kvcache-ai/Mooncake
- https://github.com/flashinfer-ai/flashinfer
