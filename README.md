<div align="center">

# benchcraft: Turn your research into benchmark tasks for AI agents

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg">
  <img src="assets/logo-light.svg" width="420" alt="benchcraft logo">
</picture>

[![How it works](https://img.shields.io/badge/HOW_IT_WORKS-000000?style=flat-square)](#how-it-works) [![Status: early development](https://img.shields.io/badge/EARLY_DEVELOPMENT-000000?style=flat-square)](#status)

**English** | [简体中文](README.zh-CN.md)

</div>

benchcraft helps researchers turn their own published or ongoing work into high-quality benchmark tasks. It follows the contribution process of [Terminal-Bench-Science](https://github.com/harbor-framework/terminal-bench-science), and aims for tasks that meet its bar for merging.

It is meant for people with research experience in a field. You bring the science and write the task yourself; benchcraft guides you through the process, builds the scaffolding and checks the result.

## How it works

This is the planned process:

```mermaid
flowchart LR
    A[Your research] --> B[Find a task]
    B --> C[Shape the proposal]
    C --> D[Build the task]
    D --> E[Test and refine]
    E --> F[Prepare the pull request]
    E -. repeat .-> D
```

| Stage | You | benchcraft |
| --- | --- | --- |
| Find a task | Provide papers, code and data | Suggests candidates and checks them against the proposal rubric |
| Shape the proposal | Write the proposal | Asks questions and simulates the review |
| Build the task | Write the instruction and the reference solution | Sets up the environment and drafts the verifier |
| Test and refine | Decide what counts as correct | Looks for ambiguities and shortcuts, and measures difficulty |
| Prepare the pull request | Review and submit | Runs the checks and collects the evidence |

## Layout

| Folder | Content |
| --- | --- |
| `frontend/` | User interface |
| `skill/` | Skills that guide each stage of the process |
| `dependency/` | Tools and pinned upstream rules |
| `benchmark/` | Benchmark cases developed with benchcraft |

## Status

Early development. No skill, interface or benchmark case is available yet.

To fetch the pinned Terminal-Bench-Science guides, rubrics and checks:

```bash
dependency/fetch_upstream.sh
```

This is an independent project and is not affiliated with the Terminal-Bench-Science team.
