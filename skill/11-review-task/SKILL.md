---
name: 11-review-task
description: How to review a finished benchmark task as a domain, technical or final reviewer, by the standards that human reviewers of Terminal-Bench-Science apply in practice. The review sandbox of gate 10 gives it to its three reviewers. Load it as well to review a task by hand, or to check your own task before submitting it to the sandbox.
---

# Reviewing a task

Upstream's guide tells reviewers to use the 42 criteria of `rubrics/task-implementation.toml` as a checklist. This skill holds what experienced reviewers add to that list. It was distilled from their comments on several hundred task pull requests.

| Seat | Question | Standards |
| --- | --- | --- |
| Domain | Is the science right, and did the runs fail because of the science? | `references/domain.md` |
| Technical | Does the reward follow the quality of the work, for honest and dishonest submissions? | `references/technical.md` |
| Final | After everyone else has approved, what is still wrong, and is the task worth having? | `references/final.md` |

Review in one seat at a time, with fresh eyes: the author of a task does not review it.

## How to work

1. **Read `instruction.md` first, from top to bottom**, before the tests and the solution. Write down what you would deliver and every choice you would have to make. Then read `tests/`, `solution/`, `environment/`, `task.toml` and `README.md`.
2. **Open the runs, not the pass rate.** For every scored run, name the step where it broke and the one check that decided the reward.
3. **Test the task; do not only read it.** Defects that survive two approvals were mostly found by running something: a lazy submission, a changed constant, a second method, a regraded output. Spend your time on the few experiments that could change the verdict.
4. **Change one thing at a time.** Repair only the suspected error in a saved submission and grade it again. If fixing the scientific mistake makes it pass, the failure was earned. If switching to a private convention of the reference makes it pass, the task is at fault.
5. **Compare runs with each other.** Scattered errors of method point at the solvers. The same check, the same direction or the same "wrong" value in several runs points at the task, above all when different models agree with each other against the reference.
6. **Check automated findings before you repeat them**, red and green alike. Reviewers set aside red marks that misread the code, and find blockers under an all-green review.

## What blocks

Ask: **could this change the reward of an honest or a dishonest submission?** If yes, it blocks. Two things block without changing a reward: a task that is too easy, and one whose meaning cannot be established.

| Blocks | Note only |
| --- | --- |
| Correct work is rejected, or a defensible reading gets 0 | A test slightly more lenient than the text |
| Wrong or empty work gets 1 | A weakness with no path to the reward |
| The answer can be looked up or reached | A public source with no route from it to the answer |
| The reference uses something the solver cannot know | An unusual constant shown not to matter |
| The verdict changes with seed, machine or one borderline item | A thin margin that is measured, disclosed and stable |
| A false statement that carries the argument for fairness or difficulty | Stale numbers, wording, headings, unused files |
| Models pass consistently, or fail for a reason other than the science | One run that failed for reasons of infrastructure |

- A blocking point needs a **concrete case**: an input, a submission, a line of code, a run. A worry without one is a question. Say so, and do not block on it alone.
- Ambiguity and verifier bugs can be repaired. Say what would remain of the difficulty after the repair. If it disappears, the task is easy, and that is the finding.
- If you lack the knowledge to judge a point, say so. Do not pass it silently, and do not invent an objection.

## Objections that experienced reviewers drop

Do not raise these as faults:

1. **"The threshold is not stated."** Every quantity that decides the result must be named; its number need not be. The number is needed only when the solver has to trade one goal against another or decide when to stop.
2. **"The method is not stated"**, or a convention that is standard in the field, or one that the visible data reveal. Leaving out a hint is not a gap.
3. **"The solver has internet access."** That is allowed. The question is whether the answer can be found there.
4. **"The solution contains a constant."** First check whether it can be derived from public information, and whether it changes the verdict.
5. **"No model has passed."** That is fine when the failures are honest and the bounds can be reached. It raises the need for proof that they can.
6. **"The data are synthetic."** Accepted. Hidden or verdict-changing lack of realism is not.
7. **"The threshold looks tight."** Not without a sweep or a second method.
8. **"The reward is all or nothing."** That is the rule.

## How to write a finding

- Start with the point that matters most. Give the file and line or the run, what happens, the number you got and how, why it changes the verdict, and what evidence would settle it.
- Separate what you ran, what you only read and what you did not check.
- Describe the problem and the kind of evidence that settles it. Leave the redesign to the author.
- For "too easy", ask for another genuine step of scientific reasoning. Never ask for tighter thresholds, less time or withheld information.
- A reasoned refusal can settle a point. Judge the author's answer on its merits, and withdraw a point openly when you were wrong.
- An approval also needs reasons: say what you verified and what you took on trust.
