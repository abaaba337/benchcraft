# AGENTS.md — 00-tbs-development

## Scope

The core skill: the order of the ten gates, the rules that hold at all of them, and the gate record.

## Route Map

| Path | Content |
| --- | --- |
| `SKILL.md` | The gates, the common rules and what a change reopens |
| `AGENTS.md` | This file |
| `templates/` | The gate record to copy for each task |
| `scripts/` | Checks of the gate record and of the task package |

## Rules

1. After a change of the pinned upstream commit, compare every stage skill with the new text.
2. The table in the gate record, `scripts/gate.py`, `SKILL.md` and the skill folders list the same gates. Change them together, and check the frontend, which reads the record.
