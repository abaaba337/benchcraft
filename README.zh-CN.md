<div align="center">

# benchcraft：把你的研究变成 AI 智能体的评测任务

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg">
  <img src="assets/logo-light.svg" width="420" alt="benchcraft 标志">
</picture>

[![工作流程](https://img.shields.io/badge/工作流程-000000?style=flat-square)](#工作流程) [![现状：开发初期](https://img.shields.io/badge/开发初期-000000?style=flat-square)](#现状)

[English](README.md) | **简体中文**

</div>

benchcraft 帮助科研人员把自己已发表或正在进行的研究，转化成高质量的评测任务。它参照 [Terminal-Bench-Science](https://github.com/harbor-framework/terminal-bench-science) 的贡献流程，目标是让做出来的任务达到能合并进去的标准。

它面向在某个领域有科研积累的人。科学内容由你提供，任务由你自己写；benchcraft 带你走完流程，搭好框架，并检查结果。

## 工作流程

以下是计划中的流程：

```mermaid
flowchart LR
    A[你的研究] --> B[找题目]
    B --> C[理清提案]
    C --> D[搭建任务]
    D --> E[测试和改进]
    E --> F[准备 PR]
    E -. 反复 .-> D
```

| 阶段 | 你 | benchcraft |
| --- | --- | --- |
| 找题目 | 提供论文、代码和数据 | 给出候选题目，对照提案标准检查 |
| 理清提案 | 写提案 | 提问，并模拟评审 |
| 搭建任务 | 写任务说明和参考解 | 搭好环境，起草验证器 |
| 测试和改进 | 决定怎样算对 | 找歧义和可以钻的空子，测难度 |
| 准备 PR | 检查并提交 | 跑检查，整理证据 |

## 目录

| 文件夹 | 内容 |
| --- | --- |
| `frontend/` | 用户交互界面 |
| `skill/` | 引导各个阶段的一组 skill |
| `dependency/` | 工具和固定版本的上游规范 |
| `benchmark/` | 用 benchcraft 做出来的评测案例 |

## 现状

开发初期，还没有可用的 skill、界面和评测案例。

取固定版本的 Terminal-Bench-Science 指南、评审标准和检查脚本：

```bash
dependency/fetch_upstream.sh
```

本项目是独立项目，与 Terminal-Bench-Science 团队没有隶属关系。
