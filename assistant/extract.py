"""Backup used only when no model is reachable: quote the best-matching line."""
import re

from .chunker import Section
from .retriever import Index, tokenize

MIN_COVERAGE = 0.6  # share of the question's (weighted) words the section must contain


def lines_of(section: Section) -> list[str]:
    """Sentences, plus table rows rewritten as 'Header: value; ...'."""
    lines, header = [], []
    for raw in section.text.splitlines():
        if not raw.startswith("|"):
            header = []
            lines += [s for s in re.split(r"(?<=\.)\s+", raw) if s]
            continue
        cells = [c.strip() for c in raw.strip("|").split("|")]
        if not header:
            header = cells
        elif set(raw) - set("|-: "):
            lines.append("; ".join(f"{h}: {c}" for h, c in zip(header, cells)))
    return lines


def coverage(index: Index, question: str, section: Section) -> float:
    words = set(tokenize(question))
    present = set(tokenize(f"{section.chapter} {section.title} {section.text}"))
    total = sum(index.idf(w) for w in words)
    return sum(index.idf(w) for w in words & present) / total if total else 0.0


def best_line(index: Index, question: str, section: Section) -> str | None:
    if coverage(index, question, section) < MIN_COVERAGE:
        return None
    words = set(tokenize(question))

    def score(line: str) -> tuple:
        shared = words & set(tokenize(line))
        return sum(index.idf(w) for w in shared), bool(re.search(r"\d", line))

    return max(lines_of(section), key=score)