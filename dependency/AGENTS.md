# AGENTS.md — dependency

## Scope

External tools for building tasks and running checks, and the pinned upstream rules.

## Route Map

| Path | Content |
| --- | --- |
| `AGENTS.md` | This file |
| `fetch_upstream.sh` | Fetches the pinned TB-Science rules; `--with-tasks` also fetches the merged tasks |
| `upstream/` | The fetched rules (contributing guide, `rubrics/`, `ci_checks/`, `tools/`, `.github/`), not committed |

## Rules

### Tools

| Tool | Use | Version | Installation |
| --- | --- | --- | --- |
| TB-Science rules | Standards, check scripts, templates | Commit `fc419fe` (2026-12-24) | `dependency/fetch_upstream.sh` |
| Docker | Runs the task environment and the verifier in containers | Open | By the user |
| uv | Installs harbor | Open | By the user |
| harbor | Creates task skeletons, runs reference solutions and models, reviews tasks | Open; the latest on PyPI is 0.31.0 | `uv tool install harbor` |

### Versions

1. The upstream rules are pinned to one commit. The full hash is only in `fetch_upstream.sh`; this file gives the short hash and the date.
2. To upgrade: compare the contributing guide, the rubrics and the PR template first, then update the affected skills, and change the pinned commit last.
3. Do not edit files in `upstream/`.
4. Credentials such as model keys and tokens belong in environment variables or `.env`, and are never committed.
