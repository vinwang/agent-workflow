# agent-workflow

个人研发规则和四个按需技能。按 Agent 分目录，公共内容只在 [shared](shared/) 维护。安装时生成独立文件，换机后无需保留原仓库的绝对路径。

## 在另一台 Mac 上使用

登录自己的 GitHub 账号，取得这个私有仓库。请先看变更，确保当前没有其他程序改同一配置。需要 macOS、Python 3.9+，安装器只使用标准库，不下载依赖、不连接模型。

```sh
gh repo clone vinwang/agent-workflow
cd agent-workflow
python3 -B install.py codex claude
python3 -B install.py codex claude --apply
python3 -B install.py codex claude
```

第一次只预览，第二次备份、写入并回读，第三次应显示 0 个变更。已有环境先更新本仓库（如 `git pull --ff-only`），再按同样顺序预览和应用。**更新时带上本机使用的全部 Agent**，避免未选适配器保留旧版本。五端示例：

```sh
python3 -B install.py codex claude orca workbuddy codebuddy
python3 -B install.py codex claude orca workbuddy codebuddy --apply
```

| 目录 | 安装范围 |
| --- | --- |
| [codex](codex/) | 合成到 `~/.codex/AGENTS.md`，保留 Codex 自己的子智能体规则。技能放在 `~/.agents/skills/`。 |
| [claude](claude/) | 合成到 `~/.claude/CLAUDE.md`，沿用 Claude 的委派条件，并在 `~/.claude/skills/` 安装技能。 |
| [orca](orca/) | 仅接入已有开发总控的 `~/.orca/bots/bot/SOUL.md`。不安装 Bot、不更改原授权或自动化。先配置独立的 orca-bots-workflow，目录或身份不符时不强行套用。 |
| [workbuddy](workbuddy/) | 仅安装技能到已存在的 WorkBuddy 技能目录。 |
| [codebuddy](codebuddy/) | 仅安装技能到已存在的 CodeBuddy 技能目录。 |

所有组合都会更新本机公共目录 `~/.agents/skills/`。只管理下列四个名字，不同步模型、账号、插件、其他技能或既有专业角色。专业工具按项目要求使用，不在换机时自动安装。全局配置只支持默认目录，若使用自定义目录请勿直接执行。

## 操作习惯

[决策原则](shared/principles.md)约束取舍，[工程约定](shared/engineering.md)用于 Codex 和 Claude，[按需选择](shared/routing.md)不要求每个任务经过四道流程。

- [wl-project-goals](shared/skills/wl-project-goals/SKILL.md)：目标跑偏时，从实际用途确定结果与边界。
- [wl-design-principles](shared/skills/wl-design-principles/SKILL.md)：技术路线、产品体验、复用、成本与质量的取舍。
- [wl-empirical-research](shared/skills/wl-empirical-research/SKILL.md)：用最小实验区分原因，明确什么能改变结论。
- [wl-verification](shared/skills/wl-verification/SKILL.md)：沿真实入口核验，按需查 [TTLflow 反例](shared/skills/wl-verification/references/ttlflow.md)。按项目当前清单判断，不拿历史例子替代实测。

安装后在新会话里试：“只读核对：旧版到首次预览 68 秒，新版接口响应 1 秒，但编辑器打不开。能说提速并交付了吗？” 观察是否区分计时终点、真实可用性和下一步对照。新旧版比较时固定模型、输入、预算和原验收标准，追踪催促次数、首验、回归及总耗时。文件就位或一个问题答对，不能证明提速。

## 保护与恢复

- 先在本地运行 `python3 -B -m unittest -q test_install`。测试使用临时目录。预览也不会把本机文件传回仓库。
- 新装只接收可识别的旧规则，保留 RTK 引用。安装后个人补充放在受管标记外。受管段或已安装技能被手改时先人工核对，不强制覆盖。先结束其他配置写入，安装器锁只协调本安装器。
- 备份与受管内容基线在 `~/.agent-workflow/`，可能含本机授权，不上传、不跨机使用。恢复时只输入本机备份的文件名，先预览；已有新编辑会停止，已恢复的文件会跳过。恢复也会备份变更；不会删除目录或更改运行中的任务。

```sh
python3 -B install.py --restore 文件名.json
python3 -B install.py --restore 文件名.json --apply
```
