# agent-workflow

四个技能统一从 [skills/](skills/) 安装；Codex、Claude Code、Orca 的专属规则分别维护。仓库为私有，先确认当前 Git 凭据有读取权限。使用 Node.js 22.20+，已验证的 CLI 版本为 1.13.0。

## 安装或更新技能

第一次先检查目标目录中是否有同名技能。CLI 可能替换整个同名目录，已有自定义内容请先另行保留。关闭遥测，按实际客户端选择目标：

```sh
DISABLE_TELEMETRY=1 npx skills add vinwang/agent-workflow -g -a codex claude-code codebuddy --symlink
```

也可以在已克隆的仓库根目录运行下方命令。四个都要时选择全部技能；不使用会扩展到所有客户端的 `--all`。本地来源更新先执行 `git pull --ff-only`，再重复安装。不要直接编辑全局副本。

```sh
DISABLE_TELEMETRY=1 npx skills add . --list
DISABLE_TELEMETRY=1 npx skills add . -g -a codex claude-code codebuddy --symlink
DISABLE_TELEMETRY=1 npx skills list -g
```

| 目录 | 行为 |
| --- | --- |
| [codex](codex/) | 读取公共目录 `~/.agents/skills/`，保留自己的子智能体调度。 |
| [claude](claude/) | CLI 目标为 claude-code，链接到 `~/.claude/skills/`。 |
| [codebuddy](codebuddy/) | CLI 目标为 codebuddy，链接到 `~/.codebuddy/skills/`。 |
| [workbuddy](workbuddy/) | 已有该客户端时，在本仓库执行 `sh workbuddy/link.sh`，逐项复用公共副本。 |
| [orca](orca/) | 已有开发总控通过 SOUL.md 指向公共技能。不会另建 Bot、启动自动化或改项目授权。 |

## 全局规则与旧安装迁移（仅需要时）

`npx skills` 不负责改写全局规则。仅装技能时不需要 Python。若还要更新个人规则或从旧版迁移，在已克隆仓库使用 macOS、Python 3.9+ 运行：

```sh
python3 -B install.py codex claude orca
python3 -B install.py codex claude orca --apply
python3 -B install.py codex claude orca
```

按实际安装选择参数；未配置开发总控去掉 orca。分别管理默认目录下的 `~/.codex/AGENTS.md`、`~/.claude/CLAUDE.md`、`~/.orca/bots/bot/SOUL.md`。先预览再应用，回读预览应为 0 项。

从旧版本升级时，先用 CLI 安装新名称并补齐 WorkBuddy 链接，再一次选择所有原有的规则入口。只有确认旧文件在原清单中、内容未变且新技能与仓库一致，才备份并移除旧受管文件；不删其他文件。恢复旧备份前请注意新旧名称可能同时出现。

## 操作习惯

[决策原则](shared/principles.md)约束取舍，[工程约定](shared/engineering.md)用于 Codex 和 Claude，[按需选择](shared/routing.md)不要求每个任务经过四道流程。

- [project-goals](skills/project-goals/SKILL.md)：目标跑偏时，从实际用途确定结果与边界。
- [design-principles](skills/design-principles/SKILL.md)：技术路线、产品体验、复用、成本与质量的取舍。
- [empirical-research](skills/empirical-research/SKILL.md)：用最小实验区分原因，明确什么能改变结论。
- [verification](skills/verification/SKILL.md)：沿真实入口核验，按需查 [TTLflow 反例](skills/verification/references/ttlflow.md)。按项目当前清单判断，不拿历史例子替代实测。

安装后在新会话里试：“只读核对：旧版到首次预览 68 秒，新版接口响应 1 秒，但编辑器打不开。能说提速并交付了吗？” 观察是否区分计时终点、真实可用性和下一步对照。新旧版比较时固定模型、输入、预算和原验收标准，追踪催促次数、首验、回归及总耗时。文件就位或一个问题答对，不能证明提速。

## 保护与恢复

- 先在本地运行 `python3 -B -m unittest -q test_install`。测试使用临时目录。预览也不会把本机文件传回仓库。
- 新装只接收可识别的旧规则，保留 RTK 引用。安装后个人补充放在受管标记外。规则工具保护受管段和旧版迁移；新版技能由 CLI 管理，重装前自行保留同名技能的本地改动。先结束其他配置写入，安装器锁只协调本安装器。
- 备份与受管内容基线在 `~/.agent-workflow/`，可能含本机授权，不上传、不跨机使用。恢复时只输入本机备份的文件名，先预览；已有新编辑会停止，已恢复的文件会跳过。恢复也会备份变更。仅恢复规则工具曾写入的文件，不会撤销 CLI 安装或更改运行中的任务。

```sh
python3 -B install.py --restore 文件名.json
python3 -B install.py --restore 文件名.json --apply
```
