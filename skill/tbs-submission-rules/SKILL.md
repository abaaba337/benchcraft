---
name: tbs-submission-rules
description: Reference for the conditions that Terminal-Bench-Science sets for tasks submitted to its own repository. It is not part of the development process. Load it only when the user asks about those conditions.
---

# TB-Science submission rules

These conditions belong to TB-Science and apply only in its repository. They do not limit how a task is developed here.

| Condition | Source in `dependency/upstream/` |
| --- | --- |
| The author works in the task's field; no data vendor submitted the task or paid for it | `CONTRIBUTING.md`, "Who Should Contribute" and "Data Vendors and Industry Sponsors" |
| The task is not in any other benchmark, dataset or training environment, and will not be. **A task accepted into this repository's benchmark is therefore not eligible as it stands**; a distinct task on the same idea may be, if the relationship is disclosed | `CONTRIBUTING.md`, "Disclosure & Integrity" |
| Conflicts of interest are disclosed, including work on another benchmark | `task-template.toml`, `conflicts_of_interest` |
| The proposal is approved before the pull request, and linked in it | `CONTRIBUTING.md`, "Propose Your Task" |
| `instruction.md` was written by a human, and `solve.sh` by a human with minimal help from a language model | `.github/pull_request_template.md`, Checklist |
| Large data comes from the upstream organization at merge | `CONTRIBUTING.md`, "Hosting large task data" |
| The author stays reachable and maintains the task until the final release | `CONTRIBUTING.md`, "Post-Merge Maintenance" |
| Pull requests are open. The pinned guide closed version 1.0 on 2026-12-01 | `CONTRIBUTING.md`, introduction |

The checklist is a statement by the author: tick only what is true. The gate record says who wrote each part.
