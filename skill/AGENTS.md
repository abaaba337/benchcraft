# AGENTS.md — skill

## Scope

Skills that help researchers build benchmarks. Each skill has its own folder and covers one stage of the process. None has been written yet.

## Route Map

| Path | Content |
| --- | --- |
| `AGENTS.md` | This file |

## Rules

### Writing a skill

1. One folder per skill, with `SKILL.md` as the entry point. Its `name` and `description` say when to use it.
2. Each folder also has an `AGENTS.md` that covers its own level only.
3. Each skill states four things: its input, its output, the decisions the user must make, and when it is done.
4. **Refer to upstream, do not copy it**: read rubrics, check scripts and templates from the pinned upstream files, and name the file and the criterion (for example `anti_cheat_robustness` in `task-implementation.toml`).
5. Use scripts for whatever a script can decide. Run the upstream static checks before any review by a model.

### Who does what

| Item | Who | Basis |
| --- | --- | --- |
| `instruction.md` | The user writes it. Skills ask questions and point out ambiguities and gaps, but never supply the text | The upstream PR checklist requires a human author; maintainers can check with `/authorship` |
| Proposal text | Same as above | `/authorship` also covers proposals |
| `solution/solve.sh` | The user writes it, with very little help from skills | The upstream PR checklist: "with minimal help from a language model" |
| Scientific judgement: where the difficulty lies, tolerances, correctness of the reference solution | The user decides. Skills provide evidence and counterexamples | Tasks must come from domain experts |
| Environment, `task.toml`, verifier code, provenance records, local checks | Skills draft, the user confirms | — |

### Stages (draft)

| Order | Skill | What it does | Upstream standard |
| --- | --- | --- | --- |
| 1 | `find-task` | Finds candidate tasks in papers, code and data and checks each against the proposal rubric. Drops those that are too easy, cannot be verified, or have public answers | `task-proposal.md` |
| 2 | `shape-proposal` | Helps the user think the proposal through by asking questions, and simulates the proposal review | `task-proposal.md`, `author-fit.md` |
| 3 | `build-task` | Builds the task skeleton, the environment image, `task.toml` and the provenance records | `separate_verifier_configured`, `environment_hygiene`, `ground_truth_provenance` |
| 4 | `build-verifier` | Designs the verifier: what to check, how to calibrate tolerances, which wrong solutions must be rejected | `verifiable`, `functional_verification`, `graded_instances_discriminate` |
| 5 | `check-instruction` | Reads the instruction as an independent expert and looks for ambiguities, gaps and excess hints | `well_specified`, `instruction_clarity`, `instruction_voice`, `test_instruction_alignment` |
| 6 | `attack-task` | Tries to pass the verifier without doing the science | `anti_cheat_robustness`, `cheat-analysis.toml` |
| 7 | `measure-difficulty` | Runs the reference solution, an empty solution and frontier models, and works out whether failures come from the science or from the task | `essential_difficulty`, `trial-analysis.toml` |
| 8 | `prepare-pr` | Runs all static checks and the rubric review, and prepares the README, the evidence and the PR checklist | All of `task-implementation.toml`, the PR template |

Stages 4 to 7 repeat until every check passes and the difficulty reaches the upstream target: frontier models succeed 10–20% of the time (see the opening of `task-proposal.md`).
