---
name: 00-tbs-development
description: The core process for every benchmark task in this repository. It sets the order of the ten stages, one skill per stage, and the evidence that closes each one. The quality bar is Terminal-Bench-Science (TB-Science). Load it before any other skill whenever someone starts, builds, changes, tests or submits a benchmark task.
---

# Benchmark development process

Every benchmark task goes through ten gates, in order. Each gate has its own skill, which says what must hold and how to get there.

**Purpose and yardstick.** The purpose of this repository is to help advance recursive self-improvement (RSI): models that build hard, sound benchmarks for models. TB-Science is the yardstick: a task is good when it passes the review sandbox of gate 10, which replays the TB-Science pipeline on the rules in `dependency/upstream/`.

## The gates

| Gate | Skill | Closed when |
| --- | --- | --- |
| 1 | `01-find-task` | One candidate is chosen, with a diagnosis |
| 2 | `02-shape-proposal` | The proposal holds up against all seven criteria, with numbers from a small trial |
| 3 | `03-build-environment` | Both images build, and nothing leaks into the agent's image |
| 4 | `04-write-instruction` | An independent reader could solve the task from the text alone |
| 5 | `05-build-solution` | The reference solution passes, and a second method supports it |
| 6 | `06-build-verifier` | Correct methods pass and wrong ones fail, on every hidden case |
| 7 | `07-run-checks` | Static checks, reference run, empty run and rubric review are clean |
| 8 | `08-attack-task` | No way to pass without the science was left open |
| 9 | `09-measure-difficulty` | Strong models fail for scientific reasons, at the target rate |
| 10 | `10-submit-task` | The review sandbox accepts the task |

The reviewers of gate 10 judge by the skill `11-review-task`. Read its standards early: they say what experienced reviewers look for, and are cheaper to meet while the task is being built.

## Rules

1. **All gates, in order.** Do not start a gate while an earlier one is open. No gate can be waived.
2. **The agent may do every step.** It may choose the problem, write the proposal, the instruction, the reference solution and the verifier, and decide how to make the task harder. The user can take over or decide at any point.
3. **Authors do not judge their own work.** Give the reading, attacking and solving to fresh agents that see only what their role allows. A solver sees the agent's image and `instruction.md`, never the solution, the tests, the gate record or the author's conversation.
4. **Evidence, not claims.** Record the command, its result and where the output is. Never write that a run passed unless it was run and its output was read.
5. **Record who wrote what.** In the evidence of gates 2, 4, 5 and 6, state truthfully whether a person, a model or both wrote it, and name the model. Comparing models as benchmark authors depends on it.
6. **Agree on a budget.** Before the first run that costs money, agree with the user on a budget and the models. Within it, work on without asking again.
7. **Keep the task private.** The package, the hidden data and the gate record stay out of any public place and out of this repository's history, also after the task is accepted. A leaked task no longer measures anything.

## Starting a task

1. Run `dependency/fetch_upstream.sh` if `dependency/upstream/` is missing.
2. Work on your own branch, never on `main`: `git fetch origin && git switch -c <GitHub login>/<task-name> origin/main`. If the branch exists, switch to it.
3. Create the workspace `benchmark/<task-name>/` (ignored by git), and copy `templates/gates.md` into it as `gates.md`.
4. Put the task package in its own subfolder of the workspace, `benchmark/<task-name>/<task-name>/`. The gate record never goes inside the package.
5. At the start of a session, and before each new gate, run:

   ```bash
   python3 skill/00-tbs-development/scripts/gate.py benchmark/<task-name>/gates.md
   ```

   It names the open gate, and fails if a gate was closed out of order or without evidence.
6. Load the skill of the open gate. Close the gate only with the evidence that skill asks for.

## When something changes

Reopen the gate in the table **and every later one**. A later gate that the change cannot have affected may be closed again on its old evidence, with one sentence saying why.

| Changed | Reopen from |
| --- | --- |
| The scientific problem or the scope | 2 |
| `environment/`, or resources in `task.toml` | 3 |
| `instruction.md` | 4 |
| `solution/` | 5 |
| `tests/` | 6 |
| `README.md` or other metadata | 7 |

## Standard

Requirements come from the pinned upstream files. The skills summarize them and name the file or criterion. Where they differ, upstream wins; correct the skill.
