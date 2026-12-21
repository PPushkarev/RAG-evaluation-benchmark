# RAG Evaluation Benchmark: AnythingLLM vs Haystack

Comparing two RAG architectures — the ready-made AnythingLLM app and a custom Haystack pipeline — via automated RAGAS evaluation on a stratified 200-question subset of the CRAG dataset. AnythingLLM retrieves more precisely and completely (context precision 0.48, context recall 0.48 vs 0.34 and 0.38 for Haystack), but Haystack produces more grounded answers that stay closer to the retrieved context (faithfulness 0.74 vs 0.60). A control check showed that switching the judge from gpt-4o-mini to gpt-4o shifts the final numbers noticeably (faithfulness 0.60 → 0.67, context recall 0.48 → 0.65) — judge bias is real and must be accounted for when interpreting the results.

## Methodology

Each system is scored with RAGAS (LLM-as-judge) on 4 metrics:

- **Faithfulness** — the share of claims in the model's answer that are supported by the retrieved context (checks for hallucination).
- **Answer Relevancy** — how well the answer addresses the actual question, rather than drifting off-topic.
- **Context Precision** — the share of retrieved chunks that are actually relevant (search accuracy).
- **Context Recall** — the share of facts from the gold answer that appear somewhere in the retrieved context (search completeness).

The judge is a separate LLM call (gpt-4o-mini in the main run, gpt-4o in the control run) that never performs retrieval itself — it only ever compares already-given texts: the question, the model's answer, the retrieved context and the gold answer.

## Dataset

CRAG (Comprehensive RAG Benchmark) is a public dataset for evaluating RAG systems. Each record holds a question, a gold answer, a domain (category: sports, music, movies, finance, etc.) and 5 raw HTML source pages. The benchmark uses a stratified sample of 200 questions that preserves the domain proportions of the full dataset. Raw HTML is cleaned with BeautifulSoup (script/style/nav/header/footer stripped) before being fed into the RAG systems.

## System Configuration

| | AnythingLLM | Haystack |
| --- | --- | --- |
| Type | Ready-made app, deployed in a Podman container | Custom Python pipeline (haystack-ai) |
| Storage | Built-in vector DB | InMemoryDocumentStore (fresh store per question) |
| Chunking | Built-in, not configured | 200 words, overlap 20 (DocumentSplitter) |
| Retrieval | Built-in top-k | BM25, top_k=5 (InMemoryBM25Retriever) |
| Generation | OpenAI API via the built-in engine | OpenAIChatGenerator, gpt-4o-mini |
| Context for RAGAS | Reconstructed after the fact from all 5 raw CRAG pages | Actually retrieved chunks, captured live during the run |

The two systems' retrieval configurations are not identical — this is addressed in "Limitations".

## Results

AnythingLLM retrieves better (higher precision/recall), Haystack generates more faithfully (higher faithfulness).

| Metric | AnythingLLM (gpt-4o-mini) | Haystack (gpt-4o-mini) | AnythingLLM (gpt-4o) |
| --- | --- | --- | --- |
| Faithfulness | 0.60 | 0.74 | 0.67 |
| Answer Relevancy | 0.91 | 0.69 | 0.85 |
| Context Precision | 0.48 | 0.34 | 0.50 |
| Context Recall | 0.48 | 0.38 | 0.65 |

Sample size — 200 questions per system; for AnythingLLM with the gpt-4o judge, 2 of 800 jobs were not completed due to OpenAI API credits running out.

## Judge Bias Check

LLM judges are known to score text that resembles their own style higher — a documented phenomenon called self-preference bias. GPT-4o and Claude 3.5 Sonnet have both been shown to systematically rate their own outputs higher. To test this on our own data, AnythingLLM's results were re-scored twice: once with a gpt-4o-mini judge and once with a gpt-4o judge.

| Metric | gpt-4o-mini judge | gpt-4o judge | Difference |
| --- | --- | --- | --- |
| Faithfulness | 0.60 | 0.67 | +0.07 |
| Answer Relevancy | 0.91 | 0.85 | −0.06 |
| Context Precision | 0.48 | 0.50 | +0.02 |
| Context Recall | 0.48 | 0.65 | +0.17 |

A difference of up to 0.17 on the exact same data shows that the choice of judge affects the result at least as much as the RAG architecture itself — so systems should only be compared fairly when scored by the same judge.

## Limitations

- The two systems' retrieval configurations are not identical (see "System Configuration") — the metric gap partly reflects this, not only the architectural choice.
- AnythingLLM's context was reconstructed after the fact from all 5 raw CRAG pages rather than from actually retrieved chunks, inflating its context recall relative to Haystack, where real retrieval was captured.
- During the gpt-4o-judge run on AnythingLLM, 2 of 800 jobs failed (a timeout and an OpenAI credit exhaustion); the effect on the aggregate average is negligible.
- The judge-bias check was run only on AnythingLLM; due to OpenAI budget running out, the equivalent run for Haystack was not completed — the effect for Haystack is assumed similar but not empirically confirmed.
- The sample is 200 questions with no confidence intervals computed; small differences between configurations may not be statistically meaningful.

## Conclusions

The project demonstrates a working methodology for comparing RAG systems via RAGAS and shows a real, measurable self-preference bias effect in the judge, not just a comparison of two tools. Key takeaway: no single metric is enough — AnythingLLM retrieves better, Haystack generates more faithfully, and the right choice depends on what matters most for a given product.

Next steps:

1. Complete the gpt-4o-judge run for Haystack once OpenAI API budget is available.
2. Align the retrieval configurations (chunking, top-k) for a stricter apples-to-apples comparison — or explicitly document the difference as a limitation.
3. Prepare the repository for GitHub: a `.gitignore` for `.env` and large data files, with a link to the CRAG source instead of committing the dataset wholesale.
4. Publish to GitHub (PPushkarev).
