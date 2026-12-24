# benchcraft

[English](README.md) | **简体中文**

benchcraft 帮助科研人员把自己已发表或正在进行的研究，转化成高质量的 AI 智能体评测任务。它参照 [Terminal-Bench-Science](https://github.com/harbor-framework/terminal-bench-science) 的贡献流程，目标是让做出来的任务达到能合并进去的标准。

它面向在某个领域有科研积累的人。科学内容由你提供，任务由你自己写；benchcraft 带你走完流程，搭好框架，并检查结果。

本项目是独立项目，与 Terminal-Bench-Science 团队没有隶属关系。

## 目录

| 文件夹 | 内容 |
| --- | --- |
| `frontend/` | 用户交互界面 |
| `skill/` | 一组 skill，流程的每个阶段一个 |
| `dependency/` | 工具和固定版本的上游规范 |
| `benchmark/` | 用 benchcraft 做出来的评测案例 |

## 现状

开发初期，还没有可用的 skill、界面和评测案例。

取固定版本的 Terminal-Bench-Science 指南、评审标准和检查脚本：

```bash
dependency/fetch_upstream.sh
```
