# RAG from scratch

A Python project exploring retrieval-augmented generation (RAG) for questions about code.

The goal is to find relevant lines in a repository, use them to answer a question, and cite the exact files and line numbers. When the evidence is insufficient, the tool should say so.

## First milestone

Search a few lines of text for an exact phrase and return each match with its file name and line number. This will give us a simple way to test what the search finds and what it misses.

This lives in `search.py`. Run its tests with [uv](https://docs.astral.sh/uv/):

```bash
uvx pytest
```
