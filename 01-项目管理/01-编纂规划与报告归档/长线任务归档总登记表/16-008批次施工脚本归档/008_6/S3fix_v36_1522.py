# -*- coding: utf-8 -*-
"""008-6 g6-b071-fix · V36 15.2.2 第二条引文去重：改用 FreeBSD-kmods 仓库段（ref 3917）。"""
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
MD = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第15章-FreeBSD 15.x：基本系统进入软件包时代（2025–2026）\15.2-基本系统首次拥有独立的软件包生命周期\15.2.2-生命周期与发行解耦.md"
now = "2026-12-10 13:30:00"
SRC7 = "FreeBSD PROJECT. FreeBSD 15.0-RELEASE release notes[EB/OL].[2026-12-09]."
DISC = "以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。"
SKIP_DB = os.environ.get("SKIP_DB") == "1"

r = duckdb.connect(RT, read_only=True)
b7, t7 = r.execute("select id, block_content from fulltext_blocks where reference_id='3917'").fetchone()
q2 = ("A new FreeBSD-kmods repository is included in the default /etc/pkg/FreeBSD.conf pkg(8) "
      "configuration file. This repository contains kernel modules compiled specifically for "
      "15.0-RELEASE rather than for the 15-STABLE branch.")
assert q2 in t7 and "&#" not in q2

if not SKIP_DB:
    rc = subprocess.run([DBTOOL, "audit", "guard", "--db", "historical_claims"], cwd=ROOT,
                        capture_output=True, text=True, encoding="utf-8")
    assert rc.returncode == 0, rc.stdout[-1500:]
    c = duckdb.connect(HC)
    c.execute("update evidence set quote=?, fact_text=?, updated_at=? where evidence_id='EV-SUP-005815'",
              [q2, "15.0 说明记（包基础设施）：默认 /etc/pkg/FreeBSD.conf 新增 FreeBSD-kmods 仓库，其内核模块专为 15.0-RELEASE 而非 15-STABLE 分支编译。", now])
    c.execute("update claim set claim_text=?, updated_at=? where claim_id='CL-RM-499885'",
              ["15.0 说明记默认 pkg 配置新增 FreeBSD-kmods 仓库，其内核模块按 15.0-RELEASE 而非 15-STABLE 编译——仓库按制品类别与分支分层，解耦以仓库策略落地。", now])
    print("db updated")
    c.close()

text = open(MD, encoding="utf-8").read()
text = text.replace(
    "引文 B：升级前须先启用 FreeBSD-base 包仓库，并给出强制安装 FreeBSD-pkg-bootstrap-15.0.pkg 的命令与仓库 URL。",
    "引文 B：默认 /etc/pkg/FreeBSD.conf 新增 FreeBSD-kmods 仓库，其内核模块专为 15.0-RELEASE 而非 15-STABLE 分支编译。")
text = text.replace(
    "B 段把仓库名、URL 与自举包名固定下来：基本系统的包不是从发行介质取，而是从名为 FreeBSD-base 的仓库取。",
    "B 段把仓库分层写进默认配置：同一份 pkg 配置里并存按制品类别划分的仓库，kmods 一栏按发行版编译，服务内核接口不稳的驱动。")
text = text.replace(
    "对用户，代价是升级步骤变长：要选分支、复制配置、复制密钥、装 bootstrap；每一步都可能出错，这也是 15.0 被记为过渡态的原因。",
    "对用户，代价是升级步骤变长：要选分支、复制配置、复制密钥；装 bootstrap 另见 15.2.1，每一步都可能出错，这也是 15.0 被记为过渡态的原因。")
text = text.replace(
    "从史学看，这一段是“政策如何变成命令”的样本：抽象的解耦被写成 cp 与 pkg add，研究者可逐条复核。",
    "从史学看，这一段是“政策如何变成配置文件”的样本：抽象的解耦被写成 cp 与仓库配置行，研究者可逐条复核。")
text = text.replace(
    "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim.CL-RM-499885`；2026-12-10 V36 补证批 b071）\n\n15.0 说明：升级前启用 FreeBSD-base 仓库并装 bootstrap 包。",
    "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim.CL-RM-499885`；2026-12-10 V36 补证批 b071）\n\n15.0 说明：默认 pkg 配置新增 FreeBSD-kmods 仓库（按 15.0-RELEASE 编译）。")
old_q = ("> The FreeBSD-base package repository will need to be enabled before upgrading via pkg(8) : "
         "# pkg add -f https://pkg.freebsd.org/FreeBSD:15:$(uname -p)/base_release_0/FreeBSD-pkg-bootstrap-15.0.pkg")
assert old_q in text, "old quote line not found"
text = text.replace(old_q, "> " + q2)
open(MD, "w", encoding="utf-8", newline="\n").write(text)
print("md rewritten CJK", len(re.findall(r"[\u4e00-\u9fff]", text)))
r.close()