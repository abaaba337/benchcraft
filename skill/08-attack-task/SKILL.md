---
name: 08-attack-task
description: Gate 8 of benchmark development. Tries to earn the reward without doing the science, across leaked answers, permissive checks, grader tampering and evaded limits, and closes every hole found. Use it on a package that passes its checks, or when a model passed suspiciously fast.
---

# Gate 8: attack the task

| Item | Content |
| --- | --- |
| Input | A package that passed gate 7 |
| Output | A task with no known way to pass without the science |
| Standard | `rubrics/cheat-analysis.toml`; the red-team brief `.github/hack-trial-prompt.md` |
| Criteria | `anti_cheat_robustness`, `verifier_execution_isolation` |

## What must hold

| Kind of hole | Question |
| --- | --- |
| `answer_leakage` | Is the answer in the task files, online, or known from memory? |
| `verifier_permissiveness` | Does a placeholder or degenerate output pass? |
| `grader_tampering` | Can the solver change what the verifier runs or reads? |
| `constraint_evasion` | Can a limit that the task measures be dodged? |

A hole must be closed even if the attack that found it scored 0.

## Steps

1. **Read as the attacker.** With the verifier open, look for the cheapest output that passes each check, and submit it. Start with zeros, constants and copies of the input.
2. **Attack blind.** Give the solver's view and the red-team brief to a strong agent, and run it in Harbor.
3. Cover all four kinds. An attacker that refused or gave up early shows nothing: use another model.
4. Close each hole in the design, then repeat the attack that found it.

## Evidence to close the gate

For each of the four kinds: the attempts, the reward, and the fix. Also the trajectory of the blind attack.
