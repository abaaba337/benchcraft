# AGENTS.md — server

## Scope

The local server behind the page, in Python with the standard library only.

## Route Map

| Path | Content |
| --- | --- |
| `AGENTS.md` | This file |
| `__init__.py`, `__main__.py` | Package marker; command line and start-up |
| `app.py` | HTTP and WebSocket entry, with the token, Host and Origin checks |
| `websocket.py` | WebSocket protocol |
| `sessions.py`, `pty_child.py` | Terminal sessions; the small program that gives a command its own terminal |
| `process.py` | Running short commands |
| `paths.py` | Where things are in the repository, including the core skill |
| `errors.py` | Refusals with a code that the page translates |
| `files.py` | Browsing and editing inside a workspace |
| `tasks.py` | Workspaces, project import, gate state, the agent's first prompt |
| `agents.py` | The three agent CLIs: detection, sign-in state, start commands |
| `checks.py` | Test runs and the tools they need |
| `review.py` | The review sandbox |
| `publish.py` | Clone, diff, commit and push of the user's repository |

## Rules

1. **A page that can open a terminal can run anything**, so the entry stays closed:
   - Listen on 127.0.0.1 only.
   - Every request needs a matching Host, and Origin must be our own when the browser sends it. A WebSocket always needs Origin.
   - Everything under `/api/` needs the token of this start. It is never put in a cookie.
2. **Commands are argument lists**, never shell strings. A value from the page must not be able to become an option.
3. **Files stay inside the workspace**: open paths component by component without following links, as `files.py` does. Imported projects are read-only.
4. **Costly runs go through a plan**: the page gets the exact command first, and starts it with a single-use id and a confirmation.
5. **Only exit statuses of sign-in checks are used**. Their output is discarded.
6. **Errors for the user** are raised as `Refused(code)`, and the text is `error.<code>` in the page's text file.
7. When an agent CLI changes, check its official documentation, linked in `agents.py`, before changing a command.
