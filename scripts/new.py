"""Create a local project or adapt a clean copy made with Use this template."""
import argparse
import html
import os
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ("init", "handoff", "resume", "discuss", "plan", "pair",
          "learn", "dev", "review", "debug", "test", "ship")
# Explicit lists keep local configuration and generated artifacts out of projects.
FILES = (
    "devflow.py", ".gitignore", ".gitattributes", ".editorconfig", "LICENSE", "AGENTS.md",
    *(f".agents/skills/df-{skill}/{name}" for skill in SKILLS
      for name in ("SKILL.md", "agents/openai.yaml")),
    "docs/PRD.md", "docs/ARCHITECTURE.md", "docs/MILESTONES.md",
    "docs/LESSONS.md", "docs/HANDOFF.md", "docs/GIT.md", "docs/decisions/_template.md",
    "docs/specs/_template.md", "docs/plans/_template.md",
)
TEMPLATE_ONLY = (
    "README.en.md", "CONTRIBUTING.md", "SECURITY.md", "CHANGELOG.md",
    ".github/ISSUE_TEMPLATE/bug.yml", ".github/ISSUE_TEMPLATE/feature.yml",
    ".github/pull_request_template.md", ".github/workflows/ci.yml",
    "docs/assets/devflow-architecture.svg", "docs/assets/devflow-architecture.en.svg",
    "tests/test_devflow.py", "tests/test_template.py", "scripts/project.md", "scripts/new.py",
)
EMPTY = ("src/.gitkeep", "tests/.gitkeep")
BACKUP = ROOT / ".devflow/template-backup"


def git(path, *args):
    # Do not inherit another repository's index or working tree.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    return subprocess.check_output(["git", "--no-optional-locks", *args],
                                   cwd=path, env=env, text=True).strip()


def check_source(name):
    path = ROOT / name
    if (not path.is_file() or path.resolve() != path
            or any(parent.is_symlink() for parent in path.parents if parent != ROOT)):
        raise ValueError(f"Missing or unsafe template file: {name}")
    return path


def project_readme(name):
    if not name or not name.isprintable():
        raise ValueError("Use a printable project name.")
    title = html.escape(name, quote=False).replace("[", "&#91;").replace("]", "&#93;")
    template = check_source("scripts/project.md").read_text(encoding="utf-8")
    return template.replace("](../", "](").replace("{{PROJECT_NAME}}", title)


def project_files(name):
    files = {key: check_source(key).read_bytes() for key in FILES}
    files["README.md"] = project_readme(name).encode("utf-8")
    files.update(dict.fromkeys(EMPTY, b""))
    # Do not seed a new project with the maintainer's case notes or handoff.
    header, start, _ = files["docs/HANDOFF.md"].decode().partition("<!-- devflow:handoff:start -->")
    intro, boundary, _ = files["docs/LESSONS.md"].decode().partition("\n## 记录\n")
    if not start or not boundary:
        raise ValueError("Missing handoff or lessons markers.")
    files["docs/HANDOFF.md"] = (
        header + start + "\n尚未交接。先看 [当前里程碑](MILESTONES.md)。\n"
        "<!-- devflow:handoff:end -->\n\n## 长期备注\n\n"
        "此处可手写跨阶段注意事项，保存交接时保留。\n"
    ).encode()
    files["docs/LESSONS.md"] = (intro + boundary).encode()
    return files


def create(target, commit=True):
    if target.exists() or target.is_symlink():
        raise ValueError(f"目标已存在，未覆盖 / Target already exists: {target}")
    target = target.resolve()
    if ROOT in target.parents or not target.parent.is_dir():
        raise ValueError("Choose an existing parent outside the template.")
    if commit:
        for field in ("GIT_AUTHOR_IDENT", "GIT_COMMITTER_IDENT"):
            try:
                git(target.parent, "var", field)
            except subprocess.CalledProcessError:
                raise ValueError("Configure your Git identity or use --no-commit.") from None

    files = project_files(target.name)
    target.mkdir()
    for name, data in files.items():
        dest = target / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("xb") as stream:
            stream.write(data)
    git(target, "init", "-q", "-b", "main")
    if commit:
        git(target, "add", "--", *files)
        git(target, "-c", "maintenance.auto=false", "-c", "gc.auto=0", "commit",
            "-q", "-m", "chore: 初始化空白项目与协作规范")
    print(f"已创建本地项目 / Project created: {target}")
    print("Open the project in Codex and start with $df-init.")


def bootstrap(apply=False):
    """Adapt a fresh template checkout without changing its index, history or remotes."""
    if Path.cwd().resolve() != ROOT or not (ROOT / ".git").exists():
        raise ValueError("Run --here from the root of a fresh Git template copy.")
    if git(ROOT, "status", "--porcelain", "--untracked-files=all"):
        raise ValueError("Working tree is not clean. Preserve your edits before setup.")
    if BACKUP.parent.is_symlink() or BACKUP.is_symlink() or BACKUP.exists():
        raise ValueError("Unsafe path or existing template backup. Nothing changed.")
    if git(ROOT, "ls-files", "--", ".devflow") or not git(
            ROOT, "check-ignore", ".devflow/template-backup/README.md"):
        raise ValueError("The backup directory must be ignored by Git.")

    files = project_files(ROOT.name)
    tracked = set(git(ROOT, "ls-files").splitlines())
    if not tracked.issuperset({*files, *TEMPLATE_ONLY}):
        raise ValueError("The checkout does not contain the complete template.")
    original = check_source("README.md").read_text(encoding="utf-8")
    if not original.startswith("# DevFlow\n") or "<!-- devflow:template -->" not in original:
        raise ValueError("Project README already initialized or unrecognized.")
    # Only replace the landing page. Never reset project documents in-place.
    for name in TEMPLATE_ONLY:
        check_source(name)
    print("New README:", ROOT.name)
    print("Move original files to .devflow/template-backup/:")
    for name in ("README.md", *TEMPLATE_ONLY):
        print("  " + name)
    if not apply:
        print("Preview only. To apply: python3 scripts/new.py --here --apply")
        return

    BACKUP.mkdir(parents=True, mode=0o700)
    moved = []
    try:
        for name in ("README.md", *TEMPLATE_ONLY):
            dest = BACKUP / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            (ROOT / name).rename(dest)
            moved.append(name)
        with (ROOT / "README.md").open("xb") as stream:
            stream.write(files["README.md"])
    except OSError:
        for name in reversed(moved):
            current = ROOT / name
            if not current.exists() and not current.is_symlink():
                (BACKUP / name).rename(current)
        raise
    print("Ready. Inspect git status and git diff before committing. No changes staged.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("directory", type=Path, nargs="?", help="New local directory")
    action.add_argument("--here", action="store_true", help="Preview setup in a clean template copy")
    parser.add_argument("--apply", action="store_true", help="Apply --here and back up template files")
    parser.add_argument("--no-commit", action="store_true", help="Leave new local files untracked")
    args = parser.parse_args()
    if (args.apply and not args.here) or (args.no_commit and args.here):
        parser.error("--apply requires --here. --no-commit only applies to new local projects.")
    try:
        if not shutil.which("git"):
            raise ValueError("Install Git 2.28 or newer.")
        if args.here:
            bootstrap(args.apply)
        else:
            create(args.directory.expanduser(), not args.no_commit)
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Setup stopped: {exc}\n")
