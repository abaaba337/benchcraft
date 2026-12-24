# AGENTS.md — dependency

## Scope

External tools for building tasks and running checks, and the pinned upstream rules.

## Route Map

| Path | Content |
| --- | --- |
| `AGENTS.md` | This file |
| `fetch_upstream.sh` | Fetches the pinned TB-Science rules; `--with-tasks` also fetches the published tasks, which the similarity check needs (4.2 GB) |
| `upstream/` | The fetched rules (contributing guide, `rubrics/`, `ci_checks/`, `tools/`, `.github/`), not committed |

## Rules

### Setup

Run from the repository root. Only steps 1 and 2 are needed to start; the rest depends on the stage.

1. `python3 --version` must give 3.11 or later: the scripts read TOML with the standard library.
2. `dependency/fetch_upstream.sh` fetches the rules (15 MB). Add `--with-tasks` before the similarity check (4.2 GB, a few minutes).
3. Install uv, then harbor with the command in the table under "Tools". uv downloads Python 3.12 for harbor if it is missing. If `harbor` is not found afterwards, run `uv tool update-shell` and open a new terminal.
4. Start Docker. In WSL with Docker Desktop, turn on the integration for the distribution under Settings > Resources > WSL Integration.
5. Check:

   ```bash
   python3 skill/10-submit-task/scripts/test_sandbox.py   # no harbor, Docker or model needed
   harbor --version                                       # 0.30.0
   docker info                                            # fails if the engine is not running
   ```

### Tools

| Tool | Use | Version | Installation |
| --- | --- | --- | --- |
| Python | Runs the scripts and the workbench | 3.11 or later | By the user |
| git | Fetches the rules; clones and pushes in the workbench | Open | By the user |
| TB-Science rules | Standards, check scripts, templates | Commit `fc419fe` (2026-12-24) | `dependency/fetch_upstream.sh` |
| Agent CLI: `claude`, `codex` or `agy` | Works on tasks in the workbench; one is enough | Open | By the user, who also signs in |
| Docker | Runs the task environment and the verifier in containers | Open | By the user, from the [official page](https://docs.docker.com/get-started/get-docker/) |
| uv | Installs harbor, and fetches scikit-learn for the similarity check | Open | By the user, from the [official page](https://docs.astral.sh/uv/getting-started/installation/) |
| harbor | Creates task skeletons, runs reference solutions and models, reviews tasks | 0.30.0, the version upstream's workflows install | `uv tool install --python 3.12 harbor==0.30.0` |

### Versions

1. The upstream rules are pinned to one commit. The full hash is only in `fetch_upstream.sh`; this file gives the short hash and the date.
2. To upgrade: compare the contributing guide, the rubrics, the review workflows and the red-team brief first, then update the affected skills, and change the pinned commit last.
3. Do not edit files in `upstream/`.
4. Credentials such as model keys and tokens belong in environment variables or `.env`, and are never committed.
