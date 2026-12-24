# Verifier patterns

Use this file when designing `tests/`. The general requirements are in `06-build-verifier`: separate container, no network, reward 0 or 1, diagnostics in their own file, no privileges for the agent's code.

The verifier sees only the declared artifacts and what `tests/Dockerfile` copied in. Keep reference data, definitions and hidden inputs there. Never read them back from the agent's workspace.

## Checks that apply to every pattern

- The output exists, parses, has the right shape and contains only finite numbers.
- It is not degenerate. An all-zero array satisfies zero boundary conditions and many conservation laws, so always test a quantity that a trivial answer gets wrong.
- Hidden cases are off-centre and asymmetric, so that a constant, a mean or a midpoint does not pass by accident (`graded_instances_discriminate`).
- A crash or timeout of the submission gives reward 0. A fault of the verifier itself is reported as such.
- A second run on the same submission gives the same reward.

## Numerical computing and simulation

| Aspect | Pattern |
| --- | --- |
| Kept in `tests/` | A converged reference or a manufactured solution, hidden parameters, checks of the invariants |
| Accuracy | Relative error in a norm that fits the problem, on every hidden case |
| Structure | Conservation, dissipation, positivity, or iteration counts that stay bounded under refinement |
| Cost | Time and memory, only if the instruction states the limit |
| Guards | Run the submitted solver on new meshes and parameters. Use at least two resolutions, so that convergence itself is tested |

The error of the reference must be well below the tolerance. Show it by refining the mesh and the step.

## Machine learning and experimental data

| Aspect | Pattern |
| --- | --- |
| Kept in `tests/` | Held-out inputs and labels, split by subject, experiment, campaign or time |
| Accuracy | The main metric, and the error on the worst group of cases. Name both in the instruction |
| Interface | Call the submitted program on the hidden inputs in a fresh process |
| Guards | No overlap with the public data. Remove identifiers that could be looked up. Reject constant predictions |

## Software and data pipelines

| Aspect | Pattern |
| --- | --- |
| Kept in `tests/` | A black-box suite, with normal, boundary and malformed inputs |
| Behaviour | Results from start to finish, exit codes and state changes |
| Other requirements | Throughput, memory, concurrency or recovery, if the instruction states them |
| Guards | Generate inputs that do not appear in the instruction. Parse structured output instead of matching printed text |

## Formal proofs

| Aspect | Pattern |
| --- | --- |
| Kept in `tests/` | The original definitions, the exact theorem statements, and the script that checks them |
| Procedure | In a clean folder: copy the original definitions over the submitted ones, compile them, then the submission, then a file that restates each theorem and uses the submitted proof |
| Axioms | Print the axioms of every required theorem. In Lean 4, allow only `propext`, `Classical.choice` and `Quot.sound` |
| Guards | Reject `sorryAx`, new axioms, and `Lean.ofReduceBool` or `Lean.trustCompiler`, which `native_decide` brings in |

Compiling a submission runs its code, because Lean evaluates commands while it compiles. Treat it as code written by the agent and run it without privileges (`verifier_execution_isolation`).
