<div align="center">

# Flow2Bench: Turn your research into benchmark tasks for AI agents

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/flow2bench-wide-dark.svg">
  <img src="assets/flow2bench-wide-light.svg" width="480" alt="Flow2Bench logo">
</picture>

[![How it works](https://img.shields.io/badge/HOW_IT_WORKS-1E293B?style=flat-square)](#how-it-works) [![Status: early development](https://img.shields.io/badge/EARLY_DEVELOPMENT-10B981?style=flat-square)](#status)

**English** | [简体中文](README.zh-CN.md)

</div>

## Goals

The purpose of Flow2Bench is to help advance **recursive self-improvement (RSI)**: models that build benchmarks hard enough to show what models cannot do yet.

**Build.** Flow2Bench gives an agent one skill for each stage of building a benchmark task, from finding the problem to the finished package. An agent can work through all stages alone, or together with a researcher who brings the problem and the expertise.

**Evaluate.** Two questions decide how good a task is. Does it pass our review sandbox, which replays the review pipeline of [Terminal-Bench-Science](https://github.com/harbor-framework/terminal-bench-science), an established benchmark of real research work? And does it defeat other agents, or even the author's own sub-agents, when authors and solvers are strictly isolated from each other?

## How it works

This is the process for building a task with Flow2Bench. An agent can do every stage; you can step in at any point.

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/workflow-en-dark.svg">
  <img src="assets/workflow-en-light.svg" width="640" alt="Your research, then five steps: find a task, shape the proposal, build the task, test and refine, submit to the sandbox. Building and testing repeat until every check passes.">
</picture>

| Stage | What happens | Skills |
| --- | --- | --- |
| Find a task | Finds problems in papers, code and data that are hard and can be checked by a program | `01-find-task` |
| Shape the proposal | Tries a small version and judges the idea against the proposal criteria | `02-shape-proposal` |
| Build the task | Builds the environment, the instruction, the reference solution and the verifier | `03-build-environment`, `04-write-instruction`, `05-build-solution`, `06-build-verifier` |
| Test and refine | Runs all checks, attacks the task, measures its difficulty and makes it harder | `07-run-checks`, `08-attack-task`, `09-measure-difficulty` |
| Submit to the sandbox | Replays the review pipeline of Terminal-Bench-Science; accepted tasks join our benchmark | `10-submit-task`, `11-review-task` |

</div>

## Getting started

Flow2Bench runs on Linux, macOS and Windows with WSL 2. On Windows, do everything inside WSL.

**1. Check what you need**

| Tool | Needed for |
| --- | --- |
| [Git](https://git-scm.com/downloads) and [Python](https://www.python.org/downloads/) 3.11 or later | Everything |
| An agent: [Claude Code](https://code.claude.com/docs/en/setup), [Codex](https://learn.chatgpt.com/docs/codex/cli) or [Antigravity](https://antigravity.google/docs/cli/install) | Building tasks; install one and sign in with your own account |
| [uv](https://docs.astral.sh/uv/getting-started/installation/) | Installing Harbor and checking similarity to published tasks |
| [Harbor](https://pypi.org/project/harbor/0.30.0/) 0.30.0 and [Docker](https://docs.docker.com/get-started/get-docker/) | Running tasks in containers; you can add them later |

With Docker Desktop on Windows, also turn on [WSL integration](https://docs.docker.com/desktop/features/wsl/).

**2. Download Flow2Bench and the pinned Terminal-Bench-Science rules**

```bash
git clone https://github.com/abaaba337/flow2bench.git
cd flow2bench
git config core.hooksPath .githooks   # refuses direct pushes to main
dependency/fetch_upstream.sh
```

The rules take about 15 MB. The similarity check also needs the published tasks, 4.2 GB in total. Add them at any time:

```bash
dependency/fetch_upstream.sh --with-tasks
```

**3. Install Harbor**

```bash
uv tool install --python 3.12 harbor==0.30.0
```

**4. Start the workbench**

```bash
frontend/workbench
```

Open the address it prints in your browser. Do not share it: it gives full access to your account on this computer. The workbench runs until you press Ctrl+C.

**5. Check the setup**

Run these in the `flow2bench` folder, in a second terminal:

```bash
python3 skill/10-submit-task/scripts/test_sandbox.py   # ends with OK
harbor --version                                       # prints 0.30.0
docker info                                            # shows a Server section without errors
```

The first command tests the review sandbox with stand-ins, so it needs neither Harbor nor Docker and costs nothing. In the workbench, the step Test also shows which tools are missing.

Working with an agent uses your plan or credit with its provider. Reviews, model runs and attacks call models as well, need credentials for their providers and can cost much more. Agree on a budget first.

## Working together

Everyone builds on their own branch, and `main` changes only through pull requests, which need one approval. Without write access, [fork](https://github.com/abaaba337/flow2bench/fork) the repository and open the pull request from your fork.

```bash
git fetch origin
git switch -c <your-github-login>/<task-name> origin/main
# work, commit, then:
git push -u origin HEAD
gh pr create --base main
```

Task packages stay on your computer or in your own private repository. Git ignores them here, so that no branch gives a solution away.

## Layout

| Folder | Content |
| --- | --- |
| `frontend/` | User interface |
| `skill/` | One core skill for the process, and one skill for each stage |
| `dependency/` | Tools and pinned upstream rules |
| `benchmark/` | Benchmark cases developed with Flow2Bench |

## Status

Early development. The skills are written: `00-tbs-development` holds the process that every task must follow, ten more cover its stages, and `11-review-task` holds the standards of the reviewers, learned from the comments of people who review for Terminal-Bench-Science. Neither the skills nor the review sandbox have been tried on a complete task yet.

This is an independent project and is not affiliated with the Terminal-Bench-Science team.
