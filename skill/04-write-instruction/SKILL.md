---
name: 04-write-instruction
description: Gate 4 of benchmark development. Writes and tests instruction.md so that an independent expert could solve the task from the text alone, without hints and without hidden requirements. Use it to write, review or change a task instruction.
---

# Gate 4: write the instruction

| Item | Content |
| --- | --- |
| Input | The proposal and the environment |
| Output | `instruction.md` |
| Standard | `CONTRIBUTING.md`, "instruction.md" |
| Criteria | `well_specified`, `instruction_clarity`, `instruction_voice`, `structured_data_schema`, `resource_disclosure` |

## What must hold

- An independent expert with no access to the author could solve the task from the text.
- A convention that is standard in the field is left out. Where two are defensible, the text picks one. What expertise cannot recover is stated: paths, schemas, hidden inputs drawn differently from the public ones, limits on code the verifier runs.
- Every metric that decides the result is named. Threshold values are normally withheld. State one only when the solver has to trade it against something else, or when it is part of the science.
- Hidden cases stay inside a range that the text states.
- The text describes the outcome, not the method, and gives no hints.
- It speaks as the task, not as the grader: no "reward", "rejected" or "the grader checks".
- Paths are absolute, and the last line is `You have 28800 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.`

The best instructions take two or three paragraphs.

Never make a task harder by leaving something out. A vague instruction can stop a strong model, but that failure says nothing about the model, and the run does not count.

## Steps

1. Write the text: the goal first, then inputs, outputs, and what the result must satisfy.
2. Give it, with the public files only, to a fresh agent in the role of an independent expert. It lists every point it would have to guess: units, signs, coordinates, formats, names, choices with more than one defensible answer.
3. Ask another fresh agent to write down what a verifier for this text would check. Differences from your own plan are gaps in the text.
4. Settle every point: state it, or note that it is standard in the field.

## Evidence to close the gate

Who wrote the text, the points raised by the readers, and how each was settled.
