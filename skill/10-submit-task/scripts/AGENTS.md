# AGENTS.md — scripts

## Scope

The review sandbox. It needs Python 3.11 or later; the later stages need Docker and harbor.

## Route Map

| Path | Content |
| --- | --- |
| `AGENTS.md` | This file |
| `sandbox.py` | Runs the stages, keeps their results per package version, and gives the verdict |
| `test_sandbox.py` | Tests with a stand-in for harbor; no model is called |
