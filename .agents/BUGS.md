# BUGS.md — Problems and fixes

## How to use

1. **Look here first**: for any problem, find a similar symptom in the index and go through that entry's debugging steps in order.
2. **Merge similar problems**: add a new cause or fix to the existing entry. One symptom can have several causes; say how to tell them apart. Correct wrong statements in place.
3. **Open a new entry only for a new problem**, and add a row to the index.
4. Write only what can be reproduced: someone following the steps should get the same result.

## Entry format

Seven items, in this order:

| Item | Content |
| --- | --- |
| Category | Code, experimental results, theory and models, writing, or environment and tools |
| Location | Files, functions, tasks or sections involved |
| Symptom | What was seen, including the different forms it takes |
| Cause | Confirmed causes, numbered if there are several, and how to tell them apart |
| Debugging | Reproducible checks, in order |
| Fix | Reproducible fixes, plus one line on what did not work |
| Impact | What is affected, and whether it still applies |

Number prefixes: `E` experimental results, `C` code, `T` theory and models, `P` writing, `V` environment and tools.

## Index

| No. | Category | Symptom |
| --- | --- | --- |
| V1 | Environment and tools | The sandbox reports `oracle did not finish` for a task that is sound |
| V2 | Environment and tools | `check-task-path` and `check-separate-verifier` fail for a package that upstream has published |

## Entries

### V1 The sandbox reports `oracle did not finish` for a task that is sound

| Item | Content |
| --- | --- |
| Category | Environment and tools |
| Location | `skill/10-submit-task/scripts/sandbox.py`, stages `oracle` and `nop` |
| Symptom | Both stages fail within seconds and the verdict is `changes_requested`, for a package that upstream has published |
| Cause | Docker was not running. Harbor stopped before starting a run, and the sandbox counted the missing result as a fault of the task |
| Debugging | 1. Read `logs/oracle.log` in the review folder: it says "Docker daemon is not running". 2. Run `docker info`; it fails when Docker is not running |
| Fix | The sandbox runs `docker info` before the first stage that needs a container, and stops with exit status 2 without recording a result. If harbor starts no run at all, the stage is `inconclusive` |
| Impact | Fixed before any task was reviewed. Two tests cover it |

### V2 `check-task-path` and `check-separate-verifier` fail for a package that upstream has published

| Item | Content |
| --- | --- |
| Category | Environment and tools |
| Location | `skill/00-tbs-development/scripts/run_checks.sh`; `skill/10-submit-task/scripts/sandbox.py` |
| Symptom | Both checks fail although the package is in order |
| Cause | `domain` or `field` in `task.toml` is written with spaces or capitals, and the scripts used it unchanged as a folder name |
| Debugging | Compare the two values in `task.toml` with the folder names in `dependency/upstream/tasks/` |
| Fix | Both scripts use lower case and hyphens, as upstream's `check-task-path` does |
| Impact | Fixed. 60 published tasks pass |
