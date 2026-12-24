# DevFlow
<!-- devflow:template -->

**中文** · [English](README.en.md)　｜　[贡献指南](CONTRIBUTING.md) · [安全说明](SECURITY.md) · [MIT](LICENSE)

**和 AI 分工写代码，下一次打开项目时，知道从哪里继续。**

DevFlow 是一个面向 Codex 的项目模板。用 12 个仓库级技能约定分工，用 Markdown 保存验收证据，用本地 Python 工具核对交接与 Git 现状。项目可以使用任何技术栈。

> `$df-pair` 我来写下载状态机，你来写浏览器适配器。先约定成功、失败和结果未知的返回值，然后各自实现，最后一起测断线重连。

[![DevFlow 架构图。根据用户指令和项目约定选择九种工作模式或三个一次性流程。本机偏好、项目文档和 Git 状态各自独立。](docs/assets/devflow-architecture.svg)](docs/assets/devflow-architecture.svg)

## 快速开始

准备 Python 3.9+ 和 Git 2.28+。命令行工具只用 Python 标准库，无需 API Key。要在对话中调用技能，请在 Codex 打开生成的项目根目录。

### 方式一 · 从本地生成新项目

在 DevFlow 模板根目录运行。目标目录必须尚不存在。

```bash
python3 scripts/new.py ../my-project
cd ../my-project
python3 devflow.py status
```

默认创建独立的 `main` 分支和初始提交。若尚未设置 Git 身份，或希望先检查文件，在第一条命令末尾加 `--no-commit`。生成器不会关联远程仓库。

### 方式二 · 从 GitHub 模板副本开始

在已启用模板功能的仓库选择 **Use this template**，克隆新仓库后进入它的根目录。在干净的新副本中依次运行：

```bash
python3 scripts/new.py --here
python3 scripts/new.py --here --apply
git status --short
```

第一步只预览。应用后，原 README、生成脚本、模板测试和维护文件会移到 Git 忽略的 `.devflow/template-backup/`。新首页使用目录名，原有分支、提交历史及远程地址保持不变。检查差异后自行提交。**只在新副本中应用，勿在维护模板的仓库执行。**

## 从一句话到下一次交接

| 时机 | 在 Codex 中输入 | 你会得到什么 |
| --- | --- | --- |
| 项目起步 | `$df-init 我想做下载助手，先和我定首版范围。` | 一个真实场景、成功与失败用例、双方分工 |
| 共同开发 | `$df-pair 我写状态机，你写下载器和断网测试。` | 共享接口、各自的实现和联调结果 |
| 今天收工 | `$df-handoff 记录实测结果和待核对的部分。` | 可审查的交接摘要，保留手写备注 |
| 下次继续 | `$df-resume 核对当前改动，先告诉我下一步归谁。` | 上次记录与当前分支、提交及工作区的差异 |

**九种工作模式**按任务选用。点名技能只影响当前任务。要保存偏好，可以说“切到协作模式”，也可以运行本地命令。

| 需求 | 技能 | 工作边界 |
| --- | --- | --- |
| 讨论与计划 | [$df-discuss](.agents/skills/df-discuss/SKILL.md) · [$df-plan](.agents/skills/df-plan/SKILL.md) | 比较方案、拆解验收条件 |
| 共同实现 | [$df-pair](.agents/skills/df-pair/SKILL.md) | 双方都可以写核心代码，约定分工后分别推进 |
| 独立委托或教学 | [$df-dev](.agents/skills/df-dev/SKILL.md) · [$df-learn](.agents/skills/df-learn/SKILL.md) | 指定 AI 实现的部分，或明确要求教学 |
| 审查与排错 | [$df-review](.agents/skills/df-review/SKILL.md) · [$df-debug](.agents/skills/df-debug/SKILL.md) | 先核对证据，再按要求修复 |
| 测试与发版准备 | [$df-test](.agents/skills/df-test/SKILL.md) · [$df-ship](.agents/skills/df-ship/SKILL.md) | 验证结果、检查交付风险，发布另行授权 |

**三个一次性流程**不会切换已保存的模式。查看 [项目访谈](.agents/skills/df-init/SKILL.md)、[保存交接](.agents/skills/df-handoff/SKILL.md) 和 [恢复工作](.agents/skills/df-resume/SKILL.md) 的具体约定。

## 本地状态与共享文档

```bash
python3 devflow.py pair --milestone M1 --task "下载去重" --owner "我写状态机，AI 写适配器" --next "模拟断线"
python3 devflow.py resume
python3 devflow.py handoff --help
python3 devflow.py lesson --help
```

- **本机偏好**保存在 `.devflow/state.json`，Git 忽略它。同一工作目录共用一份。运行 `python3 devflow.py reset` 只清空本机提示并恢复讨论模式。
- **项目进度**看 [里程碑](docs/MILESTONES.md)。[最近交接](docs/HANDOFF.md) 保存当前现场，[经验库](docs/LESSONS.md) 沉淀已验证的根因和回归证据。这些文件可以提交，写入前请脱敏。
- **协作边界**见 [AGENTS.md](AGENTS.md)。模式只约定分工，不授予系统权限。恢复记录不会自动执行历史命令。模型服务和 Git 钩子的网络行为取决于各自配置。

## 项目内的文档

| 想弄清楚的事 | 从这里开始 |
| --- | --- |
| 谁会用，怎样才算成功？ | [产品需求](docs/PRD.md) · [功能规格](docs/specs/_template.md) |
| 数据如何流动，为什么这样设计？ | [架构](docs/ARCHITECTURE.md) · [决策记录](docs/decisions/_template.md) |
| 谁改哪些文件，怎样联调？ | [实施计划](docs/plans/_template.md) · [Git 工作流](docs/GIT.md) |
| 初始化后首页是什么样？ | [项目 README 模板](scripts/project.md) |

## 示例 · 下载成功后，回执丢失了

以下是演练用的虚构任务。新仓库仍保留空白模板，没有下载实现或测试结果。

**用户问题**　我只点了一次下载，断网重连后却多出一份文件。怎样让系统知道这次请求已经执行过？

| 写到哪里 | 这次具体写什么 |
| --- | --- |
| 产品需求 | 用户明确发起一次下载，即使中途断线，也不应因系统重试多出一份文件。用户主动发起的新下载仍然允许。 |
| 里程碑 | M1 只验证单个任务在重连时的行为。多设备同步、下载队列暂时延后。 |
| 功能规格 | 同一操作重发沿用同一个操作 ID。新操作即使 URL 相同也有独立 ID。结果不明时暂停并显示核对入口。 |
| 架构决策 | 先记录操作意图，再请求浏览器下载，尽可能关联浏览器下载记录。若下载已发出但记录未保存，不能仅凭超时推断失败。 |
| 实施计划 | 用户实现恢复决策，AI 实现浏览器下载器和断网测试，双方核对结果未知时的行为。 |

### 对照验收

| 编号 | 在隔离环境中操作 | 应观察到的结果 |
| --- | --- | --- |
| A1 | 发起一次下载，保存成功记录，模拟丢失响应，再重放原操作 | 下载器调用 1 次，文件 1 份，界面显示已完成 |
| A2 | 下载请求已发出，无法核实文件或浏览器记录，重连两次 | 没有再次调用下载器，界面显示待核对 |
| A3 | 用户主动对同一地址发起第二次下载 | 新操作有独立记录，能够正常执行 |

**交接示例（假设）**　A1、A3 在模拟环境通过，A2 尚未跑。M1 保留“待验证”。下一步由用户实现结果未知分支，AI 只补 A2 用例。真实浏览器仍需核查实际文件数量。

## 参与贡献

在模板根目录执行 `python3 -m unittest discover -s tests -v`。测试在临时仓库中运行，不需要调用模型。详见 [贡献指南](CONTRIBUTING.md)、[更新记录](CHANGELOG.md) 和 [安全反馈](SECURITY.md)。

DevFlow 按 [MIT 许可证](LICENSE) 分发。生成项目保留 DevFlow 的许可声明。请根据自己的代码和第三方依赖选择项目许可证。
