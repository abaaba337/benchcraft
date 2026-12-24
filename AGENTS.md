# AGENTS.md — Flow2Bench

## Scope

This file applies to the whole repository. The purpose of Flow2Bench is to help advance recursive self-improvement (RSI): models that build hard, sound benchmarks for models. Its skills take an agent, alone or together with a researcher, from a research problem to a finished benchmark task. The standard of Terminal-Bench-Science (TB-Science) is the yardstick for the result.

The repository is public.

Reading order:

1. This file.
2. The latest log in `.agents/track/`.
3. The `AGENTS.md` of the target folder, read level by level from the root.
4. For anything TB-Science requires: the original text in `dependency/upstream/`. If it is missing, run `dependency/fetch_upstream.sh` first.
5. For commits, staging, pushes or GitHub issues: `.agents/GIT.md`.
6. For errors, failing tests or unexpected results: `.agents/BUGS.md`. Write the finding back once it is fixed.

## Route Map

| Path | Content | Entry |
| --- | --- | --- |
| `AGENTS.md`, `CLAUDE.md` | This file; `CLAUDE.md` is the entry point and contains `@AGENTS.md` | — |
| `README.md`, `README.zh-CN.md` | User-facing description in English and Chinese, linked to each other at the top | — |
| `.gitignore` | Ignore rules | — |
| `assets/` | Icon and images for the project page | [`assets/AGENTS.md`](assets/AGENTS.md) |
| `frontend/` | User interface | [`frontend/AGENTS.md`](frontend/AGENTS.md) |
| `skill/` | Skills for building benchmarks, numbered in the order of the process | [`skill/AGENTS.md`](skill/AGENTS.md) |
| `dependency/` | External tools and pinned upstream rules | [`dependency/AGENTS.md`](dependency/AGENTS.md) |
| `benchmark/` | Benchmark cases built with the skills | [`benchmark/AGENTS.md`](benchmark/AGENTS.md) |
| `.githooks/` | Hook that refuses direct pushes to `main` | — |
| `.agents/` | Harness: `BUGS.md` (problems and fixes), `GIT.md` (Git workflow and issue rules), `track/` (progress logs, one per working day) | — |

## Rules

1. **Upstream text is the standard**: read the TB-Science original before writing about a requirement, and name the file it comes from. Do not rely on memory.
2. **The core skill is mandatory**: every benchmark task passes the ten gates of `skill/00-tbs-development/`, in order, with evidence on record. No gate is skipped, by a person or by a model.
3. **Do not limit the agent**: an agent may do every step, including the instruction, the reference solution and the hardening. Submitting tasks to TB-Science is not part of this project.
4. **Everything here is public**: every pushed branch, issue and pull request can be read by anyone.
   - Task packages, reference solutions, hidden data, grading details, unpublished research and credentials stay out of the repository.
   - Do not present this project as an official TB-Science project.
5. **Do not make things up**: experimental results, references and model pass rates need a source. Mark unverified statements "To confirm:" and guesses "Inference:".
6. **Ask before costly runs**: agree with the user on a budget before calling frontier models, using a GPU or running parameter sweeps. Within the budget, no further confirmation is needed. Run one computation at a time.
7. **Language**: everything in the repository is in English, including code, comments, skills, interface text, harness documents, logs and commit messages. The one exception is `README.zh-CN.md`.
   - Change `README.md` and `README.zh-CN.md` together; their content must match section by section.
8. **Setup**: in a fresh clone, or when a tool is missing, follow "Setup" in [`dependency/AGENTS.md`](dependency/AGENTS.md). Tell the user before installing anything on their machine, and leave signing in to them.
9. **Own branch, then a pull request**: before changing anything, leave `main` for a branch named `<GitHub login>/<task-name>`. `main` changes only through pull requests. Details are in `.agents/GIT.md`.

## Harness rules

1. **Keep files few**

   - The harness at the root is only `CLAUDE.md`, `AGENTS.md`, and `BUGS.md`, `GIT.md` and `track/` under `.agents/`.
   - Each folder has one rule file, its own `AGENTS.md`. There is no `AGENTS.md` inside `.agents/`, and no `CLAUDE.md` in subfolders.
   - The root `AGENTS.md` has exactly five sections: Scope, Route Map, Rules, Harness rules, Design. A subfolder's has Scope and Route Map, plus Rules when it has local rules.
   - Do not create `DESIGN.md`, `ISSUE.md`, `PROGRESS.md`, `COMMAND.md`, `TODO.md`, `PROJECT_HANDOFF.md` or `inbox/`. To-dos live in this repository's GitHub issues.
   - `track/` exists only at the root. A code folder with many problems may have its own `BUGS.md`.

2. **Self-contained and tracked**

   - The harness and the READMEs contain no paths outside the repository.
   - The harness is committed with the repository. Only local session state (`.claude/`, `.codex/`) is ignored.
   - Commit or push only when the user asks.
   - The READMEs are for users and do not describe the harness.

3. **Readability**: people check these documents.

   - Leave a blank line around headings, paragraphs, lists, tables and code blocks.
   - Use numbered lists for steps, bullets for parallel points, tables for items with several attributes.
   - State each rule in one place and refer to it elsewhere by section name or number. Do not open a section for one or two lines.
   - One idea per item, in short sentences.
   - `AGENTS.md` and `GIT.md` describe only what holds now. History goes to `track/`.

4. **Route Map**

   - Every folder has an `AGENTS.md` with a Route Map that lists only the files and folders at its own level. What is inside a subfolder is described by that subfolder.
   - Folders without an `AGENTS.md`: generated or ignored ones (`.venv/`, `.git/`, fetched upstream rules, task packages) and the harness itself (`.agents/`, `.claude/`, `.vscode/`).
   - Combine batches of similar files into one row, with the naming pattern and the count.
   - Update the Route Map whenever files are added, removed, renamed or moved.
   - Rules live at the level they apply to. References point downwards only.

5. **BUGS records**

   - Look the symptom up in `.agents/BUGS.md` before trying anything new, and go through the listed checks in order.
   - Every problem that was actually debugged gets an entry there; a log entry alone is not enough.
   - The entry format and the merging rules are in `BUGS.md`.

6. **Track logs**: one `.agents/track/yyyy-mm-dd.md` per working day, with exactly four sections:

   1. **Initial state**: copied from the previous log's final state. The first log says "No earlier log."
   2. **Entries**: what was done and what was verified. Leave a blank line between entries, and split long ones into sub-items. Leave out formatting and wording tweaks.
   3. **Final state**: two items. "Updated" lists what was changed, added, removed or moved, and whether it is committed. "Untouched" lists related parts that were left alone.
   4. **Summary**: one or two sentences on what the day achieved.

   Read the latest log before starting, and add to the day's log after finishing a piece of work. Do not compress old logs.

## Design

- **Purpose**: advance RSI. A model that can build a hard and sound benchmark can find out what models cannot do yet, which is a step towards improving them.
- **Evaluation**: a finished task goes through our review sandbox, which replays the TB-Science review pipeline, and joins our benchmark when it is accepted. The other measure is whether it defeats other agents, or the author's own sub-agents, under strict isolation. The TB-Science standard is a measure, not the purpose.
- **Structure**:

  ```
  research ──▶ frontend ──▶ skill ──▶ benchmark ──▶ evaluation
              (workbench) (one per       (task        (review sandbox,
                           stage)        packages)     other agents)
                               ▲
                           dependency
                   (upstream standards, tools)
  ```

- **Key decisions**:
  - There is one source for the standards: the pinned upstream rules. Skills refer to them, and the frontend calls the skills.
  - The process has ten gates. One core skill holds the order and the common rules, and each gate has its own skill, so that an agent reads the methods and the experience at the moment it needs them.
  - An agent may write every part of a task. The gate record says who or what wrote it.
  - The frontend is a local web page served by the Python standard library. It runs the user's own agent CLI in a terminal inside the page, so that nobody needs an IDE and the project never handles credentials.
  - Task packages stay out of this repository's git history, because a published task no longer measures anything.
- **Open**:
  - Where task packages are stored and backed up. Inference: a separate private repository fits best.
  - The open-source licence.
  - The topic and test cases of the first task.
