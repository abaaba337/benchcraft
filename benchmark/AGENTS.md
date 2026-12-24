# AGENTS.md — benchmark

## Scope

Benchmark cases built with the skills in this repository, one subfolder per task. There are none yet.

## Route Map

| Path | Content |
| --- | --- |
| `AGENTS.md` | This file |

## Rules

### What stays private

1. **Task packages never enter this repository's git history**: every task subfolder is ignored. Once the repository is public, any reference solution, verifier or hidden data in its history would leak.
2. This follows two upstream requirements:
   - A task submitted to TB-Science must not appear in any other benchmark, evaluation suite or dataset, whether before submission, under review or after merging (`CONTRIBUTING.md`, Disclosure & Integrity).
   - Reference solutions, solution approaches, verifier code, grading criteria and thresholds, and hidden data must not be published outside the task package (`README.md`, Writing about Terminal-Bench-Science).
3. **Only a case card is public**: one or two sentences about the task, plus the link to it upstream once it is merged. Cards go in the Route Map of this file.
4. Task names, descriptions and commit messages must not hint at the solution or the hidden cases.

### Task packages

1. **Format**: `instruction.md`, `task.toml`, `README.md`, `environment/`, `solution/`, `tests/`, and optionally `authoring/` and `NOTICE`. The upstream `CONTRIBUTING.md` decides. Do not put an `AGENTS.md` in a task package.
2. **Written by people**: the user writes `instruction.md`, and most of `solution/`.
3. **Hidden cases differ from the paper**: change both the parameters and the geometry, so that the answer cannot be looked up.
4. **Get consent first**: for a task derived from a joint paper, get the consent of every co-author before submitting anything. After merging, the reference solution is public under Apache-2.0.
5. **Leave the source code alone**: copy code from a research project into the task folder before changing it.
