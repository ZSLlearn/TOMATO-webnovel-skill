#!/usr/bin/env python3
"""初始化一个网文写作项目的完整目录结构。

用法：
  python scripts/init_novel_project.py 我的小说 /path/to/output
  python scripts/init_novel_project.py 我的小说  # 在当前目录下创建

这会创建一套完整的小说项目目录，包含大纲、章纲、设定集、正文、记忆系统等。
"""

from __future__ import annotations

import argparse
import os
import sys
from datetime import datetime
from pathlib import Path


# ── 项目完整目录结构 ──────────────────────────────────────

PROJECT_STRUCTURE = {
    "大纲": {
        "_description": "小说的整体规划文档，从概念诊断到分卷设计",
        "files": {
            "01_概念诊断.md": """# 概念诊断

## 基本信息

- 书名：
- 题材：
- 目标平台：
- 目标长度：

## 诊断结论

<!--
  前置规划（concept_planning）输出内容：
  - 题材归属和消费点
  - 一句话 Hook
  - premise（故事前提）
  - 故事引擎说明
  - 长度判断
  - 是否值得写
-->
""",
            "02_故事大纲.md": """# 故事大纲

## 一句话 Hook

> （谁 + 在什么局面 + 必须做什么 + 最吸引读者的点）

## 故事承诺

- 爽点：
- 情绪点：
- 反转点：
- 长线期待：

## 故事引擎

<!-- 前 10-20 章靠什么持续推进 -->

## 分卷规划

### 第一卷

- 卷目标：
- 卷核心冲突：
- 卷高潮：
- 卷末变化：

### 第二卷

- 卷目标：
- 卷核心冲突：
- 卷高潮：
- 卷末变化：
""",
            "03_长线伏笔.md": """# 长线伏笔

<!--
  写作过程中自动维护。
  每章写完时检查新增或兑现的伏笔。
  本文件与内部记忆系统 foreshadowing.jsonl 同步。
-->

| 伏笔 ID | 描述 | 埋于 | 计划兑现 | 实际兑现 | 状态 |
|---------|------|------|---------|---------|------|
| FS001 | | 第1章 | | | ○ |
""",
        },
    },
    "章纲": {
        "_description": "每卷的章节纲要，按卷拆分",
        "files": {
            "第1卷_章纲.md": """# 第 1 卷 章纲

## 卷信息

- 卷目标：
- 卷核心冲突：
- 卷末要达成的变化：

## 黄金三章检查

- [ ] 第 1 章：主角是否出场？是否有具体事件？
- [ ] 第 2 章：卖点是否显形？冲突是否升级？
- [ ] 第 3 章：是否建立"继续追"的理由？

## 第 1-10 章

| 章节 | 本章目标 | 本章冲突 | 本章新信息 | 章末拉力 |
|------|----------|----------|------------|----------|
| 第1章 | | | | |
| 第2章 | | | | |
| 第3章 | | | | |
| 第4章 | | | | |
| 第5章 | | | | |
| 第6章 | | | | |
| 第7章 | | | | |
| 第8章 | | | | |
| 第9章 | | | | |
| 第10章 | | | | |

## 第 11-20 章

| 章节 | 本章目标 | 本章冲突 | 本章新信息 | 章末拉力 |
|------|----------|----------|------------|----------|
| 第11章 | | | | |
| 第12章 | | | | |
| 第13章 | | | | |
| 第14章 | | | | |
| 第15章 | | | | |
| 第16章 | | | | |
| 第17章 | | | | |
| 第18章 | | | | |
| 第19章 | | | | |
| 第20章 | | | | |
""",
        },
    },
    "设定集": {
        "_description": "人物、世界观、关系等设定文档",
        "files": {
            "01_主角档案.md": """# 主角档案

## 基本信息

- 名字：
- 年龄：
- 起点处境：
- 核心动机：
- 最大阻碍：

## 能力/金手指

- 能力名称：
- 不可违的规则：
- 使用代价/限制：

## 人物特征

- 性格关键词：
- 口头禅/标志动作：
- 忍耐阈值（什么事会让他爆发）：
- 软肋/恐惧：
- 最擅长的事：
- 最不擅长的事：

## 外貌速写

<!-- 只写3-5个有辨识度的特征，不要面面俱到 -->
- 特征1：
- 特征2：
- 特征3：
""",
            "02_关键角色.md": """# 关键角色档案

## 角色 A

- 名字：
- 身份：
- 与主角关系：
- 关系起点温度：
- 核心特质：
- 说话风格：
- 会和主角产生什么冲突：
- 最终立场（盟友/敌人/摇摆）：

---

## 角色 B

- 名字：
- 身份：
- 与主角关系：
- 关系起点温度：
- 核心特质：
- 说话风格：
- 会和主角产生什么冲突：
- 最终立场（盟友/敌人/摇摆）：
""",
            "03_世界观设定.md": """# 世界观设定

## 基础规则

<!-- 只写会直接影响剧情推进的规则 -->

- 核心设定 1：
- 核心设定 2：
- 核心设定 3：

## 势力/组织

| 势力 | 目标 | 与主角关系 | 关键人物 |
|------|------|-----------|---------|
|      |      |           |         |

## 地图/场景

<!-- 只写常出场的场景，一两句说清即可 -->

## 特殊设定

<!-- 如：副本规则、等级系统、时间线等 -->
""",
            "04_关系网络.md": """# 人物关系网络

<!-- 用文字或简单的表格描述人物之间的关系 -->
<!-- 写作过程中持续更新 -->

## 当前关系状态

| 人物 A | 关系 | 人物 B | 当前温度 | 备注 |
|--------|------|--------|---------|------|
|        |      |        |         |      |
""",
        },
    },
    "正文": {
        "_description": "逐章正文，每章一个文件",
        "files": {},
        # 正文文件在写作过程中动态创建
        # 命名格式：第1卷/第001章-标题.txt
    },
    "记忆": {
        "_description": "AI 内部记忆系统（自动维护，但用户可查看）",
        "dirs": {
            "archives": {
                "_description": "旧卷归档",
                "files": {},
            },
        },
        "files": {
            "volume_state.md": """# 卷级状态 — 第 1 卷

## 卷信息

- 卷目标：
- 卷核心冲突：
- 卷末要达成的变化：
- 当前进度：第 1 章 / 共 ? 章
- 已偏离章纲：否

## 主角状态

- 身体：正常
- 当前目标：
- 情绪基调：
- 已知但未处理的秘密/信息：

## 关键人物状态表

| 人物 | 当前关系温度 | 最近一次互动 | 当前状态/位置 |
|------|------------|------------|-------------|
|      |            |            |             |

## 势力/环境状态

- 当前所在：
- 已触发未结束的事件：

## 本卷已埋未收伏笔 ID

<!-- 从 foreshadowing.jsonl 同步 -->
""",
            "run_log.jsonl": "",
            "foreshadowing.jsonl": "",
        },
    },
    "素材库": {
        "_description": "写作过程中收集的参考素材和灵感",
        "files": {
            "01_同类作品参考.md": """# 同类作品参考

<!--
  写作过程中用 search_corpus_examples.py 检索到的参考素材记录在这里。
  AI 会优先检索本地语料库，然后在此记录可供借鉴的结构、开头、对白写法等。
-->

## 开头参考

<!-- 记录同类作品开头的结构特点 -->

## 对白参考

<!-- 记录高张力对白的处理方式 -->

## 章末参考

<!-- 记录有拉力的章末写法 -->
""",
            "02_写作笔记.md": """# 写作笔记

<!--
  记录写作过程中的想法、问题、灵感。
  随手记，不用整理。
-->

## 待解决问题

## 灵感碎片

## 读者反馈（如有）
""",
        },
    },
}


def _create_structure(base_path: Path, structure: dict) -> None:
    """递归创建目录结构和文件。"""
    for name, config in structure.items():
        if name == "_description":
            continue

        if isinstance(config, dict):
            # 检查是否有 _description 键和 files/dirs 子键
            description = config.get("_description", "")
            has_files = "files" in config
            has_dirs = "dirs" in config

            if has_files or has_dirs or description:
                # 这是一个目录节点
                dir_path = base_path / name
                dir_path.mkdir(parents=True, exist_ok=True)

                # 写 README 描述文件
                if description:
                    (dir_path / "README.md").write_text(
                        f"# {name}\n\n{description}\n", encoding="utf-8"
                    )

                # 创建子目录
                if has_dirs:
                    _create_structure(dir_path, config["dirs"])

                # 创建文件
                if has_files:
                    for fname, content in config["files"].items():
                        fpath = dir_path / fname
                        if not fpath.exists():
                            if isinstance(content, str):
                                fpath.write_text(content, encoding="utf-8")
                            # 如果 content 是 dict，跳过（子节点）
            else:
                # 可能是纯嵌套结构
                dir_path = base_path / name
                dir_path.mkdir(parents=True, exist_ok=True)
                _create_structure(dir_path, config)


def _create_readme(base_path: Path, project_name: str) -> None:
    """在项目根目录创建 README.md。"""
    readme = f"""# {project_name}

> 创建于 {datetime.now().strftime('%Y-%m-%d %H:%M')}
> 使用 Chinese-WebNovel-Skill 写作

## 项目结构

```
├── 大纲/           ← 概念诊断、故事大纲、分卷规划、长线伏笔
├── 章纲/           ← 每卷的详细章纲（10-20章的推进计划）
├── 设定集/         ← 主角档案、关键角色、世界观、关系网络
├── 正文/           ← 逐章正文，按卷组织
├── 记忆/           ← AI 内部记忆系统（自动维护，人类可查看）
└── 素材库/         ← 参考素材和写作笔记
```

## 当前进度

- 状态：初始化完成，等待前置规划
- 上一章：
- 下一章：
- 未兑现伏笔数：0
"""
    (base_path / "README.md").write_text(readme, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="初始化一个网文写作项目的完整目录结构",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例用法：
  python init_novel_project.py 我的无限流小说
  python init_novel_project.py 长安仵作录 /path/to/projects/
  python init_novel_project.py --template infinite 轮回游戏
        """,
    )
    parser.add_argument("name", help="小说项目名称（用作文件夹名）")
    parser.add_argument("output_dir", nargs="?", default=".", help="输出目录（默认为当前目录）")
    parser.add_argument(
        "--template",
        choices=["default", "infinite", "xianxia", "yanqing"],
        default="default",
        help="项目模板类型（预留）",
    )
    args = parser.parse_args()

    base_path = Path(args.output_dir) / args.name
    if base_path.exists():
        print(f"目录已存在：{base_path}")
        print("如果要重新初始化，请先删除或选择其他目录名。")
        return 1

    print(f"正在创建小说项目：{args.name}")
    print(f"位置：{base_path.resolve()}")
    print()

    # 创建主结构
    _create_structure(base_path, PROJECT_STRUCTURE)

    # 创建项目 README
    _create_readme(base_path, args.name)

    # 在正文下创建第1卷目录
    (base_path / "正文" / "第1卷").mkdir(parents=True, exist_ok=True)

    print("项目目录结构已创建：")
    print()
    _print_tree(base_path)
    print()
    print("下一步：")
    print("  1. 给模型一段小说简介")
    print("  2. 模型运行 concept_planning → 输出写入 大纲/01_概念诊断.md")
    print("  3. 模型运行 volume_outline → 输出写入 章纲/第1卷_章纲.md")
    print("  4. 设定集填充 → 写入 设定集/")
    print("  5. 开始逐章写作 → 正文写入 正文/第1卷/")
    return 0


def _print_tree(path: Path, prefix: str = "", is_last: bool = True) -> None:
    """打印目录树。"""
    if not path.is_dir():
        return

    items = sorted(path.iterdir(), key=lambda p: (p.is_file(), p.name))
    # 过滤掉隐藏文件和 README.md（不显示，但文件确实存在）
    visible = [
        item
        for item in items
        if not item.name.startswith(".")
        and not (item.is_file() and item.name == "README.md" and item.stat().st_size < 200)
    ]

    for i, item in enumerate(visible):
        is_last_item = i == len(visible) - 1
        connector = "└── " if is_last_item else "├── "
        line = prefix + connector + item.name
        if item.is_dir():
            line += "/"
        print(line)
        if item.is_dir():
            extension = "    " if is_last_item else "│   "
            _print_tree(item, prefix + extension, is_last_item)


if __name__ == "__main__":
    raise SystemExit(main())
