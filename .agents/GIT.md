# GIT.md — Git and issue rules

Remote: `abaaba337/benchcraft`, public. The harness (`.agents/`, `AGENTS.md`, `CLAUDE.md`) is committed with the repository.

## Part 1: Git

### 1. Principles

- Run `git commit` and `git push` only when the user asks.
- One commit has one clear purpose. Commit the frontend, skills and dependencies separately.
- Treat unrelated changes as the user's work: do not edit, reformat or revert them.
- Do not use `git reset --hard` or `git checkout --` on an unclear request.
- **`main` changes only through pull requests**, for everyone, the owner included. Never push to it directly.
- **Everyone who builds a benchmark works on their own branch**, `<GitHub login>/<task-name>`, started from the latest `main`. Nobody pushes to another person's branch unless asked. Other work uses `<GitHub login>/<topic>`.
- Task packages stay out of these branches too: a pushed branch is as public as `main`. A branch carries the case card and improvements to the skills, the tools and the frontend.
- Never force-push, delete remote branches or rewrite remote history.
- Before pushing, show what will go out: `git log origin/main..HEAD --oneline` and `git diff --stat origin/main..HEAD`.

### 2. Commit steps

The order is fixed:

1. **Scope**: `git status --short`, `git diff --stat`. On `main`, create your branch first: `git switch -c <login>/<task-name>`.
2. **Sync**: `git fetch origin`. If the branch is behind `origin/main`, merge it: `git merge origin/main`. Resolve conflicts by hand, never with `-X ours` or `-X theirs`, then rerun the affected tests.
3. **Issue audit**: follow Part 2, section 5, and report the one-line summary.
4. **Stage**: `git add <file> ...` with explicit paths, never `git add -A` or `git add .`. Check with `git diff --cached --name-only`.
5. **Message**: follow section 4 and run the word check.
6. **Commit**.
7. **Pull request**, when the user asks: `git push -u origin <branch>`, then `gh pr create --base main`. Title and description follow section 4. After the merge, close the issues it completes with the comment "Landed: <commit>", and delete the branch only if its owner agrees.

**Protection of `main`.** The GitHub ruleset "Protect main" is active:

- A change needs a pull request with one approval, and every review thread resolved. New commits cancel earlier approvals.
- Force pushes to `main` and deleting it are refused.
- `abaaba337`, `Homingdung` and `yuewu2` may merge a pull request without meeting these conditions. The exemption holds only for pull requests, so they cannot push to `main` directly either. People who join later are not exempt.
- An exempt merge needs the user's word: do not use `gh pr merge --admin` without being asked.

The hook `.githooks/pre-push` refuses the same pushes before they leave the computer, in clones that have run `git config core.hooksPath .githooks`. To see the ruleset: `gh api repos/abaaba337/benchcraft/rules/branches/main`.

### 3. What to commit

| Type | Files | When |
| --- | --- | --- |
| Skill | `skill/**` | After trying it on a real example |
| Frontend | `frontend/**` | After it starts and the changed actions work |
| Dependency | `dependency/**` | After the script has run successfully |
| Case card | `benchmark/AGENTS.md` | After the review sandbox accepts the task |
| Harness | `.agents/**`, `AGENTS.md`, `CLAUDE.md`, `README.md`, `README.zh-CN.md` | After a real change to rules, logs or descriptions |
| Images | `assets/**` | After checking the exported files |
| Configuration | `.gitignore` | When it changes |

Never commit the following, not even with `git add -f`:

- Task packages in `benchmark/<task>/`, or any reference solution, verifier or hidden data
- The fetched upstream rules in `dependency/upstream/`
- Local session state: `.claude/`, `.codex/`
- Data, checkpoints and caches that can be rebuilt
- `.venv/`, `node_modules/`, `__pycache__/`, credentials

### 4. Commit messages

- English, ASCII only, short imperative sentences.
- Give the issue number and item ID in brackets where relevant, such as `(issue #6 H6)`. Do not use `Closes #n` or `Fixes #n`; close issues by hand.
- No authorship trailers for tools.
- Forbidden words (whole words, any case): `ai`, `agent`, `agents`, `codex`, `claude`, `openai`, `copilot`, `llm`, `gpt`, `anthropic`.

```bash
echo "your message" | grep -iE '\b(ai|agent|agents|codex|claude|openai|copilot|llm|gpt|anthropic)\b'
# any output means: choose another message
```

Examples:

```
Add the find-task skill
Pin the upstream rules to a newer commit
```

## Part 2: Issues

### 1. Types

Each issue has exactly one type:

| Type | Use | Lifetime |
| --- | --- | --- |
| `Mainline` | Long-term state and to-dos of one area; one per area | Stays open |
| `Plan` | A stretch of work with a deadline | Closed after the deadline check; unfinished items move to the next plan |
| `Feature` | A bounded deliverable that can be accepted | Closed when every box is ticked |
| `Bug` | A reproduced problem: description, cause, fix | Closed after the fix is verified and recorded in `.agents/BUGS.md` |
| `Tech debt` | What is owed, why it waits, when it is paid | Closed when paid |
| `Doc` | A living document or record, without to-dos | Closed when outdated |
| `Research` | Findings with sources and quotes, without to-dos | Extended in place |
| `Revision` | Item-by-item table for one round of outside comments | Closed when every item is confirmed; a new round gets a new issue |

Merge content on the same area into one issue, and close the other with "Merged into #n".

### 2. Titles, labels and types

Format: `[Type][Px] Area: one line`, with no space between the brackets:

```
[Mainline][P1] Skill: stages from research to merged task
[Bug][P2] Frontend: draft is lost on reload
```

| Priority | Meaning |
| --- | --- |
| `P0` | Blocks a deadline or is causing damage |
| `P1` | Next stage |
| `P2` | Valuable, can be scheduled |
| `P3` | Long-term or reference |

- No status words or progress numbers in titles. Progress is shown by the checkboxes.
- Every issue, open or closed, has a type label and a priority label that match its brackets. Drop the priority label and `[Px]` when closing.
- Superseded issues end with `(superseded by #n)`.
- GitHub's Type field: `Feature` for Feature, `Bug` for Bug, `Task` for everything else.
- Create the labels before opening the first issue, and do not use GitHub's default labels:

| Label | Colour | Label | Colour |
| --- | --- | --- | --- |
| `P0` | `F2B8B5` | `Feature` | `DCD3F0` |
| `P1` | `F6D2B0` | `Bug` | `F0C9C9` |
| `P2` | `F3E3B3` | `Tech debt` | `E8DCCB` |
| `P3` | `DCE3EA` | `Doc` | `E3E3E3` |
| `Mainline` | `C7D9F2` | `Research` | `D2EAD9` |
| `Plan` | `CFE8EE` | `Revision` | `EED3E3` |

### 3. Body and lifecycle

- Everything someone still has to do is a `- [ ]` item. Facts, conclusions and standing rules are plain bullets.
- Each to-do carries its own check and expected result, indented below it. Leave them out if nothing specific can be said.
- **Edit the body in place**. Comments are only for discussion and for one closing line; move conclusions back into the body.
- To edit: fetch the latest body with `gh issue view <n> --json body -q .body`, change it locally, then run `gh issue edit <n> --body-file ...`. Keep a local backup.
- Delete completed items from the body, except in `Revision` issues.

| Stage | What to do |
| --- | --- |
| Open | Search with `gh issue list --search` and update an existing issue if there is one. The first line of the body is `Parent: #n`, except for a `Mainline` |
| Update | Update related issues after each finished piece of work, without being asked |
| Close | Remove `[Px]` and comment "Merged into #n" or "Landed: <commit>" |

### 4. `Revision` issues

- Start with a reading guide: how positions are written (`file:line`, with the date), source abbreviations, categories and markers.
- Group items by category, most complex first. An item ID is a category prefix plus a number and never changes.
- Item format:

  ```
  - [ ] <marker> **ID | source | position | priority**
    - Original: "..."
    - Reviewer: exact words
    - Suggestion: ...
    - **Reply** (draft / confirmed): ...
  ```

- Markers: 🟥 confirmed by the user, 🟦 drafted and waiting for the user, ⏸️ postponed, 🟩 shelved with a reason, none for not started.
- **An item is done only when the user confirms it.** Then tick it, set 🟥, replace the suggestion with the reply, and move it into a collapsed "Completed" block at the end of its category, sorted by ID.
- Keep only the latest record of each item, and put only the adopted change in the reply.

### 5. Issue audit before every commit

Run it after syncing, even for commits that only touch `.md` files:

```bash
gh issue list --state open --limit 100 --json number,title,body \
  --jq '.[] | "#\(.number) \(.title)  done=\((.body // "") | split("- [x]") | length - 1) open=\((.body // "") | split("- [ ]") | length - 1)"'
```

The audit checks the repository against the issues, not just their format. Open the code or results behind each ticked item and confirm that it is done.

| Check | Fix on the spot |
| --- | --- |
| Matches the repository | Tick what is done, untick what is not, close what is finished. Never confirm a `Revision` item for the user |
| Title | Correct the format; remove status words and progress numbers |
| Structure | Add missing checks and expected results; move to-dos out of `Doc` and `Research` |
| No duplicates | One `Mainline` per area; merge and close the rest |
| Clean-up | Remove completed items and outdated references |
| Logs | The latest `track/` log agrees with the issues; no `TODO.md` has appeared |

Report one line before committing, even when there are no open issues:

```
Issue audit: N open | M changed (ticked a / unticked b / closed c / titles d) | K left (reason)
```

Leave decisions that belong to the user, and text written by others, unchanged, and mention them in the reply.
