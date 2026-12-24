"""DevFlow 本地协作。临时技能不切换偏好，交接和经验写入可审查的 Markdown。"""
import argparse
from datetime import datetime
import html
import json
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
LOCAL = ROOT / ".devflow"
FILE = LOCAL / "state.json"
HANDOFF = ROOT / "docs/HANDOFF.md"
LESSONS = ROOT / "docs/LESSONS.md"
START = "<!-- devflow:handoff:start -->"
END = "<!-- devflow:handoff:end -->"
MODES = {
    "discuss": "讨论", "plan": "计划", "pair": "协作", "learn": "学习", "dev": "开发",
    "review": "审查", "debug": "排错", "test": "测试", "ship": "发版准备",
}
FIELDS = {"milestone": "里程碑", "task": "任务", "owner": "分工", "next": "下一步"}
DEFAULT = {"mode": "discuss", **dict.fromkeys(FIELDS, "")}


def short(value):
    value = value.strip()
    if not value or len(value) > 250 or not value.isprintable():
        raise argparse.ArgumentTypeError("请填入 1 至 250 字的单行脱敏文本。")
    return value


def safe_path(path):
    if path.parent.is_symlink() or path.is_symlink():
        raise ValueError(f"拒绝读写符号链接：{path}")


def write(path, text):
    safe_path(path)
    path.parent.mkdir(mode=0o700, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as tmp:
        tmp.write(text)
    try:
        if path.exists():
            os.chmod(tmp.name, path.stat().st_mode & 0o777)
        os.replace(tmp.name, path)
    finally:
        Path(tmp.name).unlink(missing_ok=True)


def read():
    safe_path(FILE)
    if not FILE.exists():
        return DEFAULT.copy()
    data = json.loads(FILE.read_text(encoding="utf-8"))
    if (not isinstance(data, dict) or set(data) != set(DEFAULT)
            or not all(isinstance(v, str) and len(v) <= 250 and
                       (not v or v.isprintable()) for v in data.values())
            or data["mode"] not in MODES):
        raise ValueError("状态格式不正确，请检查 .devflow/state.json 或使用 reset 重置。")
    return data


def show(data):
    mode = data["mode"]
    print(f"当前模式 · {MODES[mode]}  $df-{mode}")
    for key, label in FIELDS.items():
        if data[key]:
            print(f"{label} · {data[key]}")
    if not any(data[k] for k in FIELDS):
        print("本机暂无任务提示，进度请看 docs/MILESTONES.md。")


def git(*args):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    return subprocess.check_output(["git", "--no-optional-locks", *args], cwd=ROOT,
                                   env=env, text=True, stderr=subprocess.PIPE).rstrip()


def revision():
    if not (ROOT / ".git").exists():
        raise ValueError("请在独立 Git 仓库中使用交接功能。")
    branch = git("branch", "--show-current") or "DETACHED"
    try:
        head = git("rev-parse", "--verify", "--quiet", "--short", "HEAD")
    except subprocess.CalledProcessError as exc:
        if not branch or exc.returncode != 1:
            raise
        head = "尚无提交"
    return f"{branch} @ {head}"


def parts(text):
    if text.count(START) != 1 or text.count(END) != 1 or text.index(START) > text.index(END):
        raise ValueError("交接标记缺失、重复或顺序不正确，已保留原文件。")
    before, rest = text.split(START)
    record, after = rest.split(END)
    return before, record.strip(), after


def quote(value):
    # 交接内容始终显示为文字，不把输入渲染为外部图片或链接。
    return html.escape(value, quote=False).replace("[", "&#91;").replace("]", "&#93;")


def handoff(args):
    safe_path(HANDOFF)
    before, _, after = parts(HANDOFF.read_text(encoding="utf-8"))
    fields = [
        ("Git 基线", revision()), ("阶段", args.milestone), ("任务", args.task),
        ("已完成", args.done), ("相关文件", args.files), ("验证", args.check),
        ("关键决策", args.decision), ("未决问题", args.risk),
        ("分工", args.owner), ("下一步", args.next),
    ]
    record = "## " + datetime.now().astimezone().isoformat(timespec="minutes") + "\n\n"
    record += "\n".join(f"- {label} · {quote(value)}" for label, value in fields)
    write(HANDOFF, before + START + "\n" + record + "\n" + END + after)
    print("已更新 docs/HANDOFF.md，保留本机偏好。尚未提交。")


def resume():
    safe_path(HANDOFF)
    base = revision()
    body = parts(HANDOFF.read_text(encoding="utf-8"))[1] if HANDOFF.exists() else "尚未交接。"
    print("上次交接（历史记录，仅供核对）\n" + body)
    old = next((line for line in body.splitlines() if line.startswith("- Git 基线 · ")), None)
    print("\n当前 Git 基线 ·", base)
    if old and old != "- Git 基线 · " + quote(base):
        print("分支或提交已变化，继续前请核对差异。")
    changes = git("status", "--short", "--untracked-files=normal")
    print(changes or "工作区干净")
    print("请对照 docs/MILESTONES.md 核对进度与分工，旧授权不自动延续。")


def lesson(args):
    safe_path(LESSONS)
    doc = LESSONS.read_text(encoding="utf-8")
    title = "### " + quote(args.title)
    if title in doc.splitlines():
        raise ValueError("经验标题已存在，请核对并更新原记录。")
    fields = [("触发条件", args.symptom), ("已确认根因", args.cause),
              ("修复原则", args.fix), ("回归证据", args.check)]
    record = "\n".join(f"- {label} · {quote(value)}" for label, value in fields)
    write(LESSONS, f"{doc.rstrip()}\n\n{title}\n\n{record}\n")
    print("已追加到 docs/LESSONS.md，尚未提交。")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest="action")
    commands.add_parser("status", help="只读查看本机偏好")
    commands.add_parser("reset", help="清空本机提示并恢复讨论模式，保留项目文档")
    commands.add_parser("resume", help="只读查看本机偏好、最近交接及 Git 现状")
    for mode, label in MODES.items():
        cmd = commands.add_parser(mode, aliases=[label], help="切换到" + label)
        cmd.set_defaults(mode=mode)
        for key, name in FIELDS.items():
            cmd.add_argument("--" + key, type=short, help=name)
    cmd = commands.add_parser("handoff", help="更新交接摘要，保留手写备注")
    for key, label in {**FIELDS, "done": "已完成", "check": "实际验证或未运行原因"}.items():
        cmd.add_argument("--" + key, type=short, required=True, help=label)
    for key, label in {"files": "相关文件", "risk": "未决问题", "decision": "关键决策"}.items():
        cmd.add_argument("--" + key, type=short, default="未记录", help=label)
    cmd = commands.add_parser("lesson", help="追加已验证的工程经验")
    for key, label in {"title": "标题", "symptom": "触发条件", "cause": "根因",
                       "fix": "修复原则", "check": "回归证据"}.items():
        cmd.add_argument("--" + key, type=short, required=True, help=label)

    args = p.parse_args()
    try:
        if args.action == "lesson":
            return lesson(args)
        if args.action == "handoff":
            return handoff(args)
        data = DEFAULT.copy() if args.action == "reset" else read()
        if hasattr(args, "mode"):
            if args.milestone and args.milestone != data["milestone"]:
                data = DEFAULT.copy()
            if args.task and args.task != data["task"]:
                data.update(owner="", next="")
            data.update(mode=args.mode, **{k: vars(args)[k] for k in FIELDS if vars(args)[k]})
        if args.action == "reset" or hasattr(args, "mode"):
            write(FILE, json.dumps(data, ensure_ascii=False, indent=2) + "\n")
        show(data)
        if args.action == "resume":
            resume()
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
