"""Hybrid search: BM25 + embeddings, merged, then reranked by a cross-encoder."""
from functools import lru_cache

import numpy as np

from .chunker import Section
from .retriever import Index

EMBED_MODEL = "BAAI/bge-small-en-v1.5"
RERANK_MODEL = "Xenova/ms-marco-MiniLM-L-6-v2"
CANDIDATES = 20
RRF_K = 60  # standard Reciprocal Rank Fusion constant


@lru_cache(maxsize=1)
def embedder():
    from fastembed import TextEmbedding
    return TextEmbedding(EMBED_MODEL)


@lru_cache(maxsize=1)
def reranker():
    from fastembed.rerank.cross_encoder import TextCrossEncoder
    return TextCrossEncoder(RERANK_MODEL)


def document(section: Section) -> str:
    return f"{section.chapter} > {section.title}\n{section.text}"


def fuse(*rankings: list[Section]) -> list[Section]:
    """Reciprocal Rank Fusion: a section ranked high in either list rises to the top."""
    scores, found = {}, {}
    for ranking in rankings:
        for rank, section in enumerate(ranking, start=1):
            scores[section.number] = scores.get(section.number, 0) + 1 / (RRF_K + rank)
            found[section.number] = section
    return [found[n] for n in sorted(scores, key=scores.get, reverse=True)]


class DenseIndex(Index):
    """What the app uses. Index already drops superseded sections."""

    def __init__(self, sections: list[Section]):
        super().__init__(sections)
        self.vectors = np.array(list(embedder().passage_embed([document(s) for s in self.sections])))

    def dense_search(self, question: str, top: int = 4) -> list[Section]:
        vector = next(iter(embedder().query_embed(question)))
        best = np.argsort(self.vectors @ vector)[::-1][:top]
        return [self.sections[i] for i in best]

    def search(self, question: str, top: int = 4) -> list[Section]:
        return self.dense_search(question, top)


class HybridIndex(DenseIndex):
    """Only compare.py uses this, to measure BM25 + embeddings + reranker."""

    def __init__(self, sections: list[Section]):
        super().__init__(sections)
        reranker()  # load before compare.py starts timing

    def fused_search(self, question: str, top: int = 4) -> list[Section]:
        keyword = Index.search(self, question, CANDIDATES)
        return fuse(keyword, self.dense_search(question, CANDIDATES))[:top]

    def search(self, question: str, top: int = 4) -> list[Section]:
        candidates = self.fused_search(question, CANDIDATES)
        scores = list(reranker().rerank(question, [document(s) for s in candidates]))
        best = sorted(range(len(candidates)), key=lambda i: scores[i], reverse=True)[:top]
        return [candidates[i] for i in best]