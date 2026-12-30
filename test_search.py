import pytest

from search import Match, search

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
