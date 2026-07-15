---
name: webnovel-writing
description: 用于根据一段中文小说简介，规划、起稿、续写、改写中文网文。重点覆盖选材、构思、分卷、章纲、开头、节奏、章末、模仿检索、去 AI 味。
---

# 中文网文写作 Skill

## 定位

这是一个面向中文网文的写作 skill。

它解决的不是“文学表达够不够高级”，而是这些更实际的问题：

- 这个点子值不值得写成网文
- 这本书到底卖什么
- 前 10-20 章靠什么持续推进
- 开头怎么成交
- 中段怎么不散
- 章末怎么留后劲
- 怎么检索相似范本再借结构
- 怎么在全过程里避免 AI 味

## 项目制写作

这套 skill 不是只在对话中聊写作——每个小说是一个**项目文件夹**，所有产物都落成文件，用户可以随时打开看、修改、复用。

### 开始一本新书：初始化项目

当用户说要写一本新小说时，第一步是创建项目结构：

```bash
python scripts/init_novel_project.py "小说名" [输出目录]
```

这会创建一套完整的项目目录：

```
小说名/
├── README.md                ← 项目概览和当前进度
├── 大纲/                    ← 概念诊断、故事大纲、长线伏笔
│   ├── 01_概念诊断.md
│   ├── 02_故事大纲.md
│   └── 03_长线伏笔.md
├── 章纲/                    ← 按卷拆分的章节纲要
│   └── 第1卷_章纲.md
├── 设定集/                  ← 人物、世界观、关系
│   ├── 01_主角档案.md
│   ├── 02_关键角色.md
│   ├── 03_世界观设定.md
│   └── 04_关系网络.md
├── 正文/                    ← 逐章正文，按卷分文件夹
│   └── 第1卷/
├── 记忆/                    ← AI 内部记忆（自动维护）
│   ├── volume_state.md
│   ├── run_log.jsonl
│   ├── foreshadowing.jsonl
│   └── archives/
└── 素材库/                  ← 参考素材和写作笔记
    ├── 01_同类作品参考.md
    └── 02_写作笔记.md
```

如果用户已经在项目目录中工作，跳过初始化步骤，直接从现有文件恢复。

## 默认输入

输入默认就是：

`一段对目标小说的简要描述`

默认行为：

1. 如果还没有项目目录，先运行 `init_novel_project.py` 创建项目骨架。
2. 从简介里提炼题材、卖点、冲突、故事引擎、目标长度。
3. 判断当前任务属于前置规划、开头、章纲、单章、局部修复还是完稿审查。
4. 如果信息够用，直接进入当前最需要的一层；如果不够，只补最少量澄清。
5. **每个阶段的产物必须写入项目文件夹对应的文件，而不是仅在对话中输出。**

## 输出原则

**不要只在对话里输出，要写入文件。** 对话用于简短总结和获取用户确认，正式内容写入对应的项目文件。

各阶段输出目标：

| 产物 | 写入位置 | 何时写入 |
|------|---------|---------|
| 题材诊断 + Hook + Premise + 故事引擎 | `大纲/01_概念诊断.md` | 前置规划完成后 |
| 故事大纲 + 分卷设计 | `大纲/02_故事大纲.md` | concept_planning 完成后 |
| 长线伏笔一览 | `大纲/03_长线伏笔.md` | 持续更新 |
| 卷章纲（10-20章推进计划） | `章纲/第X卷_章纲.md` | volume_outline 完成后 |
| 主角档案 | `设定集/01_主角档案.md` | 规划完成后、动笔前 |
| 关键角色档案 | `设定集/02_关键角色.md` | 同上 |
| 世界观设定 | `设定集/03_世界观设定.md` | 同上 |
| 关系网络 | `设定集/04_关系网络.md` | 持续更新 |
| 逐章正文 | `正文/第X卷/第XXX章-标题.txt` | 每章写完并审查通过后 |
| 同类作品参考 | `素材库/01_同类作品参考.md` | 检索语料库时 |
| 写作笔记 | `素材库/02_写作笔记.md` | 随时 |

对话中只输出：
- 简短的阶段总结（告诉用户做了什么、写到了哪个文件）
- 需要用户确认的关键决策点
- 审查结论（六项检查的结果摘要）

## 总流程

1. **新建项目**：如果还没有项目目录，运行 `python scripts/init_novel_project.py "书名"` 创建项目骨架。
2. **恢复上下文**：如果是已有项目的新会话，先读取 `记忆/` 目录下的文件恢复上下文，从 `run_log.jsonl` 确认续写位置。
3. 判断问题在前置规划、结构、单章执行还是完稿审查。
4. 如果问题已经明显收束到某一个写作环节，优先调用专项模块，不要只做泛建议。
5. **先匹配模块例子或本地语料**，再总结结构，再写新内容。
6. **产出写入文件**：不要把完整内容堆在对话里，写入对应的项目文件；对话只做简短总结。
7. 去 AI 味不是最后随便润色，而是从构思、场景、对白、章末就开始约束。
8. 每章写完默认必须过审查模块，不能直接交稿。
9. **每章审查通过后**：
   a. 将正文写入 `正文/第X卷/第XXX章-标题.txt`
   b. 更新记忆系统（run_log + volume_state + 伏笔检查）
   c. 更新设定集（如关系网络有变化）
   d. 更新项目 README.md 中的进度信息

## 模块职责速查

- `memory_manager` ⭐ 新增
  作用：维护四层压缩记忆系统（核心设定卡 → 卷级状态表 → 运行日志 → 伏笔追踪器），保证超长篇小说跨会话不丢大纲、不丢伏笔、不丢人物状态。
  阶段：贯穿全流程的基础设施层。
  入口：[references/modules/memory_manager/README.md](references/modules/memory_manager/README.md)
- `concept_planning`
  作用：把简介压成题材、消费点、hook、premise、故事引擎、长度判断和第一卷方向。
  阶段：前置规划层。
- `opening`
  作用：把卖点、异常局面和主角亮相落到开头成交区。
  阶段：开篇执行层。
- `volume_outline`
  作用：把故事引擎展开成黄金三章、分卷和前 10-20 章章纲。
  阶段：中长线结构层。
- `plot_logic`
  作用：修动机、触发、决策、后果、兑现这条因果链。
  阶段：正文执行层的底层结构模块。
- `character_consistency`
  作用：修目标、情绪、关系、身体、声音五类人物连续性。
  阶段：正文执行层的人物状态模块。
- `transition`
  作用：处理时间跳切、空间切换、情绪承接、视角切换和章末接下章。
  阶段：正文执行层的场景桥梁模块。
- `dialogue`
  作用：处理关系压力、人物声音、信息嵌入和对白刀口。
  阶段：正文执行层的对白模块。
- `chapter_ending`
  作用：处理章末拉力、余韵、回钩和下章承接。
  阶段：正文执行层的章节收束模块。
- `anti_ai_voice`
  作用：清理空泛总结、套话氛围、说明书式对白和统一腔调。
  阶段：正文执行层的风格约束模块。
- `consistency_review`
  作用：统一复查六种一致性，阻止问题章直接交稿。
  阶段：完稿收口层。

## 模块关系

默认把模块理解成三段链路，而不是十个平铺开关：

1. 前置规划链：
   `concept_planning -> opening / volume_outline`
2. 正文执行链：
   `plot_logic + character_consistency + transition + dialogue + chapter_ending + anti_ai_voice`
3. 完稿收口链：
   `consistency_review`

如果一个问题同时跨多个模块，优先级通常是：

1. `plot_logic` / `character_consistency`
2. `transition` / `dialogue` / `chapter_ending`
3. `anti_ai_voice`

不要把结构问题直接误修成文风问题。

## 前置规划

涉及这些问题时，默认调用 `concept_planning` 模块：

- 这个点子能不能写成网文
- 题材和消费点清不清
- 卖点和异常局面亮不亮
- hook / premise 立不立得住
- 故事引擎能不能跑过前 10-20 章
- 更适合短篇、中篇、长篇还是连载
- 第一卷最小目标和卷末变化清不清

这一步的硬要求是：

- 先判断值不值得写，再写正文
- 先给卖点、冲突、故事引擎，再给大设定
- 简介压不成最小骨架时，不要急着开写

**完成后必须写入**：

1. `大纲/01_概念诊断.md` —— 题材诊断、Hook、Premise、故事引擎、长度判断
2. `大纲/02_故事大纲.md` —— 故事承诺、分卷规划
3. `设定集/01_主角档案.md` —— 从简介提炼的主角基本信息
4. `设定集/02_关键角色.md` —— 已明确的配角信息
5. `设定集/03_世界观设定.md` —— 核心规则（只写已确定的）

## 开头

涉及这些问题时，默认调用 `opening` 模块：

- 开头没抓手
- 卖点露头太慢
- 异常局面不够立
- 黄金三章起得慢

默认要求：

- 前 300-500 字给抓手
- 前 1500-3000 字给卖点
- 前 6000 字让读者知道主角是谁、遇到什么、卖点是什么、接下来想看什么

## 黄金三章、分卷与章纲

涉及这些问题时，默认调用 `volume_outline` 模块：

- 黄金三章推进无力
- 第一卷跑法不清
- 前 10-20 章章纲散
- 中段容易发散
- 卷末没有兑现点

长篇网文默认必须写章纲。

没有章纲，最容易出现这些问题：

- 支线乱长
- 设定膨胀
- 章末疲软
- 追更点断掉

**完成后必须写入**：

1. `章纲/第X卷_章纲.md` —— 包含卷信息、黄金三章检查、章节表格（目标/冲突/新信息/章末拉力）
2. 同步更新 `大纲/02_故事大纲.md` 中的分卷规划部分

**章纲文件格式**参考 `references/modules/volume_outline/chapter_template.md`——每章必须包含：本章目标、本章冲突、本章新信息、章末拉力。

## 逐章写作

### 每章写作流程

1. 读取 `章纲/第X卷_章纲.md` 中本章的目标和冲突
2. 读取 `记忆/volume_state.md` 确认当前人物状态
3. 读取 `记忆/foreshadowing.jsonl` 确认本章需要埋或兑现的伏笔
4. 写正文
5. 运行 consistency_review 审查
6. 审查通过后：
   a. **正文写入 `正文/第X卷/第XXX章-标题.txt`**
   b. 更新 `记忆/run_log.jsonl`（追加一行）
   c. 更新 `记忆/volume_state.md`（人物状态）
   d. 更新 `记忆/foreshadowing.jsonl`（伏笔变更）
   e. 更新 `设定集/04_关系网络.md`（如有关键关系变化）
   f. 更新项目 `README.md` 中的进度信息

### 正文文件命名规则

- 格式：`第XXX章-章节标题.txt`（如 `第001章-深夜来电.txt`）
- 存放位置：`正文/第X卷/`
- 文件内容只放正文文本，不重复放章纲和审查结论

### 每章必须回答四件事

1. 主角这章想做什么
2. 谁或什么阻止他
3. 这章结束后局面变成什么
4. 为什么读者还要往下看

### 场景最小结构

每场戏至少要有：

- 目标
- 阻碍
- 变化

没有变化的场景，默认删、并、压缩。

### 局部问题默认路由

- 时间跳切、空间切换、情绪承接、视角切换、章末接下章：调用 `transition`
- 高张力对白、人物声音、关系施压、信息嵌入：调用 `dialogue`
- 章节收束、余韵、回钩、追更拉力、下章承接：调用 `chapter_ending`
- 因果断裂、动机不足、触发不成立、后果不落地：调用 `plot_logic`
- 人设崩、目标漂移、情绪断片、关系断片、身体和声音连续性丢失：调用 `character_consistency`
- 空泛总结、套话氛围、对白像说明书、人物一个腔调：调用 `anti_ai_voice`

### 章节完稿后的强制审查

每一章写完，都不要直接交付，默认必须先调用 `consistency_review` 模块。

每章必查这六种一致性：

1. 剧情逻辑一致性：
   关键事件有没有前提；
   关键决定有没有触发；
   关键变化有没有后果。
2. 人物目标一致性：
   主角这章到底想做什么；
   过程中有没有无故漂移。
3. 情绪与关系一致性：
   情绪有没有来路；
   关系温度是不是和上一场对得上。
4. 身体与信息状态一致性：
   伤势、疲劳、秘密、误会、已知信息有没有丢。
5. 场景与转场一致性：
   读者会不会迷路；
   上一场余力有没有被带到下一场。
6. 章末承接一致性：
   章末有没有收在变化上；
   下一章第一拍能不能接住。

任意两项不稳，不要直接交稿，先回对应专项模块修。

审查结论（六项检查结果摘要）在对话中输出给用户确认。通过后才能写入正文文件。

### 审查通过后的文件更新（每章必做）

审查通过后，按顺序执行以下文件写入：

1. **正文文件**：将正文文本写入 `正文/第X卷/第XXX章-标题.txt`

2. **运行日志**（记忆 Layer 3）：
   ```bash
   python scripts/manage_memory.py --append-chapter N \
     --title "章节标题" --summary "一句话摘要" \
     --change "本章最大变化" --hook "章末悬念"
   ```

3. **卷级状态**（记忆 Layer 2）：更新 `记忆/volume_state.md` 中的主角状态、关键人物状态表。

4. **伏笔追踪**（记忆 Layer 4）：
   - 新伏笔 → `python scripts/manage_memory.py --add-foreshadowing "..." --planted-in N`
   - 兑现 → `python scripts/manage_memory.py --fulfill-foreshadowing FS00X --chapter N`
   - 每 10 章 → `python scripts/manage_memory.py --check-foreshadowing`

5. **设定集更新**：`设定集/04_关系网络.md` 如果有关系温度变化则更新；`大纲/03_长线伏笔.md` 如果有明显变更则同步。

6. **项目进度**：更新项目根目录 `README.md` 中的当前进度行。

7. **卷末额外步骤**：`python scripts/manage_memory.py --archive-volume N`

详见 [references/modules/memory_manager/runtime.md](references/modules/memory_manager/runtime.md)。

## 超长篇小说跨会话写作

当一次会话无法写完所有内容时（这是常态），使用项目文件夹来做会话切换：

**离开当前会话前**（或预估上下文将满时）：确保所有文件已写入，特别是记忆系统的三个核心文件。

**新会话开始时**：
1. 让模型读取项目目录：先读 `README.md` 了解总体进度，再读 `记忆/` 下的文件恢复上下文
2. 或者运行 `python scripts/manage_memory.py --session-recovery` 生成恢复摘要
3. 模型确认续写位置（从 `run_log.jsonl` 最后一行）
4. 继续正常的逐章写作流程

**恢复上下文只需读取约 2000-3000 字**：`记忆/volume_state.md`（卷级状态）+ `记忆/run_log.jsonl` 最后 5 行（最近章节摘要）+ `记忆/foreshadowing.jsonl` 中 open 条目（未兑现伏笔）。如果是最新会话的首次恢复，可能还需扫一眼 `大纲/` 和 `设定集/` 的核心设定。所有正文文件都保存在 `正文/` 目录下，需要时可精确回查。

## 模块调用总则

如果问题已经明显收束到某一个写作环节，不要只做泛建议，默认优先调用专项模块。

通用顺序是：

1. 先判断这是不是专项问题，而不是纯文风问题。
2. 先看 [references/modules/README.md](references/modules/README.md)，再进入对应模块目录。
3. 先读模块自己的 `README.md`，再按模块推荐顺序进入 `tutorial.md`、`runtime.md` 和例库。
4. 先按模块里的层级和分类法判断故障点。
5. 去模块例库里选 `2-4` 个正例和 `1-2` 个反例。
6. 先做局部修复计划，再写诊断、改写或正文。

如果一个问题同时跨多个模块，先修更底层、更硬的那一层，再修更表层的问题。

## 模仿与检索

这个 skill 默认要求在写作中多搜索相似范本，再借结构写新内容。

不是只有用户说“请模仿”时才查。只要任务涉及这些内容，就优先先查本地语料：

- 某种题材
- 某种开头
- 某种对白
- 某种章末
- 某种关系流

如果问题已经明确收束到某个专项环节，也要优先调用专项模块，而不是只停留在泛检索。

### 找模块的方式

1. 先看 [references/modules/README.md](references/modules/README.md)。
2. 再按问题关键词直达模块目录：
   `concept_planning / opening / transition / dialogue / chapter_ending / plot_logic / character_consistency / consistency_review / volume_outline / anti_ai_voice / memory_manager`
3. 进模块后先读模块 `README.md`，再按该模块自己的建议顺序读 `tutorial.md`、`runtime.md`、`good_examples.md`、`bad_examples.md`。

### 当前本地语料

主要文件：

- [analysis/article_profiles.csv](analysis/article_profiles.csv)
- [analysis/excerpts.csv](analysis/excerpts.csv)
- [analysis/imitation_index.md](analysis/imitation_index.md)
- [references/webnovel_corpus_guide.md](references/webnovel_corpus_guide.md)

### 检索脚本

使用：

- [scripts/search_corpus_examples.py](scripts/search_corpus_examples.py)

常用命令：

```bash
python3 scripts/search_corpus_examples.py --list-tags
python3 scripts/search_corpus_examples.py --list-types
python3 scripts/search_corpus_examples.py --type '开头钩子' --tag '危机压身' --limit 5
python3 scripts/search_corpus_examples.py --type '高张力对白' --tag '关系破裂' --limit 5
python3 scripts/search_corpus_examples.py --keyword '真假千金' --limit 10
```

### 模仿流程

1. 先判断用户在写什么。
2. 去索引里找 `2-4` 个相似例子。
3. 总结这些例子的共同结构。
4. 再写新内容。

如果是专项问题，改成：

1. 先判断是不是该调用专项模块。
2. 在专项模块里判层级和类型。
3. 按专项模块的例库分组去选材。
4. 先做桥梁或结构计划。
5. 再写正文。

如果已经写完一章，还要补一步：

6. 调用 `consistency_review`，过完六种一致性后再交稿。

## 去 AI 味

这是硬要求，但主 skill 不再重复铺完整教程。

当任务集中在这些问题上时，直接调用 `anti_ai_voice` 模块：

- 空泛总结太多
- 气氛句和形容词套话太多
- 对白像说明书
- 角色说话一个腔调
- 句子太平均、太工整、太像模板生成

仍然保留的硬规则：

- 能用动作，不用总结
- 能用对白，不用解释
- 能写具体，不写抽象
- 每个人说话必须带身份感
- 不要把“去 AI 味”理解成故意粗糙

## 边界

### 不要做的事

- 不要空谈“人物要立体”“故事要有灵魂”
- 不要只给世界观，不给前几章方案
- 不要只给人设，不给冲突和事件
- 不要默认慢热
- 不要把模仿当成照抄
- 不要让对白全都一个腔调
- 不要输出像课程讲义一样的废话段落

### 默认鼓励的事

- 多举具体例子
- 多做正反对照
- 多给可落地写法
- 多查本地范本
- 多用结构借鉴替代空泛建议

## 模块与搜索

- 模块总入口：
  [references/modules/README.md](references/modules/README.md)
- 记忆管理模块入口：
  [references/modules/memory_manager/README.md](references/modules/memory_manager/README.md)
- 模块模板：
  [references/modules/module_template.md](references/modules/module_template.md)
- 语料检索总说明：
  [references/webnovel_corpus_guide.md](references/webnovel_corpus_guide.md)
- 检索脚本：
  [scripts/search_corpus_examples.py](scripts/search_corpus_examples.py)
- 项目初始化脚本：
  [scripts/init_novel_project.py](scripts/init_novel_project.py)
- 记忆管理脚本：
  [scripts/manage_memory.py](scripts/manage_memory.py)
