# Six kinds of verifiable task

Use this file to turn a research idea into something a program can check. A task may combine several kinds.

| Kind | Given | Asked for | How to verify | Usual shortcut | Guard |
| --- | --- | --- | --- | --- | --- |
| Explanation | A system and something it does | The mechanism, as a model that runs | Test the model under changed conditions | Fitting a curve to the shown data | Interventions where a fitted curve breaks |
| Prediction | Past data and the setting | A predictor for unseen outcomes | Compare with real outcomes that stay hidden | Leakage between related samples; a good average that hides bad cases | Split by subject, experiment or time; grade the worst cases too |
| Inverse problem | Indirect, noisy or partial measurements | The hidden field, signal or structure | Reconstruction error against the hidden truth, and physical consistency | Fitting the clean public samples | Realistic noise and other regimes in the hidden cases |
| Design | Rules and hard constraints | A new configuration, scheme or plan | An independent simulator or checker for every constraint | Meeting most constraints and quietly breaking one | Check all of them, separately |
| Optimization | A working baseline and clear metrics | A better system | Measure correctness and cost on hidden cases | Trading accuracy for speed; storing answers; relying on small sizes | Pair every cost metric with a correctness check, at several sizes |
| Formal verification | A statement or a specification | A mathematical object and a machine-checked proof | Compile against a protected copy of the definitions | One constant case that automation closes | Quantify over parameters, dimensions or steps |

## Examples

- **Explanation**: find out why a numerical scheme loses stability, then predict what it does in new parameter regimes.
- **Prediction**: predict material properties or experimental outcomes for campaigns that are not in the data.
- **Inverse problem**: identify the parameters of a differential equation, or reconstruct an image from projections.
- **Design**: a discretization that preserves a given structure, or a control schedule within strict limits.
- **Optimization**: a preconditioner whose iteration count does not grow with the mesh, at a fixed accuracy.
- **Formal verification**: find a Lyapunov functional for a time integrator and prove stability for a whole range of step ratios.

## Before settling on one

- **Inverse problems**: do the public observations determine what is graded, to the tolerance asked? If several answers fit the data equally well, accept all of them or state the missing assumption (`specification_completeness` in `rubrics/trial-analysis.toml`).
- **Explanation**: grade what the model predicts, not a written explanation.
- **Optimization**: measured time depends on the hardware. Prefer iteration counts or operation counts where they mean the same thing.
- **Any kind**: the task grades the outcome. It may not prescribe the method (`outcome_verified`).
