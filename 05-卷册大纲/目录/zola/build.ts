#!/usr/bin/env bun
/**
 * librebsd-outline2zola — 把《给我自由——一部 BSD 的历史》的卷册大纲转换为
 * 使用 zola-vitepress-theme 的 Zola 站点。
 *
 * 数据源（只读）：
 *   05-卷册大纲/目录/data/outline.txt        显示真值：四级题名、节／卷注、卷导言
 *   05-卷册大纲/第NN卷-…/第M章-…/A.B-…/     卷树：每小节一个 Markdown 文件
 *   05-卷册大纲/目录/assets/                 站点图标（logo、favicon、apple-touch-icon）
 *
 * 产物：
 *   content/_index.md                        首页：全书指标＋75 卷卷目
 *   content/vNN/_index.md                    卷页：卷导言、定位注、章目
 *   content/vNN/cMM/_index.md                章页：节标题（装配页锚）＋小节链接
 *   content/vNN/cMM/A-B-C.md                 小节页：树件正文原样
 *   toc.json                                 首页／根侧栏（75 卷）
 *   toc.doc.vNN.json                         卷页侧栏（章目）
 *   toc.doc.vNN.cMM.json                     章页与小节页侧栏（本章节／小节）
 *   themes/zola-vitepress-theme/             主题副本（模板、Sass、静态资源）
 *   static/                                  站点图标与构建期附加资源
 *
 * 用法：
 *   bun run 05-卷册大纲/目录/zola/build.ts \
 *     --out /tmp/librebsd-site \
 *     --theme D:/zola-vitepress-theme/zola-vitepress-theme \
 *     --base-url https://docs.bsdcn.org/librebsd
 *
 * 可选：--limit-vol N 只生成前 N 卷（本地试构建用）。
 */
import fs from "node:fs";
import path from "node:path";

type SubNode = { num: string; title: string; notes: string[] };
type SecNode = { num: string; title: string; notes: string[]; subs: SubNode[] };
type ChNode = { no: number; title: string; secs: SecNode[] };
type VolNode = { no: number; title: string; intro: string[]; posnotes: string[]; chs: ChNode[] };

const HERE = import.meta.dir;
const CATALOG = path.resolve(HERE, "..");
const OUTLINE_ROOT = path.resolve(CATALOG, "..");
const REPO_ROOT = path.resolve(OUTLINE_ROOT, "..");
const OUTLINE_PATH = path.join(CATALOG, "data", "outline.txt");
const ASSETS = path.join(CATALOG, "assets");

function fail(msg: string): never {
  console.error(`[outline2zola] ${msg}`);
  process.exit(1);
}

function arg(name: string): string | undefined {
  const i = process.argv.indexOf(`--${name}`);
  return i >= 0 ? process.argv[i + 1] : undefined;
}

const outDir = arg("out");
const themeDir = arg("theme");
const baseUrlRaw = arg("base-url");
const limitVol = Number(arg("limit-vol") ?? "0");
if (!outDir) fail("缺少 --out");
if (!themeDir) fail("缺少 --theme");
if (!baseUrlRaw) fail("缺少 --base-url");
const baseUrl = baseUrlRaw.replace(/\/+$/, "");

if (!fs.existsSync(path.join(themeDir, "theme.toml"))) fail(`主题目录无效：${themeDir}`);
if (!fs.existsSync(OUTLINE_PATH)) fail(`缺少 outline.txt：${OUTLINE_PATH}`);

// 输出目录会被整体清空：拒绝仓库根、大纲根与目录根，避免误传参数删源。
const outAbs = path.resolve(outDir);
const protectedDirs = [REPO_ROOT, OUTLINE_ROOT, CATALOG].map((p) => path.resolve(p));
if (protectedDirs.includes(outAbs) || outAbs === path.parse(outAbs).root) {
  fail(`拒绝把输出目录设为 ${outAbs}`);
}

/* -------------------------------------------------------------------------- */
/* outline.txt 解析（与目录页 source.ts 同判据）                                 */
/* -------------------------------------------------------------------------- */

const CN_DIGITS: Record<string, number> = { 零: 0, 一: 1, 二: 2, 三: 3, 四: 4, 五: 5, 六: 6, 七: 7, 八: 8, 九: 9 };

function cnToNum(s: string): number {
  if (/^\d+$/.test(s)) return Number(s);
  if (s === "十") return 10;
  if (s.includes("十")) {
    const [a, b] = s.split("十");
    return (a ? CN_DIGITS[a] ?? 1 : 1) * 10 + (b ? CN_DIGITS[b] ?? 0 : 0);
  }
  if (s.includes("百")) {
    const [a, rest] = s.split("百");
    return (CN_DIGITS[a] ?? 1) * 100 + (rest ? cnToNum(rest.startsWith("零") ? rest.slice(1) : rest) : 0);
  }
  return CN_DIGITS[s] ?? 0;
}

function noteGroups(tail: string): string[] {
  const out: string[] = [];
  const re = /〔[^〕]*〕/g;
  for (const m of tail.matchAll(re)) out.push(m[0]);
  const rest = tail.replace(re, "").trim();
  if (rest) out.push(rest);
  return out;
}

function parseOutline(text: string): VolNode[] {
  const vols: VolNode[] = [];
  let vol: VolNode | null = null;
  let ch: ChNode | null = null;
  let sec: SecNode | null = null;
  let mode: "none" | "intro" | "posnote" = "none";
  const flushSec = () => { if (sec && ch) ch.secs.push(sec); sec = null; };
  const flushCh = () => { flushSec(); if (ch && vol) vol.chs.push(ch); ch = null; };
  const flushVol = () => { flushCh(); if (vol) vols.push(vol); vol = null; mode = "none"; };

  for (const raw of text.split("\n")) {
    const line = raw.replace(/\s+$/, "");
    if (!line.trim()) continue;
    if (line.startsWith("# ")) {
      flushVol();
      const body = line.slice(2).trim();
      const m = body.match(/^第([一二三四五六七八九十百零\d]+)卷\s+(.*)$/);
      vol = { no: m ? cnToNum(m[1]) : vols.length + 1, title: (m ? m[2] : body).trim(), intro: [], posnotes: [], chs: [] };
      mode = "intro";
      continue;
    }
    if (line.startsWith("## ")) {
      flushCh();
      mode = "none";
      const body = line.slice(3).trim();
      const m = body.match(/^第\s*(\d+)\s*章\s+(.*)$/);
      ch = { no: m ? Number(m[1]) : (vol?.chs.length ?? 0) + 1, title: (m ? m[2] : body).trim(), secs: [] };
      continue;
    }
    let m = line.match(/^- (\d+(?:\.\d+)+)(?:\s+(.*))?$/);
    if (m && !line.startsWith("  - ")) {
      flushSec();
      mode = "none";
      const rest = (m[2] ?? "").trim();
      const [title, noteTail] = rest.split("@@");
      sec = { num: m[1], title: (title ?? "").trim(), notes: noteTail ? noteGroups(noteTail) : [], subs: [] };
      continue;
    }
    m = line.match(/^  - (\d+(?:\.\d+)+)(?:\s+(.*))?$/);
    if (m) {
      mode = "none";
      const rest = (m[2] ?? "").trim();
      const [title, noteTail] = rest.split("@@");
      sec?.subs.push({ num: m[1], title: (title ?? "").trim(), notes: noteTail ? noteGroups(noteTail) : [] });
      continue;
    }
    if (line.startsWith("> ")) { vol?.intro.push(line.slice(2).trim()); mode = "intro"; continue; }
    if (line.startsWith("! ")) { vol?.posnotes.push(line.slice(2).trim()); mode = "posnote"; continue; }
    if (mode === "intro" && vol) { vol.intro.push(line.trim()); continue; }
    if (mode === "posnote" && vol) { vol.posnotes.push(line.trim()); continue; }
  }
  flushVol();
  return vols;
}

const outline = parseOutline(fs.readFileSync(OUTLINE_PATH, "utf8"));
if (outline.length === 0) fail("outline.txt 未解析出任何卷");
const selected = limitVol > 0 ? outline.filter((v) => v.no <= limitVol) : outline;
if (selected.length === 0) fail(`--limit-vol ${limitVol} 没有匹配的卷`);

/* -------------------------------------------------------------------------- */
/* 树件读取与 Markdown 预处理                                                    */
/* -------------------------------------------------------------------------- */

/** YAML frontmatter：只取 thesis／status；支持 `|`／`|-` 块。 */
function parseFrontmatter(text: string): { fm: Record<string, string>; body: string } {
  const lines = text.split("\n");
  if (lines[0]?.replace(/^\uFEFF/, "").trim() !== "---") return { fm: {}, body: text };
  let i = 1;
  const fm: Record<string, string> = {};
  while (i < lines.length && lines[i].trim() !== "---") {
    const m = lines[i].match(/^([A-Za-z_]+):\s*(.*)$/);
    if (!m) { i++; continue; }
    const key = m[1];
    let val = m[2];
    if (val === "|" || val === "|-" || val === ">" || val === ">-") {
      const buf: string[] = [];
      i++;
      while (i < lines.length && (lines[i].startsWith("  ") || lines[i].trim() === "")) {
        if (lines[i].trim() === "") {
          if (buf.length && buf[buf.length - 1] !== "") buf.push("");
        } else buf.push(lines[i].trim());
        i++;
      }
      fm[key] = buf.join("\n").trim();
      continue;
    }
    if ((val.startsWith('"') && val.endsWith('"')) || (val.startsWith("'") && val.endsWith("'"))) val = val.slice(1, -1);
    fm[key] = val.trim();
    i++;
  }
  return { fm, body: lines.slice(i + 1).join("\n") };
}

/**
 * 正文里的非标签尖括号转义（与目录页 subpages.ts 同判据）：只放行 HTML 注释、
 * http(s)／mailto 自动链接与邮箱自动链接，其余 `<` 转成 `&lt;`，页面仍显示 `<…>`。
 * 行内代码与围栏代码块逐字保真。
 */
function escapeStrayAngles(s: string): string {
  return s
    .split(/(```[\s\S]*?```|`[^`\n]*`)/g)
    .map((seg, i) => (i % 2 === 1 ? seg : escapeAnglesInText(seg)))
    .join("");
}

function escapeAnglesInText(s: string): string {
  let out = "";
  for (let i = 0; i < s.length; i++) {
    const ch = s[i];
    if (ch !== "<") { out += ch; continue; }
    const rest = s.slice(i);
    if (rest.startsWith("<!--")) { out += "<"; continue; }
    const m = rest.match(/^<[^\s<>]*>/);
    if (m) {
      const inner = m[0].slice(1, -1);
      if (/^(https?:\/\/|mailto:)/i.test(inner) || /^[^\s<>]+@[^\s<>]+$/.test(inner)) {
        out += m[0];
        i += m[0].length - 1;
        continue;
      }
    }
    out += "&lt;";
  }
  return out;
}

/** ⟦en:X⟧ → X（纯文本题名；主题标题不做语言分段）。 */
function plainTitle(t: string): string {
  return t.replace(/⟦en:([^⟧]*)⟧/g, "$1").trim();
}

function tomlString(s: string): string {
  return JSON.stringify(s);
}

function oneLine(s: string, max = 180): string {
  const t = s.replace(/\s+/g, " ").trim();
  return t.length > max ? `${t.slice(0, max - 1)}…` : t;
}

function escapeMdInline(s: string): string {
  return s.replace(/([\\`*_[\]<>|#])/g, "\\$1");
}

function noteLine(notes: string[]): string {
  return notes.map((n) => n.trim()).filter(Boolean).join(" ");
}

/* -------------------------------------------------------------------------- */
/* 目录扫描：卷号、章号、节号、小节文件号 → 磁盘名                                */
/* -------------------------------------------------------------------------- */

const pad2 = (n: number) => String(n).padStart(2, "0");

const volDirs = fs.readdirSync(OUTLINE_ROOT).filter((n) => /^第\d+卷/.test(n));
const volDirByNo = new Map<number, string>();
for (const d of volDirs) {
  const no = Number(d.match(/^第(\d+)卷/)![1]);
  volDirByNo.set(no, d);
}

type ChapterSource = {
  chDir: string;
  secDirByNum: Map<string, string>;
  subFileByNum: Map<string, string>;
};
type VolumeSource = { volDir: string; chapters: Map<number, ChapterSource> };

function scanVolume(vol: VolNode): VolumeSource {
  const volDir = volDirByNo.get(vol.no);
  if (!volDir) fail(`缺少卷目录 V${vol.no}`);
  const volPath = path.join(OUTLINE_ROOT, volDir);
  const chDirByNo = new Map<number, string>();
  for (const d of fs.readdirSync(volPath)) {
    const m = d.match(/^第(\d+)章/);
    if (m) chDirByNo.set(Number(m[1]), d);
  }
  const chapters = new Map<number, ChapterSource>();
  for (const ch of vol.chs) {
    const chDir = chDirByNo.get(ch.no);
    if (!chDir) fail(`缺少章目录 V${vol.no} C${ch.no}`);
    const chPath = path.join(volPath, chDir);
    const secDirByNum = new Map<string, string>();
    for (const d of fs.readdirSync(chPath)) {
      const m = d.match(/^(\d+\.\d+)-/);
      if (m) secDirByNum.set(m[1], d);
    }
    const subFileByNum = new Map<string, string>();
    for (const sec of ch.secs) {
      const secDir = secDirByNum.get(sec.num);
      if (!secDir) fail(`缺少节目录 V${vol.no} C${ch.no} S${sec.num}`);
      const secPath = path.join(chPath, secDir);
      const files = new Map<string, string>();
      for (const f of fs.readdirSync(secPath)) {
        const m = f.match(/^(\d+\.\d+\.\d+)-.*\.md$/);
        if (m) files.set(m[1], f);
      }
      for (const sub of sec.subs) {
        const f = files.get(sub.num);
        if (!f) fail(`缺少小节文件 V${vol.no} ${sub.num}`);
        subFileByNum.set(sub.num, path.join(secPath, f));
      }
    }
    chapters.set(ch.no, { chDir, secDirByNum, subFileByNum });
  }
  return { volDir, chapters };
}

/* -------------------------------------------------------------------------- */
/* 产物写入                                                                     */
/* -------------------------------------------------------------------------- */

function write(rel: string, text: string) {
  const abs = path.join(outDir, rel);
  fs.mkdirSync(path.dirname(abs), { recursive: true });
  fs.writeFileSync(abs, text);
}

function copyDirFiltered(src: string, dest: string, skip: Set<string>) {
  fs.mkdirSync(dest, { recursive: true });
  for (const entry of fs.readdirSync(src, { withFileTypes: true })) {
    if (skip.has(entry.name)) continue;
    const s = path.join(src, entry.name);
    const d = path.join(dest, entry.name);
    if (entry.isDirectory()) copyDirFiltered(s, d, skip);
    else if (entry.isFile()) fs.copyFileSync(s, d);
  }
}

fs.rmSync(outDir, { recursive: true, force: true });
fs.mkdirSync(outDir, { recursive: true });

// 主题副本：只要运行期需要的文件。
const themeDest = path.join(outDir, "themes", "zola-vitepress-theme");
copyDirFiltered(themeDir, themeDest, new Set([
  ".git", ".github", ".cache", "node_modules", "demo", "docs", "tools", "bin",
  "content", "presets", "schema", "package.json", "bun.lock", "pagefind.yml", "build.ts"
]));
for (const f of ["theme.toml", "LICENSE", "THIRD-PARTY-NOTICES.md", "README.md"]) {
  const p = path.join(themeDir, f);
  if (fs.existsSync(p)) fs.copyFileSync(p, path.join(themeDest, f));
}

// 站点图标
fs.mkdirSync(path.join(outDir, "static"), { recursive: true });
for (const f of ["logo.svg", "favicon.ico", "apple-touch-icon.png"]) {
  const p = path.join(ASSETS, f);
  if (fs.existsSync(p)) fs.copyFileSync(p, path.join(outDir, "static", f));
}

// 首页卷目表：卷题列占满剩余宽度，统计列固定窄列。只作用于根页（类名 __index）。
write("static/css/librebsd.css", `/* 首页卷目表：卷题左对齐，章／节／小节计数固定窄列。 */
.vp-doc.__index table {
  display: table;
  width: 100%;
  table-layout: fixed;
}
.vp-doc.__index table th:first-child,
.vp-doc.__index table td:first-child {
  text-align: left;
}
.vp-doc.__index table th:not(:first-child),
.vp-doc.__index table td:not(:first-child) {
  width: 6rem;
  text-align: center;
}

/* 全书书名较长：桌面端顶栏标题按内容宽度展开，不按侧栏列宽截断。 */
@media (min-width: 60rem) {
  .VPNavBar.has-sidebar > .wrapper > .container > .title {
    min-width: 0;
    max-width: none;
  }
  .VPNavBarTitle.has-sidebar {
    max-width: none;
  }
}

/* 左栏对齐 book.bsdcn.org：滚动条隐藏，桌面端从顶栏下沿开始。 */
.VPSidebar {
  scrollbar-width: none;
}
.VPSidebar::-webkit-scrollbar {
  display: none;
}
@media (min-width: 60rem) {
  .VPSidebar {
    top: var(--vp-nav-height);
    bottom: auto;
    height: calc(100vh - var(--vp-nav-height));
    padding-top: 2rem;
  }
  .VPSidebar > .curtain {
    display: none;
  }
}
`);

// zola.toml
const zolaToml = `base_url = ${tomlString(baseUrl)}
title = "给我自由——一部 BSD 的历史"
description = "《给我自由——一部 BSD 的历史》卷章节目录与小节正文"
default_language = "zh-CN"
theme = "zola-vitepress-theme"
compile_sass = true
minify_html = true
build_search_index = false
generate_feeds = true
feed_filenames = ["feed.xml"]
feed_limit = 20
generate_sitemap = true
generate_robots_txt = true
skip_content_templating = ["**/*.md"]

[slugify]
paths = "safe"
taxonomies = "on"
anchors = "on"

[markdown]
smart_punctuation = false
bottom_footnotes = true
lazy_async_image = false
github_alerts = true
insert_anchor_links = "right"
external_links_target_blank = true
external_links_no_referrer = true
external_links_external = false

[markdown.highlighting]
style = "inline"
light_theme = "github-light"
dark_theme = "github-dark"
error_on_missing_language = false
data_attr_position = "pre"
add_color_scheme = false

[link_checker]
internal_level = "error"

[extra]
site_title = "给我自由——一部 BSD 的历史"
show_site_title = true
logo = "logo.svg"
logo_dark = ""
logo_alt = "《给我自由——一部 BSD 的历史》"
logo_link = "/"
logo_width = 28
logo_height = 28
favicon = "favicon.ico"
og_image = ""
og_locale = "zh_CN"
custom_css = "css/librebsd.css"
feed_url = ${tomlString(`${baseUrl}/feed.rss`)}

nav = [
  { text = "GitHub", link = "https://github.com/FreeBSD-Ask/librebsd" }
]
social_links = [
  { icon = "rss", link = "/feed.rss", label = "RSS" },
  { icon = "github", link = "https://github.com/FreeBSD-Ask/librebsd", label = "GitHub" }
]
outline_level = "deep"
sidebar_menu_label = "目录"
edit_link_pattern = "https://github.com/FreeBSD-Ask/librebsd/edit/main/:path"
pagefind = true
`;
write("zola.toml", zolaToml);

// build.sh（CI 与本地共用）
write("build.sh", `#!/bin/sh
# 由 build.ts 生成：zola 构建 → feed.rss 别名 → Pagefind 索引。
set -eu
zola build "$@"
if [ -f public/feed.xml ]; then cp public/feed.xml public/feed.rss; fi
pagefind --site public
`);

/* -------------------------------------------------------------------------- */
/* 内容与侧栏                                                                   */
/* -------------------------------------------------------------------------- */

let totalChs = 0;
let totalSecs = 0;
let totalSubs = 0;
const volumeRows: string[] = [];
const rootItems: Array<Record<string, unknown>> = [];
const rootKeys: string[] = [];

/** 全书写序（小节页上一页／下一页；与 outline.txt 顺序一致）。 */
type PageRef = { key: string; title: string; path: string };
const pageOrder: PageRef[] = [];
for (const vol of selected) {
  for (const ch of vol.chs) {
    for (const sec of ch.secs) {
      for (const sub of sec.subs) {
        const slug = sub.num.replace(/\./g, "-");
        pageOrder.push({
          key: `${vol.no}/${sub.num}`,
          title: `${sub.num} ${plainTitle(sub.title)}`,
          path: `@/v${pad2(vol.no)}/c${pad2(ch.no)}/${slug}.md`
        });
      }
    }
  }
}
const pageOrderIndex = new Map(pageOrder.map((p, i) => [p.key, i]));

for (const vol of selected) {
  const src = scanVolume(vol);
  const vSeg = `v${pad2(vol.no)}`;
  const volTitle = `第 ${vol.no} 卷 ${plainTitle(vol.title)}`;
  const chCount = vol.chs.length;
  const secCount = vol.chs.reduce((a, c) => a + c.secs.length, 0);
  const subCount = vol.chs.reduce((a, c) => a + c.secs.reduce((x, s) => x + s.subs.length, 0), 0);
  totalChs += chCount;
  totalSecs += secCount;
  totalSubs += subCount;

  // 卷页
  const volBody: string[] = [`# ${escapeMdInline(volTitle)} {#vol-${vol.no}}`, ""];
  for (const line of vol.intro) volBody.push(`> ${line}`);
  if (vol.intro.length) volBody.push("");
  for (const line of vol.posnotes) volBody.push(`> ${line}`);
  if (vol.posnotes.length) volBody.push("");
  volBody.push(`本卷共 ${chCount} 章／${secCount} 节／${subCount} 小节。`, "");
  volBody.push("## 章目", "");
  const volChapterItems: Array<Record<string, unknown>> = [];
  const volKeys: string[] = [vSeg];
  for (const ch of vol.chs) {
    const cSeg = `${vSeg}/c${pad2(ch.no)}`;
    const chTitle = `第 ${ch.no} 章 ${plainTitle(ch.title)}`;
    // 卷页一次列全本章的节与子节，读者不必逐章点进去再找条目。
    volBody.push(`### [${escapeMdInline(chTitle)}](@/${cSeg}/_index.md) {#vol-${vol.no}-ch-${ch.no}}`, "");
    const chKeys = [cSeg];
    for (const sec of ch.secs) {
      const secSlug = sec.num.replace(/\./g, "-");
      const secAnchor = `vol-${vol.no}-ch-${ch.no}-sec-${secSlug}`;
      volBody.push(`- **[${escapeMdInline(`${sec.num} ${plainTitle(sec.title)}`)}](@/${cSeg}/_index.md#${secAnchor})**`);
      for (const sub of sec.subs) {
        const slug = sub.num.replace(/\./g, "-");
        volBody.push(`  - [${escapeMdInline(`${sub.num} ${plainTitle(sub.title)}`)}](@/${cSeg}/${slug}.md)`);
        chKeys.push(`${cSeg}/${slug}`);
      }
    }
    if (ch.secs.length) volBody.push("");
    volKeys.push(...chKeys);
    volChapterItems.push({
      title: chTitle,
      path: `@/${cSeg}/_index.md`,
      key: cSeg,
      keys: chKeys,
      children: []
    });
  }
  write(`content/${vSeg}/_index.md`, `+++
title = ${tomlString(volTitle)}
description = ${tomlString(`《给我自由——一部 BSD 的历史》${volTitle}，共 ${chCount} 章／${secCount} 节／${subCount} 小节。`)}
weight = ${vol.no}
sort_by = "weight"
[extra]
nav_key = ${tomlString(vSeg)}
edit_path = ${tomlString(`05-卷册大纲/${src.volDir}/00-总览.md`)}
+++

${volBody.join("\n").trimEnd()}
`);

  write(`toc.doc.${vSeg}.json`, `${JSON.stringify({
    groups: [{
      title: volTitle,
      keys: volKeys,
      items: volChapterItems
    }]
  }, null, 2)}\n`);

  // 章页与小节页
  for (const ch of vol.chs) {
    const chapter = src.chapters.get(ch.no)!;
    const cSeg = `${vSeg}/c${pad2(ch.no)}`;
    const chTitle = `第 ${ch.no} 章 ${plainTitle(ch.title)}`;
    const chSubCount = ch.secs.reduce((a, s) => a + s.subs.length, 0);
    const chBody: string[] = [`# ${escapeMdInline(chTitle)} {#vol-${vol.no}-ch-${ch.no}}`, ""];
    const chTocItems: Array<Record<string, unknown>> = [{
      title: "本章目录",
      path: `@/${cSeg}/_index.md`,
      key: cSeg,
      keys: [cSeg],
      children: []
    }];
    const chTocKeys: string[] = [cSeg];
    let pageWeight = 0;
    for (const sec of ch.secs) {
      const secAnchor = `vol-${vol.no}-ch-${ch.no}-sec-${sec.num.replace(/\./g, "-")}`;
      chBody.push(`## ${escapeMdInline(`${sec.num} ${plainTitle(sec.title)}`)} {#${secAnchor}}`, "");
      const notes = noteLine(sec.notes);
      if (notes) chBody.push(`> ${notes}`, "");
      const secSubKeys: string[] = [];
      for (const sub of sec.subs) {
        const slug = sub.num.replace(/\./g, "-");
        secSubKeys.push(`${cSeg}/${slug}`);
        const subTitle = `${sub.num} ${plainTitle(sub.title)}`;
        const subNotes = noteLine(sub.notes);
        chBody.push(`- [${escapeMdInline(subTitle)}](@/${cSeg}/${slug}.md)${subNotes ? ` ${subNotes}` : ""}`);
      }
      if (sec.subs.length) chBody.push("");
      chTocKeys.push(...secSubKeys);
      chTocItems.push({
        title: `${sec.num} ${plainTitle(sec.title)}`,
        keys: secSubKeys,
        children: sec.subs.map((sub) => ({
          title: `${sub.num} ${plainTitle(sub.title)}`,
          path: `@/${cSeg}/${sub.num.replace(/\./g, "-")}.md`,
          key: `${cSeg}/${sub.num.replace(/\./g, "-")}`,
          keys: [`${cSeg}/${sub.num.replace(/\./g, "-")}`],
          children: []
        }))
      });
    }
    write(`content/${cSeg}/_index.md`, `+++
title = ${tomlString(chTitle)}
description = ${tomlString(`${chTitle}，共 ${ch.secs.length} 节／${chSubCount} 小节。`)}
weight = ${ch.no}
sort_by = "weight"
[extra]
nav_key = ${tomlString(cSeg)}
+++

${chBody.join("\n").trimEnd()}
`);

    write(`toc.doc.${vSeg}.${`c${pad2(ch.no)}`}.json`, `${JSON.stringify({
      groups: [{
        title: chTitle,
        keys: chTocKeys,
        items: chTocItems
      }]
    }, null, 2)}\n`);

    for (const sec of ch.secs) {
      const secSlug = sec.num.replace(/\./g, "-");
      const secTocKey = `${cSeg}.${secSlug}`;
      const secTocItems: Array<Record<string, unknown>> = [{
        title: "本章目录",
        path: `@/${cSeg}/_index.md`,
        key: cSeg,
        keys: [cSeg],
        children: []
      }];
      const secTocKeys: string[] = [];
      for (const sub of sec.subs) {
        const slug = sub.num.replace(/\./g, "-");
        secTocKeys.push(`${cSeg}/${slug}`);
        secTocItems.push({
          title: `${sub.num} ${plainTitle(sub.title)}`,
          path: `@/${cSeg}/${slug}.md`,
          key: `${cSeg}/${slug}`,
          keys: [`${cSeg}/${slug}`],
          children: []
        });
      }
      write(`toc.doc.${secTocKey}.json`, `${JSON.stringify({
        groups: [{
          title: `${sec.num} ${plainTitle(sec.title)}`,
          keys: secTocKeys,
          items: secTocItems
        }]
      }, null, 2)}\n`);

      for (const sub of sec.subs) {
        pageWeight++;
        const slug = sub.num.replace(/\./g, "-");
        const srcFile = chapter.subFileByNum.get(sub.num)!;
        const raw = fs.readFileSync(srcFile, "utf8");
        const { fm, body } = parseFrontmatter(raw);
        let text = escapeStrayAngles(body.replace(/^\uFEFF/, "").replace(/^\s*\n+/, "").trimEnd());
        if (!/^\s*#\s/.test(text)) {
          text = `# ${escapeMdInline(`${sub.num} ${plainTitle(sub.title)}`)}\n\n${text}`;
        }
        const thesis = oneLine(fm.thesis ?? "");
        const editPath = path.relative(REPO_ROOT, srcFile).split(path.sep).join("/");
        const desc = thesis || `${sub.num} ${plainTitle(sub.title)}`;
        const selfIdx = pageOrderIndex.get(`${vol.no}/${sub.num}`);
        const prev = selfIdx !== undefined && selfIdx > 0 ? pageOrder[selfIdx - 1] : null;
        const next = selfIdx !== undefined && selfIdx < pageOrder.length - 1 ? pageOrder[selfIdx + 1] : null;
        const extraLines = [
          `sidebar_toc = ${tomlString(secTocKey)}`,
          `edit_path = ${tomlString(editPath)}`
        ];
        if (prev) extraLines.push(`prev = { title = ${tomlString(prev.title)}, path = ${tomlString(prev.path)} }`);
        if (next) extraLines.push(`next = { title = ${tomlString(next.title)}, path = ${tomlString(next.path)} }`);
        write(`content/${cSeg}/${slug}.md`, `+++
title = ${tomlString(`${sub.num} ${plainTitle(sub.title)}`)}
description = ${tomlString(desc)}
weight = ${pageWeight}
[extra]
${extraLines.join("\n")}
+++

${text}
`);
      }
    }
  }

  volumeRows.push(`| [${escapeMdInline(volTitle)}](@/${vSeg}/_index.md) | ${chCount} | ${secCount} | ${subCount} |`);
  rootItems.push({
    title: volTitle,
    path: `@/${vSeg}/_index.md`,
    key: vSeg,
    keys: [vSeg],
    children: []
  });
  rootKeys.push(vSeg);
}

// 首页
const homeTitle = "给我自由——一部 BSD 的历史";
const homeBody = `# ${homeTitle}

《给我自由——一部 BSD 的历史》的卷章节目录与小节正文。全书现为 **${selected.length} 卷／${totalChs} 章／${totalSecs} 节／${totalSubs} 小节**；站点由卷册大纲的树件直接生成，按卷、章、小节三级浏览。

- 卷页：卷导言、卷级定位注与本卷全部章／节／小节目录
- 章页：节标题（保留装配页锚点，如 \`#vol-1-ch-1-sec-1-1\`）与小节链接
- 小节页：树件正文原样呈现，页脚可直达 GitHub 源文件

## 卷目

| 卷 | 章 | 节 | 小节 |
| :-- | :--: | :--: | :--: |
${volumeRows.join("\n")}
`;
write("content/_index.md", `+++
title = ${tomlString(homeTitle)}
sort_by = "weight"
[extra]
nav_key = "_index"
+++

${homeBody.trimEnd()}
`);

write("toc.json", `${JSON.stringify({
  groups: [{
    title: "卷目",
    keys: rootKeys,
    items: rootItems
  }]
}, null, 2)}\n`);

console.log(`[outline2zola] 输出 ${outDir}`);
console.log(`[outline2zola] ${selected.length} 卷／${totalChs} 章／${totalSecs} 节／${totalSubs} 小节`);
console.log(`[outline2zola] base_url ${baseUrl}`);
