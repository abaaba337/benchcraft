# AGENTS.md — frontend

## Scope

The workbench: a local web page that takes a user through the whole process without an IDE. Its four steps are import a project, develop the benchmark task, test it, and submit it. The user's own agent CLI (Claude Code, Codex or Antigravity) runs in a terminal inside the page.

A Python server from the standard library serves a page of plain JavaScript modules. There is no build step and nothing to install besides Python 3.11 or later and git. It runs on Linux, macOS and WSL. Native Windows has no pseudo-terminals for Python and is not supported.

## Route Map

| Path | Content |
| --- | --- |
| `AGENTS.md` | This file |
| `workbench` | Start command |
| [`server/`](server/AGENTS.md) | Local server: files, gate state, terminals, checks, review, commit and push |
| [`web/`](web/AGENTS.md) | The page |
| [`tests/`](tests/AGENTS.md) | Automated tests |

## Rules

1. **The interface only handles interaction**: criteria, process and checks live in the skills. The interface calls their scripts and shows the results. Gate names and stage names are read from their output, not written into the code.
2. **Do not limit the agent**: the interface does not say which part of a task a person or a model has to write.
3. **Written for researchers new to benchmarks**: use scientific terms, and explain an evaluation term when it first appears.
4. **Research stays private**: the user's papers, code, hidden data and reference solutions go nowhere except the user's machine, the model service they chose and the repository they push to. There is no telemetry, and the page loads nothing from other hosts.
5. **No credentials**: the workbench does not read, store or pass on any. Agents, git and harbor sign in on their own, in a terminal the user sees.
6. **The user decides what costs money or leaves the machine**: a paid run and a push each need a click on a dialog that shows the exact command or address. There is no force push. A package is never committed to this repository.
7. **Four steps only**: do not add features outside them.
8. **Commands**, from the repository root:

   ```sh
   frontend/workbench            # Prints the address to open; --port 0 takes any free port
   cd frontend && python3 -m unittest
   ```

   Run the tests after every change. After a change to the page, also look at it in a browser: wide and narrow, light and dark.
