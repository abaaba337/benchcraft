<div align="center">

# benchcraft: Turn your research into benchmark tasks for AI agents

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg">
  <img src="assets/logo-light.svg" width="440" alt="benchcraft logo">
</picture>

[![How it works](https://img.shields.io/badge/HOW_IT_WORKS-000000?style=flat-square)](#how-it-works) [![Status: early development](https://img.shields.io/badge/EARLY_DEVELOPMENT-000000?style=flat-square)](#status)

**English** | [简体中文](README.zh-CN.md)

</div>

## Goals

benchcraft works on two questions, side by side.

**1. Help researchers build better benchmarks.** benchcraft uses a set of skills to help experienced researchers turn their own results into high-quality benchmark tasks. It follows the standard process of [Terminal-Bench-Science](https://github.com/harbor-framework/terminal-bench-science), and aims for tasks that meet its bar for merging. You bring the science and write the task yourself; benchcraft guides you through the process, builds the scaffolding and checks the result.

**2. Measure how well models build benchmarks.** With no human help and no hints, can a large model write tasks hard enough to defeat other agents, or even its own sub-agents? Authors and solvers are strictly isolated from each other. We want this benchmark to help advance recursive self-improvement (RSI).

## How it works

This is the planned process for building a task with benchcraft:

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/process-en-dark.svg">
  <img src="assets/process-en-light.svg" width="640" alt="Your research, then five steps: find a task, shape the proposal, build the task, test and refine, prepare the pull request. Building and testing repeat until every check passes.">
</picture>

| Stage | You | benchcraft |
| --- | --- | --- |
| Find a task | Provide papers, code and data | Suggests candidates and checks them against the proposal rubric |
| Shape the proposal | Write the proposal | Asks questions and simulates the review |
| Build the task | Write the instruction and the reference solution | Sets up the environment and drafts the verifier |
| Test and refine | Decide what counts as correct | Looks for ambiguities and shortcuts, and measures difficulty |
| Prepare the pull request | Review and submit | Runs the checks and collects the evidence |

</div>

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
