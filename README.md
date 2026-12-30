# RAG from scratch

A Python project exploring retrieval-augmented generation (RAG) for questions about code.

The goal is to find relevant lines in a repository, use them to answer a question, and cite the exact files and line numbers. When the evidence is insufficient, the tool should say so.

## First milestone

Search a few lines of text for an exact phrase and return each match with its file name and line number. This will give us a simple way to test what the search finds and what it misses.

This is `search` in `search.py`.

## Second milestone

Accept a whole question. `rank` scores each line by the words it shares with the question, giving rare words more weight, and returns the best lines first. It doesn't yet match different forms of a word, and it favors long lines.

## Tests

Run the tests with [uv](https://docs.astral.sh/uv/):

```bash
uvx pytest
```
