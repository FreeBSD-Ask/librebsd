#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""引文逐字核验器＋DOC_MINE 锚可解析检查（008 卷域组严格填充用）。

判据一（Q）：小节内每段 `>` 长引文，必须能作为子串命中该节所声明的
来源正文（DOC_MINE 的参考文献全文 / ROW_MINE 的邮件 body），
比较前只做空白归一化（合并排版换行），不做任何改写。
判据二（A）：`<!-- DOC_MINE: refN#blk -->` 的 refN 必须存在，
且 blk 能按 reference_id 命中 fulltext_blocks 的 id 或 block_index。

用法：
    python quote_verbatim_check.py 26            # 只查第 26 卷
    python quote_verbatim_check.py 26 50         # 查两卷
    python quote_verbatim_check.py --all         # 查 008-17 五卷

退出码：0 全通过；1 有 FAIL。
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[3]
OUTLINE = ROOT / "05-卷册大纲"
FULLTEXT = ROOT / "04-现代研究文献" / "05-参考文献全文数据库" / "references_fulltext.duckdb"
MAIL_DIR = ROOT / "03-原始史料库" / "11-邮件列表史料"
MAIL_DBS = {
    "usenet_mail": MAIL_DIR / "07-usenet" / "duckdb" / "usenet_mail.duckdb",
    "freebsd": MAIL_DIR / "01-freebsd" / "freebsd_mail_core.duckdb",
    "netbsd": MAIL_DIR / "02-netbsd" / "netbsd_mail_core.duckdb",
    "openbsd": MAIL_DIR / "03-openbsd" / "duckdb" / "openbsd_mail.duckdb",
    "dragonfly": MAIL_DIR / "04-dragonfly" / "duckdb" / "dragonfly_mail.duckdb",
    "other-bsd": MAIL_DIR / "06-other-bsd" / "duckdb" / "other-bsd_mail.duckdb",
}
W2G17_VOLS = [26, 38, 44, 50, 52]

DOC_RE = re.compile(r"<!--\s*DOC_MINE:\s*ref(\d+)#([0-9a-zA-Z_-]+)\s*-->")
ROW_RE = re.compile(r"<!--\s*ROW_MINE:\s*([a-z0-9_.-]+)\.messages\.(\d+)b?\s*-->")
BLOCK_START = re.compile(r"^\s*<!--\s*(DOC_MINE|ROW_MINE)")
# 逐层引用标记：按行剥尽前导 ">"（含 "> > >" 逐层嵌套；源侧与引文侧同口径）
LEAD_QUOTE = re.compile(r"^(?:\s*>\s?)+")
SUB_FILE_RE = re.compile(r"^\d+\.\d+\.\d+-")


LIGATURES = {
    "\ufb00": "ff",
    "\ufb01": "fi",
    "\ufb02": "fl",
    "\ufb03": "ffi",
    "\ufb04": "ffl",
}


def norm(text: str) -> str:
    """空白归一化：去逐层引用标记与行内反引号，拆 OCR 连字，再折叠空白。"""
    for k, v in LIGATURES.items():
        text = text.replace(k, v)
    lines = [LEAD_QUOTE.sub("", ln) for ln in text.splitlines()]
    joined = " ".join(lines).replace("`", "")
    return re.sub(r"\s+", " ", joined).strip()


def norm_loose(text: str) -> str:
    """宽松归一化：在 norm 基础上再消掉排版断行连字符（word- 换行 → word）。"""
    return re.sub(r"(\w)-\s+(\w)", r"\1\2", norm(text))


def quote_paragraphs(body: str) -> list[str]:
    paras: list[str] = []
    cur: list[str] = []
    for line in body.splitlines():
        if line.startswith(">"):
            cur.append(LEAD_QUOTE.sub("", line).strip())
        else:
            if cur:
                paras.append(" ".join(cur))
                cur = []
    if cur:
        paras.append(" ".join(cur))
    return [p for p in paras if p.strip()]


def strip_blocks(body: str) -> str:
    lines = body.splitlines()
    out: list[str] = []
    i = 0
    while i < len(lines):
        if BLOCK_START.match(lines[i]):
            i += 1
            seen = False
            while i < len(lines):
                if lines[i].strip() == "":
                    i += 1
                    if seen:
                        break
                    continue
                seen = True
                i += 1
            continue
        out.append(lines[i])
        i += 1
    return "\n".join(out)


class Sources:
    def __init__(self) -> None:
        self._ft = duckdb.connect(str(FULLTEXT), read_only=True)
        self._mail: dict[str, duckdb.DuckDBPyConnection] = {}
        self._ft_cache: dict[str, str] = {}
        self._mail_cache: dict[tuple[str, str], str] = {}
        self.anchor_bad: list[str] = []

    def fulltext(self, ref: str) -> str:
        if ref in self._ft_cache:
            return self._ft_cache[ref]
        rows = self._ft.execute(
            "SELECT block_content FROM fulltext_blocks WHERE reference_id = ? "
            "ORDER BY TRY_CAST(block_index AS INTEGER)",
            [ref],
        ).fetchall()
        text = norm(" ".join(r[0] or "" for r in rows))
        self._ft_cache[ref] = text
        return text

    def anchor_ok(self, ref: str, blk: str) -> bool:
        row = self._ft.execute(
            "SELECT count(*) FROM fulltext_blocks WHERE reference_id = ? "
            "AND (id = ? OR block_index = ?)",
            [ref, blk, blk],
        ).fetchone()
        return bool(row and row[0])

    def mail(self, db_key: str, pk: str) -> str:
        key = (db_key, pk)
        if key in self._mail_cache:
            return self._mail_cache[key]
        text = ""
        con = self._mail.get(db_key)
        if con is None:
            con = self._open_mail(db_key)
        if con is not None:
            row = con.execute("SELECT body FROM messages WHERE id = ?", [int(pk)]).fetchone()
            text = norm(row[0] or "") if row else ""
        self._mail_cache[key] = text
        return text

    def _open_mail(self, db_key: str):
        """先找按列表分库的 <group>/db/<list>.duckdb，再退回 core 库。"""
        candidates = list(MAIL_DIR.glob(f"*/db/{db_key}.duckdb"))
        candidates += [p for n, p in MAIL_DBS.items() if n in db_key]
        for path in candidates:
            if path.exists():
                con = duckdb.connect(str(path), read_only=True)
                self._mail[db_key] = con
                return con
        return None


def check_file(path: Path, src: Sources) -> tuple[list[str], list[str]]:
    fails: list[str] = []
    warns: list[str] = []
    text = path.read_text(encoding="utf-8")
    body = text
    if body.startswith("---"):
        end = body.find("\n---", 3)
        body = body[end + 4:] if end > 0 else body
    prose = strip_blocks(body)
    quotes = quote_paragraphs(prose)

    doc_anchors = DOC_RE.findall(body)
    row_anchors = ROW_RE.findall(body)

    pool: list[str] = []
    unverifiable = False
    for ref, blk in doc_anchors:
        if blk.isdigit() and not src.anchor_ok(ref, blk):
            fails.append(f"A ref{ref}#{blk} 锚不可解析")
        ft = src.fulltext(ref)
        if not ft:
            unverifiable = True
        pool.append(ft)
    for db_key, pk in row_anchors:
        pool.append(src.mail(db_key, pk))

    pool_loose = [norm_loose(p) for p in pool if p]
    for q in quotes:
        nq = norm(q)
        if len(nq) < 60:
            continue
        if any(nq in p for p in pool if p):
            continue
        nql = norm_loose(q)
        if any(nql in p for p in pool_loose):
            continue
        if unverifiable:
            warns.append(f"Q 源未入全文库，无法核验：{nq[:50]}…")
            continue
        fails.append(f"Q 引文未命中源正文：{nq[:60]}…")
    return fails, warns


def main() -> int:
    args = [a for a in sys.argv[1:] if a != "--all"]
    vols = W2G17_VOLS if "--all" in sys.argv else [int(a) for a in args] or [26]
    src = Sources()
    total = 0
    bad_files = 0
    warn_files = 0
    for v in vols:
        for d in sorted(OUTLINE.glob(f"第{v:02d}卷-*")):
            for p in sorted(d.rglob("*.md")):
                # 判据 Q 只针对小节文件（^\d+\.\d+\.\d+-）；卷根 00-总览.md 为生成件，
                # 其中的 ">" 行是卷分工注而非引文，跳过以免恒 FAIL（2026-12-28 008-8 b128）。
                if not SUB_FILE_RE.match(p.name):
                    continue
                total += 1
                fails, warns = check_file(p, src)
                if warns and not fails:
                    warn_files += 1
                    print(f"WARN {p.relative_to(OUTLINE)}")
                    for w in warns[:3]:
                        print(f"     {w}")
                if fails:
                    bad_files += 1
                    print(f"FAIL {p.relative_to(OUTLINE)}")
                    for f in fails[:6]:
                        print(f"     {f}")
    print(f"Summary: files={total} fail_files={bad_files} warn_files={warn_files}")
    return 1 if bad_files else 0


if __name__ == "__main__":
    raise SystemExit(main())
