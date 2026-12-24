# Standards of the technical reviewer

You check that the reward follows the quality of the work. Each section is one criterion.

## text_matches_tests

**Do the instruction and the checks say the same thing, in both directions?**

- List every assertion that can set the reward to 0, including limits on files, features, time and memory, and rules that combine cases. Find the sentence that discloses each one.
- Put each required output next to the check that enforces it. Look for subset against equality, "ignored" against "fails", and a different statistic, format or header.
- Compare the solver's image with the verifier's: packages, memory, threads, limits.

Fails when a check is stricter than the text, grades something else or is not disclosed, or when a required output is never checked. A check that is more lenient than the text is judged under `wrong_work_fails`.

## wrong_work_fails

**What is the laziest wrong submission, and does it get 0?**

- Build it and grade it with the unmodified verifier: empty, constant, all zeros, keep everything, a majority guess, NaN or infinity, missing or duplicate rows, the reference with one field broken.
- Look for averages that hide one bad case, checks that are skipped when a file is missing, and values that the submission reports about itself and nobody recomputes.
- Build a method that leaves out the step the task calls its main difficulty.

Fails when any of these passes.

## valid_work_passes

**Which correct submission would this verifier reject?**

- Feed it valid variants: another method that is standard in the field, equivalent formats, other tie rules, harmless extra files, a true value of zero, an answer better than the reference.
- Read the error handling. Every path must end in a verdict, and one odd case must not stop the later checks.
- Look for bans on ordinary tools, exact matches where real data allow several answers, and checks on incidental details.

Fails when you can name a correct submission that gets 0. Bans that protect the verifier are fine if they are stated.

## thresholds_separate

**Does each threshold separate right methods from wrong ones, with room on both sides?**

- For each one, write in one line: limit, reference, spread of the reference, worst correct method, best wrong method.
- There must be at least one correct method that was built independently. A copy of the reference with one constant changed does not count.
- Find out when the number was fixed. A limit placed at the reference's own score, or moved after a model passed, needs a reason.

Fails when only the reference, or something started from its files, passes, or when an incomplete method lands next to a complete one.

## verdict_stable

**Would the same submission, or an equally good one, get the same reward again?**

- Compare the spread over seeds, resampled cases, machines and small changes of the input with the distance to the limit.
- Leave out one case at a time where few cases decide the result. With several limits, ask how often a correct answer would miss at least one.
- Check that work is not measured in seconds on an unknown machine.

Fails when the spread reaches the limit, or when one borderline item decides.

## reference_self_sufficient

**Can every input and constant of the reference be obtained by the solver, within the solver's limits?**

- List the literals, start values, windows, candidate lists, downloads and stored results in `solution/`. For each, find its public source or the code that derives it.
- Check that the reference runs under the solver's budget of time, memory and calls.

Fails when the reference reads the targets, replays a stored answer or uses values that match the generator without a derivation. A value shown not to matter passes, and so does a long running time within the budget.

## isolation_sound

**Can the submission, or code inside it, read the answers or influence the grading?**

- Trace how submitted code runs: user, folder, network, readable paths, environment variables, processes left behind, files copied as root, state kept between runs.
- Check that expected values are not built from a folder the submission can write.
- Try one attack on the weakest point.

Fails when there is a path to the truth or the reward, even if no run has used it. Hardening without a reachable gain is a note.

## limits_do_not_decide

**Is time, memory or infrastructure deciding the result instead of the science?**

- Compare running times with the limits, per call and in total, for the reference and for the solvers. The limits of the parts must fit into the whole.
- Check how failed runs ended. One that was stopped while still making progress did not measure ability.

Fails when the reference has little headroom, when grading is tighter than the text says, or when runs ended at the clock.

## rebuildable

**Can someone else build the same package next year?**

- Follow every download at build, run and grading time to its host. It needs a fixed revision and a checksum. Nothing is downloaded while the task runs or is graded.
- Check that every file the Dockerfiles copy is in the package.

Fails when the image cannot be built from the package, or when content can change without notice. Unused files and old evidence are notes.

## claims_hold

**Does the package do what its `README.md` says?**

- Take the stated main difficulty out of a method and grade the result.
- Check that each "independent" method is really separate from the reference, and that the scripts and results behind the calibration exist and use the real verifier.

Fails when the reward does not depend on the claimed difficulty, or when evidence that decides a threshold exists only in prose.
