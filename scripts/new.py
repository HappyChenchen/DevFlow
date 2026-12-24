"""从这份模板创建独立的本地项目。只使用 Python 标准库和 Git。"""
import argparse
import os
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
FILES = (
    ".gitignore", "AGENTS.md",
    "docs/PRD.md", "docs/ARCHITECTURE.md", "docs/MILESTONES.md",
    "docs/specs/_template.md", "docs/plans/_template.md",
)


def create(target: Path) -> None:
    if target.exists() or target.is_symlink():
        raise SystemExit(f"目录或文件已存在，未覆盖：{target}")
    target = target.resolve()
    if ROOT in target.parents:
        raise SystemExit("请在模板目录以外创建项目。")
    if not target.parent.is_dir():
        raise SystemExit(f"请先创建父目录：{target.parent}")
    if not shutil.which("git"):
        raise SystemExit("请先安装 Git。")
    # 即使从 Git 钩子等环境启动，也不要操作调用方的仓库或暂存区。
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}

    def git(*args):
        subprocess.run(["git", *args], cwd=target, env=env, check=True)

    readme = (ROOT / "scripts/project.md").read_text(encoding="utf-8")
    readme = readme.replace("](../", "](").replace("{{PROJECT_NAME}}", target.name)
    target.mkdir()
    for name in FILES:
        dest = target / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, dest)
    (target / "README.md").write_text(readme, encoding="utf-8")
    for folder in ("src", "tests"):
        (target / folder).mkdir()
        (target / folder / ".gitkeep").touch()
    git("init", "-q", "-b", "main")
    git("add", "--", *FILES, "README.md", "src/.gitkeep", "tests/.gitkeep")
    git("commit", "-q", "-m", "chore: 初始化空白项目与协作规范")
    print(f"已创建本地项目：{target}\n打开此目录，从 docs/PRD.md 开始。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="新项目目录，不能已存在")
    try:
        create(parser.parse_args().directory.expanduser())
    except (OSError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"创建未完成，已有文件会保留。请检查路径或 Git 配置。\n{exc}\n")
