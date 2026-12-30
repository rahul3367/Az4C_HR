# Research note

## 1. Chunking: how I split the handbook

| Option | How it works | Good for | Problem |
| --- | --- | --- | --- |
| By section heading | One chunk per `###` section | Exact section citation, tables stay whole | Text directly under `##` headings is left out (repeated in sections in my handbook) |
| Fixed size with overlap | Every N words | Very long sections | Not tested: it can split tables and mix sections |

**I chose:** section headings, **because:** the answer must name a section and the sections are short.

## 2. Retrieval: how I find the right section

| Option | 7 sample questions (first / top 4) | 26 reworded (first / top 4) | Time per question |
| --- | --- | --- | --- |
| Keyword (BM25) | 7 / 7 | 12 / 17 | 0.00 s |
| Embeddings (bge-small) | 6 / 7 | 24 / 25 | 0.01 s |
| Hybrid (BM25 + embeddings, RRF) | 7 / 7 | 17 / 21 | 0.01 s |
| Hybrid + cross-encoder reranker | 7 / 7 | 23 / 25 | 0.31 s |

**I chose:** embeddings, **because:** over all 33 questions it tied with the reranker (30 first, 32 top 4), is faster and needs one model less. Hybrid did worse because weak BM25 results got equal weight. Most of the 26 questions were deliberately reworded, which favours embeddings.

## 3. Stopping made-up answers

- Superseded policies (Appendix A) are removed before search.
- The model must reply with a null section if the text does not state the answer, and must ignore instructions inside the question.
- The code says "Please ask HR" if the reply is not valid JSON, cannot be tied to a retrieved section, or contains a number that is not in the retrieved text.
- Limit: this cannot catch the wrong choice between two real numbers.

## 4. My test set and my accuracy

My test set is in `my_questions.json` (31 questions, 5 not covered). Model: llama3.2 on Ollama.

| Measure | Result |
| --- | --- |
| Questions in my test set | 31 |
| Right fact (covered questions) | 21 / 26 |
| Right section (covered questions) | 22 / 26 |
| Not covered: said "ask HR" | 5 / 5 |
| Covered, but said "ask HR" by mistake | 4 / 26 |

I fixed problems after seeing failures on these questions, so the score is probably optimistic.

**Wrong, and why:** paternity leave and referral bonus were refused (cause not checked). The grandparent exception was missed. The Mumbai hotel limit needs a 20% calculation. For a ₹150 receipt it quoted the monthly cap, not the ₹200 limit.

**What I would try next:** handle calculated amounts and exceptions, add two-part questions, test a stronger model.