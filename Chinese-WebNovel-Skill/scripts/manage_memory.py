#!/usr/bin/env python3
"""记忆管理脚本 — 维护超长篇小说写作中的四层压缩记忆系统。

Layer 1: 核心设定卡 — 分散在 大纲/ 和 设定集/ 中，不是本文档范围
Layer 2: volume_state.md    — 当前卷的动态状态（记忆/volume_state.md）
Layer 3: run_log.jsonl      — 每章压缩记录（记忆/run_log.jsonl）
Layer 4: foreshadowing.jsonl — 伏笔追踪（记忆/foreshadowing.jsonl）
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional


# ── file paths ──────────────────────────────────────────────

def _resolve_book_dir(book_dir: str | None) -> Path:
    """如果传入 book_dir 就用它，否则从当前目录往上找 memory/ 目录。"""
    if book_dir:
        return Path(book_dir)
    cwd = Path.cwd()
    # 往上找 3 层，优先找"记忆/"，再找"memory/"
    for _ in range(4):
        for mem_name in ["记忆", "memory"]:
            candidate = cwd / mem_name
            if candidate.is_dir():
                return candidate
        cwd = cwd.parent
    # 回退到当前目录下，优先用"记忆"
    return Path("记忆")


def _ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


# ── init ────────────────────────────────────────────────────

def cmd_init(book_dir: str | None = None) -> int:
    """创建记忆目录结构和初始文件。

    注意：如果项目已经通过 init_novel_project.py 创建，记忆目录已存在。
    此命令通常用于在已有项目中重建记忆文件。
    """
    root = Path(book_dir) if book_dir else Path("记忆")
    _ensure_dir(root)
    _ensure_dir(root / "archives")

    # 注意：核心设定卡（Layer 1）不再放在记忆目录中，
    # 而是分布在 大纲/ 和 设定集/ 中。
    # 这里只创建 Layer 2-4 的文件。

    # 卷级状态表模板（Layer 2）
    volume_state = root / "volume_state.md"
    if not volume_state.exists():
        volume_state.write_text(
            "# 卷级状态 — 第 1 卷\n\n"
            "## 卷信息\n\n"
            "- 卷目标：\n"
            "- 卷核心冲突：\n"
            "- 卷末要达成的变化：\n"
            "- 当前进度：第 1 章 / 共 ? 章\n"
            "- 已偏离章纲：否\n\n"
            "## 主角状态\n\n"
            "- 身体：正常\n"
            "- 当前目标：\n"
            "- 情绪基调：\n"
            "- 已知但未处理的秘密/信息：\n\n"
            "## 关键人物状态表\n\n"
            "| 人物 | 当前关系温度 | 最近一次互动 | 当前状态/位置 |\n"
            "|------|------------|------------|-------------|\n"
            "|      |            |            |             |\n\n"
            "## 势力/环境状态\n\n"
            "- 当前所在：\n"
            "- 已触发未结束的事件：\n\n"
            "## 本卷已埋未收伏笔 ID\n\n"
            "（从 foreshadowing.jsonl 同步，写 ID 即可）\n",
            encoding="utf-8",
        )

    # 运行日志（Layer 3）
    run_log = root / "run_log.jsonl"
    if not run_log.exists():
        run_log.touch()

    # 伏笔追踪器（Layer 4）
    ft = root / "foreshadowing.jsonl"
    if not ft.exists():
        ft.touch()

    print(f"记忆目录已初始化：{root.resolve()}")
    print(f"  volume_state.md      — 卷级状态表（Layer 2，请手动填写）")
    print(f"  run_log.jsonl        — 运行日志（Layer 3，每章自动追加）")
    print(f"  foreshadowing.jsonl  — 伏笔追踪器（Layer 4）")
    print()
    print("注意：核心设定（Layer 1）已移到大纲/ 和 设定集/ 中。")
    print("如果尚未初始化项目，请先运行 init_novel_project.py。")
    return 0


# ── chapter operations ──────────────────────────────────────

def cmd_append_chapter(
    chapter: int,
    title: str = "",
    vol: int = 1,
    summary: str = "",
    change: str = "",
    hook: str = "",
    book_dir: str | None = None,
) -> int:
    """追加一章到运行日志。"""
    root = _resolve_book_dir(book_dir)
    log_path = root / "run_log.jsonl"

    entry = {
        "chapter": chapter,
        "title": title,
        "vol": vol,
        "summary_le_80": summary[:80],
        "key_change": change[:120],
        "ending_hook": hook[:120],
        "new_foreshadowing_ids": [],
        "fulfilled_foreshadowing_ids": [],
        "characters_updated": [],
        "written_at": datetime.now(timezone.utc).isoformat(),
    }

    with log_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    print(f"第 {chapter} 章已追加到运行日志。")
    return 0


def cmd_tail(n: int = 5, book_dir: str | None = None) -> int:
    """查看运行日志的最后 N 章。"""
    root = _resolve_book_dir(book_dir)
    log_path = root / "run_log.jsonl"

    if not log_path.exists() or log_path.stat().st_size == 0:
        print("运行日志为空。")
        return 0

    lines = log_path.read_text(encoding="utf-8").strip().split("\n")
    for line in lines[-n:]:
        entry = json.loads(line)
        print(f"--- 第 {entry['chapter']} 章：{entry['title']} ---")
        print(f"  卷：{entry.get('vol', '?')}")
        print(f"  摘要：{entry['summary_le_80']}")
        print(f"  变化：{entry['key_change']}")
        print(f"  章末：{entry['ending_hook']}")
        if entry.get("new_foreshadowing_ids"):
            print(f"  新伏笔：{', '.join(entry['new_foreshadowing_ids'])}")
        if entry.get("fulfilled_foreshadowing_ids"):
            print(f"  兑现：{', '.join(entry['fulfilled_foreshadowing_ids'])}")
        print()
    return 0


# ── foreshadowing operations ────────────────────────────────

def _load_foreshadowing(root: Path) -> list[dict]:
    ft_path = root / "foreshadowing.jsonl"
    if not ft_path.exists():
        return []
    entries = []
    for line in ft_path.read_text(encoding="utf-8").strip().split("\n"):
        if line.strip():
            entries.append(json.loads(line))
    return entries


def _save_foreshadowing(root: Path, entries: list[dict]) -> None:
    ft_path = root / "foreshadowing.jsonl"
    with ft_path.open("w", encoding="utf-8") as f:
        for entry in entries:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def cmd_add_foreshadowing(
    description: str,
    planted_in: int = 0,
    planned_payoff: int | None = None,
    book_dir: str | None = None,
) -> int:
    """添加一条伏笔。"""
    root = _resolve_book_dir(book_dir)
    entries = _load_foreshadowing(root)

    # 自动生成 ID
    max_id = 0
    for e in entries:
        m = re.match(r"FS(\d+)", e.get("id", ""))
        if m:
            max_id = max(max_id, int(m.group(1)))
    new_id = f"FS{max_id + 1:03d}"

    entry = {
        "id": new_id,
        "description": description,
        "planted_in_chapter": planted_in,
        "planned_payoff_chapter": planned_payoff,
        "actual_payoff_chapter": None,
        "status": "open",
        "notes": "",
    }
    entries.append(entry)
    _save_foreshadowing(root, entries)
    print(f"伏笔 {new_id} 已添加：{description[:60]}...")
    return 0


def cmd_fulfill_foreshadowing(
    foreshadowing_id: str,
    chapter: int,
    book_dir: str | None = None,
) -> int:
    """兑现一条伏笔。"""
    root = _resolve_book_dir(book_dir)
    entries = _load_foreshadowing(root)

    for entry in entries:
        if entry["id"] == foreshadowing_id:
            entry["status"] = "fulfilled"
            entry["actual_payoff_chapter"] = chapter
            _save_foreshadowing(root, entries)
            print(f"伏笔 {foreshadowing_id} 已在第 {chapter} 章兑现。")
            return 0

    print(f"未找到伏笔 {foreshadowing_id}。", file=sys.stderr)
    return 1


def cmd_search_foreshadowing(keyword: str, book_dir: str | None = None) -> int:
    """搜索伏笔。"""
    root = _resolve_book_dir(book_dir)
    entries = _load_foreshadowing(root)

    found = 0
    for entry in entries:
        if keyword in entry["description"] or keyword in entry.get("notes", ""):
            status_icon = {"open": "○", "fulfilled": "●", "overdue": "⚠", "partially_fulfilled": "◐", "abandoned": "✕"}.get(entry["status"], "?")
            print(f"[{status_icon}] {entry['id']} (埋于第{entry['planted_in_chapter']}章)")
            print(f"    {entry['description']}")
            if entry.get("actual_payoff_chapter"):
                print(f"    兑现于第 {entry['actual_payoff_chapter']} 章")
            print()
            found += 1

    print(f"找到 {found} 条匹配伏笔。")
    return 0


def cmd_check_foreshadowing(book_dir: str | None = None) -> int:
    """检查逾期伏笔和其他异常。"""
    root = _resolve_book_dir(book_dir)
    entries = _load_foreshadowing(root)

    open_entries = [e for e in entries if e["status"] == "open"]
    fulfilled = [e for e in entries if e["status"] == "fulfilled"]
    overdue = [e for e in entries if e["status"] == "open" and e.get("planned_payoff_chapter")]

    print(f"伏笔总览：")
    print(f"  未兑现：{len(open_entries)}")
    print(f"  已兑现：{len(fulfilled)}")
    if overdue:
        print(f"  ⚠ 逾期（有计划兑现章但未兑现）：{len(overdue)}")
        for e in overdue:
            print(f"    - {e['id']}：计划第 {e['planned_payoff_chapter']} 章兑现 → {e['description'][:60]}")
    print()

    return 0


def cmd_list_foreshadowing(
    status: str = "all",
    book_dir: str | None = None,
) -> int:
    """列出伏笔，可按状态筛选。"""
    root = _resolve_book_dir(book_dir)
    entries = _load_foreshadowing(root)

    if status != "all":
        entries = [e for e in entries if e["status"] == status]

    for entry in entries:
        status_icon = {"open": "○", "fulfilled": "●", "overdue": "⚠", "partially_fulfilled": "◐", "abandoned": "✕"}.get(entry["status"], "?")
        planted = entry["planted_in_chapter"]
        paid = entry.get("actual_payoff_chapter") or "—"
        print(f"[{status_icon}] {entry['id']}  {planted}→{paid}  {entry['description'][:80]}")
    return 0


# ── health check ────────────────────────────────────────────

def cmd_check_health(book_dir: str | None = None) -> int:
    """检查记忆系统健康状况。"""
    root = _resolve_book_dir(book_dir)
    issues = []

    # 检查三个核心记忆文件（Layer 2-4）
    for fname in ["volume_state.md", "run_log.jsonl", "foreshadowing.jsonl"]:
        fpath = root / fname
        if not fpath.exists():
            issues.append(f"❌ 缺失：{fname}")
        elif fname.endswith(".jsonl") and fpath.stat().st_size == 0:
            issues.append(f"⚠ 空文件：{fname}")

    # 检查运行日志连续性
    log_path = root / "run_log.jsonl"
    if log_path.exists() and log_path.stat().st_size > 0:
        lines = log_path.read_text(encoding="utf-8").strip().split("\n")
        chapters = []
        for line in lines:
            try:
                chapters.append(json.loads(line)["chapter"])
            except (json.JSONDecodeError, KeyError):
                issues.append(f"⚠ run_log.jsonl 中有格式错误行")
        if chapters and chapters != sorted(chapters):
            issues.append(f"⚠ 章节顺序异常：{chapters}")
        if chapters and len(chapters) >= 2:
            for i in range(1, len(chapters)):
                if chapters[i] != chapters[i - 1] + 1:
                    issues.append(f"⚠ 章节不连续：第 {chapters[i-1]} 章 → 第 {chapters[i]} 章")

    # 检查伏笔是否有悬挂
    ft_path = root / "foreshadowing.jsonl"
    if ft_path.exists():
        entries = _load_foreshadowing(root)
        open_count = sum(1 for e in entries if e["status"] == "open")
        if open_count > 20:
            issues.append(f"⚠ 未兑现伏笔超过 20 条（{open_count} 条），建议检查是否有需要废弃的")

    if issues:
        print("记忆健康检查发现问题：\n")
        for issue in issues:
            print(f"  {issue}")
        print(f"\n共 {len(issues)} 个问题。")
        return 1
    else:
        print("记忆系统健康，三个核心文件正常。")
        return 0


# ── session recovery ────────────────────────────────────────

def cmd_session_recovery(book_dir: str | None = None) -> int:
    """生成新会话恢复摘要。这个命令输出一段文本，可以直接粘贴到新会话的开头，让模型快速恢复上下文。"""
    root = _resolve_book_dir(book_dir)
    project_root = root.parent  # 项目根目录

    # Layer 1: 核心设定分布在项目的 大纲/ 和 设定集/ 中
    # 这里只做快速摘要，详细信息请读对应文件
    core_summary = ""
    outline_dir = project_root / "大纲"
    if outline_dir.is_dir():
        core_summary += "核心设定文件：\n"
        for f in sorted(outline_dir.glob("*.md")):
            core_summary += f"  - 大纲/{f.name}\n"
    settings_dir = project_root / "设定集"
    if settings_dir.is_dir():
        for f in sorted(settings_dir.glob("*.md")):
            core_summary += f"  - 设定集/{f.name}\n"
    if not core_summary:
        core_summary = "（未找到大纲和设定集文件，请先运行前置规划）"

    # Layer 2: 卷级状态
    vs = root / "volume_state.md"
    vs_content = vs.read_text(encoding="utf-8") if vs.exists() else "（未找到卷级状态表）"

    # Layer 3: 最后 5 章
    log_path = root / "run_log.jsonl"
    recent = ""
    if log_path.exists() and log_path.stat().st_size > 0:
        lines = log_path.read_text(encoding="utf-8").strip().split("\n")
        recent_lines = lines[-5:]
        for line in recent_lines:
            e = json.loads(line)
            recent += f"第{e['chapter']}章《{e['title']}》：{e['summary_le_80']}\n"
            recent += f"  变化：{e['key_change']} | 章末：{e['ending_hook']}\n\n"

    # Layer 4: 未兑现伏笔
    open_fs = ""
    ft_path = root / "foreshadowing.jsonl"
    if ft_path.exists():
        entries = _load_foreshadowing(root)
        open_entries = [e for e in entries if e["status"] == "open"]
        if open_entries:
            open_fs = "未兑现伏笔：\n"
            for e in open_entries:
                open_fs += f"- {e['id']}（第{e['planted_in_chapter']}章）：{e['description']}\n"

    print("=" * 50)
    print("会话恢复摘要")
    print("=" * 50)
    print()
    print("## 项目核心文件\n")
    print(core_summary)
    print("\n## 当前卷状态\n")
    print(vs_content)
    print("\n## 最近章节\n")
    print(recent)
    print("\n## 伏笔状态\n")
    print(open_fs or "无未兑现伏笔。")

    # 判断续写位置
    if log_path.exists() and log_path.stat().st_size > 0:
        lines = log_path.read_text(encoding="utf-8").strip().split("\n")
        last = json.loads(lines[-1])
        print(f"\n>> 上次写到第 {last['chapter']} 章，章末停在：{last['ending_hook']}")
        print(f">> 下一章：第 {last['chapter'] + 1} 章")

    return 0


# ── archive volume ──────────────────────────────────────────

def cmd_archive_volume(vol: int, book_dir: str | None = None) -> int:
    """归档当前卷状态，准备开始新卷。"""
    root = _resolve_book_dir(book_dir)
    archives = _ensure_dir(root / "archives")

    vs_path = root / "volume_state.md"
    if not vs_path.exists():
        print("volume_state.md 不存在，无法归档。", file=sys.stderr)
        return 1

    # 复制当前卷状态到归档
    archive_path = archives / f"vol_{vol}_state.md"
    archive_path.write_text(vs_path.read_text(encoding="utf-8"), encoding="utf-8")

    # 生成卷级总结
    log_path = root / "run_log.jsonl"
    vol_chapters = []
    if log_path.exists():
        for line in log_path.read_text(encoding="utf-8").strip().split("\n"):
            if line.strip():
                e = json.loads(line)
                if e.get("vol") == vol:
                    vol_chapters.append(e)

    summary_lines = [
        f"# 第 {vol} 卷总结\n\n",
        f"- 起止章节：第 {vol_chapters[0]['chapter']} 章 — 第 {vol_chapters[-1]['chapter']} 章\n" if vol_chapters else "",
        f"- 总章数：{len(vol_chapters)}\n\n",
        "## 主要事件链\n\n",
    ]
    for ch in vol_chapters:
        summary_lines.append(f"- 第{ch['chapter']}章：{ch['summary_le_80']}\n")

    summary_path = archives / f"vol_{vol}_summary.md"
    summary_path.write_text("".join(summary_lines), encoding="utf-8")
    print(f"第 {vol} 卷已归档到 {archives.resolve()}")

    # 创建新卷模板
    new_vol = root / "volume_state.md"
    new_vol.write_text(
        f"# 卷级状态 — 第 {vol + 1} 卷\n\n"
        "## 卷信息\n\n"
        "- 卷目标：\n"
        "- 卷核心冲突：\n"
        "- 卷末要达成的变化：\n"
        f"- 当前进度：第 ? 章 / 共 ? 章\n"
        "- 已偏离章纲：否\n\n"
        "## 主角状态\n\n"
        "- 身体：\n"
        "- 当前目标：\n"
        "- 情绪基调：\n"
        "- 已知但未处理的秘密/信息：\n\n"
        "## 关键人物状态表\n\n"
        "| 人物 | 当前关系温度 | 最近一次互动 | 当前状态/位置 |\n"
        "|------|------------|------------|-------------|\n"
        "|      |            |            |             |\n\n"
        "## 势力/环境状态\n\n"
        "- 当前所在：\n"
        "- 已触发未结束的事件：\n\n"
        "## 本卷已埋未收伏笔 ID\n\n",
        encoding="utf-8",
    )
    print(f"volume_state.md 已重置为第 {vol + 1} 卷模板。")
    return 0


# ── rebuild from existing chapters ──────────────────────────

def cmd_rebuild_from_text(text_dir: str, book_dir: str | None = None) -> int:
    """从已有的章节文本反推重建记忆文件。读取 text_dir 下的章节文件，逐章生成运行日志和伏笔追踪。"""
    text_path = Path(text_dir)
    if not text_path.is_dir():
        print(f"文本目录 {text_dir} 不存在。", file=sys.stderr)
        return 1

    root = _resolve_book_dir(book_dir)
    _ensure_dir(root)
    _ensure_dir(root / "archives")

    chapter_files = sorted(
        text_path.glob("*.txt"),
        key=lambda p: int(re.match(r"(\d+)", p.stem).group(1)) if re.match(r"(\d+)", p.stem) else 0,
    )

    if not chapter_files:
        print(f"在 {text_dir} 中未找到 .txt 章节文件。文件名应以数字开头（如 001.txt）。")
        return 1

    print(f"找到 {len(chapter_files)} 个章节文件。")
    print("注意：自动重建只能生成占位记录，摘要和伏笔需要手动补充。")
    print("继续将为每个章节创建占位记录…")

    log_path = root / "run_log.jsonl"
    count = 0
    for cf in chapter_files:
        m = re.match(r"(\d+)", cf.stem)
        chapter_num = int(m.group(1)) if m else 0
        if chapter_num == 0:
            continue
        # 读取前 200 字作为粗略摘要
        preview = cf.read_text(encoding="utf-8")[:200].replace("\n", " ")
        entry = {
            "chapter": chapter_num,
            "title": cf.stem,
            "vol": 1,
            "summary_le_80": preview[:80],
            "key_change": "（待补充）",
            "ending_hook": "（待补充）",
            "new_foreshadowing_ids": [],
            "fulfilled_foreshadowing_ids": [],
            "characters_updated": [],
            "written_at": datetime.now(timezone.utc).isoformat(),
        }
        with log_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        count += 1

    print(f"已从 {count} 个章节文件重建运行日志（占位记录）。")
    print("请手动补充每章的 summary、key_change、ending_hook，以及伏笔追踪。")
    return 0


# ── main ────────────────────────────────────────────────────

def main() -> int:
    parser = argparse.ArgumentParser(
        description="记忆管理脚本 — 维护四层压缩记忆系统",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例用法：
  python manage_memory.py --init
  python manage_memory.py --append-chapter 12 --title "深夜密谈" --summary "..." --change "..." --hook "..."
  python manage_memory.py --tail 5
  python manage_memory.py --add-foreshadowing "信封没有署名"
  python manage_memory.py --fulfill-foreshadowing FS005 --chapter 24
  python manage_memory.py --check-foreshadowing
  python manage_memory.py --check-health
  python manage_memory.py --session-recovery
  python manage_memory.py --archive-volume 1
  python manage_memory.py --rebuild-from-text ./chapters/
        """,
    )

    # 初始化
    parser.add_argument("--init", action="store_true", help="初始化记忆目录结构")
    parser.add_argument("--book-dir", help="书籍目录路径（包含 memory/ 子目录）")

    # 章节管理
    parser.add_argument("--append-chapter", type=int, help="追加章节到运行日志")
    parser.add_argument("--title", help="章节标题（配合 --append-chapter）")
    parser.add_argument("--vol", type=int, default=1, help="卷号")
    parser.add_argument("--summary", help="一句话摘要（配合 --append-chapter）")
    parser.add_argument("--change", help="本章最大变化（配合 --append-chapter）")
    parser.add_argument("--hook", help="章末悬念（配合 --append-chapter）")
    parser.add_argument("--tail", type=int, help="查看运行日志最后 N 章")

    # 伏笔管理
    parser.add_argument("--add-foreshadowing", help="添加一条伏笔")
    parser.add_argument("--planted-in", type=int, default=0, help="伏笔埋在哪一章")
    parser.add_argument("--planned-payoff", type=int, help="计划兑现章节")
    parser.add_argument("--fulfill-foreshadowing", help="兑现伏笔 ID")
    parser.add_argument("--chapter", type=int, help="章节号（配合 --fulfill-foreshadowing）")
    parser.add_argument("--search-foreshadowing", help="按关键词搜索伏笔")
    parser.add_argument("--check-foreshadowing", action="store_true", help="检查伏笔逾期")
    parser.add_argument("--list-foreshadowing", nargs="?", const="all", help="列出伏笔（可选状态筛选：open/fulfilled）")

    # 健康检查与会话恢复
    parser.add_argument("--check-health", action="store_true", help="检查记忆系统健康")
    parser.add_argument("--session-recovery", action="store_true", help="生成新会话恢复摘要")

    # 归档与重建
    parser.add_argument("--archive-volume", type=int, help="归档指定卷号")
    parser.add_argument("--rebuild-from-text", help="从章节文本目录重建记忆")

    args = parser.parse_args()

    # --init
    if args.init:
        return cmd_init(args.book_dir)

    # --session-recovery
    if args.session_recovery:
        return cmd_session_recovery(args.book_dir)

    # --check-health
    if args.check_health:
        return cmd_check_health(args.book_dir)

    # --check-foreshadowing
    if args.check_foreshadowing:
        return cmd_check_foreshadowing(args.book_dir)

    # --list-foreshadowing
    if args.list_foreshadowing is not None:
        return cmd_list_foreshadowing(args.list_foreshadowing, args.book_dir)

    # --search-foreshadowing
    if args.search_foreshadowing:
        return cmd_search_foreshadowing(args.search_foreshadowing, args.book_dir)

    # --append-chapter
    if args.append_chapter:
        return cmd_append_chapter(
            chapter=args.append_chapter,
            title=args.title or "",
            vol=args.vol,
            summary=args.summary or "",
            change=args.change or "",
            hook=args.hook or "",
            book_dir=args.book_dir,
        )

    # --tail
    if args.tail:
        return cmd_tail(args.tail, args.book_dir)

    # --add-foreshadowing
    if args.add_foreshadowing:
        return cmd_add_foreshadowing(
            description=args.add_foreshadowing,
            planted_in=args.planted_in,
            planned_payoff=args.planned_payoff,
            book_dir=args.book_dir,
        )

    # --fulfill-foreshadowing
    if args.fulfill_foreshadowing:
        if not args.chapter:
            print("请使用 --chapter 指定兑现章节。", file=sys.stderr)
            return 1
        return cmd_fulfill_foreshadowing(
            foreshadowing_id=args.fulfill_foreshadowing,
            chapter=args.chapter,
            book_dir=args.book_dir,
        )

    # --archive-volume
    if args.archive_volume:
        return cmd_archive_volume(args.archive_volume, args.book_dir)

    # --rebuild-from-text
    if args.rebuild_from_text:
        return cmd_rebuild_from_text(args.rebuild_from_text, args.book_dir)

    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
