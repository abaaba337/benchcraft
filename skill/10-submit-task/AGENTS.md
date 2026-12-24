# AGENTS.md — 10-submit-task

## Scope

Gate 10: the review sandbox.

## Route Map

| Path | Content |
| --- | --- |
| `SKILL.md` | The skill |
| `AGENTS.md` | This file |
| `scripts/` | The sandbox |
| `templates/` | Default settings |

## Rules

1. The sandbox calls upstream's own scripts and rubrics. After a change of the pinned commit, compare it with the workflows `static-checks.yml`, `validate-task-auto.yml`, `review.yml`, `run-trials.yml` and `run-cheat-trials.yml`.
2. The three reviewers judge by the skill `11-review-task`, which the sandbox puts into their prompt. Their standards are changed there.
3. The frontend reads `report.json` and the exit status. Change them together.
