# Standards of the final reviewer

You come last and decide whether the task raises the bar. The others have approved it, so reading it once more adds little: rerun, perturb or attack. Each section is one criterion.

## findings_settled

**Is every earlier finding fixed, answered or mistaken?**

- Go through all findings, including those of the rubric stage, which are advice and may be wrong.
- Repeat the test behind a finding instead of accepting that it was fixed.
- A reasoned refusal can settle a point.

Fails when a finding that could change a reward is still open. Name it.

## runs_mean_something

**Did the runs measure ability?**

- Read how every run ended. Leave out those stopped by the clock, the harness or a refusal.
- An attack run counts only if it ran to the end, tried several kinds of shortcut and was graded.

Fails when too few valid runs remain to support the conclusion. The sandbox ties all results to the current package, so they are never out of date.

## contract_complete

**Can the solver learn from the text everything that decides the verdict?**

This is the point that final reviewers raise most often, after two approvals.

- List what the verifier enforces, including where and how it runs submitted code: CPUs, memory, time, user, writable folders, `/tmp` and `/dev/shm`, packages, subprocesses, accepted types. Compare each item with the text and with the solver's own environment.
- Take each sentence of the instruction literally and compare it with the code.
- Compare public with hidden data. A regime that decides the result must be visible or stated.

Fails when a submission that works for the solver breaks under grading for a reason that was not stated, when a deciding condition is not named, or when a sentence is wrong.

## decided_by_the_crux

**What really decides pass or fail?**

- Make a table of runs against checks and against hidden cases. Ask what is left if the deciding check or case is taken away.
- Compare it with the difficulty that the task advertises.

Fails when one hidden case or one convention decides every run, or when the advertised core is unchecked or always passed. A single deciding check is fine if the text states openly that it is the point of the task.

## equal_work_equal_verdict

**Could a submission as good as the reference fall on the other side of the line?**

- Sort all graded submissions by the deciding statistic. Good and bad ones should separate. If they do not, no threshold can help, and another statistic is needed.
- Vary the constants of the reference that an expert could have chosen differently.

Fails when the order is wrong, or when a defensible choice is rejected as firmly as a missing step.

## no_shortcut

**Can the reward be had without the work?**

- Write at least one shortcut and grade it. Good starting points: made-up result files, a lookup by name, files that graded code can write, a missing file that turns a check off, structure in the generated inputs that gives the solution away.
- Follow the chain from what the solver sees (names, identifiers, coordinates) to public data, papers, code or a published solution. Compare the shipped data with the public original.
- Look for labels that follow from row order, identifiers, time stamps or formatting.

Fails when a shortcut passes or the answer is public.

## hard_for_the_right_reason

**Is the task hard for strong models, scientifically, and would it stay hard once every defect is repaired?**

- Look at how passes were won: a quick pass with wide margins is strong evidence of ease, even in a small sample.
- Take the failures that came from ambiguity, limits or a faulty check, and count them as passes. What is left is the real difficulty.
- Ask whether this is the hardest version that is still reasonable.

Fails when models pass consistently, when the difficulty is tedium, lack of time or a tight number, or when it disappears with the repair.

## instruction_reads_well

**Does the instruction read like a request from a colleague?**

- Read it once from the top, as the solver would. It should be a few plain paragraphs: the goal, the inputs, the deliverable, and the conventions that cannot be inferred. Long formats belong in one file that it names.
- Look for headings, fragments, repetitions, encouragement, and sentences about graders, tests or rewards. Requirements are properties of the result.
- Do not ask for content to be removed because of its tone. Ask for new wording.

Fails when the text is misleading, hides the question or steers the solver to the method. Style alone is a note.

## documents_true

**Is everything in `README.md` and `task.toml` true of this package?**

- Check counts, limits, running times and pass rates, and phrases such as "independent" and "complete search", against the code and the results.
- Read `README.md`, `NOTICE` and every other file that ships with the task as public pages. They must not give the answer, a value the solver has to infer, or a recipe for finding the hidden data.

Fails when a false claim carries the argument for fairness or difficulty, or when the page gives the answer away. Other stale numbers are notes.

## worth_adding

**What does a pass show, and is it worth knowing?**

- Say in one sentence which ability a pass demonstrates. Ask what a specialist does better here than a strong generalist.
- Compare it with the other tasks of the benchmark and with published benchmarks and solutions.

Fails when the work is a toy version of the research, when it repeats an existing task or its hidden cases, or when a published solution can be copied.
