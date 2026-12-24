# Making a task harder

Use this file when models pass more often than the upstream target. Pick the direction that answers what the models did, and combine directions only when one is not enough.

## Four directions

### 1. Take the task out of the greenhouse

- **Why models pass**: clean textbook inputs match solutions they know.
- **Change**: realistic noise, missing data, irregular geometry, non-uniform coefficients, coupled effects.
- **Condition**: the instruction states what kind of data to expect.
- **Example**: from a cube with a uniform mesh to a curved domain with strong anisotropy, or to coefficients that jump.

### 2. Make the chain longer

- **Why models pass**: one or two steps are easy to get right, and short runs hide slow errors.
- **Change**: longer simulated time, or more dependent stages, so that an early mistake spoils the end. Add a cost limit that rules out brute force and leaves the reference solution ample room.
- **Condition**: a limit on submitted code is stated in the instruction and enforced by the verifier (`resource_disclosure`).
- **Example**: a time horizon at which a scheme that does not preserve the structure drifts visibly.
- **Sign that it is needed**: over the present horizon, good and poor solutions give nearly the same result.

### 3. Test outside the public cases

- **Why models pass**: a method tuned to the examples also does well on similar hidden cases, and an average hides the bad ones.
- **Change**: hidden cases from other scales, geometries or parameter ranges, and a metric on the worst cases.
- **Condition**: the instruction says that the hidden inputs are drawn differently, gives the range the solution must cover, and names the worst-case metric. It does not list the cases.
- **Example**: public cases at moderate parameters, hidden ones up to the end of the stated range.

### 4. Strengthen the reference solution

- **Why models pass**: the reference is slow prototype code, so the bar set from it is low.
- **Change**: improve the reference (`05-build-solution`), then calibrate the verifier again.
- **Condition**: the bar still accepts any correct method. It must not fit only the reference (`essential_difficulty`).

## What never counts as difficulty

| Do not | Why |
| --- | --- |
| Leave the instruction vague or incomplete | Fails `well_specified` |
| Add unannounced special cases or format traps | Tests guessing, not skill |
| Tighten a tolerance until only the reference passes | Fails `essential_difficulty` |
| Set very short time limits | Results depend on the machine |
| Rely on obscure interfaces or a broken environment | A technical obstacle, not science |
| Pile up routine work | Volume is not difficulty (`rubrics/task-proposal.md`, Difficult) |
| Try many tasks and keep those that current models happen to fail | Finds gaps that the next model closes (`CONTRIBUTING.md`, Task Difficulty) |

If no direction makes the science harder, the idea is too easy. Say so, and go back to gate 1.
