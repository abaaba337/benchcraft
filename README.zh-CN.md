<div align="center">

# Flow2Bench：把你的研究变成 AI 智能体的评测任务

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/flow2bench-wide-dark.svg">
  <img src="assets/flow2bench-wide-light.svg" width="480" alt="Flow2Bench 标志">
</picture>

[![工作流程](https://img.shields.io/badge/工作流程-1E293B?style=flat-square)](#工作流程) [![现状：开发初期](https://img.shields.io/badge/开发初期-10B981?style=flat-square)](#现状)

[English](README.md) | **简体中文**

</div>

## 目标

Flow2Bench 的最终目的是推动**递归式自我改进（RSI）**：让大模型自己做出足够难的 benchmark，找出大模型现在还做不到的事。

**开发。** Flow2Bench 把开发一个评测任务的过程拆成多个环节，从找题目到完整的任务包，每个环节给智能体一个 skill。智能体可以独立走完全程，也可以和科研人员合作，由科研人员提供问题和专业知识。

**评估。** 一个任务好不好，看两个问题。它能通过我们的评审沙箱吗？沙箱模拟的是 [Terminal-Bench-Science](https://github.com/harbor-framework/terminal-bench-science) 的评审流水线，那是一个以真实科研工作为题的成熟 benchmark。在出题方和解题方严格隔离的前提下，它能不能难倒其他智能体，甚至难倒出题方自己的子智能体？

## 工作流程

以下是用 Flow2Bench 做一个任务的流程。每个阶段都可以由智能体完成，你也可以随时介入。

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/workflow-zh-dark.svg">
  <img src="assets/workflow-zh-light.svg" width="640" alt="从你的研究出发，分五步：找题目、理清提案、搭建任务、测试和改进、提交沙箱评审。搭建和测试反复进行，直到检查全部通过。">
</picture>

| 阶段 | 做什么 | skill |
| --- | --- | --- |
| 找题目 | 从论文、代码和数据里找出够难、又能用程序检验的问题 | `01-find-task` |
| 理清提案 | 先试一个小规模版本，再对照提案标准判断 | `02-shape-proposal` |
| 搭建任务 | 做好环境、任务说明、参考解和验证器 | `03-build-environment`、`04-write-instruction`、`05-build-solution`、`06-build-verifier` |
| 测试和改进 | 跑完所有检查，攻击任务，测难度并加难 | `07-run-checks`、`08-attack-task`、`09-measure-difficulty` |
| 提交沙箱评审 | 模拟 Terminal-Bench-Science 的评审流水线，通过的任务收入我们的 benchmark | `10-submit-task`、`11-review-task` |

</div>

## 快速开始

Flow2Bench 可以在 Linux、macOS 和 Windows 的 WSL 2 里运行。在 Windows 上，所有步骤都在 WSL 里做。

**1. 准备工具**

| 工具 | 用途 |
| --- | --- |
| [Git](https://git-scm.com/downloads) 和 [Python](https://www.python.org/downloads/) 3.11 或更高版本 | 所有步骤 |
| 一个智能体：[Claude Code](https://code.claude.com/docs/en/setup)、[Codex](https://learn.chatgpt.com/docs/codex/cli) 或 [Antigravity](https://antigravity.google/docs/cli/install) | 开发任务；装一个，用自己的账号登录 |
| [uv](https://docs.astral.sh/uv/getting-started/installation/) | 安装 Harbor，检查和已发布任务的相似度 |
| [Harbor](https://pypi.org/project/harbor/0.30.0/) 0.30.0 和 [Docker](https://docs.docker.com/get-started/get-docker/) | 在容器里运行任务；可以以后再装 |

在 Windows 上用 Docker Desktop 时，还要打开 [WSL 集成](https://docs.docker.com/desktop/features/wsl/)。

**2. 下载 Flow2Bench 和固定版本的 Terminal-Bench-Science 规范**

```bash
git clone https://github.com/abaaba337/flow2bench.git
cd flow2bench
git config core.hooksPath .githooks   # 拦住直接推送到 main
dependency/fetch_upstream.sh
```

规范约 15 MB。相似度检查还需要已发布的任务，总共 4.2 GB，随时可以补上：

```bash
dependency/fetch_upstream.sh --with-tasks
```

**3. 安装 Harbor**

```bash
uv tool install --python 3.12 harbor==0.30.0
```

**4. 启动工作台**

```bash
frontend/workbench
```

在浏览器里打开它打印的地址。不要把地址分享给别人：拿到它就能完全访问你在这台电脑上的账户。工作台会一直运行，按 Ctrl+C 停止。

**5. 检查是否装好**

另开一个终端，在 `flow2bench` 文件夹里运行：

```bash
python3 skill/10-submit-task/scripts/test_sandbox.py   # 最后一行是 OK
harbor --version                                       # 输出 0.30.0
docker info                                            # 有 Server 一节，没有报错
```

第一条命令用替身测试评审沙箱，不需要 Harbor 和 Docker，也不花钱。工作台的 Test 一步也会显示还缺哪些工具。

使用智能体会消耗你在对应服务商的套餐或额度。评审、模型试跑和攻击测试也要调用模型，需要相应服务商的凭据，费用可能高得多，请先定好预算。

## 协作方式

每个人都在自己的分支上开发，`main` 只能通过 pull request 合并，合并前需要一人批准。没有写权限时，先 [fork](https://github.com/abaaba337/flow2bench/fork) 本仓库，再从你的 fork 提 pull request。

```bash
git fetch origin
git switch -c <你的 GitHub 用户名>/<任务名> origin/main
# 开发、提交，然后：
git push -u origin HEAD
gh pr create --base main
```

任务包只留在你的电脑上，或放进你自己的私有仓库。Git 在这里会忽略它们，这样任何分支都不会泄露解法。

## 目录

| 文件夹 | 内容 |
| --- | --- |
| `frontend/` | 用户交互界面 |
| `skill/` | 一个管流程的核心 skill，加上每个环节各一个 skill |
| `dependency/` | 工具和固定版本的上游规范 |
| `benchmark/` | 用 Flow2Bench 做出来的评测案例 |

## 现状

开发初期。skill 已经写好：`00-tbs-development` 是每个任务都必须遵守的流程，另外十个对应流程的各个环节，`11-review-task` 是评审标准，从 Terminal-Bench-Science 真人评审的意见里学来。skill 和评审沙箱都还没有在完整的任务上用过。

本项目是独立项目，与 Terminal-Bench-Science 团队没有隶属关系。
