# Orca (OSDI '22) 스냅샷

- URL: https://www.usenix.org/conference/osdi22/presentation/yu
- venue: 16th USENIX Symposium on Operating Systems Design and Implementation (OSDI 22), 2022-07, Carlsbad, CA
- pages: 521–538
- ISBN: 978-1-939133-28-1
- 저자: Gyeong-In Yu, Joo Seong Jeong (Seoul National University); Geon-Woo Kim (FriendliAI and SNU); Soojeong Kim (FriendliAI); Byung-Gon Chun (FriendliAI and SNU)
- fetch일: 2026-12-02 (KST)
- 주의: Orca 는 arXiv 에 없다. `arXiv:2207.05221` 은 다른 논문("Language Models (Mostly) Know What They Know")이므로 인용하면 안 된다.

## Abstract 발췌 (verbatim, USENIX 페이지)

> In this paper, we propose iteration-level scheduling, a new scheduling mechanism that schedules execution at the granularity of iteration (instead of request) where the scheduler invokes the execution engine to run only a single iteration of the model on the batch.

> In addition, to apply batching and iteration-level scheduling to a Transformer model at the same time, we suggest selective batching, which applies batching only to a selected set of operations.

> Our evaluation on a GPT-3 175B model shows that ORCA can significantly outperform NVIDIA FasterTransformer in terms of both latency and throughput: 36:9× throughput improvement at the same level of latency.

- 페이지 원문의 `36:9×` 는 PDF 추출 표기다. 본문 문서에서는 "36.9× (페이지 표기 `36:9×`)" 로 적고, 원문 표기를 함께 남긴다.

## BibTeX

```bibtex
@inproceedings {280922,
  author = {Gyeong-In Yu and Joo Seong Jeong and Geon-Woo Kim and Soojeong Kim and Byung-Gon Chun},
  title = {Orca: A Distributed Serving System for {Transformer-Based} Generative Models},
  booktitle = {16th USENIX Symposium on Operating Systems Design and Implementation (OSDI 22)},
  year = {2022},
  pages = {521--538},
  publisher = {USENIX Association},
  month = jul
}
```
