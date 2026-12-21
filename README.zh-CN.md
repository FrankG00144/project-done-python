<h1 align="center">
  <img src="./assets/brand/project-done.png" width="560" alt="Project Done">
</h1>
<p align="center"><strong>你来决策，Agent 负责执行，工程经验得以留存。</strong></p>
<p align="center">
  <a href="./README.md">English</a> · 简体中文 ·
  <a href="#快速开始">快速开始</a> ·
  <a href="./docs/zh-CN/guide.md">使用手册</a> ·
  <a href="./examples/README.zh-CN.md">完整案例</a> ·
  <a href="./LICENSE">MIT</a>
</p>

**Project Done 把一项需求从方案讨论推进到最终代码审查——既提供三个 Codex 技能，也提供一份与 Agent 无关的 Python 包。** 无论是开发新功能还是修复缺陷，你和 Agent 一起敲定方案、明确范围。授权后，Agent 负责实现、测试、审查和修复，你来做最后的判断。

等你回来，Agent 会告诉你先看哪几处改动、实际跑过哪些测试、还有什么风险。换个会话接手时，一份简短的 Markdown 记录能说明哪些决定仍然有效。想自己维护这段代码时，还可以让 Agent 带你在代码里跟踪一次请求，从入口一路读到结果。

> **仓库说明。** 除原有的 Codex 技能外，本仓库还附带一份**与 Agent 无关的 Python 移植版**——同一套规则以 CLI 和可导入 API 的形式提供，可用于 Claude Code、Cursor 或任意 Agent。见[在 Codex 之外使用移植版](#在-codex-之外使用移植版)与 [STRUCTURE.md](STRUCTURE.md)。

## 为什么需要 Project Done？

把代码交给 AI 写以后，你可能还在每个任务里反复操心这几件事。

- **“方案还没讨论完，怎么就动手了？”** 先确认具体方案，再明确授权实施。两件事可以在一条消息里说清楚。
- **“上次刚定下来的事，怎么又要解释一遍？”** 对话太长、上下文被压缩或换了 Agent，都能从同一份记录找回决定、理由和下一步。
- **“测试通过了，测的是我眼前这一版吗？”** 把审查结论和测试结果对应到具体改动，包括新文件。修复之后，重新检查受影响的结论。
- **“下个月这段代码出问题，我自己能查吗？”** 拿一个具体例子顺着代码走一遍，找出容易出错的位置和能发现问题的测试。

## 一项需求怎样完成

```mermaid
flowchart TD
  A[你提出需求] --> B[Exec 调查现有代码，提出方案和验收场景]
  B --> C{你确认方案并授权实施了吗？}
  C -->|继续讨论| B
  C -->|确认实施| D[开发、测试与自审]
  D --> E[按风险和可用条件安排独立审查]
  E -->|发现问题| D
  E --> F[主控核对最终改动和验证证据]
  F --> G[你审查代码，决定是否交付]
  B -. 关键决定 .-> L[(Log)]
  F -. 验证结果与缺口 .-> L
  L -. 新会话接手 .-> B
  G -->|按需| R[Retro 讲解实现，提炼经验]
```

小修复可以只用一句话说明方案，做一次针对性测试和自审。较大的需求由主控协调分工，为每个工作区指定一位写入负责人，并请独立审查者检查实现。碰到需要改变原定范围的取舍，Agent 会把问题交回给你决定。

## 三个技能分别做什么

| 技能 | 什么时候用 | 能得到什么 |
| --- | --- | --- |
| [`$project-exec`](skills/project-exec/SKILL.md) | “从需求分析开始，做到交给我最终审查。” | 确认过的方案、范围内的实现、测试依据、审查结论和代码阅读顺序。 |
| [`$project-log`](skills/project-log/SKILL.md) | “明天换个会话，接着今天的工作做。” | 一份简短的 `process.md`，列出有效决定、负责人、阻塞和详细依据的链接。 |
| [`$project-retro`](skills/project-retro/SKILL.md) | “帮我看懂这次做了什么，有什么值得记住。” | 代码导读、项目复盘、疑难故障分析，或下个项目能用上的经验。 |

三个技能可以单独安装，也可以一起用。获得维护授权后，Log 会在重要决定变化时主动更新记录。Retro 默认在对话里讲解，是否把经验或案例保存下来由你另行决定。

## 快速开始

先在 Codex 里安装 Exec。想安装全套、手动安装或从旧版迁移，可以看[安装指南](docs/zh-CN/guide.md#安装)。

```text
$skill-installer 请从 GitHub 仓库 iamy1m/project-done 的 v1.0.0
安装 skills/project-exec。如果已经安装，请保留现有版本。
```

打开你的项目，先试一次只读分析。可以把下面的例子换成自己遇到的问题。

```text
$project-exec 订单列表里数量为零时显示成了横杠。
请顺着数据查到格式化函数。还有哪些值会受影响？
给出最小改法和验收场景。本轮只读，等我决定。
```

看看 Agent 能否指出哪一行把零当成了缺失值，再用几个例子区分“数量为零”和“没有数量”。如果方案合适，接下来的工作可以一次交代清楚。

```text
零是有效数量。我确认你提出的缺失值判断方案，开始实施。
只改格式化函数和对应测试。允许运行本地测试、审查差异并修复范围内的问题。
交给我 Review 就停，不提交、不访问外部服务、不部署。
```

## 在 Codex 之外使用移植版

原项目是一个 Codex 技能包——手册要求使用支持 Agent Skills 的 Codex 客户端，安装到 `$HOME/.agents/skills/`，技能通过 `$project-exec` / `$project-log` / `$project-retro` 调用。它并未声明支持 Claude Code 或 Cursor。

本仓库另外提供一份**与 Agent 无关的 Python 移植版**。规则是一个带 CLI 和可导入 API 的 Python 包；任何能运行 shell 命令的 Agent 都能使用。

| 环境 | 用法 |
| --- | --- |
| Claude Code | `pip install -e .`，然后在终端调用 `python -m project_done ...`。如果你的环境支持项目指令文件，可加载 `AGENT.md`。 |
| Cursor | 在集成终端使用同样的 CLI；把 `AGENT.md` 加入项目规则，让 Agent 了解停止点和权限约定。 |
| 其他 Agent | 导入 API（`ENGINE`、`AgentAdapter`）或调用 CLI；端到端 golden 适配器同样与 Agent 无关。 |
| 不用 Agent | CLI 和 API 仍是一份可查询的规则库。 |

| Codex 命令 | Python 移植版对应命令 |
| --- | --- |
| `$skill-installer Install ...` | `pip install -e .` |
| `$project-exec` | `python -m project_done rules project-exec`、`plan`、`decide` |
| `$project-log` | `python -m project_done doc project-log SKILL.md` |
| `$project-retro` | `python -m project_done doc project-retro SKILL.md`、`agent-plan` |

完整命令列表与预留的端到端 Agent 测试接口见 [STRUCTURE.md](STRUCTURE.md)。

## 实际使用场景

**三个测试都通过了，顾客看到的结果却是错的。** 在[取消订单的案例](examples/README.zh-CN.md#完整需求)里，支付恰好在取消操作写入前完成。数据库里的订单仍是“已付款”，接口却告诉顾客“已取消”。独立审查者发现，前三个测试都漏掉了支付抢先完成的情况。开发 Agent 在测试中模拟这个时序，稳定复现了问题。

| 场景 | 值得追问的问题 |
| --- | --- |
| [需求迭代](examples/README.zh-CN.md#完整需求) | 如果支付先完成，顾客应该看到什么？这个决定要在开发前敲定。 |
| [日常缺陷](examples/README.zh-CN.md#小缺陷) | 能否用三个输入验证格式化修复，省去单独建档？ |
| [线上排查](examples/README.zh-CN.md#线上故障) | 要看哪条脱敏记录，才能判断是第一次请求还是重试改变了订单？ |
| [多 Agent 交接](examples/README.zh-CN.md#5-换个会话继续) | 下一步由谁来改？上一轮的测试还覆盖当前版本吗？ |
| [项目讲解](docs/zh-CN/guide.md#3-做完以后把项目看懂) | 跟着一行数据走完导出流程。它可能在哪里丢失？哪个测试能发现？ |

如果装了 Log 和 Retro，可以在同一项需求上试试下面两个问题。前一个帮你接手，后一个帮你弄懂实现。

```text
$project-log 只读已有的订单取消记录和当前代码。上次决定支付先完成时
应该返回什么？哪些测试仍然适用于当前版本？还有什么没验证？
```

```text
$project-retro 带我读一遍取消订单的代码。为什么一次都没写入，
既可能表示订单已经取消，也可能表示支付先完成了？从哪个测试看起？
只在对话里讲解。
```

## 设计理念

**少花时间盯进度，把项目理解得更透。**

- **人做关键决策。** 需求、重要取舍和最终验收由你负责。
- **Agent 自主推进。** 获得授权后，在约定范围内持续完成开发、修复和复验，直到约定的停止点。
- **上下文长期可读。** 用 Markdown 留下决定和理由，方便下个会话接手，也方便日后自己查阅。
- **独立审查。** 请未参与方案设计和实现的人或 Agent 质疑原有假设。没能完成的审查在交接时说明。
- **持续学习。** 把一次失误变成下次能用的检查问题，也说清这条经验在什么情况下才适用。
- **按需组合。** 每个技能都能独立工作，没有自定义 `AGENTS.md` 也能使用。

## 使用文档

[使用手册](docs/zh-CN/guide.md) · [配置说明](docs/zh-CN/guide.md#配置) · [完整案例](examples/README.zh-CN.md) · [English guide](docs/en/guide.md) · [项目标志](assets/brand) · [版本记录](CHANGELOG.md)

## 常见问题

**技能会在后台运行，或给文件加锁吗？** 不会。技能通过指令指导 Codex 工作。可用的 Agent、工作区隔离和权限控制取决于实际工具。私人记录请保存在公开仓库之外。

**确认方案后，Agent 会直接推送或部署吗？** 只有你明确授权这些步骤才会执行。代码可以交给人审查时，真实联调可能还没做。

**可以换语言、换模型吗？** 技能统一维护英文规则，对话和记录可以跟随你的语言。换模型后先对照当前代码核实已有记录。不同模型的执行表现可能有差异。

## 参与贡献

遇到 Agent 提前开工，或接手时漏掉关键决定？欢迎用一个简短的虚构案例复现问题，并说明原本希望它停在哪里。详见[贡献指南](CONTRIBUTING.md)。

## 许可证

[MIT](LICENSE)
