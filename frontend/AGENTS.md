# AGENTS.md — frontend

## Scope

The user interface. It takes a researcher step by step from their own results to a benchmark task that is ready to submit. There is no code yet.

## Route Map

| Path | Content |
| --- | --- |
| `AGENTS.md` | This file |

## Rules

1. **The interface only handles interaction**: criteria, process and checks live in the skills. The interface calls them and does not reimplement them.
2. **Blank editors for what people must write**: users write `instruction.md` and `solve.sh` themselves. The interface shows review comments only, with no option to generate or rewrite the text.
3. **Written for researchers new to benchmarks**: ask questions in scientific terms, and explain an evaluation term when it first appears.
4. **Research stays private**: the user's papers, code, hidden data and reference solutions go nowhere except the user's machine and the model service they chose.
