# 记忆管理模块运行规则

## 一、总原则

记忆管理的本质是**分层压缩**：

- 最稳定的信息放最外层（核心设定）
- 最频繁变化的信息放里层（每章更新）
- 每层有自己的更新频率和读取时机
- 新会话开始时按需加载，不全量读取

**关键认知**：记忆文件的目的是让模型在有限的上下文窗口里，用最少 token 获得最多有效信息。不是把整本小说存下来，而是存"接下来写作需要知道的所有前置信息"。

## 二、什么时候记忆介入

### 写新章节前（恢复上下文）

```
读取顺序：
1. 项目 README.md            → 知道总体进度
2. 记忆/volume_state.md      → 知道当前卷的目标和人物状态
3. 记忆/run_log.jsonl 最后 5 条 → 知道最近几章发生了什么
4. 记忆/foreshadowing.jsonl 中 status=open 的条目 → 知道有哪些未兑现伏笔
```

注意：核心设定不再单独放在记忆目录中，而是分布在项目的 `大纲/` 和 `设定集/` 中——`大纲/01_概念诊断.md`、`大纲/02_故事大纲.md`、`设定集/01_主角档案.md`、`设定集/03_世界观设定.md`。首次恢复时可能需要读取这些文件，后续会话只需读取记忆文件即可。

这样可以做到：**开全新会话，只读约 3000 字，就能继续写第 N 章**。

### 写完章节并过 consistency_review 后（更新记忆）

```
更新顺序：
1. 正文写入 正文/第X卷/第XXX章-标题.txt
2. 追加一行到 记忆/run_log.jsonl
3. 更新 记忆/volume_state.md 中的人物状态部分
4. 检查本章是否有新伏笔或兑现 → 更新 记忆/foreshadowing.jsonl
5. 更新 设定集/04_关系网络.md（如果有关键关系变化）
6. 更新项目 README.md 中的进度
7. 如果本章是卷末 → 触发卷级总结，归档旧卷状态到 记忆/archives/
```

### 会话开始时（检查记忆健康）

```
1. 确认 记忆/ 目录存在且三个核心文件（volume_state.md, run_log.jsonl, foreshadowing.jsonl）都在
2. 如果缺失任何文件 → 从现有章节反推重建
3. 运行 manage_memory.py --check-health → 检查伏笔逾期等异常
```

## 三、四层记忆的具体格式和更新规则

### Layer 1：核心设定卡

核心设定不再单独存放在记忆目录中，而是分散在项目的以下文件中：

- `大纲/01_概念诊断.md` —— 书名、题材、Hook、Premise、故事引擎、长度判断
- `大纲/02_故事大纲.md` —— 故事承诺（爽点/情绪点/反转点/长线期待）、分卷规划
- `设定集/01_主角档案.md` —— 主角核心档案（起点处境、核心动机、金手指规则）
- `设定集/03_世界观设定.md` —— 世界观核心规则（只写不会变的部分）

这些文件在项目初始化时就创建了模板，前置规划阶段填充内容。正常写书过程中不修改这些文件，除非故事发生根本性转向。

### Layer 2：卷级状态表

**文件**：`记忆/volume_state.md`

**结构**：

```markdown
# 卷级状态 — 第 X 卷

## 卷信息
- 卷目标：
- 卷核心冲突：
- 卷末要达成的变化：
- 当前进度：第 X 章 / 共 Y 章
- 已偏离章纲：[是/否，说明]

## 主角状态
- 身体：[伤势/疲劳/特殊状态]
- 当前目标：[这一刻最想达成什么]
- 情绪基调：[当前主导情绪]
- 已知但未处理的秘密/信息：

## 关键人物状态表
| 人物 | 当前关系温度 | 最近一次互动 | 当前状态/位置 |
|------|------------|------------|-------------|
|      |            |            |             |

## 势力/环境状态
- 当前副本/地图：
- 重要 NPC 当前位置和状态：
- 已触发但未结束的事件：

## 已埋未收伏笔（仅列 ID，详情见 foreshadowing.jsonl）
```

**更新规则**：
- **每章写完必须更新**：主角状态（身体、目标、情绪）
- **关键人物状态**：如果本章有互动，更新对应行
- **势力/环境**：如果本章有位置移动或新事件，更新
- **换卷时**：整个文件归档到 `记忆/archives/vol_X_state.md`，创建新文件

### Layer 3：运行日志

**文件**：`记忆/run_log.jsonl`

**格式**（每行一条 JSON）：

```json
{
  "chapter": 12,
  "title": "章节标题",
  "vol": 1,
  "summary_le_80": "一句话摘要，不超过80字",
  "key_change": "本章发生的最大变化",
  "ending_hook": "章末停在什么悬念/变化上",
  "new_foreshadowing_ids": ["FS014"],
  "fulfilled_foreshadowing_ids": ["FS003"],
  "characters_updated": ["主角", "配角A"],
  "written_at": "ISO时间或留空"
}
```

**更新规则**：
- 每章 consistency_review 通过后追加一行
- `summary_le_80` 必须控制在 80 字以内——这是压缩的核心
- `key_change` 回答"这章过后，什么不一样了"

**为什么用 JSONL**：追加不需要重写整个文件；可以快速 grep 或 tail；脚本易解析。

### Layer 4：伏笔追踪器

**文件**：`记忆/foreshadowing.jsonl`

**格式**（每行一条 JSON）：

```json
{
  "id": "FS001",
  "description": "一个具体可核查的描述",
  "planted_in_chapter": 3,
  "planned_payoff_chapter": null,
  "actual_payoff_chapter": null,
  "status": "open",
  "notes": "补充说明"
}
```

**状态流转**：
```
open → partially_fulfilled → fulfilled
open → abandoned（明确放弃这条伏笔）
open → overdue（超过计划兑现章但未兑现）
```

**更新规则**：
- 写新章时如果埋了新伏笔 → 追加新行，`status: "open"`
- 如果本章兑现了伏笔 → 更新对应行 `status: "fulfilled"` 和 `actual_payoff_chapter`
- 每 10 章跑一次 `--check-foreshadowing` → 检测 overdue 伏笔
- 伏笔描述必须是**具体可核查**的，不能写"有人会背叛"这种模糊句
  - 好：`"第3章中李四说'我不会去北境'，暗示他实际知道北境的秘密"`
  - 差：`"后面会有反转"`

### 归档机制

当一个卷写完时：

```
记忆/
├── volume_state.md          ← 新卷的
├── run_log.jsonl            ← 持续追加
├── foreshadowing.jsonl      ← 持续维护
└── archives/
    ├── vol_1_state.md       ← 旧卷归档
    ├── vol_1_summary.md     ← 卷级总结（新会话恢复时可能用到）
    └── vol_2_state.md
```

卷级总结 (`vol_X_summary.md`) 的内容：
- 本卷的起止章节
- 本卷的主要事件链（5-10 条）
- 本卷结束时的人物状态变化
- 本卷中埋了但未兑现的伏笔 ID 列表

## 四、新会话的标准启动流程

当用户开始一次新的写作会话时：

```
Step 1: 检测
  检查 记忆/ 目录是否存在且有文件。
  如果存在 → 进入 Step 2。
  如果不存在 → 告知用户需要先做前置规划（concept_planning + volume_outline），然后创建记忆文件。

Step 2: 加载核心上下文（只读最需要的信息）
  a. 读取项目 README.md → 了解总体进度
  b. 读取 记忆/volume_state.md → 了解当前卷的目标和人物状态
  c. 读取 记忆/run_log.jsonl 的最后 3-5 行 → 知道最近发生了什么
  d. 读取 记忆/foreshadowing.jsonl，过滤 status=open → 知道有哪些未兑现伏笔
  总计约 2000-3000 字，足够恢复写作上下文。

Step 3: 确认续写位置
  从 run_log.jsonl 最后一行确定当前写到第几章。
  告知用户：上次写到第 X 章，章末停在 [ending_hook]上。
  询问：继续写第 X+1 章，还是回顾/修改之前的章节？

Step 4: 如果用户要回顾前面某章
  不需要加载完整正文——从 run_log.jsonl 找到那一行的 summary 和 key_change。
  如果需要完整上下文，去 正文/第X卷/ 目录读取对应章节。
```

## 五、每章写完后的标准更新流程

```
写完第 N 章，consistency_review 通过后：

1. 正文写入文件：
   写入 正文/第X卷/第XXX章-标题.txt

2. 生成本章的压缩记录：
   - summary_le_80（一句话摘要）
   - key_change（最大变化）
   - ending_hook（章末停在什么上）

3. 追加到 记忆/run_log.jsonl：
   python scripts/manage_memory.py --append-chapter N \
     --title "章节标题" \
     --summary "摘要" \
     --change "变化" \
     --hook "章末悬念"

4. 更新 记忆/volume_state.md：
   - 主角状态（身体/目标/情绪）
   - 如果有互动 → 更新关键人物状态表
   - 如果有位置移动 → 更新势力/环境状态

5. 伏笔检查：
   - 本章埋了新伏笔？ → manage_memory.py --add-foreshadowing
   - 本章兑现了旧伏笔？ → manage_memory.py --fulfill-foreshadowing FS003
   - 如果是每 10 章的倍数 → manage_memory.py --check-foreshadowing

6. 设定集同步：
   - 更新 设定集/04_关系网络.md（如有关系温度变化）
   - 更新 大纲/03_长线伏笔.md（如有明显变更）

7. 更新项目 README.md 中的进度

8. 如果是卷末：
   - 生成卷级总结
   - 归档 volume_state.md → 记忆/archives/
   - 创建新卷的 volume_state.md
```

## 六、manage_memory.py 脚本

脚本位于 `scripts/manage_memory.py`，提供以下命令：

```bash
# 初始化记忆目录（在新项目中，init_novel_project.py 已自动创建 记忆/ 目录）
python scripts/manage_memory.py --init --book-dir 记忆/

# 追加章节记录
python scripts/manage_memory.py --append-chapter 12 \
  --title "深夜密谈" \
  --summary "主角从线人处得知敌人下周的行动计划" \
  --change "主角获得关键情报，但也暴露了自己的信息源" \
  --hook "线人被跟踪，主角收到最后一条消息：'他们来了'"

# 查看最近 N 章
python scripts/manage_memory.py --tail 5

# 搜索伏笔
python scripts/manage_memory.py --search-foreshadowing "戒指"

# 添加伏笔
python scripts/manage_memory.py --add-foreshadowing \
  "第12章中张三递给主角的信封上没有署名，暗示发信人不希望被认出"

# 兑现伏笔
python scripts/manage_memory.py --fulfill-foreshadowing FS005 --chapter 24

# 检查逾期伏笔
python scripts/manage_memory.py --check-foreshadowing

# 检查记忆健康
python scripts/manage_memory.py --check-health

# 生成会话恢复摘要（新会话开始时用）
python scripts/manage_memory.py --session-recovery

# 归档当前卷
python scripts/manage_memory.py --archive-volume 1
```

## 七、与现有模块的关系

记忆管理模块**不是替代**任何现有模块，而是**嵌入**到现有流程中：

```
写完第 N 章
  → consistency_review（现有）
  → 审查通过
  → 正文写入 正文/第X卷/第XXX章-标题.txt（新）
  → memory_manager：更新 run_log + volume_state + 伏笔检查（新）
  → 设定集同步（新）
  → 项目进度更新（新）

新会话开始
  → 读取项目目录恢复上下文（新）
  → 确认当前位置
  → 正常进入写作流程（现有）
```

## 八、边界和不要做的事

- 不要把记忆文件变成正文存档——正文存在 `正文/` 目录下，记忆文件只存压缩记录
- 不要在 Layer 1 核心设定卡里写人物动态状态——那是 Layer 2 的职责
- 不要跳过更新——哪怕只写了一章也要更新
- 不要为了"准确"把摘要写成 300 字——80 字的硬限制就是为了压缩
- 伏笔描述必须具体可核查，模糊描述等于没记
