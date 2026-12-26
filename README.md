# 大作业论文skill

给正在写中文课程论文、尤其是技术综述的人使用。把课程要求、范文、阅读笔记和已有草稿放在一起，从你当前卡住的地方开始。

**调用名** `$course-paper`　·　[技能入口](skills/course-paper/SKILL.md)　·　[结构设计](skills/course-paper/references/structure.md)　·　[中文改写实例](skills/course-paper/references/prose.md)　·　[证据与图表核验](skills/course-paper/references/evidence.md)

## 一个例子

“缓存复用、请求路由、多轮对话这几节总在讲同一篇论文，该怎么分？”

可以先看调度器改变了什么。缓存管理决定历史结果放在哪、保留多久。路由决定这次请求交给谁。会话调度决定多次请求怎样共同完成任务。同一篇工作可以支持不同判断，核心机制选一处展开，其余位置只交代新增约束。

再写成一段比较：

> 把请求交给已保存历史结果的节点，可以减少重复计算。但相似请求集中到达时，该节点的等待队列也会变长。若额外等待超过省下的计算时间，空闲节点可能更早返回结果。因而，仅凭命中率难以判断用户最终要等多久。

这是为了说明写法构造的例子。写进论文前需要补入与实际条件相符的证据。

## 安装

在 Codex 中使用技能安装器：

```text
$skill-installer 请从 https://github.com/xy-lo/course-paper-skill/tree/main/skills/course-paper 安装 course-paper。
```

也可以在 macOS 或 Linux 终端安装。以下命令在目标目录不存在时才复制，已有同名技能时请先确认版本。

```sh
git clone https://github.com/xy-lo/course-paper-skill.git
dest="${CODEX_HOME:-$HOME/.codex}/skills/course-paper"
mkdir -p "$(dirname "$dest")"
if [ ! -e "$dest" ] && [ ! -L "$dest" ]; then
  cp -R course-paper-skill/skills/course-paper "$dest"
fi
```

重启 Codex 后使用 `$course-paper`。写作指南本身没有第三方依赖。文献检索、Word 编辑和渲染需要当前环境具备相应工具与材料访问权限。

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
