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


def test_tokenize_lowercases_splits_on_punctuation_and_keeps_repeats():
    assert tokenize('@app.get("/app")') == ["app", "get", "app"]


def test_rare_word_outranks_common_word():
    results = rank("commands.txt", COMMANDS, "How do I run the type checker?")
    # Every line shares "run". Line 5 adds "type" (1 of 4 lines), the others
    # add "the" (3 of 4 lines).
    assert [r.match.line_number for r in results] == [5, 1, 3, 4]


def test_score_is_idf_for_one_use_in_an_average_length_line():
    results = rank("a.txt", "red car\nblue car", "red")
    assert results[0].score == pytest.approx(math.log(2))


def test_shorter_line_outranks_longer_line_with_same_words():
    results = rank("app.py", APP, "Which URL path checks that my app is running?")
    assert [r.match.line_number for r in results] == [6, 3]


def test_repetition_helps_with_diminishing_returns():
    # Equal lengths, so only the number of times "x" occurs differs.
    results = rank("a.txt", "x a b\nx x a\nx x x\na b c", "x")
    assert [r.match.line_number for r in results] == [3, 2, 1]
    three, two, one = [r.score for r in results]
    assert two - one > three - two


def test_ties_keep_file_order():
    results = rank("a.txt", "red car\nblue bus\nred bus", "red")
    assert [r.match.line_number for r in results] == [1, 3]
    assert results[0].score == results[1].score


def test_rank_returns_nothing_without_shared_words():
    assert rank("app.py", APP, "database") == []


def test_rank_rejects_question_without_words():
    with pytest.raises(ValueError):
        rank("app.py", APP, "?!")


def test_rank_handles_text_without_words():
    assert rank("empty.txt", "\n", "anything") == []
