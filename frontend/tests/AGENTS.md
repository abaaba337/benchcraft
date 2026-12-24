# AGENTS.md — tests

## Scope

Automated tests of the workbench. They work in a temporary copy of the parts they need, with stand-ins for the agents, harbor and the review sandbox, and push only to local bare repositories. They cost nothing and need no network.

## Route Map

| Path | Content |
| --- | --- |
| `AGENTS.md` | This file |
| `__init__.py`, `helpers.py` | Package marker; temporary repository, stand-in commands, HTTP and WebSocket clients |
| `test_security.py` | Token, Host, Origin, and paths that try to leave the workspace |
| `test_tasks.py` | Import, workspace, gate state, first prompt |
| `test_sessions.py` | Terminals and agent detection |
| `test_submit.py` | Checks, review, conditions for commit and push |
| `test_page.py` | Texts, vendored files, no outside resources |

## Rules

1. No test calls a real agent, a paid model or a remote repository.
2. Stop every process a test starts.
