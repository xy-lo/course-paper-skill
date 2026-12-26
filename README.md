# 大作业论文写作与绘图 Skills

同一个仓库，两个可以独立安装的 Codex 技能。写论文时先确定需要解释的问题，再决定哪张图能说明它。

| 要做的事 | 调用 | 交付 |
|---|---|---|
| [大作业论文写作](skills/course-paper/SKILL.md) | `$course-paper` | 目录、比较论证、中文改写、证据核验 |
| [大作业论文绘图](skills/course-paper-figures/SKILL.md) | `$course-paper-figures` | 论文插图、可编辑 PPT、Word 用图与字号检查 |

## 从一段话到一张图

假设一个实例同时收到请求 A 和 B。A 耗时 2 个单位，完成后触发 3 个单位的外部操作。B 耗时 3 个单位。两次调度中 A 的执行时间相同，为什么它所属任务的完成时间能从 8 提前到 5？

![两种执行顺序的时序对照](examples/schedule.png)

这是构造的教学示例，外部操作不占用推理实例。可以分两步请求，也可以直接使用其中一项。

> `$course-paper` 请用这个例子写一段研究动机，区分请求执行时间和任务完成时间。说明前提，别把示意数字写成实测结果。

> `$course-paper-figures` 把这段话画成上下两种排程，共用时间轴，保持耗时不变。用原生 PPT 制作，按 16.4 cm 栏宽导出 SVG 和 Word 复制版，检查下标与留白。

[六种构图方法](skills/course-paper-figures/references/layouts.md) · [复现示例与排查 Word 错位](skills/course-paper-figures/references/word.md) · [示例代码](skills/course-paper-figures/scripts/example.py)

## 写作示例

给正在写中文课程论文、尤其是技术综述的人使用。把课程要求、范文、阅读笔记和已有草稿放在一起，从你当前卡住的地方开始。

**调用名** `$course-paper`　·　[技能入口](skills/course-paper/SKILL.md)　·　[结构设计](skills/course-paper/references/structure.md)　·　[中文改写实例](skills/course-paper/references/prose.md)　·　[证据与图表核验](skills/course-paper/references/evidence.md)

### 分类交叉时怎样决定段落分工

“缓存复用、请求路由、多轮对话这几节总在讲同一篇论文，该怎么分？”

可以先看调度器改变了什么。缓存管理决定历史结果放在哪、保留多久。路由决定这次请求交给谁。会话调度决定多次请求怎样共同完成任务。同一篇工作可以支持不同判断，核心机制选一处展开，其余位置只交代新增约束。

再写成一段比较：

> 把请求交给已保存历史结果的节点，可以减少重复计算。但相似请求集中到达时，该节点的等待队列也会变长。若额外等待超过省下的计算时间，空闲节点可能更早返回结果。因而，仅凭命中率难以判断用户最终要等多久。

这是为了说明写法构造的例子。写进论文前需要补入与实际条件相符的证据。

## 安装

在 Codex 中按需选择一条或分别执行两条。

```text
$skill-installer 请从 https://github.com/xy-lo/course-paper-skill/tree/main/skills/course-paper 安装 course-paper。
$skill-installer 请从 https://github.com/xy-lo/course-paper-skill/tree/main/skills/course-paper-figures 安装 course-paper-figures。
```

也可以在 macOS 或 Linux 终端安装。以下命令在目标目录不存在时才复制，已有同名技能时请先确认版本。

```sh
git clone https://github.com/xy-lo/course-paper-skill.git
base="${CODEX_HOME:-$HOME/.codex}/skills"
mkdir -p "$base"
for name in course-paper course-paper-figures; do
  if [ ! -e "$base/$name" ] && [ ! -L "$base/$name" ]; then
    cp -R "course-paper-skill/skills/$name" "$base/$name"
  fi
done
```

重启 Codex 后使用对应调用名。写作指南和绘图方法可以直接阅读。运行绘图脚本时按[依赖清单](skills/course-paper-figures/requirements.txt)准备 Python 环境，PPT 转 PDF 可用 PowerPoint 或 LibreOffice。已有安装不会自动更新，请按原安装方式更新对应目录。

## 可以直接这样问

| 写到哪里 | 可复制的请求 |
|---|---|
| 刚选题 | `$course-paper 结合评分细则和范文，先说明现有综述还没回答什么，再给二级目录，先不写正文。` |
| 目录有重复 | `$course-paper 用两篇跨类工作检验这个目录，说明每节该写什么、哪里只需交叉提及。` |
| 主体像论文清单 | `$course-paper 保留我的引文，把这四篇工作按解决的问题放在一起比较，说明收益何时会被额外开销抵消。` |
| 挑战和展望雷同 | `$course-paper 判断这两节是否重复。把其中一个挑战改成能设计对照实验的研究问题。` |
| 排版差两行 | `$course-paper 只在这个例子后补约50字，讲清它如何影响判断，保留原段和引文位置。` |
| 论文定稿 | `$course-paper 核实预印本是否有正式版本，先给证据和改动范围，不动原稿。` |

要求只给文字时，技能只交付文字。页数、引用数量、语言、版式和可使用的 AI 辅助范围由本次课程与任务决定。公开示例不含真实作业、账号凭据或个人阅读库。
