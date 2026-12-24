"""Offline release checks. All operations are confined to disposable copies."""
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

from test_devflow import ROOT, isolated_git

GEN = runpy.run_path(str(ROOT / "scripts/new.py"))
PROJECT = {*GEN["FILES"], *GEN["EMPTY"], "README.md"}
TEMPLATE = PROJECT.union(GEN["TEMPLATE_ONLY"])
SKILLS = {"df-" + k for k in GEN["SKILLS"]}


class TemplateTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        isolated_git(self, temp.name)
        self.repo = self.base / "copy" / "Example 项目"
        self.repo.mkdir(parents=True)
        for name in TEMPLATE:
            dest = self.repo / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, dest)
        self.git("init", "-q", "-b", "main")
        self.git("add", ".")
        self.git("commit", "-qm", "test: 创建临时模板副本")
        self.git("remote", "add", "origin", "https://example.invalid/example.git")

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.repo, text=True).strip()

    def run_setup(self, *args, ok=True):
        r = subprocess.run([sys.executable, "scripts/new.py", *args],
                           cwd=self.repo, capture_output=True, text=True)
        self.assertEqual(r.returncode == 0, ok, r.stdout + r.stderr)
        return r.stdout

    def test_template_matches_local_creation(self):
        local = self.base / self.repo.name
        self.run_setup(str(local))
        before = (self.git("rev-parse", "HEAD"), self.git("branch", "--show-current"),
                  self.git("remote", "-v"))
        self.assertIn("Preview only", self.run_setup("--here"))
        self.assertEqual(self.git("status", "--porcelain"), "")
        backup = self.repo / ".devflow/template-backup"
        self.assertFalse(backup.exists())
        self.run_setup("--here", "--apply")
        self.assertEqual(before, (self.git("rev-parse", "HEAD"), self.git("branch", "--show-current"),
                                  self.git("remote", "-v")))
        self.assertEqual(self.git("diff", "--cached", "--name-only"), "")
        self.assertTrue(self.git("check-ignore", ".devflow/template-backup/README.md"))
        for name in ("README.md", *GEN["TEMPLATE_ONLY"]):
            self.assertEqual((backup / name).read_bytes(), (ROOT / name).read_bytes())
        for name in GEN["TEMPLATE_ONLY"]:
            self.assertFalse((self.repo / name).exists(), name)
        for name in PROJECT:
            self.assertEqual((local / name).read_bytes(), (self.repo / name).read_bytes(), name)
        self.assertIn(self.repo.name, (self.repo / "README.md").read_text())
        subprocess.run([sys.executable, "devflow.py", "resume"], cwd=self.repo,
                       check=True, capture_output=True)

    def test_refuse_uncommitted_or_existing_backup(self):
        target = self.repo / "README.md"
        original = target.read_bytes()
        target.write_text("local edits")
        self.run_setup("--here", "--apply", ok=False)
        self.assertEqual(target.read_text(), "local edits")
        target.write_bytes(original)
        backup = self.repo / ".devflow/template-backup"
        backup.mkdir(parents=True)
        self.run_setup("--here", "--apply", ok=False)
        self.assertEqual(target.read_bytes(), original)

    def test_preserve_project_notes(self):
        doc = self.repo / "docs/HANDOFF.md"
        custom = doc.read_bytes() + b"handwritten\n"
        doc.write_bytes(custom)
        self.git("commit", "-qam", "docs: 保留手写交接")
        self.run_setup("--here", "--apply")
        self.assertEqual(doc.read_bytes(), custom)

    def test_no_commit_and_no_overwrite(self):
        dst = self.base / "draft"
        self.run_setup(str(dst), "--no-commit")
        self.assertTrue((dst / ".git").is_dir())
        self.assertEqual(subprocess.check_output(["git", "ls-files"], cwd=dst), b"")
        output = subprocess.check_output([sys.executable, "devflow.py", "resume"], cwd=dst, text=True)
        self.assertIn("尚无提交", output)
        self.run_setup(str(dst), ok=False)
        self.assertIn("draft", (dst / "README.md").read_text())
        self.run_setup(str(self.repo / "nested"), ok=False)
        self.assertFalse((self.repo / "nested").exists())

    def test_refuse_linked_project_input(self):
        file = self.repo / "AGENTS.md"
        file.rename(self.base / "external")
        file.symlink_to(self.base / "external")
        target = self.base / "project"
        self.run_setup(str(target), ok=False)
        self.assertFalse(target.exists())


class DocumentationTest(unittest.TestCase):
    def test_links_and_skill_discovery(self):
        for name in TEMPLATE:
            file = ROOT / name
            self.assertTrue(file.is_file() and not file.is_symlink(), name)
            if file.suffix != ".md":
                continue
            for url in re.findall(r'\]\(([^)]+)\)', file.read_text(encoding="utf-8")):
                if not url.startswith("https://"):
                    target = (file.parent / url.split("#")[0]).resolve().relative_to(ROOT)
                    self.assertIn(target.as_posix(), TEMPLATE, name)
        folders = ROOT / ".agents/skills"
        self.assertEqual({p.name for p in folders.glob("df-*")}, SKILLS)
        for skill in SKILLS:
            text = (folders / skill / "SKILL.md").read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\nname: " + skill + "\ndescription: "))
            self.assertIn("$" + skill, (ROOT / "AGENTS.md").read_text(encoding="utf-8"))

    def test_diagrams_cover_actual_skills(self):
        for asset in ("devflow-architecture.svg", "devflow-architecture.en.svg"):
            root = ET.parse(ROOT / "docs/assets" / asset).getroot()
            labels = [s.strip()[1:] for s in root.itertext() if s.strip().startswith("$df-")]
            self.assertCountEqual(labels, SKILLS)


if __name__ == "__main__":
    unittest.main()
