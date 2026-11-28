#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""assemble_index.py — 05-卷册大纲/目录装配器（四层解耦，2026-09-18 立）。

**唯一写者**：`05-卷册大纲/目录/index.html` 自此为**装配产物**，一切修改走本器。

四层源 → 单文件交付物：

| 层 | 源文件 | 说明 |
| - | - | - |
| 内容层 | `data/outline.txt` | **纯文本行式**，零 HTML 标记；卷/章/节题与溯源注的唯一编辑入口 |
| 格式层 | `assets/doc.css` | 原 `<style id="format-layer">` 正文 |
| 现代化层 | `assets/modern.css` | 原 `<style id="modern-layer">` 正文 |
| 行为层 | `assets/theme-preset.js`、`assets/doc.js` | 主题预设（head 内早执行）＋ 目录引擎 |
| 数据层 | `data/catalog.json`、`data/schema.jsonld` | 运行时数据（persons/refs/revs）＋ 结构化元数据；**persons 段为派生投影**（唯一真值＝`10-交叉索引/cross_indexes.duckdb.person_bio_research`，唯一写者＝`export_catalog_data.py`，2026-11-21 立；refs/revs 暂为过渡手工池） |
| 页壳 | `assets/page.template.html` | head／页框／main 骨架／tail，含占位符 |

**内容源语法**（`data/outline.txt`，纯文本行式）：

```
# 第一卷  自由与必然：从图灵机到 UNIX      → 卷题（<h2>），「第N卷」与题名间 2 个半角空格
> 本卷所书皆为形式主义化的重构……            → 卷导言（<p class="vol-overview">，可选）
! UNIX 本体技术演进；版本编年见卷1—3……      → 卷分工注（<p class="vol-note">，可选）
## 1 UNIX 的思想与技术前史                  → 章题（<h3 class="chapter">），含「第 M 章 」前缀
- 1.1 从数学逻辑到语言哲学：现代形式化思想的形成      → 节（<li>）：节号 ＋ 1 个半角空格 ＋ 题文
- 2.1 @@〔第一卷第 8 章 8.5 分工注〕@@ 商业大厦…    → @@ 定界＝溯源注**前置**（紧跟节号）
- 7.8 V7 前夜的 UNIX 生态与操作系统谱系@@〔时间：1978 年〕  → @@ 定界＝溯源注**后置**（行尾）
- 2.1 ⟦en:POSIX⟧：从接口兼容到标准化        → 语言标记：⟦lang:文本⟧ → <span lang="lang">（WCAG 3.1.2；2026-10-12 立）
  - 1.1.1 巴贝奇差分机的机械方案            → 小节（<li>，嵌套 <ul class="subsections">；ADR-0020，2026-11-06 立）：
                                              两前导空格＋「- M.N.P 题名」，M.N 须等于父节号，P 节内自 1 连续唯一；
                                              @@ 注文（前置／后置）与语言标记同节行适用；
                                              唯一写者＝merge_subsections.py（卷批幂等合并），数据落盘前零小节行为合法零态
```

**标准形（canonical）**：一元素一行、LF、UTF-8 无 BOM；卷题后空一行；`<h3>` 与 `<ul class="sections">`
紧邻无空行；节 `<li>` 之间无空行；`</ul>` 紧邻下一 `<h3>` 或 `</section>`；卷块之间空一行。
口径数字（卷/章/节）**由内容源派生**，不手工维护。

**模板条件区块**（2026-10-04 立）：`{{IF:<度量键>}}…{{ENDIF}}` **同一行**包裹页壳片段；
键值为 0 或缺省时整行剔除，为正时保留内层内容（行结构不变）。当前用于 `page.template.html`
的 `N_PENDING` 瓦片——未决项为 0 时隐藏该指标。新增条件须在 `derive_metrics()` 有对应键。

用法：
  python assemble_index.py            # 装配（写 index.html）
  python assemble_index.py --check    # 漂移检测：重装到内存与磁盘逐字节比对，不一致即退出码 1
"""
import argparse
import base64
import gzip
import hashlib
import html
import importlib.util
import io
import json
import pathlib
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")   # 勿用 io.TextIOWrapper 包装：会让先前的包装器被回收而关闭共享缓冲区

REPO = pathlib.Path(__file__).resolve().parents[3]
BASE = REPO / "05-卷册大纲" / "目录"
INDEX = BASE / "index.html"
TPL = BASE / "assets" / "page.template.html"
DOC_CSS = BASE / "assets" / "doc.css"
MODERN_CSS = BASE / "assets" / "modern.css"
THEME_JS = BASE / "assets" / "theme-preset.js"
DOC_JS = BASE / "assets" / "doc.js"
# 行为层源件清单（2026-10-12 143 批 wave5）：src/js/*.js 按 manifest 顺序拼接，
# assets/doc.js 自此为派生件（装配器唯一写者；拼接异于盘面 → 常规装配写回、--check FAIL）。
SRC_JS_DIR = BASE / "src" / "js"
SRC_JS_MANIFEST = SRC_JS_DIR / "manifest.txt"
CHECK_MODE = False
OUTLINE = BASE / "data" / "outline.txt"
CATALOG = BASE / "data" / "catalog.json"
UI_STRINGS = BASE / "data" / "ui-strings.json"
SCHEMA = BASE / "data" / "schema.jsonld"
# 品牌资源：**页面资产层**承载页面用派生件（2026-09-18 第十六批）
#   - 源：仓库根 logo.svg（1336px 光栅内嵌）／favicon.ico（单帧 256²）
#   - 页面用：BASE/assets/logo.svg（真矢量，21,887 B）／assets/favicon.ico（16²／32²／48²，6,424 B）
#     ／assets/apple-touch-icon.png（180²，8,737 B；2026-10-12 138 批 D2：自 logo.svg 经
#     Playwright canvas 生成，生成器 script/_138_touchicon.mjs，底 #F9F5F0＋12px 边距居中）
#   - 生成器：script/_r66/vectorize_logo.py（源文件不动，与字体子集同模式：源全量、页面用派生件）
BRAND_LOGO = BASE / "assets" / "logo.svg"
BRAND_FAVICON = BASE / "assets" / "favicon.ico"
BRAND_TOUCH = BASE / "assets" / "apple-touch-icon.png"

# 复用 embed.py 的数据层序列化／SRI 函数（同目录）
_spec = importlib.util.spec_from_file_location("_embed", pathlib.Path(__file__).with_name("embed.py"))
_embed = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_embed)

SEC_RE = re.compile(r"^(\d+\.\d+)\s(.*)$")
SUB_RE = re.compile(r"^(\d+\.\d+\.\d+)\s(.*)$")
SUB_LINE_RE = re.compile(r"^  - (.*)$")
VOL_RE = re.compile(r"^# (.*)$")
OVER_RE = re.compile(r"^> (.*)$")
NOTE_RE = re.compile(r"^! (.*)$")
CH_RE = re.compile(r"^## (.*)$")
SEC_LINE_RE = re.compile(r"^- (.*)$")
# 语言标记（2026-10-12 立，136 批；U+27E6/U+27E7）：⟦lang:文本⟧ → <span lang="lang">文本</span>。
#   用于 WCAG 2.1 AA 3.1.2 局部语言标注（如 ⟦en:USENIX⟧）；lang 为小写 BCP47 主码（en、en-US……）。
#   装配期消费——定界符不落产物；未配对／嵌套／空文本在 esc()／plain() 处硬失败（不静默透传）。
LANG_RE = re.compile(r"⟦([a-z]{2,3}(?:-[A-Za-z0-9]{2,8})*):([^⟦⟧]+)⟧")
CN = "一二三四五六七八九十"


def cn2int(s):
    if s == "十":
        return 10
    if s.startswith("十"):
        return 10 + CN.index(s[1]) + 1
    if "十" in s:
        a, b = s.split("十")
        return (CN.index(a) + 1) * 10 + (CN.index(b) + 1 if b else 0)
    return CN.index(s) + 1


def read(p):
    return p.read_text(encoding="utf-8")


def behavior_source():
    """行为层源＝src/js/manifest.txt 按序拼接（2026-10-12 143 批 wave5）。
    assets/doc.js 为派生件：拼接异于盘面 → 常规装配写回（装配器＝唯一写者）、
    --check 报漂移 FAIL。清单缺位回退直读 doc.js（拆分前兼容态，旧树／备份件）。"""
    if not SRC_JS_MANIFEST.exists():
        return read(DOC_JS)
    parts = []
    for ln in SRC_JS_MANIFEST.read_text(encoding="utf-8").splitlines():
        ln = ln.strip()
        if ln and not ln.startswith("#"):
            parts.append((SRC_JS_DIR / ln).read_bytes())
    blob = b"".join(parts)
    disk = DOC_JS.read_bytes()
    if disk != blob:
        if CHECK_MODE:
            sys.exit("漂移：src/js 拼接（%d B）≠ assets/doc.js（%d B）——常规装配将写回"
                     % (len(blob), len(disk)))
        DOC_JS.write_bytes(blob)
        print("assemble：src/js 拼接刷新 assets/doc.js（%d B）" % len(blob))
    return blob.decode("utf-8")


def write(p, s):
    p.write_bytes(s.replace("\r\n", "\n").encode("utf-8"))


# ── 内容层：解析 ────────────────────────────────────────────────────────
_CN_DIGIT = {'零': 0, '一': 1, '二': 2, '三': 3, '四': 4, '五': 5,
             '六': 6, '七': 7, '八': 8, '九': 9}


def cn2int_robust(s):
    """中文数字 → int（支持 1—99：X／十／X十／十X／X十Y）；阿拉伯直返；失败返回 None。"""
    if s.isdigit():
        return int(s)
    if s in _CN_DIGIT:
        return _CN_DIGIT[s]
    if s == '十':
        return 10
    if s.startswith('十') and len(s) == 2 and s[1] in _CN_DIGIT:
        return 10 + _CN_DIGIT[s[1]]
    if s.endswith('十') and len(s) == 2 and s[0] in _CN_DIGIT:
        return _CN_DIGIT[s[0]] * 10
    if '十' in s:
        a, _, b = s.partition('十')
        if a in _CN_DIGIT and b in _CN_DIGIT:
            return _CN_DIGIT[a] * 10 + _CN_DIGIT[b]
    return None


_VOLNUM_RE = re.compile(r'第\s*([\d一二三四五六七八九十]+)\s*卷')
_CHNUM_RE = re.compile(r'第\s*(\d{1,3})\s*章')


def _split_note(rest, ln, kind):
    """节／小节行题文与 @@ 注文切分（前置／后置／无注；前置缺第二定界符即硬失败）。"""
    if rest.startswith("@@"):
        end = rest.find("@@", 2)
        if end < 0:
            sys.exit("outline.txt 第 %d 行：%s前置注文缺第二 @@ 定界符：%r" % (ln, kind, rest[:60]))
        return rest[end + 2:].lstrip(), rest[2:end], True
    if "@@" in rest:
        i = rest.index("@@")
        return rest[:i].rstrip(), rest[i + 2:], False
    return rest, None, False


def parse_outline(text):
    """outline.txt → [{num, title, overview, note, chapters:[{num, title, secs:[…]}]}]
    2026-10-07 S8：卷／章锚点 id 一律取卷题／章题的**真实号**（中文数字解析）——
    此前按 enumerate 顺序编号，卷号连续（含 S1–S6 挂尾恰在尾部）时二者一致；
    卷 12 撤销后顺序与真实号错位，导致 vol-N 锚点与全库引用体系错配（第五件
    50 处误报「章越界」、第七件 R 组误报）。解析失败即 sys.exit，硬失败优于静默错位。
    2026-11-06（ADR-0020）：节条目 dict 化并增第四级小节——小节行＝两前导空格＋
    `- M.N.P 题名`，挂于当前节（subs 列表）；M.N 须等于父节号、P 节内自 1 连续唯一；
    @@ 注文与语言标记同节行。零小节行为合法零态。"""
    vols, vol = [], None
    ch = None
    for ln, raw in enumerate(text.split("\n"), 1):
        line = raw.rstrip()
        if not line.strip():
            continue
        m = VOL_RE.match(line)
        if m:
            mv = _VOLNUM_RE.search(m.group(1))
            vnum = cn2int_robust(mv.group(1)) if mv else None
            if vnum is None:
                sys.exit("outline.txt 第 %d 行：卷题无法解析真实卷号：%r" % (ln, line[:40]))
            vol = {"num": vnum, "title": m.group(1), "overview": None, "note": None, "chapters": []}
            vols.append(vol)
            ch = None
            continue
        if vol is None:
            sys.exit("outline.txt 第 %d 行：卷题之前出现内容：%r" % (ln, line[:40]))
        m = OVER_RE.match(line)
        if m:
            if vol["overview"] is not None:
                sys.exit("outline.txt 第 %d 行：同一卷出现两个卷导言" % ln)
            vol["overview"] = m.group(1)
            continue
        m = NOTE_RE.match(line)
        if m:
            if vol["note"] is not None:
                sys.exit("outline.txt 第 %d 行：同一卷出现两个卷分工注" % ln)
            vol["note"] = m.group(1)
            continue
        m = CH_RE.match(line)
        if m:
            mc = _CHNUM_RE.search(m.group(1))
            cnum = int(mc.group(1)) if mc else None
            if cnum is None:
                sys.exit("outline.txt 第 %d 行：章题无法解析真实章号：%r" % (ln, line[:40]))
            ch = {"num": cnum, "title": m.group(1), "secs": []}
            vol["chapters"].append(ch)
            continue
        m = SEC_LINE_RE.match(line)
        if m:
            if ch is None:
                sys.exit("outline.txt 第 %d 行：章题之前出现节" % ln)
            body = m.group(1)
            ms = SEC_RE.match(body)
            if not ms:
                sys.exit("outline.txt 第 %d 行：节行缺少「节号 空格」前缀：%r" % (ln, body[:40]))
            num, rest = ms.group(1), ms.group(2)
            title, src, pre = _split_note(rest, ln, "节")
            ch["secs"].append({"num": num, "title": title, "src": src, "pre": pre, "subs": []})
            continue
        m = SUB_LINE_RE.match(line)
        if m:
            if ch is None or not ch["secs"]:
                sys.exit("outline.txt 第 %d 行：小节行之前无宿主节：%r" % (ln, line[:50]))
            sec = ch["secs"][-1]
            body = m.group(1)
            ms = SUB_RE.match(body)
            if not ms:
                sys.exit("outline.txt 第 %d 行：小节行缺少「小节号 空格」前缀：%r" % (ln, body[:40]))
            num, rest = ms.group(1), ms.group(2)
            if not num.startswith(sec["num"] + "."):
                sys.exit("outline.txt 第 %d 行：小节 %s 不归属当前节 %s" % (ln, num, sec["num"]))
            p = int(num.rsplit(".", 1)[1])
            expect = len(sec["subs"]) + 1
            if p != expect:
                sys.exit("outline.txt 第 %d 行：小节号 %s 不连续（期望 .%d）" % (ln, num, expect))
            title, src, pre = _split_note(rest, ln, "小节")
            sec["subs"].append({"num": num, "title": title, "src": src, "pre": pre})
            continue
        sys.exit("outline.txt 第 %d 行：无法识别的行：%r" % (ln, line[:50]))
    return vols


def esc(t):
    """文本 → HTML（内容源存解码文本，转义由格式层负责）。

    2026-10-12（136 批）：支持语言标记 ⟦lang:文本⟧ → <span lang="lang">文本</span>
    （WCAG 2.1 AA 3.1.2 局部语言；标注渐进）。定界符由本器消费、不落产物；
    未配对／嵌套／空文本／语言码不符即 sys.exit（硬失败优于静默透传）。"""
    if "⟦" not in t and "⟧" not in t:
        return html.escape(t, quote=False)
    out, pos = [], 0
    for m in LANG_RE.finditer(t):
        out.append(html.escape(t[pos:m.start()], quote=False))
        out.append('<span lang="%s">%s</span>' % (m.group(1), html.escape(m.group(2), quote=False)))
        pos = m.end()
    out.append(html.escape(t[pos:], quote=False))
    s = "".join(out)
    if "⟦" in s or "⟧" in s:
        sys.exit("语言标记形制非法（未配对／嵌套／空文本／语言码不符）：%r" % t[:80])
    return s


def plain(t):
    """语言标记 → 纯文本（⟦en:X⟧ → X）——JSON-LD 等非 HTML 语境用（2026-10-12，136 批）。"""
    if "⟦" not in t and "⟧" not in t:
        return t
    s = LANG_RE.sub(r"\2", t)
    if "⟦" in s or "⟧" in s:
        sys.exit("语言标记形制非法（未配对／嵌套／空文本／语言码不符）：%r" % t[:80])
    return s


def render_outline(vols):
    """标准形渲染：31 卷块（每块以 </section> + 空行 结尾）。
    2026-11-06（ADR-0020）：节条目 dict 化；有小节时节 <li> 展开为多行，
    下嵌 <ul class="subsections">（锚 vol-V-ch-C-sec-M-N-sub-P）；无小节保持单行原形（零态零漂移）。"""
    out = []
    for vol in vols:
        v = vol["num"]
        out.append('<section class="doc-block" id="vol-%d" role="doc-part">' % v)
        out.append("<h2>%s</h2>" % esc(vol["title"]))
        out.append("")
        if vol["overview"] is not None:
            out.append('<p class="vol-overview">%s</p>' % esc(vol["overview"]))
            out.append("")
        if vol["note"] is not None:
            out.append('<p class="vol-note">%s</p>' % esc(vol["note"]))
            out.append("")
        for ch in vol["chapters"]:
            m = ch["num"]
            out.append('<h3 class="chapter" id="vol-%d-ch-%d">%s</h3>' % (v, m, esc(ch["title"])))
            out.append('<ul class="sections">')
            for sec in ch["secs"]:
                num, title, src, pre = sec["num"], sec["title"], sec["src"], sec["pre"]
                if src is None:
                    inner = esc(title)
                elif pre:
                    inner = '<span class="src">%s</span> %s' % (esc(src), esc(title))
                else:
                    inner = '%s<span class="src">%s</span>' % (esc(title), esc(src))
                sec_id = "vol-%d-ch-%d-sec-%s" % (v, m, num.replace(".", "-"))
                if not sec["subs"]:
                    out.append('<li id="%s"><span class="sec-num">%s</span> %s</li>' % (sec_id, num, inner))
                    continue
                out.append('<li id="%s"><span class="sec-num">%s</span> %s' % (sec_id, num, inner))
                out.append('<ul class="subsections">')
                for sub in sec["subs"]:
                    snum, stitle, ssrc, spre = sub["num"], sub["title"], sub["src"], sub["pre"]
                    if ssrc is None:
                        sinner = esc(stitle)
                    elif spre:
                        sinner = '<span class="src">%s</span> %s' % (esc(ssrc), esc(stitle))
                    else:
                        sinner = '%s<span class="src">%s</span>' % (esc(stitle), esc(ssrc))
                    sid = "vol-%d-ch-%d-sec-%s-sub-%d" % (v, m, num.replace(".", "-"),
                                                          int(snum.rsplit(".", 1)[1]))
                    out.append('<li id="%s"><span class="sec-num">%s</span> %s</li>' % (sid, snum, sinner))
                out.append("</ul>")
                out.append("</li>")
            out.append("</ul>")
        out.append("</section>")
        out.append("")
    return "\n".join(out)


def render_toc_static(vols):
    """P3-2：无脚本静态目录（noscript 回退）——左栏卷+章、右栏全量节。
    标记与 assets/doc.js 动态版同 class，便于共用样式；不含需 JS 的折叠控件。
    2026-09-30：题面一律经 esc() 转义——此前直出原文，致 `AT&T` 等以裸 `&`
    输出（与内容区 `&amp;` 不一致，严格校验不通过），见 98 号文 §八·丙-1。
    2026-11-06（ADR-0020）：右栏节条目下嵌 <ul class="toc-sub-list"> 小节
    （锚与正文区一致）；无小节时保持单行原形（零态零漂移）。"""
    left = ['<ul class="toc-left-list">']
    right = []
    for v in vols:
        i = v["num"]
        left.append('<li class="toc-vol"><a href="#vol-%d" data-target="vol-%d">%s</a>'
                    % (i, i, esc(v["title"])))
        left.append('<ul class="toc-ch-list">')
        for ch in v["chapters"]:
            m = ch["num"]
            left.append('<li><a href="#vol-%d-ch-%d" data-target="vol-%d-ch-%d">%s</a></li>'
                        % (i, m, i, m, esc(ch["title"])))
            right.append('<div class="toc-sec-title">%s</div>' % esc(ch["title"]))
            right.append('<ul class="toc-sec-list">')
            for sec in ch["secs"]:
                num, title = sec["num"], sec["title"]
                sid = "vol-%d-ch-%d-sec-%s" % (i, m, num.replace(".", "-"))
                if not sec["subs"]:
                    right.append('<li><a href="#%s" data-target="%s"><span class="sec-num">%s</span> %s</a></li>'
                                 % (sid, sid, esc(num), esc(title)))
                    continue
                right.append('<li><a href="#%s" data-target="%s"><span class="sec-num">%s</span> %s</a>'
                             % (sid, sid, esc(num), esc(title)))
                right.append('<ul class="toc-sub-list">')
                for sub in sec["subs"]:
                    snum, stitle = sub["num"], sub["title"]
                    subid = "vol-%d-ch-%d-sec-%s-sub-%d" % (i, m, num.replace(".", "-"),
                                                            int(snum.rsplit(".", 1)[1]))
                    right.append('<li><a href="#%s" data-target="%s"><span class="sec-num">%s</span> %s</a></li>'
                                 % (subid, subid, esc(snum), esc(stitle)))
                right.append('</ul>')
                right.append('</li>')
            right.append('</ul>')
        left.append('</ul>')
        left.append('</li>')
    left.append('</ul>')
    return chr(10).join(left), chr(10).join(right)


def derive_has_part(vols):
    """P3-3：JSON-LD Book.hasPart —— 卷级 Chapter 节点（position/name）。
    2026-10-12（136 批）：name 经 plain() 去语言标记（JSON-LD 为纯文本语境，不得含 ⟦⟧）。"""
    import json as _json
    parts = [{"@type": "Chapter", "position": i, "name": plain(v["title"])}
             for i, v in enumerate(vols, 1)]
    return _json.dumps(parts, ensure_ascii=False, separators=(",", ":"))


def derive_metrics(vols):
    n_vol = len(vols)
    n_ch = sum(len(v["chapters"]) for v in vols)
    n_sec = sum(len(c["secs"]) for v in vols for c in v["chapters"])
    # 第四级小节总数（ADR-0020，2026-11-06）：计全部小节（含空骨架）；零态合法 0。
    # 小节行 @@ 注文不计入 N_SRC／N_PENDING（该二键口径仍为节级溯源注，与第九件对拍实现一致）。
    n_sub = sum(len(s["subs"]) for v in vols for c in v["chapters"] for s in c["secs"])
    n_bib = sum(1 for v in vols for c in v["chapters"] if "卷末书目述评" in c["title"])
    n_src = sum(1 for v in vols for c in v["chapters"] for s in c["secs"] if s["src"])
    n_pending = sum(1 for v in vols for c in v["chapters"]
                    for s in c["secs"]
                    if s["src"] and re.match(r"〔(?:待补|待重建)", s["src"]))
    # 2026-10-11 收紧：仅认**结构性待补声明**（注文以〔待补／〔待重建起首），
    #   不再匹配注文中部的引述。缘由：7.3 注引述镜像旧标注“待补（B3 深化）”被旧判据
    #   误计为 1，致未决项瓦片自 0 复活且无告警（131 批）。第九件 E4 以独立实现交叉核验。
    return {
        "N_VOL": n_vol, "N_CH": n_ch, "N_SEC": n_sec, "N_SUB": n_sub,
        "N_CH_MAIN": n_ch - n_bib, "N_CH_BIBLIO": n_bib,
        "N_SRC": n_src,
        "N_PENDING": n_pending,
        "TRIPLE": "%d 卷 %d 章 %d 节" % (n_vol, n_ch, n_sec),
        "QUAD": "%d 卷 %d 章 %d 节 %d 小节" % (n_vol, n_ch, n_sec, n_sub),
    }


# ── 装配 ────────────────────────────────────────────────────────────────
def data_uri(path, mime):
    """品牌资源 → data URI（保持单文件交付物；CSP 允许 data:）。"""
    return "data:%s;base64,%s" % (mime, base64.b64encode(path.read_bytes()).decode("ascii"))


def _escape_script_json(text):
    """`<script>` 内嵌 JSON 的 `</` 转义：防数据里的 `</script` 提前闭合元素。

    JSON 字符串中 `\\/` 与 `/` 等价（RFC 8259），故对 JSON 语义无损；只替换 `</`
    而不动其余 `/`，保持非结束标签的原文可读。JSON-LD 的 hasPart 卷名与 UI 文案
    都可能由数据注入，二者同口径（2026-11-28 补）。
    """
    return text.replace("</", "<\\/")


def assemble():
    tpl = read(TPL)
    # 非正文文案层（2026-09-30 立）：先替换 {{UI:<键>}}，再走度量替换，
    #   使文案内 {{TRIPLE}}／{{N_CH_MAIN}} 等派生值可解析（顺序不可颠倒）。
    _ui = json.loads(read(UI_STRINGS))
    _ui_flat = {k: v for k, v in _ui.items() if not k.startswith("_") and isinstance(v, str)}
    for _k, _v in _ui_flat.items():
        tpl = tpl.replace("{{UI:%s}}" % _k, _v)
    _left_ui = re.findall(r"\{\{UI:[^}]+\}\}", tpl)
    if _left_ui:
        sys.exit("模板存在未替换 UI 占位符：%s" % sorted(set(_left_ui)))
    vols = parse_outline(read(OUTLINE))
    met = derive_metrics(vols)
    met["HAS_PART"] = derive_has_part(vols)
    # 模板条件区块（2026-10-04 立）：`{{IF:<度量键>}}…{{ENDIF}}` 同行包裹；
    #   键值为 0 或缺省时整行剔除、为正时保留内层内容（行结构不变）。
    #   当前用途：未决项 N_PENDING＝0 时隐藏该指标瓦片（ykla 2026-10-04 令）。
    def _if_drop(m: re.Match) -> str:
        return (m.group(2) + "\n") if met.get(m.group(1)) else ""
    tpl, _n_if = re.subn(r"[ \t]*\{\{IF:(\w+)\}\}(.*?)\{\{ENDIF\}\}[ \t]*\n?", _if_drop, tpl, flags=re.S)
    _left_if = re.findall(r"\{\{(?:IF:|ENDIF)\}\}", tpl)
    if _left_if:
        sys.exit("模板存在未闭合或未替换的条件区块标记：%s" % sorted(set(_left_if)))
    body = render_outline(vols)
    _toc_l, _toc_r = render_toc_static(vols)

    catalog = _embed.load_catalog()
    content = {k: v for k, v in catalog.items() if k not in ("$schema", "version")}
    blob_body = _embed.encode_blob(_embed.serialize_content(content))
    sri = _embed.integrity_of(blob_body)

    schema = read(SCHEMA)
    for k, v in met.items():
        schema = schema.replace("{{%s}}" % k, str(v))
    for k, v in met.items():
        tpl = tpl.replace("{{%s}}" % k, str(v))

    # 运行时映射（供行为层 document.getElementById("ui-strings") 读取）：
    #   先把文案内的派生标记（{{TRIPLE}} 等）解析为实际值——该注入发生在度量替换之后，
    #   若不预先解析会残留 {{...}} 并触发末尾的「未替换占位符」守卫；仍余标记者剔除并示警。
    _ui_runtime, _ui_dropped = {}, []
    for _k, _v in _ui_flat.items():
        _vv = re.sub(r"\{\{(\w+)\}\}", lambda m: str(met.get(m.group(1), m.group(0))), _v)
        if "{{" in _vv:
            _ui_dropped.append(_k)
            continue
        _ui_runtime[_k] = _vv
    if _ui_dropped:
        print("INFO：运行时映射剔除含未解析标记的键：%s" % sorted(_ui_dropped))

    subs = {
        "THEME_JS": read(THEME_JS).strip("\n"),
        "CSS_FORMAT": read(DOC_CSS).strip("\n"),
        "CSS_MODERN": read(MODERN_CSS).strip("\n"),
        # JSON-LD 与 UI_JSON 同属 <script> 内嵌 JSON：hasPart 的卷名由数据注入，
        # 含 "</" 时会提前闭合 script 元素，故与 UI_JSON 同口径转义为 "<\/"（2026-11-28）。
        "JSONLD": _escape_script_json(schema.strip("\n")),
        "TOC_STATIC_LEFT": _toc_l,
        "TOC_STATIC_RIGHT": _toc_r,
        "OUTLINE": body,
        "BLOB": blob_body,
        "SRI": sri,
        "JS_BEHAVIOR": behavior_source().strip("\n"),
        "LOGO": data_uri(BRAND_LOGO, "image/svg+xml"),
        "FAVICON": data_uri(BRAND_FAVICON, "image/x-icon"),
        "TOUCH_ICON": data_uri(BRAND_TOUCH, "image/png"),
        # 非正文文案层 → 行为层运行时映射（同一真相源；"</" 须转义为 "<\/"）
        "UI_JSON": _escape_script_json(
            json.dumps(_ui_runtime, ensure_ascii=False, separators=(",", ":"))),
    }
    for k, v in subs.items():
        if ("{{%s}}" % k) not in tpl:
            sys.exit("模板缺少占位符 {{%s}}" % k)
        tpl = tpl.replace("{{%s}}" % k, v)
    left = re.findall(r"\{\{[A-Z_]+\}\}", tpl)
    if left:
        sys.exit("模板存在未替换占位符：%s" % sorted(set(left)))
    # 首尾规范化（2026-09-18 版式整治）：DOCTYPE 前不留空行；结尾恰一个换行
    tpl = tpl.lstrip("\n")
    tpl = tpl.rstrip("\n") + "\n"
    return tpl


def _blob_canon(text):
    """内嵌数据块归一：按解压后的载荷比对，不比压缩流字节与标签属性。

    缘由（2026-11-19 CI 实跑实测）：gzip 输出随 zlib 实现／版本漂移——本机 Python 3.15 为
    zlib-ng，CI Python 3.14 为 zlib，同一输入产出的压缩字节不同（gzip 头 mtime 已固定为 0，
    非时间戳问题）。随压缩流漂移的不止块体本身，还有标签上的 `data-integrity` SRI——
    它按去空白 base64 的 SHA-256 计算，压缩流一变 SRI 即变。故归一必须把开标签属性
    一并剥去，只保留“载荷指纹”；逐字节比对会让 --check 在任何跨环境的克隆上恒红，
    而判据本意是“装配产物是否与内容源同步”，落点应是解压载荷。载荷相同则
    渲染行为完全相同（SRI 是各环境对自家压缩流的自洽校验，页面装载器按本环境重算）。
    """
    def _sub(m):
        body = "".join(m.group(2).split())
        try:
            raw = gzip.decompress(base64.b64decode(body))
        except Exception:
            return "<BLOB-UNDECODABLE>"
        return ("<script type=application/gzip+base64 id=opt-data-blob>"
                "<PAYLOAD sha256=%s bytes=%d></script>"
                % (hashlib.sha256(raw).hexdigest(), len(raw)))
    return _embed.BLOB_RE.sub(_sub, text)


def cmd_check():
    disk = read(INDEX)
    built = assemble()
    if disk == built:
        print("装配产物与磁盘 index.html 一致：✅ 无漂移")
        return 0
    if _blob_canon(disk) == _blob_canon(built):
        print("装配产物与磁盘 index.html 一致：✅ 无漂移"
              "（内嵌数据块按解压载荷比对——压缩流随 zlib 实现版本漂移，不参与比对）")
        return 0
    d, b = disk.split("\n"), built.split("\n")
    print("装配产物与磁盘 index.html 不一致：❌ 漂移（%d 行 vs %d 行）" % (len(d), len(b)))
    shown = 0
    for i in range(max(len(d), len(b))):
        x = d[i] if i < len(d) else "<缺行>"
        y = b[i] if i < len(b) else "<缺行>"
        if x != y:
            print("  首差 行 %d：\n    磁盘 %r\n    装配 %r" % (i + 1, x[:110], y[:110]))
            shown += 1
            if shown >= 3:
                break
    print("  （运行 python assemble_index.py 重新装配）")
    return 1


def cmd_selftest():
    """非空自检：数据块归一三例＋JSON-LD／UI 文案的 `</` 转义正负路径三例。"""
    payload = b'{"persons":[1,2,3],"refs":{"1":"x"},"revs":[]}'
    low, high = gzip.compress(payload, 9, mtime=0), gzip.compress(payload, 1, mtime=0)
    other = gzip.compress(payload.replace(b"1,2,3", b"1,2,4"), 9, mtime=0)

    def sri(b):
        """模拟 sync_integrity：SRI 按去空白 base64 的 SHA-256（压缩流一变即变）。"""
        b64 = base64.b64encode(b).decode()
        import hashlib as _h
        return "sha256-" + base64.b64encode(_h.sha256(b64.encode()).digest()).decode()

    def wrap(b):
        s = base64.b64encode(b).decode()
        body = "\n".join(s[i:i + 76] for i in range(0, len(s), 76))
        return ('<script type="application/gzip+base64" id="opt-data-blob" nonce="N" '
                'data-integrity="%s">\n%s\n</script>' % (sri(b), body))

    cases = [
        ("同载荷异压缩流判同（zlib 版本漂移免疫，含 SRI 属性随流漂移）",
         _blob_canon(wrap(low)) == _blob_canon(wrap(high))),
        ("异载荷判不同（真漂移照拦）", _blob_canon(wrap(low)) != _blob_canon(wrap(other))),
        ("未含数据块文本原样返回", _blob_canon("abc") == "abc"),
    ]
    # JSON-LD／UI 文案的 `</` 转义：正路径（普通 JSON 不动）＋负路径（载荷里的
    # `</script>` 必须变成 `<\/script>`，迷你 script 块只剩 1 个真实结束标签）。
    inject = '{"hasPart":[{"name":"x</script><img src=x onerror=alert(1)>"}]}'
    escaped = _escape_script_json(inject)
    block = '<script type="application/ld+json">%s</script>' % escaped
    cases += [
        ("JSON-LD：</script> 转义为 <\\/script>（载荷不再含结束标签）",
         "<\\/script>" in escaped and "</script>" not in escaped),
        ("JSON-LD：普通 JSON 原样（无 </ 时不改写）",
         _escape_script_json('{"a":"b/c"}') == '{"a":"b/c"}'),
        ("JSON-LD：迷你 script 块只保留 1 个真实 </script>",
         block.count("</script>") == 1),
    ]
    bad = [c for c in cases if not c[1]]
    for label, ok in cases:
        print("  [%s] %s" % ("PASS" if ok else "FAIL", label))
    print("  selftest：%d 例，未达预期 %d 例" % (len(cases), len(bad)))
    return 0 if not bad else 1


def main():
    ap = argparse.ArgumentParser(description="05-卷册大纲/目录装配器（四层解耦）")
    ap.add_argument("--check", action="store_true", help="漂移检测（重装到内存与磁盘比对）")
    ap.add_argument("--selftest", action="store_true", help="数据块归一判据的非空自检")
    args = ap.parse_args()
    if args.selftest:
        return cmd_selftest()
    global CHECK_MODE
    CHECK_MODE = args.check
    if args.check:
        return cmd_check()
    built = assemble()
    old = read(INDEX)
    if built == old:
        print("assemble：无变更（幂等）")
    else:
        write(INDEX, built)
        _old_n, _new_n = len(old.encode("utf-8")), len(built.encode("utf-8"))
        print("assemble：已装配 %d → %d 字节" % (_old_n, _new_n))
        # O17 单体膨胀守卫（2026-09-27 补入）：产物字节较上一版增幅 >5% 时告警。
        # 单体性由第九件门禁硬校验（零外链／SRI／内嵌字体），但膨胀失控无护栏；
        # 本项**只告警不 FAIL**（不改变退出码）——正常增删章节约在千分之几量级，
        # 越过 5% 通常是内嵌资源被整块替换或装配源被重复注入。
        if _old_n and _new_n > _old_n * 1.20:
            print("  ⚠ 单体膨胀告警：增幅 %.1f%%（%d → %d 字节，阈值 20 个百分点；2026-09-29 由 5 上调：P3-2 无脚本静态目录为有意增体量）"
                  % ((_new_n / _old_n - 1) * 100, _old_n, _new_n))
    vols = parse_outline(read(OUTLINE))
    met = derive_metrics(vols)
    print("口径（由内容源派生）：%s" % met["QUAD"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
