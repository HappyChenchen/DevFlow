# Security · 安全说明

**Do not put secrets, private handoffs or exploitable details in a public issue.** 请勿在公开 Issue 中上传真实数据、凭据或可利用的细节。

## Report privately · 私下报告

Use **Security → Report a vulnerability** if the hosting repository offers it. Otherwise ask a maintainer for a private channel with a brief, non-sensitive message. Do not disclose details until a private channel is available. Include the affected revision, OS, Python and Git versions, impact and a minimal example with fictional data.

如果仓库已启用私密报告，请从 Security 页面提交。若没有该入口，请先用不含敏感细节的文字向维护者索取私密渠道。提供受影响版本、环境、影响和最小脱敏样例。当前维护范围为默认分支。

## Data boundaries · 数据边界

- DevFlow's Python commands read and write local files and invoke Git. They require no model key. Your Git hooks, signing tools, coding assistant and CI have their own permissions and network behavior.
- Review repository instructions, hooks and scripts before running code in an unfamiliar checkout. A saved mode is a preference, never permission to act.
- `.devflow/` is ignored by Git. Markdown notes are shareable files. Keep private logs, paths, personal details and authorization decisions out of them. Inspect staged changes and commit metadata before publishing.
- If a credential leaks, revoke or rotate it at the provider first. Removing a file from a later commit does not erase prior history.

本地工具无需模型密钥。Git 钩子、代码助手和 CI 各有独立权限。协作模式不会提供系统级隔离。发布前请核查文档、暂存内容、历史提交及作者信息。若密钥泄露，先在服务端撤销或轮换。
