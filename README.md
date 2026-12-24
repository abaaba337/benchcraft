# benchcraft

**English** | [简体中文](README.zh-CN.md)

benchcraft helps researchers turn their own published or ongoing work into high-quality benchmark tasks for AI agents. It follows the contribution process of [Terminal-Bench-Science](https://github.com/harbor-framework/terminal-bench-science), and aims for tasks that meet its bar for merging.

It is meant for people with research experience in a field. You bring the science and write the task yourself; benchcraft guides you through the process, builds the scaffolding and checks the result.

This is an independent project and is not affiliated with the Terminal-Bench-Science team.

## Layout

| Folder | Content |
| --- | --- |
| `frontend/` | User interface |
| `skill/` | Skills, one per stage of the process |
| `dependency/` | Tools and pinned upstream rules |
| `benchmark/` | Benchmark cases developed with benchcraft |

## Status

Early development. No skill, interface or benchmark case is available yet.

To fetch the pinned Terminal-Bench-Science guides, rubrics and checks:

```bash
dependency/fetch_upstream.sh
```
