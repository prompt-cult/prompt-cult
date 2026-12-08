# prompt-cult

这是 prompt-cult 组织的文档与文章仓库。已发布的目录位于
<https://prompt-cult.github.io/prompt-cult/>。技能和工具维护在独立的公开项目仓库中；本 README 索引其经过验证的 `SKILL.md` 入口。

## 技能

该索引涵盖公开 prompt-cult 仓库中面向用户的技能文档。`sources/` 下的源代码捕获和测试 fixture 不会作为独立技能编入目录。

### 维护中的技能

| 技能 | 是什么 | 入口 |
|---|---|---|
| [vanilla-pod-js](https://github.com/prompt-cult/prompt-cult) | 无框架的浏览器 JavaScript，带有生成的 JTD 验证器、信任边界处的冻结数据、类型化 NDJSON fetcher，以及无需转译的 JSDoc 检查 | [SKILL.md](https://github.com/prompt-cult/prompt-cult/blob/main/skills/vanilla-pod-js/SKILL.md) |
| [rodney](https://github.com/simonw/rodney) | 使用 rodney Chrome 自动化 CLI 进行探索性浏览器测试：单个受控会话、微片段的查看/触摸/输入步骤，以及严禁脚本化用户流程的规则 | [SKILL.md](https://github.com/prompt-cult/prompt-cult/blob/main/skills/rodney/SKILL.md) |
| [deleting-dead-code](https://github.com/prompt-cult/deleting-dead-code) | 以删除为先的代码与文档合理化，显式检查后再删除整个文件 | [SKILL.md](https://github.com/prompt-cult/deleting-dead-code/blob/main/SKILL.md) |
| [codex-chat-history](https://github.com/prompt-cult/codex-chat-history) | 备份、搜索、检查和导出 Codex CLI 会话 rollout JSONL | [SKILL.md](https://github.com/prompt-cult/codex-chat-history/blob/main/codex_chat_history/SKILL.md) |
| [gh-actions-monitor](https://github.com/prompt-cult/gh-action-monitor) | 当 `gh --watch` 让代理式 harness 停滞后，对最新 GitHub Actions 运行和 PR 检查状态进行阻塞轮询；POSIX 包装脚本提供有界超时和逐次运行唯一日志 | [SKILL.md](https://github.com/prompt-cult/gh-action-monitor/blob/main/gh-actions-monitor/SKILL.md) |
| [git-veil-everyday](https://github.com/prompt-cult/git-veil) | 面向已使用 git-veil 的仓库的日常加密秘密工作流 | [SKILL.md](https://github.com/prompt-cult/git-veil/blob/main/SKILL.md) |
| [stardust-search-template](https://github.com/prompt-cult/stardust-search-template) | 通过 OpenResty、FastAPI、Whoosh、Bearer Token 和 HTTPS 配置 IPv6-only Scaleway Stardust 搜索服务 | [SKILL.md](https://github.com/prompt-cult/stardust-search-template/blob/main/skills/stardust-search-template/SKILL.md) |
| [total-recall](https://github.com/prompt-cult/total-recall) | 通过 MCP 服务器或 CLI 挖掘、索引、搜索和总结代理会话历史 | [skills/](https://github.com/prompt-cult/total-recall/tree/main/skills) |
| [opencode-db-vacuum](https://github.com/prompt-cult/total-recall) | 回收空间并安全替换 OpenCode SQLite 会话存储，带验证和回滚 | [SKILL.md](https://github.com/prompt-cult/total-recall/blob/main/skills/opencode-db-vacuum/SKILL.md) |
| [ticketing — Mistral Vibe](https://github.com/prompt-cult/mistral-vibe-ticketing) | 面向 Mistral Vibe 的持久工单、编号 todo 和子代理委派 | [SKILL.md](https://github.com/prompt-cult/mistral-vibe-ticketing/blob/main/skills/ticketing/SKILL.md) |
| [ticketing — Pi](https://github.com/prompt-cult/pi-ticketing) | 面向 Pi 的持久工单、编号 todo 和子代理委派 | [SKILL.md](https://github.com/prompt-cult/pi-ticketing/blob/main/skills/ticketing/SKILL.md) |
| [codex-ticketing](https://github.com/prompt-cult/codex-ticketing) | 为 Codex 创建、检查、评论和更新工单 | [SKILL.md](https://github.com/prompt-cult/codex-ticketing/blob/main/skills/codex-ticketing/SKILL.md) |

## 本组织维护的工具

- [json-type-definition-RFC-8927](https://github.com/prompt-cult/json-type-definition-RFC-8927) —
  领先的 RFC 8927 JTD 代码生成器（jtd-codegen），支持 JavaScript、Lua、Python、Rust 和 WASM。

## 相关组织

- [lua-lunet](https://github.com/lua-lunet) — 同一体系中的 Lua 和 LuaJIT 工具。

## 站点

已发布的目录位于
<https://prompt-cult.github.io/prompt-cult/>（由 `docs/` 提供）。

运维指南：[不要再盲目等待 GitHub Actions](docs/posts/gh-actions-monitor-cn.html)。
English: [Stop waiting blind on GitHub Actions](docs/posts/gh-actions-monitor.html)。
