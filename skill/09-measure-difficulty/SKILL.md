---
name: 09-measure-difficulty
description: Gate 9 of benchmark development. Runs strong models on the task in isolation, finds out why each run passed or failed, and makes the task harder when models pass too often. Use it to estimate pass rates, analyse trajectories, tell a hard task from a broken one, or harden a task.
---

# Gate 9: measure the difficulty

| Item | Content |
| --- | --- |
| Input | A package that passed gates 7 and 8, a budget and the models to run |
| Output | A pass rate, and the cause of every result |
| Standard | `rubrics/trial-analysis.toml`; `CONTRIBUTING.md`, "Run an AI agent" and "Analyze the agent trajectory" |
| Criteria | `difficult`, `essential_difficulty`, `novel`, `agentic` |

## What must hold

- Strong models succeed 10–20% of the time, the upstream target at release (`rubrics/task-proposal.md`). Report the number of runs with the rate.
- Failures come from the science, not from the task.
- Passes come from doing the work, not from a shortcut.

## Steps

1. Plan the rounds. One full run can take 2 to 8 hours, so one or two rounds a day is realistic.
2. Run several strong models in Harbor, with the full time budget and in isolation.
3. Analyse **every** trial, passes included. Pass `-m`, because the default judge is too small:

   ```bash
   harbor analyze -r dependency/upstream/rubrics/trial-analysis.toml -m <strong-model> <job-dir>
   ```

4. Read the trajectories, and find the exact step at which each run went right or wrong. Why a model fails is worth more than the fact that it failed. Rule out the task first:

   | Cause | Examples | Counts as difficulty | Action |
   | --- | --- | --- | --- |
   | Environment | Missing library, memory too small for a correct solution | No | Back to gate 3 |
   | Instruction | Unstated sign convention, missing output column | No | Back to gate 4 |
   | Reference or verifier | Wrong reference value, brittle parser, tolerance inside numerical noise | No | Back to gate 5 or 6 |
   | Outside the agent | Refusal, rate limit, interrupted run | No | Run again |
   | Science | Unstable over long times, fails outside the public cases, misses the structure of the problem | Yes | Record it |

5. **If every model fails**, find out whether the task can be solved at all. Write `authoring/hint.md` from `task-hint-template.md` and run again on a copy of the task with the hints appended to the instruction. Such runs never count towards the pass rate. If they still fail with every hint, suspect the task.
6. **If models pass too often**, load `references/hardening.md`. Aim at a structural weakness of the models, and do not manufacture noise:
   1. State what the models did, and why it was enough.
   2. State which scientific demand would defeat that, and predict how the runs will change.
   3. Make that one change, reopen the gates it affects, and compare the result with the prediction.

   Changing the task without such a hypothesis goes round in circles and wastes the budget. After two rounds in which the predictions fail, go back to the diagnosis of gate 1. Record every round, failed ones included: whether a model can make a task harder for another model is what this repository wants to find out.

## Evidence to close the gate

Models, number of runs, passes, the cause of each result as read from the trajectory, and each round of hardening with its prediction and outcome.
