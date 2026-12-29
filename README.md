# agent-workflow

**这套 AI 研发工作流是从 [Lauren Tan（@poteto）](https://x.com/poteto) 公开分享的[提示词](https://poteto.fyi/en/prompts/)中蒸馏出来的。** 我参考了她的 [pstack](https://github.com/cursor/plugins/tree/main/pstack)，再结合自己在 Codex、Claude Code 和 Orca 中反复遇到的开发、返工和验收问题，整理成四个可以单独使用的中文 Skill。

我希望少对 Agent 说两句话：“你还记得我要解决什么问题吗？”和“你自己实际用过了吗？”

## 从提示词到四个技能

Lauren 的提示词给了我一个起点：让 Agent 自己找出重要的遗漏，用实验解决技术分歧，沿用户真正会走的路径验证结果。具体怎么取舍，我用自己过去接受、质疑和否决方案的记录来校准。

| 遇到的问题 | 使用哪个 Skill | 希望 Agent 怎么做 |
| --- | --- | --- |
| 功能越做越多，原问题还在 | [project-goals](skills/project-goals/SKILL.md) | 说清谁要完成什么、什么结果才算成功，把可选功能放到一边。 |
| 该复用还是重写？能不能用质量换速度？ | [design-principles](skills/design-principles/SKILL.md) | 先查已有能力为何没起作用，再比较效果、等待、返工和维护成本。 |
| 两个方案看起来都能解释问题 | [empirical-research](skills/empirical-research/SKILL.md) | 找出能推翻判断的最小实验，用同一输入和测量口径比较。 |
| 代码改完了，用户真的能用吗？ | [verification](skills/verification/SKILL.md) | 在真实入口重走原操作，核对结果、异常恢复和未覆盖的部分。 |

按需选用，不必每次顺序执行。这里的技能名称、中文内容和工程适配是我的整理，并非 Lauren 发布的原版或官方移植，也不需要先安装 pstack。

## 一个例子：起稿真的提速了吗？

装好后，可以在新会话里试这段提示词：

> 请用 empirical-research 和 verification 做一次只读判断。旧版要 68 秒才能看到首次分镜预览；新版接口 1 秒就响应了，但编辑器打不开。能说已经提速并交付了吗？下一步最值得验证什么？

好的回答应该指出：**接口响应和首次预览不是同一个时间点，不能据此宣称提速。** 编辑器打不开也意味着用户还不能完成起稿。下一步是用同一份素材分别记录两版从提交到首次预览、再到可编辑的时间，同时核对分镜有没有缩水。

更多例子见[视频编辑器验收地图](skills/verification/references/ttlflow.md)。换到你自己的项目时，请替换成你的用户入口和历史失败案例，不要照搬这里的项目编号或指标。

## 安装或更新技能

只想使用四个 Skill，运行下面的命令并选择客户端即可。**安装前先检查同名目录**，CLI 可能覆盖已有修改。已验证环境为 Node.js 24.22.3、skills CLI 1.13.0。

```sh
npx skills add vinwang/agent-workflow -g
```

如果同时使用 Codex、Claude Code 和 CodeBuddy，可指定目标、共享同一份技能并关闭遥测：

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

## 可选：全局规则与旧版迁移

[决策原则](shared/principles.md)、[工程约定](shared/engineering.md)和[技能选择规则](shared/routing.md)包含我的个人偏好、工具选择及分工方式。建议先读后改，只安装适合你的部分。

`npx skills` 不负责改写全局规则。仅装技能时不需要 Python。若还要更新个人规则或从旧版迁移，在已克隆仓库使用 macOS、Python 3.9+ 运行：

```sh
python3 -B install.py codex claude orca
python3 -B install.py codex claude orca --apply
python3 -B install.py codex claude orca
```

按实际安装选择参数；未配置开发总控去掉 orca。分别管理默认目录下的 `~/.codex/AGENTS.md`、`~/.claude/CLAUDE.md`、`~/.orca/bots/bot/SOUL.md`。先预览再应用，回读预览应为 0 项。

从旧版本升级时，先用 CLI 安装新名称并补齐 WorkBuddy 链接，再一次选择所有原有的规则入口。只有确认旧文件在原清单中、内容未变且新技能与仓库一致，才备份并移除旧受管文件；不删其他文件。恢复旧备份前请注意新旧名称可能同时出现。

## 保护与恢复

- 先在本地运行 `python3 -B -m unittest -q test_install`。测试使用临时目录。预览也不会把本机文件传回仓库。
- 新装只接收可识别的旧规则，保留 RTK 引用。安装后个人补充放在受管标记外。规则工具保护受管段和旧版迁移；新版技能由 CLI 管理，重装前自行保留同名技能的本地改动。先结束其他配置写入，安装器锁只协调本安装器。
- 备份与受管内容基线在 `~/.agent-workflow/`，可能含本机授权，不上传、不跨机使用。恢复时只输入本机备份的文件名，先预览；已有新编辑会停止，已恢复的文件会跳过。恢复也会备份变更。仅恢复规则工具曾写入的文件，不会撤销 CLI 安装或更改运行中的任务。

```sh
python3 -B install.py --restore 文件名.json
python3 -B install.py --restore 文件名.json --apply
```

## 来源与致谢

感谢 Lauren Tan 公开分享她的工作方法。想从自己的工作记录中提炼规则，可以从这几处读起：

- [Lauren 的提示词与教程](https://poteto.fyi/en/prompts/)：看看她怎样把目标、证据和验收写进任务。
- [pstack · Make it yours](https://github.com/cursor/plugins/blob/main/pstack/docs/guide/09-make-it-yours.md)：用 `/automate-me` 提炼个人判断，用 `/correct` 处理反复出现的错误。
- [pstack · 工作方式与示例](https://github.com/cursor/plugins/blob/main/pstack/README.md)：了解原版工具和用法。

## 许可证

本仓库采用 [MIT License](LICENSE)。引用的外部提示词、文章和工具归各自作者所有，遵循原项目条款。
