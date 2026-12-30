"""Shows how often each retriever finds the right section. Use these numbers in RESEARCH.md."""
import json
import sys
import time

from assistant.chunker import split_sections
from assistant.dense import HybridIndex
from assistant.qa import load_handbook
from assistant.retriever import Index

path = sys.argv[1] if len(sys.argv) > 1 else "data/sample_qa.json"
with open(path, encoding="utf-8") as file:
    questions = [q for q in json.load(file) if q["section"]]

index = HybridIndex(split_sections(load_handbook()))
methods = {
    "BM25": lambda q: Index.search(index, q),
    "Embeddings": index.dense_search,
    "Hybrid": index.fused_search,
    "Hybrid + reranker": index.search,
}

print(f"{len(questions)} answerable questions")
for name, search in methods.items():
    start = time.perf_counter()
    results = [[s.number for s in search(index.expand(q["question"]))] for q in questions]
    seconds = (time.perf_counter() - start) / len(questions)
    first = sum(q["section"] == r[0] for q, r in zip(questions, results))
    top4 = sum(q["section"] in r for q, r in zip(questions, results))
    print(f"{name:18} top-1: {first}  top-4: {top4}  {seconds:.2f}s per question")