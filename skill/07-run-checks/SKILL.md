---
name: 07-run-checks
description: Gate 7 of benchmark development. Runs the upstream static checks, the reference solution, an empty agent and the rubric review on a complete task package. Use it before attacking a task or running strong models on it, and again after every change.
---

# Gate 7: run the checks

| Item | Content |
| --- | --- |
| Input | The complete package |
| Output | A package that passes every mechanical check and the rubric review |
| Standard | `CONTRIBUTING.md`, "Test your Task" and "Running Checks Locally"; `rubrics/task-implementation.toml` |

Run these checks after every change, before anything that costs money. A defect found by a model run costs hours; found here it costs minutes.

## Steps

1. Generate the README header with upstream's `tools/task-readme/generate.py`, and write its three sections: Difficulty (at most 600 words), Reference solution (300), Verification (700).
2. Run every static check:

   ```bash
   skill/00-tbs-development/scripts/run_checks.sh <task-dir>
   ```

3. Run the reference solution and an agent that does nothing. The rewards must be 1 and 0. Repeat the first if anything is random or timed:

   ```bash
   harbor run -p <task-dir> -a oracle
   harbor run -p <task-dir> -a nop
   ```

4. Review the package against the rubric. This calls a model and counts towards the budget:

   ```bash
   harbor check -r dependency/upstream/rubrics/task-implementation.toml -m <strong-model> <task-dir>
   ```

5. For every criterion that did not pass, fix the task or write down why the judge is wrong.

## Evidence to close the gate

The output of the static checks, both job folders with their rewards, the number of repeats, the review, and the answer to every criterion that did not pass.
