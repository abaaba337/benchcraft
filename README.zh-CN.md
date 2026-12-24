<div align="center">

# benchcraft：把你的研究变成 AI 智能体的评测任务

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg">
  <img src="assets/logo-light.svg" width="440" alt="benchcraft 标志">
</picture>

[![工作流程](https://img.shields.io/badge/工作流程-000000?style=flat-square)](#工作流程) [![现状：开发初期](https://img.shields.io/badge/开发初期-000000?style=flat-square)](#现状)

[English](README.md) | **简体中文**

</div>

## 目标

benchcraft 同步做两件事。

**1. 帮助科研人员做出更好的 benchmark。** benchcraft 用一组 skill，帮助有科研积累的研究人员把自己的成果转化成高质量的评测任务。它参照 [Terminal-Bench-Science](https://github.com/harbor-framework/terminal-bench-science) 的标准流程，目标是让任务达到能合并进去的标准。科学内容由你提供，任务由你自己写；benchcraft 带你走完流程，搭好框架，并检查结果。

**2. 评测大模型开发 benchmark 的能力。** 在没有人类帮助和提示的情况下，大模型能不能出足够难的题，难倒其他智能体，甚至难倒它自己的子智能体？出题方和解题方严格隔离。我们希望这个 benchmark 有助于推动递归式自我改进（RSI）。

## 工作流程

以下是计划中用 benchcraft 做一个任务的流程：

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/process-zh-dark.svg">
  <img src="assets/process-zh-light.svg" width="640" alt="从你的研究出发，分五步：找题目、理清提案、搭建任务、测试和改进、准备 PR。搭建和测试反复进行，直到检查全部通过。">
</picture>

| 阶段 | 你 | benchcraft |
| --- | --- | --- |
| 找题目 | 提供论文、代码和数据 | 给出候选题目，对照提案标准检查 |
| 理清提案 | 写提案 | 提问，并模拟评审 |
| 搭建任务 | 写任务说明和参考解 | 搭好环境，起草验证器 |
| 测试和改进 | 决定怎样算对 | 找歧义和可以钻的空子，测难度 |
| 准备 PR | 检查并提交 | 跑检查，整理证据 |

</div>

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
