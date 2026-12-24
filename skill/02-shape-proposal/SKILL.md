---
name: 02-shape-proposal
description: Gate 2 of benchmark development. Turns a chosen problem into a proposal, tests the idea on a small version, and judges it against the seven Terminal-Bench-Science proposal criteria. Use it after 01-find-task and before building the package.
---

# Gate 2: shape the proposal

| Item | Content |
| --- | --- |
| Input | The candidate and diagnosis from gate 1 |
| Output | A proposal, and numbers from a small trial that support it |
| Standard | `rubrics/task-proposal.md` |

## What must hold

| Criterion | Question |
| --- | --- |
| Verifiable | Can a program separate correct from wrong almost without error, every time? |
| Well-specified | Would two people write verifiers that accept the same solutions? |
| Solvable | Is there a solution, or a convincing argument for one? |
| Difficult | Would it take a specialist real effort, for a good reason? |
| Scientifically grounded and interesting | Is it real research work that someone cares about? |
| Scope | Does the work truly belong to the field it claims? |
| Outcome-verified | Is only the result graded, not the method? |

## Steps

1. Solve a small version with the best method known, under the time and memory the task will allow.
2. Solve it with the obvious simple methods, and let a strong model try it. If they do as well, the task is not hard yet: change the problem or go back to gate 1.
3. Write the proposal: the problem, inputs and outputs, how the result is checked, why it is solvable, why it is hard. Use the numbers from the trial. Check the seven criteria before writing, not after.
4. Give it to a fresh agent with `rubrics/task-proposal.md`. It lists reasons for and against each criterion, then decides.
5. Revise until the decision is Accept or better, or drop the idea.

## Evidence to close the gate

The proposal, who wrote it, the trial numbers for the best and the simple methods, and the verdict on each criterion.
