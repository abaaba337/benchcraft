---
name: 06-build-verifier
description: Gate 6 of benchmark development. Designs and calibrates the verifier so that every correct method passes and every wrong one fails, on every hidden case. Use it to write tests, choose tolerances, design hidden cases or fix a verifier that accepts or rejects the wrong submissions.
---

# Gate 6: build the verifier

| Item | Content |
| --- | --- |
| Input | The instruction, the reference solution and its estimated error |
| Output | `tests/` with its Dockerfile, `test.sh`, the tests and the hidden cases |
| Standard | `CONTRIBUTING.md`, "Tests (Separate Verifier Mode)" and "Run the Oracle agent" |
| Criteria | `verifiable`, `functional_verification`, `test_instruction_alignment`, `graded_instances_discriminate`, `verifier_execution_isolation`, `artifact_efficiency`, `do_not_modify_enforced`, `ctrf_reporting` |

## What must hold

- The verifier checks the outcome, never the method. A correct answer found in a completely different way passes.
- Requirements and tests match one to one, in both directions.
- The reward is exactly 0 or 1. Details go to another file such as `metrics.json`: if `reward.json` exists, Harbor reads it instead of `reward.txt`.
- The origin of every reference value is stated. If the reference solution produced it, say so, and show that the tolerance survives a varied implementation.
- Tolerances lie well above the error of correct methods and well below that of wrong ones.
- Submitted code runs without privileges, `/logs/verifier` is locked before it starts, and root writes the reward.
- pytest and `pytest-json-ctrf` are installed in the verifier image, at the versions upstream pins.

## Steps

1. Load `references/verifier-patterns.md` and pick the pattern for the kind of task.
2. Write down the wrong solutions that must fail: the simple methods from gate 2, degenerate outputs, and the usual shortcuts for this kind of task.
3. Read every check as someone trying to cheat. **Do not check a reported quantity on its own**: boundary values submitted as a separate array pass when they are all zero. Tie them to the solution inside the domain, so that a made-up value contradicts something.
4. Keep the public cases ordinary, and accept only on unseen ones, some of them extreme, inside the range the instruction states. Solutions tuned to the public examples then fail at once.
5. Run every correct and wrong method on **each** hidden case. Include a constant, the mean, the centre, the identity and a copy of the input. Set the tolerances from the gap.
6. If there is no clear gap, the problem or the cases must change, not the tolerance.
7. Run the verifier repeatedly on the same submissions. The reward must never change.

When a model fails, you must be able to show that the model is wrong, and not the reference or the grading.

## Evidence to close the gate

The table from each requirement to its test, the calibration table (method by hidden case), the origin of the reference values, and the number of repeats.
