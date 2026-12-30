from typing import NamedTuple


class Match(NamedTuple):
    path: str
    line_number: int
    line: str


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
