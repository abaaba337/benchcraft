# AGENTS.md — benchcraft

## Scope

This file applies to the whole repository. benchcraft follows the standard process of Terminal-Bench-Science (TB-Science). It uses a set of skills to help experienced researchers turn their own results into high-quality benchmark tasks that meet the bar for merging into TB-Science.

The repository is private for now and will be open-sourced later.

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
| `skill/` | Skills for building benchmarks, one per stage | [`skill/AGENTS.md`](skill/AGENTS.md) |
| `dependency/` | External tools and pinned upstream rules | [`dependency/AGENTS.md`](dependency/AGENTS.md) |
| `benchmark/` | Benchmark cases built with the skills | [`benchmark/AGENTS.md`](benchmark/AGENTS.md) |
| `.agents/` | Harness: `BUGS.md` (problems and fixes), `GIT.md` (Git workflow and issue rules), `track/` (progress logs, one per working day) | — |

## Rules

1. **Upstream text is the standard**: read the TB-Science original before writing about a requirement, and name the file it comes from. Do not rely on memory.
2. **People own the science**: the user writes the task instruction and the reference solution. Skills only ask, check and scaffold.
3. **Write as if public**: treat every file that enters git history as something that will be published.
   - Task packages, reference solutions, hidden data, grading details, unpublished research and credentials stay out of the repository.
   - Do not present this project as an official TB-Science project.
4. **Do not make things up**: experimental results, references and model pass rates need a source. Mark unverified statements "To confirm:" and guesses "Inference:".
5. **Ask before costly runs**: get the user's confirmation before calling frontier models, using a GPU or running parameter sweeps. Run one computation at a time.
6. **Language**: everything in the repository is in English, including code, comments, skills, interface text, harness documents, logs and commit messages. The one exception is `README.zh-CN.md`.
   - Change `README.md` and `README.zh-CN.md` together; their content must match section by section.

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

- **Purpose**: researchers know the scientific problem but not the conventions of agent benchmarks. benchcraft fills that gap, so that they can build tasks from their own results that can be merged into TB-Science.
- **Structure**:

  ```
  research ──▶ frontend ──▶ skill ──▶ benchmark ──▶ TB-Science
              (dialogue)  (process and  (task packages)
                            judgement)
                               ▲
                           dependency
                   (upstream standards, tools)
  ```

- **Second track**: a benchmark of how well models develop benchmarks. With no human help and no hints, can a model write tasks that defeat other agents, or its own sub-agents, under proper isolation? It is meant to help advance recursive self-improvement.
- **Key decisions**:
  - There is one source for the standards: the pinned upstream rules. Skills refer to them, and the frontend calls the skills.
  - Skills do not write the task instruction or the reference solution, because upstream requires people to write them.
  - Task packages stay out of this repository's git history, because upstream does not allow a task to be published elsewhere.
- **Open**:
  - Where task packages are stored and backed up. Inference: a separate private repository fits best.
  - The form and the technology of the frontend.
  - The stages in `skill/`, which are a draft.
  - The open-source licence.
  - The topic and test cases of the first task.
