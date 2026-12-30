"""Offline regression tests for Codex service tier selection."""
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


def load(host, name):
    source = ROOT / host / "claude-implement" / "scripts" / (name + ".py")
    spec = importlib.util.spec_from_file_location(name, source)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


runner = load("antigravity", "codex_task")
project = load("codex", "project")


class FastTests(unittest.TestCase):
    def test_command(self):
        for action in ("edit", "propose"):
            for tier in ("fast", None):
                with self.subTest(action=action, tier=tier), tempfile.TemporaryDirectory() as tmp:
                    args = SimpleNamespace(action=action, model=runner.model_id("GPT-6.3 Astra"),
                                           effort="ultra", service_tier=tier, file=["a.py"],
                                           plan=Path(tmp) / "plan.json")

                    def execute(cmd, **kwargs):
                        self.assertEqual(cmd[cmd.index("--model") + 1], "gpt-6.3-astra")
                        self.assertEqual(cmd[cmd.index("--effort") + 1], "ultra")
                        self.assertEqual(cmd.count("--service-tier"), int(bool(tier)))
                        if tier:
                            self.assertEqual(cmd[cmd.index("--service-tier") + 1], "fast")
                        Path(cmd[cmd.index("--output-last-message") + 1]).write_text("{}")
                        return SimpleNamespace(returncode=0, stderr="")

                    with patch.object(runner, "cli", return_value="codex"), \
                         patch.object(runner, "input_brief", return_value="task"), \
                         patch.object(runner, "model_options"), \
                         patch.object(runner.subprocess, "run", side_effect=execute):
                        runner.run_codex(args, {"rules": {}})

    def test_catalog(self):
        model = dict(slug="gpt-6.3-astra", visibility="list",
                     supported_reasoning_levels=[{"effort": "ultra"}])
        with patch.object(runner.subprocess, "run") as run:
            for meta in ({"additional_speed_tiers": ["fast"]}, {"service_tiers": [{"id": "priority"}]}, {}):
                run.return_value = SimpleNamespace(returncode=0, stdout=json.dumps({"models": [dict(model, **meta)]}))
                if meta:
                    self.assertTrue(runner.model_options("codex", model["slug"], "ultra", "fast"))
                else:
                    with self.assertRaisesRegex(ValueError, "fast"):
                        runner.model_options("codex", model["slug"], "ultra", "fast")

    def test_persistence(self):
        def change(text, **overrides):
            options = dict(action="set", worker=None, model=None, effort=None, service_tier=None)
            options.update(overrides)
            return project.update(text, True, SimpleNamespace(**options))

        original = "# Project\r\nKeep this"
        base = change(original, worker="codex", model="gpt-6.3-astra", effort="ultra")
        fast = change(base, service_tier="fast")
        self.assertIn("--model gpt-6.3-astra --effort ultra --service-tier fast", fast)
        self.assertEqual(change(fast, service_tier="fast"), fast)
        self.assertIn("--service-tier fast", change(fast, effort="high"))
        self.assertEqual(change(fast, service_tier="default"), base)
        self.assertNotIn("--service-tier", change(fast, worker="claude"))
        self.assertEqual(change(fast, action="clear"), original)
        with self.assertRaises(ValueError):
            change(original, worker="claude", service_tier="fast")


if __name__ == "__main__":
    unittest.main()
