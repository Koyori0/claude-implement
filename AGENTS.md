# 本项目的代码分工

## 在 Codex 中委派 Claude

使用全局 Skill `$claude-implement` 处理以下分工指令及后续委派。若当前会话未列出它，直接读取 `${CODEX_HOME:-$HOME/.codex}/skills/claude-implement/SKILL.md`。讨论、引用或配置触发语不算启用。忽略 Claude 的大小写和空格差异。

- 「这次项目代码使用claude来写」「这次代码用claude opus5.6 high 写」只在本对话的本项目生效，保留项目原有默认设置。
- 「这个项目以后都用claude opus5.6 high 写」按 Skill 创建或更新本文件内的托管段，新对话沿用该分工。没有托管段时默认由 Codex 正常处理。
- 「恢复 Codex 写代码」「停止使用 Claude」仅在当前对话停用委派。「这个项目恢复 Codex 写代码」同时移除托管段，保留其他规则。
- 委派期间 Codex 规划、审查并运行验证，Claude Code 编写代码、测试和修复。每次调用沿用指定模型和强度。不可用时说明阻塞，不自动代写。只有开关指令时，确认分工并等待需求。

## Antigravity 与 Codex

- 在 Antigravity 中使用 `/claude-implement`。用户说「用 Codex 开发」时，由 Antigravity 统筹，Codex 默认直接编辑工作区，Antigravity 审查实际改动并独立验证。仅在用户或项目规则要求先审后写时使用只读提案。选择 Claude 时仍由 Antigravity 统筹。
- 「用gpt-6.3 astra ultra fast来写」委派 Codex，使用 `--model gpt-6.3-astra --effort ultra --service-tier fast`，每次返修沿用相同参数。指定组合不可用时说明原因，不自动换模型。
- 「这个项目以后都用 Codex 开发」使用共享管理器设置 `--worker codex`。在原生 Codex 对话中由 Codex 直接开发，不嵌套调用。
- Codex 开发前必须检查适用的项目及目录规范，保护用户已有改动，按规则完成验证。无法满足时说明阻塞，不跳过检查或擅自换人。
