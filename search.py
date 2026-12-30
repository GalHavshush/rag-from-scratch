import math
import re
from collections import Counter
from typing import NamedTuple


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


def tokenize(text: str) -> set[str]:
    """Return the distinct lowercase runs of letters or digits in text."""
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def rank(path: str, text: str, question: str) -> list[RankedMatch]:
    """Return lines sharing words with question, best first.

    A line scores the sum of ln(N / df) over the shared words, where N is the
    number of lines with words and df is how many of them contain the word.
    """
    question_words = tokenize(question)
    if not question_words:
        raise ValueError("question must contain at least one word")
    lines = [
        (Match(path, number, line), words)
        for number, line in enumerate(text.split("\n"), start=1)
        if (words := tokenize(line))
    ]
    df = Counter(word for _, words in lines for word in words)
    # fsum gives the same total in any order, so equal lines tie exactly.
    ranked = [
        RankedMatch(math.fsum(math.log(len(lines) / df[w]) for w in shared), match)
        for match, words in lines
        if (shared := question_words & words)
    ]
    return sorted(ranked, key=lambda r: r.score, reverse=True)
