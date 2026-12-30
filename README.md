# claude-implement

在 **Codex** 或 **Google Antigravity** 的对话中，用一句话指定谁写代码。当前助手负责拆分任务、审查改动和运行验证，选定的开发者负责编写代码、测试和修复。

> 这次用 Claude Opus 5.6 high 写。给导入功能加一项校验，跳过重复记录并补上回归测试。

也可以在 Antigravity 里指定 Codex，或把分工保存到项目中，让新对话沿用。

## 支持的分工

| 你在哪里对话 | 谁写代码 | 默认执行方式 |
| --- | --- | --- |
| Codex | Claude Code | Claude 直接编辑，Codex 审查并验证 |
| Antigravity | Claude Code | Claude 直接编辑，Antigravity 审查并验证 |
| Antigravity | Codex | Codex 直接编辑，Antigravity 审查并验证 |

在原生 Codex 对话中选择 Codex 开发时，当前会话直接完成任务，不会嵌套启动另一个 Codex。

## 快速开始

### 1. 准备环境

本项目在 macOS 上开发，脚本需要 Python 3.9 或更高版本。按需准备要调用的工具。

- **Claude Code** 使用 Claude 订阅登录，可运行 `claude auth login --claudeai`。
- **Codex CLI** 使用 ChatGPT 账号登录，可运行 `codex login`。脚本也会查找 macOS 版 ChatGPT 自带的 Codex 可执行文件。

### 2. 安装 Skill

```sh
git clone https://github.com/Koyori0/claude-implement.git
cd claude-implement

codex_dir="${CODEX_HOME:-$HOME/.codex}/skills"
agy_dir="$HOME/.gemini/config/skills"
mkdir -p "$codex_dir" "$agy_dir"
cp -Rn codex/claude-implement "$codex_dir/"
cp -Rn antigravity/claude-implement "$agy_dir/"
```

只用 Codex 时可省略最后一行。Antigravity 版使用 Codex 目录内的共享脚本，需要同时复制两个目录。这里的 `cp -Rn` 会跳过已有文件。更新旧版本时，请先比较本地修改，再替换对应文件。

### 3. 验证安装

在上一步的终端中，按需运行对应命令。

```sh
# 检查 Claude Code 订阅登录
python3 -I "$codex_dir/claude-implement/scripts/implement.py" --check

# 检查 Codex 登录并列出当前可用模型和推理强度
python3 -I "$agy_dir/claude-implement/scripts/codex_task.py" check
python3 -I "$agy_dir/claude-implement/scripts/codex_task.py" models
```

在要开发的项目里新建对话，直接说明分工。如果没有自动触发，在 Codex 中输入 `$claude-implement`，或在 Antigravity 中输入 `/claude-implement`，然后附上需求。

## 常用指令

| 想做什么 | 可以这样说 |
| --- | --- |
| 临时指定 Claude | 这次代码用 Claude Opus 5.6 high 写 |
| 在 Antigravity 中指定 Codex | 这次用 Codex gpt-6.3-astra xhigh 开发 |
| 在 Antigravity 中请求 Fast | 用gpt-6.3 astra ultra fast来写 |
| 只委派一个模块 | 只让 Claude 实现 CSV 导出模块 |
| 持久设置 | 这个项目以后都用 Claude 开发 |
| 在 Antigravity 中先审后写 | 用 Codex 先出方案和补丁，等我批准后再改 |
| 当前对话停止委派 | 停止委派，恢复当前助手开发 |
| 取消持久设置 | 取消项目默认分工 |

示例中的模型和推理强度取决于本机 CLI 版本和账号可用范围。明确指定的组合不可用时，Skill 会报告原因，避免静默切换模型。返修沿用本次分工和参数。

### 指定 Fast 服务层级

在 Antigravity 中说「用gpt-6.3 astra ultra fast来写」，Skill 会向 Codex 传入 `--model gpt-6.3-astra --effort ultra --service-tier fast`。其中 `ultra` 控制推理强度，`fast` 单独请求快速服务。Fast 可能消耗更多用量。未选择 Fast 时，脚本默认不传服务层级。

直接编辑、只读提案和返修均支持 Fast。运行以下命令可以检查当前模型目录是否支持这组参数，无需发起开发任务。

```sh
python3 -I "$HOME/.gemini/config/skills/claude-implement/scripts/codex_task.py" models --model gpt-6.3-astra --effort ultra --service-tier fast
```

如需持久设置，可以说「这个项目以后都用 Codex GPT-6.3 Astra ultra fast 开发」。说「这个项目以后关闭 fast」可保留模型和强度，只恢复默认服务层级。

### 临时设置与项目默认

临时指令只对当前项目的当前对话生效。单个任务的要求优先于对话设置，对话设置优先于项目默认。

持久设置由 [project.py](codex/claude-implement/scripts/project.py) 管理。它在 Git 根目录的 `AGENTS.md` 中创建或更新一个带标记的区段，保留其余内容。非 Git 项目默认使用当前目录。取消时仅移除托管区段。若该文件由脚本创建且取消后为空，脚本会删除它。

在目标项目根目录运行以下命令可以只读查看当前项目设置。

```sh
python3 -I "${CODEX_HOME:-$HOME/.codex}/skills/claude-implement/scripts/project.py" status
```

项目分工写入版本控制后会随仓库共享。其他使用者仍需安装对应的 Skill 和 CLI。

## 编辑、审查与验收

**直接编辑**是默认方式。Antigravity 调用 Codex 时，脚本会收集目标路径适用的 `AGENTS.md`、`AGENTS.override.md`、`GEMINI.md` 及常驻规则。其他开发规范可通过 `--rule` 补充。执行后，统筹助手检查实际差异并独立运行项目要求的验证。

**先审后写**适用于 Antigravity 委派 Codex。Codex 先在只读环境中生成提案，审查通过后再应用。若目标文件、规则或提案在审查后发生变化，脚本会拒绝应用。该模式支持 UTF-8 文本的精确替换和新建。

请只在可信项目中运行，并确认任务、项目规则和相关代码可以发送给对应服务。直接编辑按工作区授予写权限，文件清单无法提供逐文件隔离。若执行中断，先检查工作区是否已有部分改动。

## 实现与配置

- [Codex Skill](codex/claude-implement/SKILL.md) 管理 Claude 委派、模型参数与验收。
- [Antigravity Skill](antigravity/claude-implement/SKILL.md) 管理开发者选择和两种执行方式。
- [implement.py](codex/claude-implement/scripts/implement.py) 调用本机 Claude Code。
- [codex_task.py](antigravity/claude-implement/scripts/codex_task.py) 提供模型查询、直接编辑、只读提案及应用补丁。
