---
title: 不要再盲目等待 GitHub Actions
description: gh watch 为什么会让代理式 harness 停滞，以及 gh-actions-monitor 如何恢复有界、可观察的 CI 轮询。
date: 2026-12-04
slug: gh-actions-monitor-cn
---

# 不要再盲目等待 GitHub Actions

[`gh-actions-monitor`](https://github.com/prompt-cult/gh-action-monitor) 是一个小型轮询工具，适用于需要获取 GitHub Actions 运行或 PR 检查最新状态、又不愿信任 `gh --watch` 的代理。仓库：
[`prompt-cult/gh-action-monitor`](https://github.com/prompt-cult/gh-action-monitor)。
0.2.3 版本新增了安全的全局日志 opt-in，每次调用都会生成唯一文件。

## 故障模式

`gh watch` 在终端里看起来合理，但在代理式 harness 中仍可能出错。长时间盲目睡眠会掩盖状态变化。刷新终于到来时，结果可能已经过期，harness 可能已接近自己的超时，而代理在等待期间没有获得任何有用信息。最坏的情况是，运行早已失败，但会话仍在睡眠。

包装脚本正是为了防止这种工作停滞。它以较短间隔轮询最新的 `gh` 状态，并在被监控的运行或检查完成后立即返回。Lua 实现仍是规范版本；POSIX `sh` 包装脚本只增加运行时检测和可选的进程控制。

## 基本用法

监控单个运行：

```sh
gh-actions-monitor run RUN_ID \
  --repo OWNER/REPO \
  --interval 15 \
  --soft-deadline 480 \
  --timeout 1200
```

监控 PR 上的所有检查，并在失败时立即返回：

```sh
gh-actions-monitor pr-checks PR_NUMBER \
  --repo OWNER/REPO \
  --interval 15 \
  --soft-deadline 480 \
  --timeout 1200 \
  --fail-fast
```

重要选项：

- `--interval` 控制请求最新状态的频率。
- `--soft-deadline` 在运行看起来异常卡住时强制重新检查。
- `--timeout` 限制监控器自身的等待时间。
- `--fail-fast` 在 PR 检查失败时立即返回。
- 需要更详细的交接信息时可以使用 `--verbose`。

退出码保持稳定：`0` 成功，`2` 被监控对象失败，`3` 软截止时间，`4` 硬超时，`5` 工具或 `gh` 错误。

## 可选的包装脚本控制

包装脚本具有直接 `exec` 快速路径。未设置可选环境控制时，它不会调用 `timeout`、`gtimeout`、`tee` 或 `mktemp`。

### 外部超时

`GH_ACTIONS_MONITOR_TIMEOUT` 限制整个 Lua 进程，包括卡住的 `gh` 子进程。它独立于工具自身的 `--timeout` 选项：

```sh
GH_ACTIONS_MONITOR_TIMEOUT=1200 \
  gh-actions-monitor run RUN_ID --repo OWNER/REPO
```

所选的 `timeout` 或 `gtimeout` 状态会原样传递；GNU 风格超时命令通常用 `124` 表示超时。

### 每次运行的唯一日志

`GH_ACTIONS_MONITOR_LOG_DIR` 是安全的全局 opt-in。包装脚本会创建目录，并使用 `mktemp` 为每次调用分配唯一文件，因此并发运行不会共用写入者：

```sh
GH_ACTIONS_MONITOR_LOG_DIR=.tmp/logs/gh-actions-monitor \
  gh-actions-monitor run RUN_ID --repo OWNER/REPO --timeout 1200
```

`GH_ACTIONS_MONITOR_LOG` 仍是显式的单命令覆盖选项，并且优先于目录：

```sh
GH_ACTIONS_MONITOR_LOG=.tmp/logs/monitor_00.txt \
  gh-actions-monitor run RUN_ID --repo OWNER/REPO
```

内置日志会通过 `tee` 合并 stdout/stderr，同时保留 Lua 工具的退出状态。

## 依赖与渐进式披露

必需：

- `gh`
- `jq`
- LuaJIT，或面向 Lua 5.1 API 的 `lua`

可选：

- `timeout` 或 `gtimeout`，仅与 `GH_ACTIONS_MONITOR_TIMEOUT` 一起使用
- `tee`，与任一日志变量一起使用
- `mktemp`，在未设置显式日志文件时与 `GH_ACTIONS_MONITOR_LOG_DIR` 一起使用
- `actionlint`，用于验证工作流
- `shellcheck`，用于检查包装脚本

macOS 上可能没有 `timeout`。Coreutils 提供 `gtimeout`，也可能通过 `libexec/gnubin` 暴露 `timeout`。请使用 `command -v timeout` 和 `command -v gtimeout` 检查；安装任何内容前必须先请求批准。

启用全局默认值之前，请使用 `command -v` 检查可用性，说明外部超时可能终止合法的长运行、日志可能包含仓库或运行元数据，并在编辑 shell 配置前请求批准。获得批准后，以下 zsh 行会启用包装脚本、30 分钟外部超时和私有逐次调用日志：

```zsh
export PATH="$HOME/.config/opencode/skills/gh-actions-monitor/gh-actions-monitor:$PATH"
export GH_ACTIONS_MONITOR_TIMEOUT=1800
export GH_ACTIONS_MONITOR_LOG_DIR="$HOME/.local/state/gh-actions-monitor"
```

## 经过验证的运维纪律

包装脚本解决了等待问题，但周围的代理纪律仍然重要。

### 检查新运行前先暂停

GitHub 需要一点时间来注册 push 或 PR 事件。不要立即把空的运行列表判定为失败。先进行短暂且有界的等待，然后再查询：

```sh
sleep 5
timeout 15 gh run list --repo OWNER/REPO --branch BRANCH --limit 4
```

### 使用稳定的作业 ID

进行定向重跑和失败检查时，请使用作业的稳定 `databaseId`，不要使用浏览器 URL 中的编号：

```sh
timeout 30 gh run view RUN_ID --repo OWNER/REPO --json jobs \
  --jq '.jobs[] | {name, databaseId, conclusion, url}'
```

```sh
gh run rerun RUN_ID --repo OWNER/REPO --job DATABASE_ID
```

### 优先使用一个阻塞监控器

不要用反复手动轮询取代监控器。不要为了加快迭代而取消活动运行。等待其完成，然后仅在适当时重跑失败或已取消的作业。

### 保持日志完整且可归因

将日志写入已加入 gitignore 的 `.tmp/` 目录。每条命令使用一个编号 clobber 文件，或让 `GH_ACTIONS_MONITOR_LOG_DIR` 分配唯一文件。不要让两个写入者共用一个文件。

不要在实时日志上使用 `head` 或 `tail` 猜测发生了什么。请读取完整的捕获文件，或对 tee 保存的文件执行 grep，查找相关运行、作业或错误。在交接中记录运行 ID、head SHA 和确切日志路径。

使用手动 `tee` 管道时，请启用 `pipefail`，防止 `tee` 掩盖监控器的退出状态：

```zsh
setopt pipefail
gh-actions-monitor run RUN_ID --repo OWNER/REPO --timeout 1200 2>&1 \
  | tee .tmp/logs/monitor_00.txt
```

```bash
set -o pipefail
gh-actions-monitor run RUN_ID --repo OWNER/REPO --timeout 1200 2>&1 \
  | tee .tmp/logs/monitor_00.txt
```

### 推送前验证工作流

使用 `actionlint`，并显式声明有意的例外：

```sh
actionlint \
  -ignore 'label "custom-runner-[^"]+" is unknown' \
  -ignore 'SC2046' \
  -ignore 'SC2086' \
  .github/workflows/build.yml
```

将 Build 和 Pages 等不同名称的工作流视为独立验证通道，而不是重复构建。

## 原始 Lua 逃生通道

包装脚本是可选的。要绕过运行时检测和包装脚本控制，请直接调用规范工具：

```sh
luajit gh-actions-monitor/gh-actions-monitor.lua run RUN_ID --repo OWNER/REPO
```

运维目标很简单：永远不要让 CI 等待变成盲目睡眠，也永远不要让管道掩盖重要的状态。
