import math
import re
from collections import Counter
from typing import NamedTuple

# Common BM25 defaults. Tune only against an evaluation set.
K1 = 1.2  # how quickly repeating a word stops adding to the score
B = 0.75  # how much line length matters, from 0 to 1


class Match(NamedTuple):
    path: str
    line_number: int
    line: str


class RankedMatch(NamedTuple):
    score: float
    match: Match


def search(path: str, text: str, query: str) -> list[Match]:
    """Return every line of text that contains query exactly, with its source."""
    if not query:
        raise ValueError("query must not be empty")
    # splitlines() also splits on characters editors don't count as new lines,
    # which would shift the line numbers we cite.
    return [
        Match(path, number, line)
        for number, line in enumerate(text.split("\n"), start=1)
        if query in line
    ]


def tokenize(text: str) -> list[str]:
    """Return the lowercase runs of letters or digits in text, in order."""
    return re.findall(r"[a-z0-9]+", text.lower())


def rank(path: str, text: str, question: str) -> list[RankedMatch]:
    """Return lines sharing words with question, best first, scored with BM25.

    Each shared word adds its idf, ln(N / df), times a factor that grows with
    repetition (up to K1 + 1) and shrinks as the line gets longer than average.
    """
    question_words = set(tokenize(question))
    if not question_words:
        raise ValueError("question must contain at least one word")
    lines = [
        (Match(path, number, line), Counter(words))
        for number, line in enumerate(text.split("\n"), start=1)
        if (words := tokenize(line))
    ]
    if not lines:
        return []
    df = Counter(word for _, counts in lines for word in counts)
    average_length = sum(counts.total() for _, counts in lines) / len(lines)

    def score(counts: Counter[str], shared: set[str]) -> float:
        norm = 1 - B + B * counts.total() / average_length
        # fsum gives the same total in any order, so equal lines tie exactly.
        return math.fsum(
            math.log(len(lines) / df[word])
            * counts[word]
            * (K1 + 1)
            / (counts[word] + K1 * norm)
            for word in shared
        )

    ranked = [
        RankedMatch(score(counts, shared), match)
        for match, counts in lines
        if (shared := question_words & counts.keys())
    ]
    return sorted(ranked, key=lambda r: r.score, reverse=True)
