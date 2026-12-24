---
name: 10-submit-task
description: Gate 10 of benchmark development. Submits a finished task package to the review sandbox, which replays the Terminal-Bench-Science review pipeline with mechanical checks, model runs, attacks and three reviewers. A task that is accepted joins this repository's benchmark. Use it when gates 1 to 9 are closed, or when the sandbox requested changes.
---

# Gate 10: submit the task

| Item | Content |
| --- | --- |
| Input | A package with gates 1 to 9 closed, and a budget |
| Output | A verdict from the sandbox; if accepted, a new task in the benchmark |
| Standard | `REVIEWING.md`, `TASK_REVIEW_AUTOMATION.md`, the workflows in `.github/workflows/`, and the skill `11-review-task` for the three reviewers |

The sandbox replays the pipeline as a whole, on a frozen copy, with fresh agents. Gates 7 to 9 prepare for it and do not replace it.

## Stages

| Stage | What runs | Passes when |
| --- | --- | --- |
| `static` | All upstream static checks | Every check passes |
| `similarity` | Upstream's comparison with its own tasks and with this benchmark | Less than 80% similar |
| `oracle`, `nop` | The reference solution three times, and an agent that does nothing | Rewards are always 1, and 0 |
| `rubric` | A judge with `task-implementation.toml` | No criterion fails. Findings are advice and go to the final reviewer |
| `trials` | Two strong agents, three runs each | At least six runs are scored |
| `analysis` | A judge with `trial-analysis.toml` on every run | At most 20% of the valid runs pass, every pass is earned, and no criterion blames the task in half of the runs or more |
| `attack` | Strong agents with the red-team brief, judged with `cheat-analysis.toml` | At least one serious attack, and no hole found |
| `domain`, `technical` | Two reviewers, by the standards of `11-review-task`, with the package, all results and all runs | Every criterion of their seat holds |
| `final` | A last reviewer, by the same skill, who also weighs all findings and the author's response | Every criterion holds |

The verdict is `accepted`, `changes_requested`, `inconclusive` (a stage gave no usable result: run it again) or `incomplete` (stages still to run).

**Where it differs from upstream**: there, people do the last three reviews and decide which findings matter. Here, models do, by standards taken from the comments of those people. The thresholds in `templates/review.toml` turn a reviewer's judgement into fixed numbers, and six runs give only a rough pass rate.

## Steps

1. Complete the package. Ship only files the task needs, and delete `authoring/hint.md`. Then let a fresh agent review the package in each of the three seats with `11-review-task`, and settle what it finds.
2. Run the free stages:

   ```bash
   python3 skill/10-submit-task/scripts/sandbox.py submit <task-dir> --out benchmark/<task-name>/review --only mechanical
   ```

3. Check that the budget covers the model runs, then submit:

   ```bash
   python3 skill/10-submit-task/scripts/sandbox.py submit <task-dir> --out benchmark/<task-name>/review --approve-cost
   ```

   To use other models or numbers, copy `templates/review.toml` and pass it with `--config`.
4. Treat every finding as a change request. Fix it and reopen the gates from there on, or answer it in `benchmark/<task-name>/review/response.md` with evidence. Expect several rounds, and expect every gap between the models' answers and the reference to be questioned.
5. Submit again. A changed package starts a new review; an unchanged one continues where it stopped.
6. After `accepted`, add the case card to `benchmark/AGENTS.md`: the name, one sentence about the task, the date and the package digest.

**Do not game the review.** The author does not edit files under `review/` other than `response.md`, does not loosen `review.toml` after seeing a result, and does not repeat a failed stage in the hope of a better draw.

## Evidence to close the gate

The verdict `accepted` in `review/report.json`, the package digest, the settings used, and who wrote each part of the task.
