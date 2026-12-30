# claude-implement

让 Codex 或 Google Antigravity 统筹开发，并按对话指令选择 Claude Code 或 Codex 编写代码和测试。

| 对话环境 | 示例 | 效果 |
| --- | --- | --- |
| Codex | 这次代码用 Claude Opus 5.6 high 写 | 在当前对话中委派 Claude Code |
| Antigravity | 这次用 Codex 开发 | Codex 直接编辑工作区，Antigravity 独立验收 |
| Antigravity | 用 Codex 先提案，等我批准后再改 | 只读生成提案，审查通过后应用 |
| 两者 | 这个项目以后都用 Claude 开发 | 把默认分工保存到项目根目录的 AGENTS.md |
| 两者 | 取消项目默认分工 | 移除本工具管理的默认分工，保留其余规则 |

## 安装

在 macOS 上准备 Python 3.9 或更高版本。按需安装并登录 Claude Code 和 Codex CLI。脚本使用 Claude 订阅或 ChatGPT 登录。不同版本的 CLI 支持的模型、推理强度和命令行参数可能不同。

在仓库根目录执行以下命令。已有同名 Skill 时，先比较本地修改再决定是否更新。Antigravity 版依赖 Codex 目录内的共享脚本。

```sh
codex_dir="${CODEX_HOME:-$HOME/.codex}/skills"
agy_dir="$HOME/.gemini/config/skills"
mkdir -p "$codex_dir" "$agy_dir"
cp -Rn codex/claude-implement "$codex_dir/"
cp -Rn antigravity/claude-implement "$agy_dir/"
```

新建对话后可用自然语言触发，也可在 Codex 使用 `$claude-implement`，在 Antigravity 使用 `/claude-implement`。通过以下命令检查登录和可选模型。

```sh
python3 -I "$codex_dir/claude-implement/scripts/implement.py" --check
python3 -I "$agy_dir/claude-implement/scripts/codex_task.py" check
python3 -I "$agy_dir/claude-implement/scripts/codex_task.py" models
```

## 使用范围

- 在目标项目根目录执行开发任务。临时分工仅作用于当前对话和项目。持久分工由 `project.py` 在目标项目的 `AGENTS.md` 中维护独立区段。
- Codex 在原生会话中直接开发。Antigravity 委派 Codex 时可以指定模型和推理强度，例如「这次用 Codex gpt-6.3-astra xhigh 开发」。请以本机模型列表为准。
- 直接编辑允许开发者写入工作区。文件清单用于限定任务，无法逐文件隔离。仅在可信项目中运行，确认代码和规则可以发送给对应服务。任务失败时检查是否有部分写入。
- 完整指令及脚本参数见 [Codex Skill](codex/claude-implement/SKILL.md) 和 [Antigravity Skill](antigravity/claude-implement/SKILL.md)。
