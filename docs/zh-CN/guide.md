# Project Done 使用手册

[项目首页](../../README.zh-CN.md) · [English](../en/guide.md) · [完整案例](../../examples/README.zh-CN.md)

初次使用，选一件事，指定一个停止点。比如请 Exec 解释一个小缺陷，给出方案就停。这个试验不需要建立项目档案、接入额外服务或修改仓库。

## 安装

使用支持 [Agent Skills 的 Codex 客户端](https://developers.openai.com/codex/skills/)。下面的安装方式**选一种即可**。[skills](../../skills) 下的每个目录都是一个完整技能，安装时连同参考资料和元数据一起保留。

### 通过 Codex 安装

如果能用 [Skill Installer](https://github.com/openai/skills/blob/main/skills/.system/skill-installer/SKILL.md)，把下面这段发给 Codex。只装部分技能时，删掉不需要的路径即可。

```text
$skill-installer 请从 GitHub 仓库 iamy1m/project-done 的 v1.0.0
将以下目录安装到用户级技能目录。若已安装，请保留原有版本。
skills/project-exec
skills/project-log
skills/project-retro
```

### 手动安装

想先检查内容，可以下载 [v1.0.0 源码 ZIP](https://github.com/iamy1m/project-done/archive/refs/tags/v1.0.0.zip)。解压后从 `skills/` 里选出所需的完整目录，复制到用户级技能目录。例如，执行技能的入口应为 `$HOME/.agents/skills/project-exec/SKILL.md`。如只想给一个项目使用，经项目负责人同意，也可放进仓库的 `.agents/skills/`。

也可以在有 Git 和 `mktemp` 的 POSIX shell 里执行下面这段命令。若任一目标已存在，脚本会在复制前停止。输出的最后一行列出了临时源码目录，方便检查。

```sh
(
  set -eu
  src="$(mktemp -d)"
  git clone --quiet --depth 1 --branch v1.0.0 \
    https://github.com/iamy1m/project-done.git "$src"
  dst="$HOME/.agents/skills"
  set -- project-exec project-log project-retro
  for name do
    if [ -e "$dst/$name" ] || [ -L "$dst/$name" ]; then
      printf 'Already exists: %s\n' "$dst/$name" >&2
      exit 1
    fi
  done
  mkdir -p "$dst"
  for name do
    cp -R "$src/skills/$name" "$dst/"
  done
  printf 'Installed in %s\nSource checkout: %s\n' "$dst" "$src"
)
```

### 验证安装

在 Codex 的下一轮输入 `$` 查看已安装的名字。如果找不到，检查目录是否多嵌套了一层、不同范围是否重复安装，或者技能是否被禁用。必要时重启 Codex。再用下面的只读提示试一次。菜单中出现名称说明能发现技能，还要看回答是否停在你指定的位置。

### 升级、迁移与回退

1. 找出正在生效的技能目录，核实有没有自行修改过的内容。先在所有技能发现目录之外备份旧版本，再把待替换的版本移出发现范围。私人项目档案单独保留。
2. 从 `engineering-workflow` 或 `project-progress` 迁移时，工程执行改用 `$project-exec`，上下文管理改用 `$project-log`。原来用于执行的 `$project-done` 也替换为 `$project-exec`。对话里能理解旧称，不代表有对应的旧命令。
3. 安装选定的版本。请 Log 只读已有的 `process.md`，检查当前有效的决定和下一步。原有目录名、语言和链接可以保留。
4. 卸载时将所选技能目录移出发现范围。回退时把备份放回原位置，再核对技能列表和个人指令中显式使用的名称。保留已有项目记录。

## 配置

没有自定义 `AGENTS.md` 也可以使用。习惯固定后，可以参考[可选示例](../../examples/AGENTS.example.md)，把需要的偏好写进自己的指令。私人路径和凭据请留在公开仓库之外。三项技能只维护一套英文规则，交流语言可以自己选。例如直接说“请用中文讲解这次改动，保留原始方法名”。

下表的占位符代表你选定的私有目录。使用时请将提示词里的占位符换成实际位置。它们不是环境变量。指定存放位置本身不授予写入权限。

| 需要留下什么 | 常用位置 | 什么时候用 |
| --- | --- | --- |
| 当前任务与交接 | `<progress-root>/<project>/process.md` | 下个会话还要接着用这次的判断和依据 |
| 独立问题排查 | `<progress-root>/issues/<date>-<issue>.md` | 有价值的问题没有归属项目 |
| 项目复盘 | `<progress-root>/<project>/retro.md` | 对照最初目标和实际结果 |
| 个人经验 | `<retro-root>/lessons/<topic>.md` | 带适用条件的经验可能在其他项目用到 |
| 疑难故障 | `<retro-root>/incidents/<date>-<issue>.md` | 保存排查过程，包括还没能确定的原因 |

同一个需求即使涉及多个仓库，也可以共用一份记录。能够单独验收、单独交接的工作再拆开。

## 跑一遍工作流

### 1. 把需要你决定的问题找出来

```text
$project-exec 订单列表里数量为零时显示成了横杠。
从接口返回值一路查到格式化函数。本轮只读，告诉我影响了哪些值，
给出最小改法和可验收的例子。
```

先看当前行为、影响范围和能实际观察到的验收结果。假如零也可能代表“未知”，就先把业务含义定下来。想清楚后可以一次交代后续范围。

```text
零是有效数量。我确认你提出的缺失值判断方案，开始实施。
只改格式化函数和对应测试。允许跑本地测试、审查并修复范围内的问题。
交给我 Review 就停，不提交、不访问外部服务。
```

较大的任务要明确谁能改、谁来审。同一个工作区同时只由一位负责人写入。独立审查者检查同一版改动，包括新文件。修复后，受影响的结论需要重新核实。无法独审时，交接里应写明缺口。

### 2. 留下决定，换个会话继续

小修复可以跳过记录。长期任务一次说清项目、位置、负责人和维护期限。重要变化发生时及时记录，上下文可能在来得及交接之前就被压缩。

```text
$project-log 先找有没有订单导出的现有档案。授权本会话主控在
<progress-root>/order-export/ 建立或维护记录，持续到本次审查结束。
留下当前决定、变更原因、适用版本、测试依据、阻塞和下一步。不要改代码。
```

换会话先读。原来的分工到期后，再明确移交维护权。影响他人工作的报告要立即同步，由一位主控核对后更新共享记录。

```text
$project-log 读 <progress-root>/order-export/process.md 和待交接报告，
对照当前工作区。哪些决定还有效，哪些测试说的是另一版，下一步做什么？
本轮只读，不更新、不归档。
```

### 3. 做完以后，把项目看懂

```text
$project-retro 沿着一次导出请求讲到下载文件中的一行。
哪里可能把重复行丢掉，哪个测试能发现？按阅读顺序给我三个文件。
只在对话里讲。
```

做项目复盘时，可以追问从方案到交付发生了哪些变化。查故障时，可以问哪条证据能区分几种可能原因。做个人成长回顾时，可以对比几次决策，找一件下次值得练习的事。每一类资料各自确认保存范围。允许维护项目日志不会自动授予个人经验的写入权限。

## 常见问题

**不给环境权限，也能帮我查问题吗？** 可以。提供脱敏现象和已知版本，请 Agent 列出授权操作人能做的最小检查、要看什么结果，以及每种结果说明了什么。参考[线上故障案例](../../examples/README.zh-CN.md#线上故障)。

**Agent 说“完成了”，我应该看什么？** 看审查的是哪一版、实际跑过什么、观察到了什么。测试代码编译、模拟测试、真实联调和发布各有各的证据。

**技能能阻止两个 Agent 同时写文件吗？** 技能指导分工和交接。隔离、文件权限和并发控制由工具提供。需要并行修改时使用独立工作区，归属不清先停写。

**换模型会影响表现吗？** 有可能。先试只读分析，再试一次交接。显式点名技能，用简短例子说明验收要求和权限边界。先验证模型能停在指定位置，再扩大任务范围。
