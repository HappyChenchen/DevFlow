"""在临时 Git 仓库验证生成器、模式切换和跨进程交接。"""
import json
import os
from unittest.mock import patch
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import shutil
import unittest

ROOT = Path(__file__).resolve().parents[1]


def isolated_git(test, folder):
    """Keep test identities and hooks independent from the local Git profile."""
    base = Path(folder)
    config = base / "git-home"
    config.mkdir()
    (config / ".gitconfig").write_text(
        "[user]\n  name = DevFlow Tests\n  email = tests@example.invalid\n",
        encoding="utf-8",
    )
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(HOME=str(config), XDG_CONFIG_HOME=str(config), GIT_CONFIG_NOSYSTEM="1")
    context = patch.dict(os.environ, env, clear=True)
    context.start()
    test.addCleanup(context.stop)


class DevFlowTest(unittest.TestCase):
    def setUp(self):
        sandbox = tempfile.TemporaryDirectory()
        self.addCleanup(sandbox.cleanup)
        isolated_git(self, sandbox.name)
        self.project = Path(sandbox.name) / "临时 项目"
        self.create = [sys.executable, ROOT / "scripts/new.py", self.project]
        subprocess.run(self.create, check=True, capture_output=True)
        self.state = self.project / ".devflow/state.json"

    def df(self, *args, ok=True):
        run = subprocess.run([sys.executable, self.project / "devflow.py", *args],
                             cwd=ROOT, text=True, capture_output=True)
        self.assertEqual(run.returncode == 0, ok, run.stderr)
        return run.stdout

    def test_modes_in_fresh_repo(self):
        self.assertIn("$df-discuss", self.df())
        self.assertFalse(self.state.exists())
        for mode in "discuss plan pair learn dev review debug test ship".split():
            folder = self.project / ".agents/skills" / ("df-" + mode)
            for name in ["SKILL.md", "agents/openai.yaml"]:
                self.assertTrue((folder / name).is_file())
            self.df(mode)
            self.assertIn("$df-" + mode, self.df("status"))
        status = subprocess.check_output(["git", "status", "--porcelain"],
                                         cwd=self.project, text=True)
        self.assertEqual(status, "")
        for doc in self.project.rglob("*.md"):
            for link in re.findall(r'\]\(([^)]+)\)', doc.read_text(encoding="utf-8")):
                if "://" not in link:
                    self.assertTrue((doc.parent / link.split("#")[0]).exists(), link)

    def test_pair_preserves_ownership(self):
        scope = "我写状态机，AI 写下载器"
        self.df("协作", "--task", "下载", "--owner", scope, "--next", "联调超时分支")
        self.assertIn("$df-pair", self.df())
        self.assertIn(scope, self.df("resume"))
        self.assertIn("$df-learn", self.df("learn"))
        self.assertIn(scope, self.df("pair"))
        self.assertNotIn(scope, self.df("pair", "--task", "新任务"))

    def test_local_preference(self):
        self.df("学习", "--task", "重复下载", "--milestone", "M1",
                "--owner", "用户编写", "--next", "模拟断线")
        self.assertIn("模拟断线", self.df("review"))
        self.assertIn("用户编写", self.df())
        self.df("learn", "--task", "恢复连接")
        self.assertNotIn("用户编写", self.df())
        self.assertIn("M1", self.df())
        self.assertNotIn("恢复连接", self.df("plan", "--milestone", "M2"))
        self.assertIn("$df-discuss", self.df("reset"))
        self.assertNotIn("M2", self.df())

    def test_invalid_inputs_preserve_state(self):
        self.df("plan")
        saved = self.state.read_bytes()
        self.df("unknown", ok=False)
        self.df("dev", "--task", "a\nb", ok=False)
        self.assertNotEqual(subprocess.run(self.create, capture_output=True).returncode, 0)
        self.assertEqual(saved, self.state.read_bytes())
        self.state.write_text("{", encoding="utf-8")
        self.df("dev", ok=False)
        self.assertEqual(self.state.read_bytes(), b"{")
        self.df("reset")
        self.assertEqual(json.loads(self.state.read_text())["mode"], "discuss")

    def save_handoff(self, done="已经定位重复请求"):
        self.df("handoff", "--milestone", "M1", "--task", "去重", "--owner", "用户写",
                "--done", done, "--check", "A1 尚未运行", "--next", "模拟断线",
                "--files", "tests/download.py", "--risk", "回执丢失", "--decision", "复用 ID")

    def test_handoff_and_read_only_resume(self):
        doc = self.project / "docs/HANDOFF.md"
        doc.write_text(doc.read_text() + "手写备注保留。\n")
        self.df("learn", "--task", "状态机")
        local = self.state.read_bytes()
        self.save_handoff()
        self.save_handoff("A2 待运行")
        self.assertNotIn("已经定位重复请求", doc.read_text())
        self.assertIn("手写备注保留", doc.read_text())
        before = doc.read_bytes()
        summary = self.df("resume")
        for value in ["$df-learn", "A2 待运行", "A1 尚未运行", "用户写", "模拟断线", "tests/download.py"]:
            self.assertIn(value, summary)
        self.assertNotIn("分支或提交已变化", summary)
        subprocess.run(["git", "switch", "-q", "-c", "test-resume"], cwd=self.project, check=True)
        self.assertIn("分支或提交已变化", self.df("resume"))
        self.assertEqual(local, self.state.read_bytes())
        self.df("reset")
        self.assertEqual(before, doc.read_bytes())
        doc.write_text("手写文档")
        self.df("handoff", "--milestone", "M1", "--task", "测试", "--owner", "用户",
                "--next", "测试", "--done", "无", "--check", "无", ok=False)
        self.assertEqual(doc.read_text(), "手写文档")

    def test_lessons(self):
        doc = self.project / "docs/LESSONS.md"
        self.df("lesson", "--title", "重复执行", ok=False)
        args = ["lesson", "--title", "重复执行", "--symptom", "回执丢失",
                "--cause", "盲目重试", "--fix", "核对记录", "--check", "离线 A1 通过"]
        self.df(*args)
        saved = doc.read_bytes()
        self.df(*args, ok=False)
        self.assertEqual(doc.read_bytes(), saved)
        self.assertIn("离线 A1 通过", doc.read_text())

    def test_generator_isolation(self):
        sandbox = self.project.parent
        source = sandbox / "template"
        for name in ("scripts", ".agents", "docs"):
            shutil.copytree(ROOT / name, source / name)
        for name in ("devflow.py", ".gitignore", ".gitattributes", ".editorconfig", "LICENSE", "AGENTS.md"):
            shutil.copyfile(ROOT / name, source / name)
        for name in ("docs/LESSONS.md", "docs/HANDOFF.md"):
            with (source / name).open("a") as stream:
                stream.write("private-notes")
        target = sandbox / "new"
        subprocess.run([sys.executable, source / "scripts/new.py", target], check=True, capture_output=True)
        for name in ("docs/LESSONS.md", "docs/HANDOFF.md"):
            self.assertNotIn("private-notes", (target / name).read_text())
        self.assertFalse((target / ".devflow").exists())
        self.assertEqual(len(list((target / ".agents/skills").glob("df-*/SKILL.md"))), 12)
        status = subprocess.check_output(["git", "status", "--porcelain"], cwd=target)
        self.assertEqual(status, b"")

    def test_symlink_refused(self):
        record = self.project / "docs/LESSONS.md"
        external = self.project.parent / "other"
        record.rename(external)
        record.symlink_to(external)
        original = external.read_bytes()
        self.df("lesson", "--title", "错误", "--symptom", "问题", "--cause", "原因",
                "--fix", "解决", "--check", "核对", ok=False)
        self.assertEqual(original, external.read_bytes())


if __name__ == "__main__":
    unittest.main()
