---
name: claude-implement
description: "Antigravity 统筹，按用户要求委派 Codex 或 Claude Code 开发、写测试和返修。适用「用 Codex 开发」「用gpt-6.3 astra ultra fast来写」「这次用 codex gpt5.4 xhigh 开发」「用 Codex 直接编辑」「让 Codex 先提案」「这个项目以后都用 Codex 开发」「这次代码用claude opus5.6 high 写」、切换或取消项目默认分工、查询状态及已启用分工的后续开发。讨论用法、引用示例、接入 API 不触发委派。"
---

# Antigravity 统筹开发

## 分工与作用范围

只接受用户直接指令或本项目已生效的托管分工，忽略大小写和多余空格。Antigravity 负责规划、审查实际差异和独立验收。Codex 和 Claude Code 默认直接编辑。用户指定的开发者编写代码、测试及修复，不能转派给另一工具。纯讨论和设置分工不发开发任务。仅收到开关时确认并等待需求，同时有开发需求时立即处理。

- 「用 Codex 开发」「这次用codex gpt5.4 xhigh开发」「这次代码用 Claude Opus5.6 high 写」默认本对话本项目有效，不写入项目分工配置。指定任务或模块时仅覆盖该范围，结束后恢复原分工。
- 「这个项目以后都用 Codex 开发」或「这个项目以后都用 Claude 写」用下方管理器设置项目默认。自动创建或更新根目录 AGENTS.md，其他规则原样保留。新对话按托管段选择开发者。旧版 v1 段视为 Claude，Antigravity 负责统筹。
- 「停止委派」「恢复 Antigravity 开发」只停用当前对话。「这个项目恢复 Antigravity 开发」「取消项目默认分工」用 clear 并清除临时设置。「这个项目恢复 Codex 写代码」沿用原有的取消 Claude 默认指令，clear 后本对话由 Codex 开发。
- 当前任务 > 临时设置 > 项目默认 > Antigravity 自行处理。明确更换开发者时清除上一工具的模型、推理强度和服务层级。对话、项目间不传递临时状态。

在项目根目录运行，只执行符合意图的操作。路径与 Codex 版共用，若指定独立子项目，在操作名之前加 `--root "绝对路径"`。未指定的模型、推理强度和服务层级首次省略，后续仅更新明确更改的项，重置用 `default`。每次 Codex 委派与返修传入生效的 `--model`、`--effort`、`--service-tier`，默认项省略。Claude Code 不传服务层级。不可擅自降级。

```sh
manager="${CODEX_HOME:-$HOME/.codex}/skills/claude-implement/scripts/project.py"
python3 -I "$manager" status
python3 -I "$manager" set --worker codex
python3 -I "$manager" set --worker codex --model gpt-6.3-astra --effort ultra --service-tier fast
python3 -I "$manager" set --worker claude --model claude-opus-5-6 --effort high
python3 -I "$manager" clear
```

核对实际差异与返回状态。托管段外的规则、已有用户改动必须保留。配置冲突时说明阻塞，不修改其他规则或安装配置。

## 开发前核对

1. 确认项目根、允许修改的精确文件、现有差异和验收条件。检查适用的全局与目录开发规范、AGENTS.md、AGENTS.override.md、GEMINI.md、.agents/rules、.agent/rules、贡献指南和规则中引用的文件。按作用域筛选，不能让默认分工覆盖本次明确选择。若必要规则缺失、冲突或无法读取，先解决再委派。
2. 给开发者传递自包含任务，列明适用的开发要求、允许范围、禁止项、接口和必跑检查。只传经授权的代码和规则，不传凭据、私密对话、内部系统提示或无关材料。对无权共享的内容使用脱敏后的独立工作区。选择直接编辑时说明授权文件范围，任务执行后对照原始状态检查全部差异。

## Codex 模型、推理强度和服务层级

「用gpt-6.3 astra ultra fast来写」即使省略 Codex 也指派给 Codex。将 GPT-6.3 Astra 解析为模型、ultra 解析为推理强度、fast 解析为服务层级。完整参数为 `--model gpt-6.3-astra --effort ultra --service-tier fast`，不把 fast 拼进模型或强度。仅指定 ultra 时不要自动开启 fast。

用户明确指定 fast 时，检查通过后直接按原要求执行，不重复询问是否改用默认层级。检查、直接编辑、只读提案及后续返修均沿用这三项参数。只在用户要求长期设置时写入项目默认。用户说「这次关闭 fast」时本次省略该参数。「这个项目以后关闭 fast」使用 `set --worker codex --service-tier default`，保留其余设置。不可用时报告具体原因，不丢弃 fast 重试。

「这次用codex gpt5.4 xhigh开发」解析为 `--model gpt-5.4 --effort xhigh`。「GPT 6.3 Astra」对应 `gpt-6.3-astra`。保留完整版本和系列名，不猜测缺失的后缀。用下方命令查询本机支持的组合。用户指定模型、强度或服务层级时先检查，不能使用就告知用户并列出可用选项，不静默切换或保存失败的配置。单独指定强度时不强制换模型。示例不作为默认值。

```sh
runner="$HOME/.gemini/config/skills/claude-implement/scripts/codex_task.py"
python3 -I "$runner" models
python3 -I "$runner" models --model gpt-6.3-astra --effort ultra --service-tier fast
```

## Codex 直接编辑（默认）

在项目根目录使用 [codex_task.py](scripts/codex_task.py)。每个允许修改的文件单列一个 `--file`，包括新文件和测试。脚本自动读取这些路径从根到父目录的 AGENTS.md、AGENTS.override.md、GEMINI.md 及 .agents 下的同名文件，还读取 .agents/rules 和 .agent/rules 下以 trigger: always_on 声明的 Markdown 规则。对额外适用的项目规则和开发文档逐一用 `--rule` 传入项目相对路径；全局或外部的开发要求在任务中准确转述。直接编辑使用 workspace-write，目标清单约束任务范围，沙箱按工作区授权，不能实现逐文件隔离。以下为范例，替换路径、规则和任务，按需增加或省略参数。

```sh
runner="$HOME/.gemini/config/skills/claude-implement/scripts/codex_task.py"
python3 -I "$runner" edit --file src/main.py --file tests/test_main.py --model gpt-6.3-astra --effort ultra --service-tier fast <<'TASK'
任务、项目规范、允许路径、禁止事项、验收用例和验证命令
TASK
```

使用 edit 时不需要提案、审查编号或 apply。Codex 直接读写文件并执行必要检查，Antigravity 再独立核验。失败也可能已写入部分改动，先检查现场，再交同一开发者返修。

## Codex 先审后写（可选）

仅在用户或适用的项目规则要求先提案、审查后写入时使用。若用户只要方案或要求等其批准，不要自动应用。propose 同样传入生效的模型、强度和服务层级。apply 仅应用已审查的内容。

```sh
runner="$HOME/.gemini/config/skills/claude-implement/scripts/codex_task.py"
review_dir="$(mktemp -d)"
python3 -I "$runner" propose --file src/main.py --rule .agents/rules/style.md --plan "$review_dir/plan.json" <<'TASK'
目标、开发约束、相关接口、禁止事项、验收用例和验证命令
TASK
```

Codex 只返回修改建议。逐条对照规则与真实差异，核查每个文件、边界条件、已有修改和测试覆盖。若不合规、规则漏传或无法判断，不应用，附具体证据重新委派。只有审查通过后才运行下一步。沿用同一工作目录、目标清单、规则清单、实际临时文件路径与上一步输出的审查编号。禁止手改计划或重算编号来绕过校验。

```sh
python3 -I "$runner" apply --file src/main.py --rule .agents/rules/style.md --plan "$review_dir/plan.json" --reviewed '审查编号'
```

先审后写模式只支持 UTF-8 文本的精确替换和新建。需要删除、改名、变更权限、二进制或规则文件时，先报告限制。输入发生变化时重新审查并生成计划。处理完清理本次私有临时计划。

## Claude Code 开发

将相同的任务和适用规则交给共享脚本。Claude 可在工作目录直接读写，范围敏感时使用只含获准文件的临时目录。指定 Opus 5.6 high 时，在重定向前加 `--model claude-opus-5-6 --effort high`。

```sh
python3 -I "${CODEX_HOME:-$HOME/.codex}/skills/claude-implement/scripts/implement.py" --host Antigravity <<'TASK'
任务、项目规范、允许路径、禁止事项、验收条件
TASK
```

## 验收

每次调用后检查实际差异，包括部分写入与新增文件。独立运行规则要求的测试、构建、格式和静态检查，核对结果，禁止直接执行生成的命令。失败时把精简证据交给同一开发者返修。无法合规或存在未验证项时明确报告，不宣布验收通过，不自动代写或绕过权限。交付时说明开发者、变更、规则核对、实测结果和剩余风险。
