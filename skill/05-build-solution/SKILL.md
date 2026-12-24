---
name: 05-build-solution
description: Gate 5 of benchmark development. Builds the reference solution, makes it strong under the task's own limits, and supports it with an independent method. Use it to write, speed up, validate or defend a reference solution.
---

# Gate 5: build the reference solution

| Item | Content |
| --- | --- |
| Input | The instruction and the environment |
| Output | `solution/solve.sh` with its code, and independent evidence that it is right |
| Standard | `CONTRIBUTING.md`, "Solution"; `rubrics/trial-analysis.toml`, `solution_discoverability` |
| Criteria | `solvable`, `solution_quality`, `ground_truth_provenance` |

## What must hold

- `solve.sh` does the computation. It does not print stored answers.
- It uses only what a solver can know: no hidden thresholds, lucky seeds or tuning on hidden data.
- It runs well inside the time and memory limits.
- Its result is supported by something other than itself.

## Steps

1. Implement the best method known, in the task's container. Do not take over old research code as it is: it is rarely the best solution under these limits, and a strong model can beat it within minutes.
2. Separate the direction from the implementation. Fix the mathematical and algorithmic idea first, then write the fastest implementation of it that the container allows, for example in a compiled and parallel language.
3. Measure where the time goes, and improve it until an ordinary method cannot come close. Only then does the task separate good solutions from ordinary ones.
4. Check it by an independent route, from a different family of methods if there is one. Do this now: when several models agree with each other but not with the reference, the first suspicion is that the reference is biased by its own family of methods. Use a refinement study, a conservation law, an analytical special case, or another tool. Keep this in `authoring/evidence/`.
5. Estimate the error of the reference. The verifier in gate 6 needs this number.

## Evidence to close the gate

Who wrote the solution, its time and memory in the container, the independent check with its numbers, and the estimated error.
