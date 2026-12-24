---
name: 03-build-environment
description: Gate 3 of benchmark development. Creates the Harbor task package, task.toml, the Docker images and the data hosting so that builds are reproducible and nothing leaks to the solver. Use it to start a task package or to change its environment or resources.
---

# Gate 3: build the environment

| Item | Content |
| --- | --- |
| Input | The proposal from gate 2 |
| Output | A task package whose agent image and verifier image both build |
| Standard | `CONTRIBUTING.md`, "Create your Task"; `task-template.toml` |
| Criteria | `environment_hygiene`, `deterministic_reproducible`, `resource_configuration`, `task_toml_schema`, `task_name` |

## Steps

1. Create the skeleton with upstream's own command, from the root of a copy of the upstream repository, so that canary strings and fields are right:

   ```bash
   harbor tasks init <task-name> --include-canary-strings --metadata-template task-template.toml -p tasks/<domain>/<field>/
   ```

2. Fill in `task.toml` from the comments in the template. These values are easy to get wrong:

   | Field | Required |
   | --- | --- |
   | `artifacts` | At the top level, listing every output the verifier needs |
   | `[task] name` | `terminal-bench-science/<task-name>`; the name is kebab-case, at most three parts |
   | `[agent] timeout_sec` | Exactly `28800.0` |
   | `[environment] network_mode` | `"public"` |
   | `[verifier] environment_mode` | `"separate"` |
   | `[verifier.environment]` | `network_mode = "no-network"`, and all of `cpus`, `memory_mb`, `storage_mb`, `gpus` |
   | Resources | CPU tasks: at most 4 CPUs and 16 GB. GPU tasks: one H100 and `backend = "hosted"` |

3. Fix the dependencies and the hardware limits, so that every model starts from the same line. Pin Python packages, not apt packages. Do not use `nproc`: it returns the number of CPUs of the host.
4. Copy nothing from `solution/` or `tests/` into the agent's image. Then look inside the built image, including its layers, for answers, generators and leftover files.
5. Files over 100 MB go to a dataset host and are fetched while the image is built, pinned to a full commit hash and a checksum.
6. Run the heaviest correct solution you have. Timeouts and memory limits must be stable, with ample room.
7. Record how the data was made in `authoring/provenance/`.

## Evidence to close the gate

Both build logs, and what was found when looking inside the agent's image.
