"""BM25 keyword search over handbook sections."""
import math
import re
from collections import Counter

from .chunker import Section, short_forms

STOPWORDS = set(
    "a an and are am at be by can could do does for from get give has have how i if in is it many "
    "may me much my of on or our per should the there this to we what when where which who will "
    "with you your long".split()
)
K1, B = 1.5, 0.75  # standard BM25 settings
TITLE_WEIGHT = 2


def tokenize(text: str) -> list[str]:
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [stem(w) for w in words if w not in STOPWORDS]


def stem(word: str) -> str:
    """Only strips plurals: 'leaves' -> 'leave'."""
    if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word


class Index:
    def __init__(self, sections: list[Section]):
        self.short_forms = short_forms(sections)
        self.sections = [s for s in sections if s.status == "current"]
        self.counts = [Counter(self._words(s)) for s in self.sections]
        self.average = sum(sum(c.values()) for c in self.counts) / len(self.sections)
        self.found_in = Counter(word for c in self.counts for word in c)

    def expand(self, question: str) -> str:
        """'How much EL?' -> 'How much EL (earned leave)?'"""
        for short, full in self.short_forms.items():
            pattern = rf"(?<!\w){re.escape(short)}(?!\w)"
            question = re.sub(pattern, lambda m: f"{m[0]} ({full})", question, flags=re.IGNORECASE)
        return question

    @staticmethod
    def _words(section: Section) -> list[str]:
        heading = f"{section.chapter} {section.title}"
        return tokenize(heading) * TITLE_WEIGHT + tokenize(section.text)

    def idf(self, word: str) -> float:
        """Rare words count for more than common ones."""
        n = self.found_in[word]
        return math.log(1 + (len(self.sections) - n + 0.5) / (n + 0.5))

    def _score(self, words: list[str], counts: Counter) -> float:
        length = K1 * (1 - B + B * sum(counts.values()) / self.average)
        return sum(self.idf(w) * counts[w] * (K1 + 1) / (counts[w] + length) for w in words)

    def search(self, question: str, top: int = 4) -> list[Section]:
        words = tokenize(question)
        scored = [(self._score(words, c), i) for i, c in enumerate(self.counts)]
        best = sorted(scored, reverse=True)[:top]
        return [self.sections[i] for score, i in best if score > 0]