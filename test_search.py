import math

import pytest

from search import Match, rank, search, tokenize

APP = """\
from fastapi import FastAPI

app = FastAPI(title="knowledge-rag")


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok"}
"""


def test_returns_each_matching_line_with_its_source():
    assert search("app.py", APP, "healthz") == [
        Match("app.py", 6, '@app.get("/healthz")'),
        Match("app.py", 7, "def healthz() -> dict[str, str]:"),
    ]


def test_misses_evidence_that_uses_different_words():
    assert search("app.py", APP, "running") == []


def test_rejects_empty_query():
    with pytest.raises(ValueError):
        search("app.py", APP, "")


COMMANDS = """\
run the tests

run the server
run the linter
run mypy to type check
"""


def test_tokenize_lowercases_and_splits_on_punctuation():
    assert tokenize('@app.get("/Healthz")') == {"app", "get", "healthz"}


def test_rare_word_outranks_common_word():
    results = rank("commands.txt", COMMANDS, "How do I run the type checker?")
    # Every line shares "run". Line 5 adds "type" (1 of 4 lines), the others
    # add "the" (3 of 4 lines). The blank line isn't counted.
    assert [r.match.line_number for r in results] == [5, 1, 3, 4]
    assert results[0].score == pytest.approx(math.log(4 / 1))
    assert results[1].score == pytest.approx(math.log(4 / 3))


def test_ties_keep_file_order():
    results = rank("app.py", APP, "Which URL path checks that my app is running?")
    assert [r.match.line_number for r in results] == [3, 6]
    assert results[0].score == results[1].score


def test_rank_returns_nothing_without_shared_words():
    assert rank("app.py", APP, "database") == []


def test_rank_rejects_question_without_words():
    with pytest.raises(ValueError):
        rank("app.py", APP, "?!")
