"""Manage only the claude-implement section of a project's AGENTS.md."""
import argparse
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile

START = "<!-- claude-implement:start"
END = "<!-- claude-implement:end -->"
MODEL = r"[a-z][a-z0-9]*(?:[-.][a-z0-9]+)*"
CLAUDE_EFFORTS = ("default", "low", "medium", "high", "xhigh", "max")
EFFORTS = CLAUDE_EFFORTS + ("ultra", "persistent")
HEADER = re.compile(
    re.escape(START) + rf" (?:v1|v2 worker=(claude|codex)) created=([01]) gap=([012]) model=({MODEL}) effort=([a-z]+)(?: tier=(fast))? -->"
)


def project_root(explicit):
    if explicit:
        return explicit.resolve(strict=True)
    try:
        git = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True,
                             text=True, check=True)
        return Path(git.stdout.rstrip("\n")).resolve(strict=True)
    except (FileNotFoundError, subprocess.CalledProcessError):
        return Path.cwd()


def render(created, gap, model, effort, nl, worker, tier="default"):
    flags = []
    if model != "default":
        flags.extend(["--model", model])
    if effort != "default":
        flags.extend(["--effort", effort])
    tier_field = ""
    if tier != "default":
        if worker != "codex" or tier != "fast":
            raise ValueError("fast 服务层级仅适用于 Codex。")
        flags.extend(["--service-tier", tier])
        tier_field = f" tier={tier}"
    if worker:
        who = "Codex" if worker == "codex" else "Claude Code"
        options = f"参数为 `{' '.join(flags)}`" if flags else "沿用该工具的默认参数"
        native = ("在 Codex 对话中由 Codex 直接开发、测试并核对规则，不再转派。"
                  if worker == "codex" else "在 Codex 对话中由 Codex 统筹，按 $claude-implement 委派 Claude Code。")
        return nl.join([
            f"{START} v2 worker={worker} created={created} gap={gap} model={model} effort={effort}{tier_field} -->",
            "## 项目默认代码分工", "",
            f"默认由 {who} 编写代码、测试及修复，{options}。明确的临时分工优先。",
            "在 Antigravity 中由 Antigravity 统筹，使用 /claude-implement 委派上述开发者并独立验收。",
            native,
            "开发前读取所有适用的项目和目录规则，保留已有改动。规则冲突时停止并报告，不能跳过必需检查或擅自换人。",
            "变更或取消项目默认分工时使用 claude-implement 的 project.py，只管理本段。",
            END,
        ])
    # Retain exact v1 rendering so older managed blocks can be checked and migrated.
    choice = f"附加参数 `{' '.join(flags)}`" if flags else "使用 Claude Code 默认模型与推理强度"
    return nl.join([
        f"{START} v1 created={created} gap={gap} model={model} effort={effort} -->",
        "## 项目默认代码分工",
        "",
        "本项目新对话默认使用全局 Skill `$claude-implement`。Codex 统筹、审查并运行验证，Claude Code 编写代码、测试和修复。",
        f"每次调用 implement.py（含返修）都{choice}。用户当前任务或对话的明确指令优先。",
        "若 Skill 未列出，读取 `${CODEX_HOME:-$HOME/.codex}/skills/claude-implement/SKILL.md`。不可用时说明阻塞，不自动代写。",
        "临时切换不改文件。用户明确更改项目默认或说「这个项目恢复 Codex 写代码」时，按该 Skill 更新或移除本段，保留其他规则。",
        END,
    ])


def locate(text):
    if "claude-implement:start" not in text and "claude-implement:end" not in text:
        return None
    error = "托管区段有重复、缺损或手动编辑，已保留原文件。请先核对区段。"
    if text.count("claude-implement:start") != 1 or text.count("claude-implement:end") != 1:
        raise ValueError(error)
    match = HEADER.search(text)
    if not match or match[5] not in EFFORTS:
        raise ValueError(error)
    worker, created, gap, model, effort, tier = match.groups()
    tier = tier or "default"
    nl = "\r\n" if text.startswith("\r\n", match.end()) else "\n"
    block = render(created, gap, model, effort, nl, worker, tier)
    start = match.start()
    end = start + len(block)
    if not text.startswith(block, start) or (text[end:] and not text.startswith(nl, end)):
        raise ValueError(error)
    return start, end, created, gap, model, effort, nl, worker or "claude", tier


def update(text, exists, args):
    section = locate(text)
    if section:
        start, end, created, gap, model, effort, nl, worker, tier = section
        if args.action == "clear":
            before, after = text[:start], text[end:]
            separator = nl * int(gap)
            if separator and before.endswith(separator):
                before = before[:-len(separator)]
            after = after.removeprefix(nl)
            if before.lstrip("\ufeff") and after and not before.endswith("\n") and not after.startswith(nl):
                before += nl
            remaining = before + after
            return None if created == "1" and not remaining else remaining
        if args.worker and args.worker != worker:
            worker, model, effort, tier = args.worker, "default", "default", "default"
        return text[:start] + render(created, gap, args.model or model,
                                     args.effort or effort, nl, worker, args.service_tier or tier) + text[end:]
    if args.action == "clear":
        return text
    nl = "\r\n" if "\r\n" in text else "\n"
    gap = 0 if text in ("", "\ufeff") or text.endswith(nl * 2) else (1 if text.endswith(nl) else 2)
    return text + nl * gap + render(int(not exists), gap, args.model or "default",
                                    args.effort or "default", nl, args.worker or "claude",
                                    args.service_tier or "default") + nl


def save(path, original, result, mode):
    # Preserve all bytes outside the section. Refuse concurrent edits before replacing.
    def check():
        if path.is_symlink() or not path.is_file() or path.read_bytes() != original:
            raise ValueError("AGENTS.md 已被其他进程修改，请重新读取。")

    if result is None:
        check()
        path.unlink()
        return
    temp = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as out:
            temp = Path(out.name)
            out.write(result.encode("utf-8"))
        os.chmod(temp, mode)
        if original is None:
            os.link(temp, path)  # Never overwrite a concurrently created file.
        else:
            check()
            os.replace(temp, path)
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, help="明确指定项目根目录，默认使用 Git 根目录或当前目录")
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("status")
    actions.add_parser("clear")
    enable = actions.add_parser("set")
    enable.add_argument("--worker", choices=("claude", "codex"))
    enable.add_argument("--model", type=str.lower, help="完整模型 ID、别名或 default")
    enable.add_argument("--effort", type=str.lower, choices=EFFORTS)
    enable.add_argument("--service-tier", type=str.lower, choices=("fast", "default"))
    args = parser.parse_args()
    if getattr(args, "model", None):
        args.model = re.sub(r"\s+", "-", args.model.strip())
        args.model = re.sub(r"^gpt(?=[0-9])", "gpt-", args.model)
    if getattr(args, "model", None) is not None and not re.fullmatch(MODEL, args.model):
        parser.error("请使用模型 ID，例如 claude-opus-5-6。")
    root = project_root(args.root)
    if not root.is_dir() or root in (Path.home(), Path(root.anchor), Path(os.getenv("CODEX_HOME", "~/.codex")).expanduser().resolve()):
        raise ValueError("请选择具体项目目录。")
    path = root / "AGENTS.md"
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError(f"拒绝修改符号链接或非普通文件 {path}")
    original = path.read_bytes() if path.exists() else None
    text = (original or b"").decode("utf-8")
    if "\x00" in text:
        raise ValueError("AGENTS.md 不是 UTF-8 文本。")
    if args.action == "set":
        current = locate(text)
        worker = args.worker or (current[7] if current else "claude")
        if worker == "claude" and args.effort and args.effort not in CLAUDE_EFFORTS:
            parser.error("Claude Code 不支持此强度，未更改项目设置。")
        if args.model and ((worker == "codex" and args.model.startswith("claude-"))
                           or (worker == "claude" and args.model.startswith("gpt-"))):
            parser.error("模型与开发工具不匹配。")
    if args.action != "status":
        result = update(text, original is not None, args)
        if result != text:
            if args.action == "set" and worker == "codex" and (args.model or args.effort or args.service_tier):
                section = locate(result)
                runner = Path.home() / ".gemini/config/skills/claude-implement/scripts/codex_task.py"
                options = []
                for flag, value in (("--model", section[4]), ("--effort", section[5]),
                                    ("--service-tier", section[8])):
                    if value != "default":
                        options.extend([flag, value])
                if options and runner.is_file():
                    check = subprocess.run([sys.executable, "-I", str(runner), "models", *options],
                                           stdout=subprocess.DEVNULL)
                    if check.returncode:
                        raise ValueError("Codex 模型、强度或服务层级未通过检查，未更改项目设置。")
            mode = stat.S_IMODE(path.stat().st_mode) if original is not None else 0o644
            save(path, original, result, mode)
            text = result or ""
            print("已删除自动创建的空文件" if result is None else "已更新项目规则")
        else:
            print("无需修改")
    section = locate(text)
    print(path)
    print(f"持久模式已开启，worker={section[7]} model={section[4]} effort={section[5]} service-tier={section[8]}"
          if section else "无托管分工")
    override = root / "AGENTS.override.md"
    if override.is_file() and override.stat().st_size:
        print("注意，AGENTS.override.md 可能覆盖此文件。未修改覆盖文件。")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as exc:
        raise SystemExit(str(exc))
