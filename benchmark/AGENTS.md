# AGENTS.md — benchmark

## Scope

Benchmark cases built with the skills in this repository, one subfolder per task. A task belongs to the benchmark once the review sandbox has accepted it. There are none yet.

## Route Map

| Path | Content |
| --- | --- |
| `AGENTS.md` | This file |

## Rules

### What stays private

1. **Task packages never enter this repository's git history**: every task subfolder is ignored. Once the repository is public, any reference solution, verifier or hidden data in its history would leak.
2. Reference solutions, solution approaches, verifier code, thresholds and hidden data are never published. The same holds for the packages of other benchmarks (upstream `README.md`, "Writing about Terminal-Bench-Science").
3. **Only a case card is public**: the name, one or two sentences about the task, the date of acceptance and the package digest. Cards go in the Route Map of this file.
4. Task names, descriptions and commit messages must not hint at the solution or the hidden cases.

### Process

1. **The core skill is mandatory**: every task goes through the ten gates of the skill `00-tbs-development`, in order and without exception.
2. Each task has one workspace, `benchmark/<task-name>/`. It holds:

   | Name | Content |
   | --- | --- |
   | `gates.md` | Gate record |
   | `<task-name>/` | Task package |
   | `source/` | Clone of the user's project, when it was imported with git; read only |
   | `jobs/` | Results of the test runs |
   | `review/`, `review.toml` | Sandbox results, and the settings if they differ from the default |
   | `repository/` | Clone of the user's own repository that receives the accepted package |
   | `.workbench.json` | Notes of the workbench |

3. A task joins the benchmark when the review sandbox (`10-submit-task`) gives the verdict `accepted` for its current package. Only then does it get a case card.

### Task packages

1. **Format**: `instruction.md`, `task.toml`, `README.md`, `environment/`, `solution/`, `tests/`, and optionally `authoring/` and `NOTICE`. The upstream `CONTRIBUTING.md` decides. Do not put an `AGENTS.md` in a task package.
2. **Who wrote it**: people and agents may write any part. The gate record says which.
3. **Hidden cases differ from the paper**: change both the parameters and the geometry, so that the answer cannot be looked up.
4. **Get consent first**: for a task derived from joint work, get the consent of every co-author.
5. **Leave the source code alone**: copy code from a research project into the task folder before changing it.
