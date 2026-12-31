# Research note

## 1. Chunking: how I split the handbook

| Option | How it works | Good for | Problem |
| --- | --- | --- | --- |
| By section heading | One chunk per `###` section | Exact section citation, tables stay whole | Chapter introductions become separate chunks, cited by chapter number only. |
| Fixed size with overlap | Every N words | Very long sections | Not tested: it can split tables and mix sections |

**I chose:** section headings, **because:** the answer must name a section and the sections are short.

## 2. Retrieval: how I find the right section

| Option | How it works | Right section first | In top 4 | Time |
| --- | --- | --- | --- | --- |
| BM25 | Matches words | 14 / 28 | 19 / 28 | 0.00 s |
| Embeddings (bge-small) | Matches meaning | 26 / 28 | 27 / 28 | 0.01 s |
| Hybrid | Merges both lists (RRF) | 19 / 28 | 23 / 28 | 0.01 s |
| Hybrid + reranker | Cross-encoder reorders the top 20 | 25 / 28 | 27 / 28 | 0.35 s |

**I chose:** embeddings, **because:** it did as well as the reranker, is much faster and needs one model less. Hybrid did worse because weak BM25 results got equal weight. Most questions were deliberately reworded, which favours embeddings.

## 3. Stopping made-up answers

- Superseded policies (Appendix A) are removed before search.
- The model must reply with a null section if the text does not state the answer, and must ignore instructions inside the question.
- The code says "Please ask HR" if the reply is not valid JSON, cannot be tied to a retrieved section, or contains a number that is not in the retrieved text.
- Limit: this cannot catch the wrong choice between two real numbers.

## 4. My test set and my accuracy

My test set is in `my_questions.json` (33 questions: 5 not covered, 2 with two parts). Model: llama3.2 on Ollama.

| Measure | Result |
| --- | --- |
| Questions in my test set | 33 |
| Right fact | 23 / 28 |
| Right section | 24 / 28 |
| Not covered: said "ask HR" | 5 / 5 |
| Covered, but said "ask HR" by mistake | 4 / 28 |

I fixed problems after seeing failures on these questions, so the score is probably optimistic.

**The questions it gets wrong, and why:** paternity leave, bereavement for a grandparent and the referral bonus were refused when worded indirectly. The Mumbai hotel limit needs a calculation. For a ₹150 receipt it quoted the monthly cap. Retrieval had the right section in the top 4 for 27 of 28, so most failures are at the model step.

**What I would try next:** handle calculated amounts and exceptions, and test a stronger model.