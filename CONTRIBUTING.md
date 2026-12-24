# Contributing · 参与贡献

中文或英文均可。先描述一个可复现的小场景。涉及隐私或安全的问题请按 [安全说明](SECURITY.md) 处理。

## Local checks · 本地验证

Use Python 3.9+ and Git 2.28+. Run from the repository root. No model or Python package installation is required.

```sh
python3 -m unittest discover -s tests -v
git diff --check
git diff --cached --check
```

Tests create disposable repositories with a fictional Git identity. They do not contact a model or change your global Git settings. For a manual smoke test, generate a sibling project with `python3 scripts/new.py ../devflow-sample --no-commit`. Use a separate, clean template copy for `--here`.

测试使用独立临时目录和虚构 Git 身份。手动测试请使用新目录，勿在维护中的模板仓库执行就地初始化。注明哪些检查尚未运行。

## Review checklist · 提交前

1. Keep the change small. For a bug, add a case that reproduces the failure. For a skill, include an example prompt, expected behavior and a boundary case.
2. Keep Python tools standard-library only. Check `scripts/new.py` when adding files. Local creation and in-place initialization should produce equivalent project files.
3. Keep both READMEs aligned. Preserve existing project files, Git settings and user edits. Use fictional data for tests, screenshots and examples.
4. Review the exact diff and your commit identity. Never attach a live handoff, local state, tokens or raw diagnostic dumps. State what changed and how to roll it back.

新增技能请同时检查技能目录、项目约定、生成清单、测试和架构图。提交时遵循 [Git 约定](docs/GIT.md)，说明变更范围、验证结果及迁移影响。

Contributions are accepted under the [MIT License](LICENSE).
