//! `dbtool audit-a11y` —— 第二十二件门禁：目录页无障碍自动化审计
//! （替代 `audit_a11y.py`；axe-core 无头扫描）。
//!
//! 设立缘由（2026-10-12，138 批 wave3 批 D；r66 审计 E5「本方案重点新增」）
//! 本页人工无障碍审计已到收益递减点——静态结构早已整治，**正因如此才需要自动化**：
//! 把 WCAG 2.x 规则固化为常备门禁，防止回归。
//!
//! 判据（与 Python 版逐项一致）：
//!   A **axe 扫描**：四组合（1920×1080 / 390×844 × light/oled）`violations` 中
//!     `impact ∈ {critical, serious}` 数 = 0；moderate 记 INFO 不 FAIL。
//!   B **键盘契约**：`#exportMenu` 打开后首项聚焦、ArrowDown/ArrowUp 焦点移动、
//!     Escape 关闭并归还焦点至触发钮、`aria-expanded` 同步。
//!   C **媒体分支非空转**：forced-colors / prefers-contrast: more /
//!     prefers-reduced-motion 三态关键声明实测变化。
//!
//! 退出码：0 PASS；1 FAIL；2 依赖缺失／扫描失败／环境错误。
//!
//! 依赖：node（PATH）＋ playwright 1.x ＋ 同目录 axe.min.js（4.14.0，MPL-2.0）。
//! 依赖缺失一律 exit 2，不静默跳过。JS 运行器逻辑与 Python 版逐字节同构。

use anyhow::Result;
use serde_json::Value;
use std::path::{Path, PathBuf};
use std::process::{Command, ExitCode};

const PROG: &str = "audit_a11y.py";
const USAGE: &str = "usage: audit_a11y.py [-h] [--selftest]";
const HELP: &str = "usage: audit_a11y.py [-h] [--selftest]\n\n第二十二件门禁：目录页无障碍自动化审计（axe-core）\n\noptions:\n  -h, --help  show this help message and exit\n  --selftest  判据非空：缺陷副本须被拦下\n";

fn nl() -> &'static str {
    if cfg!(windows) { "\r\n" } else { "\n" }
}

/// 把逻辑换行 `\n` 转为平台换行后写出（等价 Python print 的文本模式 stdout）。
fn flush(out: &str, err: &str) {
    use std::io::Write;
    let nl = nl();
    let mut so = std::io::stdout();
    let _ = so.write_all(out.replace('\n', nl).as_bytes());
    let _ = so.flush();
    let mut se = std::io::stderr();
    let _ = se.write_all(err.replace('\n', nl).as_bytes());
    let _ = se.flush();
}

/// 等价 Python `pathlib.Path.as_uri()`：盘符/UNC 路径 → `file://` URI，百分号编码非保留字符。
/// 复刻实测行为：盘符 `C:/…` → `file:///C:/…`，`@`→`%40`；其余 ASCII 字母数字及
/// `/:+.-_~` 保留，其他字符按 UTF-8 字节 `%XX` 编码（大写十六进制）。
fn path_as_uri(p: &Path) -> String {
    let s = p.to_string_lossy().replace('\\', "/");
    let mut out = String::new();
    if let Some(rest) = s.strip_prefix("//") {
        // UNC：//host/share → file://host/share
        out.push_str("file://");
        out.push_str(rest);
    } else if s.len() >= 2 && s.as_bytes()[1] == b':' {
        // 盘符：C:/… → file:///C:/…
        out.push_str("file:///");
        out.push_str(&s);
    } else {
        out.push_str("file://");
        out.push_str(&s);
    }
    let mut encoded = String::with_capacity(out.len());
    for ch in out.chars() {
        if ch.is_ascii_alphanumeric() || matches!(ch, '/' | ':' | '+' | '.' | '-' | '_' | '~') {
            encoded.push(ch);
        } else {
            let mut buf = [0u8; 4];
            for b in ch.encode_utf8(&mut buf).as_bytes() {
                encoded.push_str(&format!("%{:02X}", b));
            }
        }
    }
    encoded
}

/// playwright 入口解析（复刻 Python resolve_playwright_entry 的候选顺序）。
fn resolve_playwright_entry(root: &Path) -> Option<PathBuf> {
    let tests_nm = root
        .join("05-卷册大纲")
        .join("目录")
        .join("tests")
        .join("node_modules");
    let candidates = [
        tests_nm.join("playwright").join("index.mjs"),
        PathBuf::from(
            "C:/Users/ykla/AppData/Roaming/npm/node_modules/@executeautomation/playwright-mcp-server/node_modules/playwright/index.mjs",
        ),
    ];
    candidates.into_iter().find(|c| c.exists())
}

/// RUNNER_JS：与 Python 源逐字节一致（`__PW__` 占位由调用方替换）。
const RUNNER_JS: &str = r#"
import { chromium } from '__PW__';
import { readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
const [INDEX, AXE_PATH] = process.argv.slice(2);
const AXE = readFileSync(AXE_PATH, 'utf8');
// 2026-11-17 批 A 修复：字符串拼 file:/// + 盘符路径在 UNC 映射盘（D: → \\host\d）下产出畸形 URL 致 goto 挂死；
// 一律走 pathToFileURL（UNC 自动转 file://host/path 形）。
const FILE_URL = pathToFileURL(INDEX).href;
const combos = [
  { w: 1920, h: 1080, theme: 'light' },
  { w: 1920, h: 1080, theme: 'oled' },
  { w: 390, h: 844, theme: 'light' },
  { w: 390, h: 844, theme: 'oled' },
];
const out = { combos: [], keyboard: null, media: null, errors: [] };
const browser = await chromium.launch({ headless: true });

async function newPage(w, h) {
  const page = await browser.newPage({ viewport: { width: w, height: h } });
  await page.addInitScript(() => { try { localStorage.setItem('sme-theme', ''); } catch (e) { } });
  await page.addInitScript({ content: AXE });
  page.on('pageerror', e => out.errors.push(String(e).slice(0, 120)));
  await page.goto(FILE_URL, { waitUntil: 'load' });
  await page.waitForTimeout(1200);
  return page;
}

for (const c of combos) {
  const page = await newPage(c.w, c.h);
  if (c.theme === 'oled') {
    await page.evaluate(() => document.documentElement.setAttribute('data-theme', 'oled'));
  } else {
    await page.evaluate(() => document.documentElement.removeAttribute('data-theme'));
  }
  await page.waitForTimeout(300);
  const r = await page.evaluate(async () => {
    const res = await window.axe.run(document, { resultTypes: ['violations'] });
    return res.violations.map(v => ({ id: v.id, impact: v.impact, nodes: v.nodes.length,
      help: String(v.help).slice(0, 70), sample: (v.nodes[0] && (v.nodes[0].target || []).join(' ')) || '' }));
  });
  out.combos.push({ w: c.w, h: c.h, theme: c.theme, violations: r });
  await page.close();
}

/* B 键盘契约（1920 light；先展开工具栏——按钮默认折叠） */
{
  const page = await newPage(1920, 1080);
  try {
    await page.click('#optToolsToggle');
    await page.waitForTimeout(300);
    await page.click('#optExport');
    await page.waitForTimeout(250);
    out.keyboard = await page.evaluate(() => {
      const m = document.getElementById('exportMenu');
      const items = [].slice.call(m.querySelectorAll('[role="menuitem"]'));
      const trig = document.getElementById('optExport');
      const r = { opened: m.classList.contains('open'),
                  expanded: trig.getAttribute('aria-expanded'), n: items.length };
      items[0].focus();
      r.first = document.activeElement === items[0];
      items[0].dispatchEvent(new KeyboardEvent('keydown', { key: 'ArrowDown', bubbles: true }));
      r.afterDown = document.activeElement === items[1];
      items[1].dispatchEvent(new KeyboardEvent('keydown', { key: 'ArrowUp', bubbles: true }));
      r.afterUp = document.activeElement === items[0];
      items[0].dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true }));
      r.afterEsc = document.activeElement === trig;
      r.closed = !m.classList.contains('open');
      return r;
    });
  } catch (e) { out.errors.push('keyboard: ' + String(e).slice(0, 120)); }
  await page.close();
}

/* C 媒体分支（1920 light 页内切换 emulateMedia） */
{
  const page = await newPage(1920, 1080);
  try {
    const sample = () => page.evaluate(() => ({
      breadcrumbBorderTopColor: getComputedStyle(document.querySelector('.breadcrumb')).borderTopColor,
      muted: getComputedStyle(document.documentElement).getPropertyValue('--muted').trim(),
      scrollBehavior: getComputedStyle(document.documentElement).scrollBehavior,
    }));
    const normal = await sample();
    await page.emulateMedia({ forcedColors: 'active' });
    await page.waitForTimeout(250);
    const forced = await sample();
    await page.emulateMedia({ forcedColors: 'none', contrast: 'more' });
    await page.waitForTimeout(250);
    const contrast = await sample();
    await page.emulateMedia({ contrast: 'no-preference', reducedMotion: 'reduce' });
    await page.waitForTimeout(250);
    const reduced = await sample();
    out.media = { normal, forced, contrast, reduced };
  } catch (e) { out.errors.push('media: ' + String(e).slice(0, 120)); }
  await page.close();
}

await browser.close();
console.log('A11Y_JSON::' + JSON.stringify(out));
"#;

/// 生成临时 mjs 路径并写入 RUNNER_JS（复刻 Python tempfile.TemporaryDirectory + write_text）。
fn write_runner_js(pw_uri: &str) -> Result<PathBuf> {
    let td = unique_temp("a11y_");
    let _ = std::fs::create_dir_all(&td);
    let js = td.join("a11y_run.mjs");
    let content = RUNNER_JS.replace("__PW__", pw_uri);
    // 写盘 UTF-8 无 BOM、LF（Python write_text newline="\n"）。
    std::fs::write(&js, content.as_bytes())?;
    Ok(js)
}

fn unique_temp(tag: &str) -> PathBuf {
    let nanos = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map(|d| d.as_nanos())
        .unwrap_or(0);
    std::env::temp_dir().join(format!("{tag}_{}_{}", std::process::id(), nanos))
}

/// 跑一次 JS 扫描器；返回解析后的 JSON（或 None + 输出尾部）。
/// 复刻 run_scan：拼 stdout+stderr，找 A11Y_JSON:: 行；成功取 out[-400:]，失败 out[-800:]。
fn run_scan(index_path: &Path, pw_uri: &str, axe: &Path) -> (Option<Value>, String) {
    let js = match write_runner_js(pw_uri) {
        Ok(p) => p,
        Err(e) => return (None, format!("写入运行器失败：{e}")),
    };
    let output = Command::new("bun")
        .arg(&js)
        .arg(index_path)
        .arg(axe)
        .output();
    let output = match output {
        Ok(o) => o,
        Err(e) => return (None, format!("无法启动 bun：{e}")),
    };
    let stdout = String::from_utf8_lossy(&output.stdout).into_owned();
    let stderr = String::from_utf8_lossy(&output.stderr).into_owned();
    // out = stdout + "\n" + stderr
    let mut out = String::new();
    out.push_str(&stdout);
    out.push('\n');
    out.push_str(&stderr);

    // 找 stdout 中首个以 A11Y_JSON:: 开头的行
    let line = stdout
        .split('\n')
        .map(|l| l.trim_end_matches('\r'))
        .find(|l| l.starts_with("A11Y_JSON::"));
    match line {
        None => (None, tail_chars(&out, 800)),
        Some(l) => {
            let payload = &l["A11Y_JSON::".len()..];
            match serde_json::from_str::<Value>(payload) {
                Ok(v) => (Some(v), tail_chars(&out, 400)),
                Err(e) => (
                    None,
                    format!("JSON 解析失败：{e}\n{}", tail_chars(&out, 400)),
                ),
            }
        }
    }
}

/// Python 切片 `s[-n:]` 按字符（非字节）取尾部 n 个字符。
fn tail_chars(s: &str, n: usize) -> String {
    let chars: Vec<char> = s.chars().collect();
    if chars.len() <= n {
        s.to_string()
    } else {
        chars[chars.len() - n..].iter().collect()
    }
}

/// brief：复刻 `"；".join("%s/%s×%d" % (id, impact, nodes))`。
fn brief(vs: &[&Value]) -> String {
    vs.iter()
        .map(|v| {
            let id = v.get("id").and_then(Value::as_str).unwrap_or("");
            let impact = v.get("impact").and_then(Value::as_str).unwrap_or("");
            let nodes = v.get("nodes").and_then(Value::as_i64).unwrap_or(0);
            format!("{id}/{impact}\u{d7}{nodes}")
        })
        .collect::<Vec<_>>()
        .join("\u{ff1b}")
}

/// 取所有组合的全部 violations（扁平）。
fn all_violations(data: &Value) -> Vec<Value> {
    let mut out = Vec::new();
    if let Some(combos) = data.get("combos").and_then(Value::as_array) {
        for c in combos {
            if let Some(vs) = c.get("violations").and_then(Value::as_array) {
                for v in vs {
                    out.push(v.clone());
                }
            }
        }
    }
    out
}

/// A/B/C 判据求值，返回 (ok, lines)。逐行复刻 judge()。
fn judge(data: &Value) -> (bool, Vec<String>) {
    let mut ok = true;
    let mut lines: Vec<String> = Vec::new();
    let empty = Vec::new();
    let combos = data
        .get("combos")
        .and_then(Value::as_array)
        .unwrap_or(&empty);

    // A
    let sev: Vec<(&Value, &Value)> = combos
        .iter()
        .flat_map(|c| {
            c.get("violations")
                .and_then(Value::as_array)
                .into_iter()
                .flatten()
                .filter_map(|v| {
                    let imp = v.get("impact").and_then(Value::as_str).unwrap_or("");
                    if imp == "critical" || imp == "serious" {
                        Some((c, v))
                    } else {
                        None
                    }
                })
                .collect::<Vec<_>>()
        })
        .collect();
    let mods: Vec<&Value> = combos
        .iter()
        .flat_map(|c| {
            c.get("violations")
                .and_then(Value::as_array)
                .into_iter()
                .flatten()
                .filter(|v| v.get("impact").and_then(Value::as_str).unwrap_or("") == "moderate")
                .collect::<Vec<_>>()
        })
        .collect();
    if !sev.is_empty() {
        ok = false;
        let sub: Vec<&Value> = sev.iter().take(6).map(|(_, v)| *v).collect();
        lines.push(format!(
            "A axe 扫描: FAIL（critical/serious {} 处）：{}",
            sev.len(),
            brief(&sub)
        ));
    } else {
        lines.push(format!(
            "A axe 扫描: PASS（4 组合 critical/serious = 0；moderate = {}）",
            mods.len()
        ));
    }
    if !mods.is_empty() {
        let sub: Vec<&Value> = mods.iter().take(6).copied().collect();
        lines.push(format!("   INFO moderate: {}", brief(&sub)));
    }

    // B
    let kb = data.get("keyboard").cloned().unwrap_or(Value::Null);
    let kb_obj = kb.as_object();
    let kb_get =
        |k: &str| -> Option<bool> { kb_obj.and_then(|o| o.get(k)).and_then(Value::as_bool) };
    let b_ok = kb_get("opened") == Some(true)
        && kb_get("first") == Some(true)
        && kb_get("afterDown") == Some(true)
        && kb_get("afterUp") == Some(true)
        && kb_get("afterEsc") == Some(true)
        && kb_get("closed") == Some(true)
        && kb_obj
            .and_then(|o| o.get("expanded"))
            .and_then(Value::as_str)
            == Some("true");
    if !b_ok {
        ok = false;
        let kb_dump = serde_json::to_string(&kb).unwrap_or_default();
        let truncated = tail_chars(&kb_dump, 200);
        lines.push(format!("B 键盘契约: FAIL {truncated}"));
    } else {
        lines.push("B 键盘契约: PASS（exportMenu 打开→首项聚焦→ArrowDown/ArrowUp 移动→Escape 关并归还焦点）".to_string());
    }

    // C
    let med = data.get("media").cloned().unwrap_or(Value::Null);
    if let (Some(n), Some(f), Some(ct), Some(rd)) = (
        med.get("normal"),
        med.get("forced"),
        med.get("contrast"),
        med.get("reduced"),
    ) {
        let s = |o: &Value, k: &str| -> String {
            o.get(k).and_then(Value::as_str).unwrap_or("").to_string()
        };
        let n_bc = s(n, "breadcrumbBorderTopColor");
        let f_bc = s(f, "breadcrumbBorderTopColor");
        let n_mu = s(n, "muted");
        let ct_mu = s(ct, "muted");
        let n_sb = s(n, "scrollBehavior");
        let rd_sb = s(rd, "scrollBehavior");
        let c_ok = n_bc == "rgb(255, 201, 223)"
            && f_bc == "rgb(0, 0, 0)"
            && n_mu != ct_mu
            && n_sb == "smooth"
            && rd_sb == "auto";
        let detail = format!(
            "forced: breadcrumb border 色 {n_bc}\u{2192}{}；contrast: --muted {n_mu}\u{2192}{}；reduced: scroll-behavior {n_sb}\u{2192}{}",
            f_bc, ct_mu, rd_sb
        );
        if !c_ok {
            ok = false;
            lines.push(format!("C 媒体分支: FAIL {detail}"));
        } else {
            lines.push(format!("C 媒体分支: PASS（{detail}）"));
        }
    } else {
        ok = false;
        lines.push(
            "C 媒体分支: FAIL（数据缺失：media 对象缺 normal/forced/contrast/reduced）".to_string(),
        );
    }

    if let Some(errs) = data.get("errors").and_then(Value::as_array) {
        if !errs.is_empty() {
            let sub: Vec<String> = errs
                .iter()
                .take(3)
                .map(|e| {
                    e.as_str()
                        .map(tail_chars_of_120)
                        .unwrap_or_else(|| e.to_string())
                })
                .collect();
            lines.push(format!("   INFO 页面错误: {}", sub.join("; ")));
        }
    }

    (ok, lines)
}

/// Python `String(e).slice(0, 120)` 等价：按字符取前 120。
fn tail_chars_of_120(s: &str) -> String {
    s.chars().take(120).collect()
}

/// 复刻 cmd_selftest。返回值：0 命中／1 未命中；输出经 flush（平台换行）。
fn cmd_selftest(index: &Path, pw_uri: &str, axe: &Path) -> u8 {
    let src = match std::fs::read_to_string(index) {
        Ok(s) => s,
        Err(_) => {
            flush("selftest FAIL：无法读取 index.html\n", "");
            return 1;
        }
    };
    let lang_needle = "lang=\"zh-Hans\"";
    if !src.contains(lang_needle) {
        // 复刻 assert：Python 抛出 AssertionError（带 traceback，含文件/行号路径，不可逐字节
        // 对齐），此处给出等价语义断言信息并退出 1。正常夹具不触发。
        eprintln!("AssertionError: 夹具：未找到 html lang");
        return 1;
    }
    // broken = src.replace('lang="zh-Hans"', "", 1)
    let broken0 = src.replacen(lang_needle, "", 1);
    // assert broken.count("</body>") >= 1
    if broken0.matches("</body>").count() < 1 {
        eprintln!("AssertionError: 夹具：未找到 </body>");
        return 1;
    }
    // head, _, tail = broken.rpartition("</body>")
    let pos = broken0.rfind("</body>").unwrap();
    let head = &broken0[..pos];
    let tail = &broken0[pos + "</body>".len()..];
    let broken = format!("{head}<button></button></body>{tail}");

    // 写临时 broken.html
    let td = unique_temp("a11y_st_");
    let _ = std::fs::create_dir_all(&td);
    let f = td.join("broken.html");
    if std::fs::write(&f, broken.as_bytes()).is_err() {
        flush("selftest FAIL：无法写入夹具\n", "");
        return 1;
    }
    let (data, tail_out) = run_scan(&f, pw_uri, axe);
    let _ = std::fs::remove_dir_all(&td);
    let data = match data {
        Some(d) => d,
        None => {
            flush(&format!("selftest FAIL：扫描器未产出（{tail_out}）\n"), "");
            return 1;
        }
    };
    let vs = all_violations(&data);
    let vs_refs: Vec<&Value> = vs.iter().collect();
    // ids: {id: impact}
    let mut html_lang: Option<String> = None;
    let mut button_name: Option<String> = None;
    for v in &vs {
        let id = v.get("id").and_then(Value::as_str).unwrap_or("");
        let impact = v.get("impact").and_then(Value::as_str).unwrap_or("");
        if id == "html-has-lang" {
            html_lang = Some(impact.to_string());
        }
        if id == "button-name" {
            button_name = Some(impact.to_string());
        }
    }
    let sub: Vec<&Value> = vs_refs.iter().take(8).copied().collect();
    let brief8 = brief(&sub);
    let mut out = String::new();
    out.push_str(&format!("selftest 结果：violations = {brief8}\n"));
    out.push_str(&format!(
        "  html-has-lang: {} ｜ button-name: {}\n",
        html_lang.as_deref().unwrap_or("None"),
        button_name.as_deref().unwrap_or("None")
    ));
    let hits = matches!(html_lang.as_deref(), Some("serious") | Some("critical"))
        && button_name.as_deref() == Some("critical");
    out.push_str(&format!(
        "判据非空自证：{}\n",
        if hits {
            "通过（去 lang＋空按钮均被对应规则拦下）"
        } else {
            "**未通过**"
        }
    ));
    flush(&out, "");
    if hits { 0 } else { 1 }
}

struct Opts {
    selftest: bool,
}

enum Parse {
    Opts(Opts),
    Help,
    Err(String),
}

fn parse(args: &[String]) -> Parse {
    let mut selftest = false;
    let mut i = 0;
    while i < args.len() {
        let a = args[i].as_str();
        if a == "-h" || a == "--help" {
            return Parse::Help;
        } else if a == "--selftest" {
            selftest = true;
        } else {
            return Parse::Err(format!("unrecognized arguments: {a}"));
        }
        i += 1;
    }
    Parse::Opts(Opts { selftest })
}

pub fn run(root: &Path, args: &[String]) -> Result<ExitCode> {
    let opts = match parse(args) {
        Parse::Help => {
            flush(HELP, "");
            return Ok(ExitCode::SUCCESS);
        }
        Parse::Err(msg) => {
            let err = format!("{USAGE}\n{PROG}: error: {msg}\n");
            flush("", &err);
            return Ok(ExitCode::from(2));
        }
        Parse::Opts(o) => o,
    };

    // 依赖检查（顺序同 Python main）。AXE 与 Python 的 HERE/axe.min.js 对应：
    // 脚本同目录 = root/00-编纂规则与格式规范/01-规则/脚本与命令。
    let axe = root
        .join("00-编纂规则与格式规范")
        .join("01-规则")
        .join("脚本与命令")
        .join("axe.min.js");

    let bun_ok = which("bun").is_some();
    if !bun_ok {
        flush(
            "依赖缺失：bun 不可用（JS 运行时与包管理器基线见 流程规则/02）（exit 2）\n",
            "",
        );
        return Ok(ExitCode::from(2));
    }
    if !axe.exists() {
        flush(
            &format!("依赖缺失：{} 不存在（exit 2）\n", axe.display()),
            "",
        );
        return Ok(ExitCode::from(2));
    }
    let pw = match resolve_playwright_entry(root) {
        Some(p) => p,
        None => {
            flush(
                "依赖缺失：playwright 入口解析失败（候选均不存在）（exit 2）\n",
                "",
            );
            return Ok(ExitCode::from(2));
        }
    };
    let index = root.join("05-卷册大纲").join("目录").join("index.html");
    if !index.exists() {
        flush("依赖缺失：index.html 不存在（exit 2）\n", "");
        return Ok(ExitCode::from(2));
    }

    let pw_uri = path_as_uri(&pw);

    if opts.selftest {
        let code = cmd_selftest(&index, &pw_uri, &axe);
        return Ok(ExitCode::from(code));
    }

    let (data, tail) = run_scan(&index, &pw_uri, &axe);
    let data = match data {
        Some(d) => d,
        None => {
            flush(&format!("扫描失败：{tail}\n"), "");
            return Ok(ExitCode::from(2));
        }
    };
    let (ok, lines) = judge(&data);
    let mut out = String::new();
    for l in &lines {
        out.push_str(l);
        out.push('\n');
    }
    out.push_str("总判定: ");
    out.push_str(if ok { "PASS" } else { "FAIL" });
    out.push('\n');
    flush(&out, "");
    Ok(ExitCode::from(if ok { 0 } else { 1 }))
}

/// 复刻 shutil.which：在 PATH 中查找可执行文件。
fn which(name: &str) -> Option<PathBuf> {
    let path = std::env::var_os("PATH")?;
    for dir in std::env::split_paths(&path) {
        let candidate = dir.join(name);
        if candidate.is_file() {
            return Some(candidate);
        }
        #[cfg(windows)]
        {
            let candidate_exe = dir.join(format!("{name}.exe"));
            if candidate_exe.is_file() {
                return Some(candidate_exe);
            }
        }
    }
    None
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn brief_format() {
        let v: Value = serde_json::json!({"id": "x", "impact": "serious", "nodes": 3});
        let got = brief(&[&v]);
        assert_eq!(got, "x/serious\u{d7}3");
    }

    #[test]
    fn path_as_uri_encodes_at() {
        // 复刻 Python pathlib as_uri：@ -> %40，盘符 -> file:///C:
        let p = PathBuf::from(
            "C:/Users/ykla/AppData/Roaming/npm/node_modules/@executeautomation/playwright-mcp-server/node_modules/playwright/index.mjs",
        );
        assert_eq!(
            path_as_uri(&p),
            "file:///C:/Users/ykla/AppData/Roaming/npm/node_modules/%40executeautomation/playwright-mcp-server/node_modules/playwright/index.mjs"
        );
    }

    #[test]
    fn tail_chars_by_char() {
        let s = "abcdefg";
        assert_eq!(tail_chars(s, 3), "efg");
        assert_eq!(tail_chars(s, 100), "abcdefg");
    }

    #[test]
    fn parse_flags() {
        let s = |xs: &[&str]| xs.iter().map(|x| x.to_string()).collect::<Vec<_>>();
        assert!(matches!(parse(&s(&[])), Parse::Opts(o) if !o.selftest));
        assert!(matches!(parse(&s(&["--selftest"])), Parse::Opts(o) if o.selftest));
        assert!(matches!(parse(&s(&["-h"])), Parse::Help));
        assert!(matches!(parse(&s(&["--bogus"])), Parse::Err(_)));
    }
}
