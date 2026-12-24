# DevFlow

[中文](README.md) · **English**　｜　[Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE)

**Split the coding work with your AI assistant. Pick up where you left off.**

DevFlow is a starter repository for Codex. Twelve project skills describe who owns which changes. Markdown records acceptance checks. A local Python CLI compares the last handoff with Git. Choose your own application stack.

> `$df-pair` I'll write the download state machine. You own the browser adapter. Let's agree on success, failure and unknown outcomes before we implement our parts and test reconnection together.

[![DevFlow architecture. Instructions guide skill selection. The CLI separates local preferences, shared notes and Git observations.](docs/assets/devflow-architecture.en.svg)](docs/assets/devflow-architecture.en.svg)

## Quick start

Use Python 3.9+ and Git 2.28+. The CLI uses the standard library and needs no model key. Open the generated project root in Codex to use its skills. The skill instructions, project templates and some CLI output are in Chinese. You can request responses in English.

### Generate a local project

Run these commands from the template root. Choose a directory that does not exist.

```sh
python3 scripts/new.py ../my-project
cd ../my-project
python3 devflow.py status
```

The generator initializes a new Git repository on `main`, makes an initial commit and leaves remotes unset. Add `--no-commit` to the first command to review the files first or work without a configured Git identity.

### Start from a GitHub template copy

When the source repository offers **Use this template**, create a repository, clone the new copy and run these commands in its clean root.

```sh
python3 scripts/new.py --here
python3 scripts/new.py --here --apply
git status --short
```

The first command previews the changes. Applying the plan moves the original README, generator, template tests and maintenance files to the ignored `.devflow/template-backup/` directory. It writes a project README named after the folder. The command preserves existing branches, history and remotes. Review the changes before committing. **Only apply this to a fresh copy.**

## A typical session

| When | Prompt for Codex | Expected outcome |
| --- | --- | --- |
| Starting out | `$df-init Help me scope a download assistant.` | One scenario, a success case, a failure case and ownership |
| Working together | `$df-pair I'll implement recovery. You write the adapter and disconnect tests.` | A shared interface, separate changes and integration checks |
| Signing off | `$df-handoff Record the checks we actually ran and what remains.` | A reviewable handoff that keeps manual notes |
| Returning | `$df-resume Check Git and tell me who takes the next step.` | The previous handoff compared with the current worktree |

**Nine modes** describe how to collaborate. Mentioning a skill applies to the current task. Ask Codex to remember a preference or save it with the CLI.

| Goal | Skills | Scope |
| --- | --- | --- |
| Discuss and plan | [$df-discuss](.agents/skills/df-discuss/SKILL.md) · [$df-plan](.agents/skills/df-plan/SKILL.md) | Compare alternatives and define acceptance checks |
| Pair | [$df-pair](.agents/skills/df-pair/SKILL.md) | Both parties can implement core logic |
| Delegate or learn | [$df-dev](.agents/skills/df-dev/SKILL.md) · [$df-learn](.agents/skills/df-learn/SKILL.md) | Delegate an implementation or ask for guided practice |
| Review and debug | [$df-review](.agents/skills/df-review/SKILL.md) · [$df-debug](.agents/skills/df-debug/SKILL.md) | Inspect evidence and fix only the requested scope |
| Verify and prepare a release | [$df-test](.agents/skills/df-test/SKILL.md) · [$df-ship](.agents/skills/df-ship/SKILL.md) | Check results and risks. Publishing needs separate authorization. |

**Three one-off workflows** preserve the saved mode. Read the [initial interview](.agents/skills/df-init/SKILL.md), [handoff](.agents/skills/df-handoff/SKILL.md) and [resume](.agents/skills/df-resume/SKILL.md) instructions.

## Local state and shared notes

```sh
python3 devflow.py pair --milestone M1 --task "Deduplication" --owner "I own recovery, AI owns the adapter" --next "Simulate a disconnect"
python3 devflow.py resume
python3 devflow.py handoff --help
python3 devflow.py lesson --help
```

- **Local preferences** live in `.devflow/state.json`, ignored by Git and shared within one working directory. Run `python3 devflow.py reset` to clear local hints and return to discussion mode.
- **Project records** include [milestones](docs/MILESTONES.md), the [latest handoff](docs/HANDOFF.md) and [verified lessons](docs/LESSONS.md). These files can be committed. Redact sensitive details before writing.
- **Permissions** stay under your control. [AGENTS.md](AGENTS.md) describes collaboration preferences. Resuming does not run commands from old notes. Model services and Git hooks may have separate network behavior.

## Project guide

| Question | Files |
| --- | --- |
| Who needs the feature and how will they know it works? | [Product brief](docs/PRD.md) · [Behavior spec](docs/specs/_template.md) |
| How does data flow, and why? | [Architecture](docs/ARCHITECTURE.md) · [Decision record](docs/decisions/_template.md) |
| Who edits which files and how do we integrate? | [Implementation plan](docs/plans/_template.md) · [Git workflow](docs/GIT.md) |
| What will the new project look like? | [Project README](scripts/project.md) |

## Example · The download finished, but the reply was lost

This fictional exercise illustrates an acceptance plan. The starter does not implement downloads.

| Case | Test action | Evidence to collect |
| --- | --- | --- |
| A1 | Drop the reply after a successful download and replay the same operation ID. | One adapter call, one file, completed status |
| A2 | Reconnect twice when the result cannot be verified. | No second download, visible request for verification |
| A3 | Start a new download for the same URL with a new operation ID. | Independent operation, allowed to run |

A useful handoff would distinguish a passing mock test from a real browser check, name the untested branch and identify who will implement it.

## Contributing

Run `python3 -m unittest discover -s tests -v` at the template root. Tests use temporary Git repositories without model calls. See [Contributing](CONTRIBUTING.md), [Changelog](CHANGELOG.md) and [Security](SECURITY.md).

DevFlow is distributed under the [MIT License](LICENSE). Generated projects retain the DevFlow notice. Choose a license for your own code and review third-party requirements separately.
