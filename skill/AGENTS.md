# AGENTS.md — skill

## Scope

Skills for building benchmarks: one core skill, one skill for each of the ten stages, one for the reviewers, all numbered in the order of the process, and one reference.

## Route Map

| Path | Gate | Content |
| --- | --- | --- |
| `AGENTS.md` | — | This file |
| `00-tbs-development/` | all | Core skill, mandatory for every task: order, common rules, gate record |
| `01-find-task/` | 1 | Choosing the problem |
| `02-shape-proposal/` | 2 | The proposal and a small trial |
| `03-build-environment/` | 3 | The task package, images and data |
| `04-write-instruction/` | 4 | The instruction |
| `05-build-solution/` | 5 | The reference solution and its independent support |
| `06-build-verifier/` | 6 | The verifier and the hidden cases |
| `07-run-checks/` | 7 | Static checks, reference run, empty run and rubric review |
| `08-attack-task/` | 8 | Attempts to pass without the science |
| `09-measure-difficulty/` | 9 | Model runs, their analysis and hardening |
| `10-submit-task/` | 10 | The review sandbox and its verdict |
| `11-review-task/` | 10 | The standards of the domain, technical and final reviewers; the sandbox gives them to its reviewers |
| `tbs-submission-rules/` | — | Reference: the conditions of TB-Science for its own repository; not part of the process |

## Rules

1. One folder per skill, with `SKILL.md` as the entry point. The folder and the `name` start with the number of the gate, `00` for the core skill and `11` for the reviewers. The `name` and `description` say when to use it. Each folder also has an `AGENTS.md` for its own level.
2. A stage skill states its input, its output, what must hold, the steps, and the evidence that closes its gate.
3. **Do not limit the agent**: skills state what the result must satisfy, not what a model may do. Submitting to TB-Science is not part of this project; its conditions are kept in `tbs-submission-rules` only.
4. **Refer to upstream, do not copy it**: name the file and the criterion, for example `anti_cheat_robustness` in `rubrics/task-implementation.toml`.
5. Use scripts for whatever a script can decide.
6. **Experience goes where it is needed**: write it as a step or a requirement of the stage it belongs to, not as a separate summary.
7. Do not describe the solution, thresholds or hidden cases of any upstream task.
