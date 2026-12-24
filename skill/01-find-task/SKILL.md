---
name: 01-find-task
description: Gate 1 of benchmark development. Finds a problem worth turning into a benchmark task, from a paper, codebase, dataset, workflow or list of research ideas, and diagnoses whether a program can check it and whether strong models would find it hard. Use it when a new task starts or when an idea turned out too easy.
---

# Gate 1: find the task

| Item | Content |
| --- | --- |
| Input | Papers, code, data, a workflow or a field to search in |
| Output | One candidate, its kind, and a diagnosis |
| Standard | `CONTRIBUTING.md`, "Task Guidelines"; `rubrics/task-proposal.md`, "Difficult" and "Scientifically Grounded & Interesting" |

## What must hold

- The task comes from real, research-level work that needs judgement about what to compute and why. A textbook exercise or generic data handling does not qualify.
- A program can tell a correct result from a wrong one.
- There is a ground truth that stands up to scrutiny, and a reference solution you can trust. Building a task is not the same as aiming a model at an open problem.
- The answer cannot be looked up or recalled.
- No task in `benchmark/` or among the upstream tasks covers the same problem.

## Steps

1. Read the sources. Start from everyday research with clear limits and an objective way to accept a result. List the points where the work takes real judgement and where a newcomer goes wrong.
   - The best places are steps where the program runs and the plot looks good, but the physics is wrong.
   - Keep a list of research ideas, each with its background, the expected result and how to judge it. Try them again whenever a new model appears.
2. Load `references/task-archetypes.md` and match each point to one or more of the six kinds of task.
3. For each candidate, write at most ten points: what a program can check, where the answer could leak, how a strong model would solve the plain version within minutes, and what then remains hard, and why.
4. Choose the candidate whose remaining difficulty is scientific.

## Evidence to close the gate

The chosen candidate, its kind, the diagnosis, and the candidates that were dropped with the reason.
