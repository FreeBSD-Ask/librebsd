//! `dbtool scan-invisible` —— 扫描 git 跟踪的 `.md` 不可见字符（替代 scan_md_invisible.py）。
//!
//! 判据与 Python 版逐项一致：
//!   * 目标码位＝ Unicode `Zs` 类（除 U+0020 半角空格）＋ `Cf` 类格式控制符
//!     ＋ 四个 Hangul 填充符与 U+034F、U+FFFD（只报不删）。
//!   * 文件发现口径＝ `git ls-files -z -- *.md`（相对仓库根，正斜杠），与 Python 同源。
//!   * 逐文件按 UTF-8 严格解码；不可解码者计数并列前 5 条披露；读取失败另计
//!     （Python 版在 open 处直接抛错，此处改为计数披露，见“读取失败”行，仅非零时打印）。
//!   * 逐行判定围栏（``` 或 ~~~ 开头即翻转），命中分类 `box`（fence／table／image／text）
//!     与 `pos`（行首／行尾／CJK 邻接／emoji 邻接／BOM 等），与 Python `classify` 一致。
//!   * 输出三件到 `script/_inv_md/`：`detail.jsonl`（逐处明细）、`inventory.tsv`
//!     （按码位汇总）、`summary.txt`（汇总）。`detail.jsonl` 采用 Python
//!     `json.dumps(ensure_ascii=False)` 默认分隔符版式。
//!   * 退出码恒为 0（Python 版 `main()` 无返回值，`sys.exit(None)` 即 0）。
//!
//! 零 unsafe、零新增依赖；Unicode 名称以静态表内嵌（与 Python `unicodedata` 17.0.0 同源），
//! 不引入 `unicode-names` 类重依赖。

use anyhow::{Context, Result, bail};
use std::collections::{HashMap, HashSet};
use std::fs;
use std::io::Write;
use std::path::Path;
use std::process::{Command, ExitCode};

/// Python 版 `SPECIFIC` 六项（含非 Zs／Cf 的孤立不可见字符与替换字符）。
const SPECIFIC: [u32; 6] = [0x034F, 0x115F, 0x1160, 0x3164, 0xFFA0, 0xFFFD];

/// 命中码位的 Unicode 名称（升序，供二分查找）。
/// 由 `unicodedata` 17.0.0 导出；`SPECIFIC` 中的 U+034F／U+FFFD 用 Python 侧自定名称。
const NAMES: &[(u32, &str)] = &[
    (0x00A0, "NO-BREAK SPACE"),
    (0x00AD, "SOFT HYPHEN"),
    (0x034F, "CGJ 组合字形连接符"),
    (0x0600, "ARABIC NUMBER SIGN"),
    (0x0601, "ARABIC SIGN SANAH"),
    (0x0602, "ARABIC FOOTNOTE MARKER"),
    (0x0603, "ARABIC SIGN SAFHA"),
    (0x0604, "ARABIC SIGN SAMVAT"),
    (0x0605, "ARABIC NUMBER MARK ABOVE"),
    (0x061C, "ARABIC LETTER MARK"),
    (0x06DD, "ARABIC END OF AYAH"),
    (0x070F, "SYRIAC ABBREVIATION MARK"),
    (0x0890, "ARABIC POUND MARK ABOVE"),
    (0x0891, "ARABIC PIASTRE MARK ABOVE"),
    (0x08E2, "ARABIC DISPUTED END OF AYAH"),
    (0x115F, "HANGUL CHOSEONG FILLER"),
    (0x1160, "HANGUL JUNGSEONG FILLER"),
    (0x1680, "OGHAM SPACE MARK"),
    (0x180E, "MONGOLIAN VOWEL SEPARATOR"),
    (0x2000, "EN QUAD"),
    (0x2001, "EM QUAD"),
    (0x2002, "EN SPACE"),
    (0x2003, "EM SPACE"),
    (0x2004, "THREE-PER-EM SPACE"),
    (0x2005, "FOUR-PER-EM SPACE"),
    (0x2006, "SIX-PER-EM SPACE"),
    (0x2007, "FIGURE SPACE"),
    (0x2008, "PUNCTUATION SPACE"),
    (0x2009, "THIN SPACE"),
    (0x200A, "HAIR SPACE"),
    (0x200B, "ZERO WIDTH SPACE"),
    (0x200C, "ZERO WIDTH NON-JOINER"),
    (0x200D, "ZERO WIDTH JOINER"),
    (0x200E, "LEFT-TO-RIGHT MARK"),
    (0x200F, "RIGHT-TO-LEFT MARK"),
    (0x202A, "LEFT-TO-RIGHT EMBEDDING"),
    (0x202B, "RIGHT-TO-LEFT EMBEDDING"),
    (0x202C, "POP DIRECTIONAL FORMATTING"),
    (0x202D, "LEFT-TO-RIGHT OVERRIDE"),
    (0x202E, "RIGHT-TO-LEFT OVERRIDE"),
    (0x202F, "NARROW NO-BREAK SPACE"),
    (0x205F, "MEDIUM MATHEMATICAL SPACE"),
    (0x2060, "WORD JOINER"),
    (0x2061, "FUNCTION APPLICATION"),
    (0x2062, "INVISIBLE TIMES"),
    (0x2063, "INVISIBLE SEPARATOR"),
    (0x2064, "INVISIBLE PLUS"),
    (0x2066, "LEFT-TO-RIGHT ISOLATE"),
    (0x2067, "RIGHT-TO-LEFT ISOLATE"),
    (0x2068, "FIRST STRONG ISOLATE"),
    (0x2069, "POP DIRECTIONAL ISOLATE"),
    (0x206A, "INHIBIT SYMMETRIC SWAPPING"),
    (0x206B, "ACTIVATE SYMMETRIC SWAPPING"),
    (0x206C, "INHIBIT ARABIC FORM SHAPING"),
    (0x206D, "ACTIVATE ARABIC FORM SHAPING"),
    (0x206E, "NATIONAL DIGIT SHAPES"),
    (0x206F, "NOMINAL DIGIT SHAPES"),
    (0x3000, "IDEOGRAPHIC SPACE"),
    (0x3164, "HANGUL FILLER"),
    (0xFEFF, "ZERO WIDTH NO-BREAK SPACE"),
    (0xFFA0, "HALFWIDTH HANGUL FILLER"),
    (0xFFF9, "INTERLINEAR ANNOTATION ANCHOR"),
    (0xFFFA, "INTERLINEAR ANNOTATION SEPARATOR"),
    (0xFFFB, "INTERLINEAR ANNOTATION TERMINATOR"),
    (0xFFFD, "REPLACEMENT CHARACTER（只报不删）"),
    (0x110BD, "KAITHI NUMBER SIGN"),
    (0x110CD, "KAITHI NUMBER SIGN ABOVE"),
    (0x13430, "EGYPTIAN HIEROGLYPH VERTICAL JOINER"),
    (0x13431, "EGYPTIAN HIEROGLYPH HORIZONTAL JOINER"),
    (0x13432, "EGYPTIAN HIEROGLYPH INSERT AT TOP START"),
    (0x13433, "EGYPTIAN HIEROGLYPH INSERT AT BOTTOM START"),
    (0x13434, "EGYPTIAN HIEROGLYPH INSERT AT TOP END"),
    (0x13435, "EGYPTIAN HIEROGLYPH INSERT AT BOTTOM END"),
    (0x13436, "EGYPTIAN HIEROGLYPH OVERLAY MIDDLE"),
    (0x13437, "EGYPTIAN HIEROGLYPH BEGIN SEGMENT"),
    (0x13438, "EGYPTIAN HIEROGLYPH END SEGMENT"),
    (0x13439, "EGYPTIAN HIEROGLYPH INSERT AT MIDDLE"),
    (0x1343A, "EGYPTIAN HIEROGLYPH INSERT AT TOP"),
    (0x1343B, "EGYPTIAN HIEROGLYPH INSERT AT BOTTOM"),
    (0x1343C, "EGYPTIAN HIEROGLYPH BEGIN ENCLOSURE"),
    (0x1343D, "EGYPTIAN HIEROGLYPH END ENCLOSURE"),
    (0x1343E, "EGYPTIAN HIEROGLYPH BEGIN WALLED ENCLOSURE"),
    (0x1343F, "EGYPTIAN HIEROGLYPH END WALLED ENCLOSURE"),
    (0x1BCA0, "SHORTHAND FORMAT LETTER OVERLAP"),
    (0x1BCA1, "SHORTHAND FORMAT CONTINUING OVERLAP"),
    (0x1BCA2, "SHORTHAND FORMAT DOWN STEP"),
    (0x1BCA3, "SHORTHAND FORMAT UP STEP"),
    (0x1D173, "MUSICAL SYMBOL BEGIN BEAM"),
    (0x1D174, "MUSICAL SYMBOL END BEAM"),
    (0x1D175, "MUSICAL SYMBOL BEGIN TIE"),
    (0x1D176, "MUSICAL SYMBOL END TIE"),
    (0x1D177, "MUSICAL SYMBOL BEGIN SLUR"),
    (0x1D178, "MUSICAL SYMBOL END SLUR"),
    (0x1D179, "MUSICAL SYMBOL BEGIN PHRASE"),
    (0x1D17A, "MUSICAL SYMBOL END PHRASE"),
    (0xE0001, "LANGUAGE TAG"),
    (0xE0020, "TAG SPACE"),
    (0xE0021, "TAG EXCLAMATION MARK"),
    (0xE0022, "TAG QUOTATION MARK"),
    (0xE0023, "TAG NUMBER SIGN"),
    (0xE0024, "TAG DOLLAR SIGN"),
    (0xE0025, "TAG PERCENT SIGN"),
    (0xE0026, "TAG AMPERSAND"),
    (0xE0027, "TAG APOSTROPHE"),
    (0xE0028, "TAG LEFT PARENTHESIS"),
    (0xE0029, "TAG RIGHT PARENTHESIS"),
    (0xE002A, "TAG ASTERISK"),
    (0xE002B, "TAG PLUS SIGN"),
    (0xE002C, "TAG COMMA"),
    (0xE002D, "TAG HYPHEN-MINUS"),
    (0xE002E, "TAG FULL STOP"),
    (0xE002F, "TAG SOLIDUS"),
    (0xE0030, "TAG DIGIT ZERO"),
    (0xE0031, "TAG DIGIT ONE"),
    (0xE0032, "TAG DIGIT TWO"),
    (0xE0033, "TAG DIGIT THREE"),
    (0xE0034, "TAG DIGIT FOUR"),
    (0xE0035, "TAG DIGIT FIVE"),
    (0xE0036, "TAG DIGIT SIX"),
    (0xE0037, "TAG DIGIT SEVEN"),
    (0xE0038, "TAG DIGIT EIGHT"),
    (0xE0039, "TAG DIGIT NINE"),
    (0xE003A, "TAG COLON"),
    (0xE003B, "TAG SEMICOLON"),
    (0xE003C, "TAG LESS-THAN SIGN"),
    (0xE003D, "TAG EQUALS SIGN"),
    (0xE003E, "TAG GREATER-THAN SIGN"),
    (0xE003F, "TAG QUESTION MARK"),
    (0xE0040, "TAG COMMERCIAL AT"),
    (0xE0041, "TAG LATIN CAPITAL LETTER A"),
    (0xE0042, "TAG LATIN CAPITAL LETTER B"),
    (0xE0043, "TAG LATIN CAPITAL LETTER C"),
    (0xE0044, "TAG LATIN CAPITAL LETTER D"),
    (0xE0045, "TAG LATIN CAPITAL LETTER E"),
    (0xE0046, "TAG LATIN CAPITAL LETTER F"),
    (0xE0047, "TAG LATIN CAPITAL LETTER G"),
    (0xE0048, "TAG LATIN CAPITAL LETTER H"),
    (0xE0049, "TAG LATIN CAPITAL LETTER I"),
    (0xE004A, "TAG LATIN CAPITAL LETTER J"),
    (0xE004B, "TAG LATIN CAPITAL LETTER K"),
    (0xE004C, "TAG LATIN CAPITAL LETTER L"),
    (0xE004D, "TAG LATIN CAPITAL LETTER M"),
    (0xE004E, "TAG LATIN CAPITAL LETTER N"),
    (0xE004F, "TAG LATIN CAPITAL LETTER O"),
    (0xE0050, "TAG LATIN CAPITAL LETTER P"),
    (0xE0051, "TAG LATIN CAPITAL LETTER Q"),
    (0xE0052, "TAG LATIN CAPITAL LETTER R"),
    (0xE0053, "TAG LATIN CAPITAL LETTER S"),
    (0xE0054, "TAG LATIN CAPITAL LETTER T"),
    (0xE0055, "TAG LATIN CAPITAL LETTER U"),
    (0xE0056, "TAG LATIN CAPITAL LETTER V"),
    (0xE0057, "TAG LATIN CAPITAL LETTER W"),
    (0xE0058, "TAG LATIN CAPITAL LETTER X"),
    (0xE0059, "TAG LATIN CAPITAL LETTER Y"),
    (0xE005A, "TAG LATIN CAPITAL LETTER Z"),
    (0xE005B, "TAG LEFT SQUARE BRACKET"),
    (0xE005C, "TAG REVERSE SOLIDUS"),
    (0xE005D, "TAG RIGHT SQUARE BRACKET"),
    (0xE005E, "TAG CIRCUMFLEX ACCENT"),
    (0xE005F, "TAG LOW LINE"),
    (0xE0060, "TAG GRAVE ACCENT"),
    (0xE0061, "TAG LATIN SMALL LETTER A"),
    (0xE0062, "TAG LATIN SMALL LETTER B"),
    (0xE0063, "TAG LATIN SMALL LETTER C"),
    (0xE0064, "TAG LATIN SMALL LETTER D"),
    (0xE0065, "TAG LATIN SMALL LETTER E"),
    (0xE0066, "TAG LATIN SMALL LETTER F"),
    (0xE0067, "TAG LATIN SMALL LETTER G"),
    (0xE0068, "TAG LATIN SMALL LETTER H"),
    (0xE0069, "TAG LATIN SMALL LETTER I"),
    (0xE006A, "TAG LATIN SMALL LETTER J"),
    (0xE006B, "TAG LATIN SMALL LETTER K"),
    (0xE006C, "TAG LATIN SMALL LETTER L"),
    (0xE006D, "TAG LATIN SMALL LETTER M"),
    (0xE006E, "TAG LATIN SMALL LETTER N"),
    (0xE006F, "TAG LATIN SMALL LETTER O"),
    (0xE0070, "TAG LATIN SMALL LETTER P"),
    (0xE0071, "TAG LATIN SMALL LETTER Q"),
    (0xE0072, "TAG LATIN SMALL LETTER R"),
    (0xE0073, "TAG LATIN SMALL LETTER S"),
    (0xE0074, "TAG LATIN SMALL LETTER T"),
    (0xE0075, "TAG LATIN SMALL LETTER U"),
    (0xE0076, "TAG LATIN SMALL LETTER V"),
    (0xE0077, "TAG LATIN SMALL LETTER W"),
    (0xE0078, "TAG LATIN SMALL LETTER X"),
    (0xE0079, "TAG LATIN SMALL LETTER Y"),
    (0xE007A, "TAG LATIN SMALL LETTER Z"),
    (0xE007B, "TAG LEFT CURLY BRACKET"),
    (0xE007C, "TAG VERTICAL LINE"),
    (0xE007D, "TAG RIGHT CURLY BRACKET"),
    (0xE007E, "TAG TILDE"),
    (0xE007F, "CANCEL TAG"),
];

struct Args {
    selftest: bool,
}

pub fn run(root: &Path, argv: &[String]) -> Result<ExitCode> {
    let args = parse(argv)?;
    if args.selftest {
        return selftest();
    }
    let rels = git_md_files(root)?;
    let report = scan(root, &rels)?;
    let out = root.join("script").join("_inv_md");
    fs::create_dir_all(&out).with_context(|| format!("创建输出目录失败：{}", out.display()))?;
    write_outputs(&out, &report)?;
    print_summary(&report);
    Ok(ExitCode::SUCCESS)
}

fn parse(argv: &[String]) -> Result<Args> {
    let mut args = Args { selftest: false };
    for a in argv {
        match a.as_str() {
            "--selftest" => args.selftest = true,
            other => bail!("未知参数：{other}"),
        }
    }
    Ok(args)
}

/// `git ls-files -z -- *.md`，与 Python 版 `list_md()` 同口径。
fn git_md_files(root: &Path) -> Result<Vec<String>> {
    let out = Command::new(exe_resolve::resolve("git"))
        .arg("ls-files")
        .arg("-z")
        .arg("--")
        .arg("*.md")
        .current_dir(root)
        .output()
        .context("运行 git ls-files 失败")?;
    if !out.status.success() {
        bail!("git ls-files 退出码 {:?}", out.status.code());
    }
    Ok(out
        .stdout
        .split(|b| *b == 0)
        .filter(|s| !s.is_empty())
        .map(|s| String::from_utf8_lossy(s).into_owned())
        .collect())
}

struct CpStat {
    cp: u32,
    count: u64,
    files: HashSet<String>,
    box_count: OrderedCounter,
    pos_count: OrderedCounter,
}

impl CpStat {
    fn new(cp: u32) -> Self {
        CpStat {
            cp,
            count: 0,
            files: HashSet::new(),
            box_count: OrderedCounter::default(),
            pos_count: OrderedCounter::default(),
        }
    }
}

/// 保持首次出现顺序的计数器（复刻 Python `Counter` 插入序）。
#[derive(Default)]
struct OrderedCounter {
    items: Vec<(&'static str, u64)>,
}

impl OrderedCounter {
    fn add(&mut self, key: &'static str) {
        if let Some(slot) = self.items.iter_mut().find(|(k, _)| *k == key) {
            slot.1 += 1;
        } else {
            self.items.push((key, 1));
        }
    }
}

struct Detail {
    file: String,
    line: usize,
    col: usize,
    cp: u32,
    name: &'static str,
    box_: &'static str,
    pos: &'static str,
    text: String,
}

struct Report {
    files: usize,
    bom_files: Vec<String>,
    decode_err: Vec<(String, String)>,
    unreadable: Vec<(String, String)>,
    per_cp: Vec<CpStat>,
    per_file: Vec<(String, u64)>,
    details: Vec<Detail>,
}

fn scan(base: &Path, rels: &[String]) -> Result<Report> {
    let mut rep = Report {
        files: rels.len(),
        bom_files: Vec::new(),
        decode_err: Vec::new(),
        unreadable: Vec::new(),
        per_cp: Vec::new(),
        per_file: Vec::new(),
        details: Vec::new(),
    };
    let mut cp_index: HashMap<u32, usize> = HashMap::new();
    for rel in rels {
        let path = base.join(rel);
        let raw = match fs::read(&path) {
            Ok(b) => b,
            Err(e) => {
                rep.unreadable.push((rel.clone(), e.to_string()));
                continue;
            }
        };
        if raw.starts_with(b"\xef\xbb\xbf") {
            rep.bom_files.push(rel.clone());
        }
        let text = match std::str::from_utf8(&raw) {
            Ok(t) => t,
            Err(e) => {
                rep.decode_err.push((rel.clone(), utf8_error_msg(&e, &raw)));
                continue;
            }
        };
        let mut in_fence = false;
        for (ln0, line) in text.split('\n').enumerate() {
            let ln = ln0 + 1;
            let (was_fence, next_fence) = fence_state(line, in_fence);
            in_fence = next_fence;
            let chars: Vec<char> = line.chars().collect();
            for (idx, &ch) in chars.iter().enumerate() {
                let cp = ch as u32;
                if !is_target(cp) {
                    continue;
                }
                let (box_, pos) = classify(&chars, idx, was_fence);
                let slot = *cp_index.entry(cp).or_insert_with(|| {
                    rep.per_cp.push(CpStat::new(cp));
                    rep.per_cp.len() - 1
                });
                let st = &mut rep.per_cp[slot];
                st.count += 1;
                st.files.insert(rel.clone());
                st.box_count.add(box_);
                st.pos_count.add(pos);
                match rep.per_file.iter_mut().find(|(f, _)| f == rel) {
                    Some(slot) => slot.1 += 1,
                    None => rep.per_file.push((rel.clone(), 1)),
                }
                rep.details.push(Detail {
                    file: rel.clone(),
                    line: ln,
                    col: idx + 1,
                    cp,
                    name: name_of(cp),
                    box_,
                    pos,
                    text: line.to_string(),
                });
            }
        }
    }
    Ok(rep)
}

/// 围栏判定：返回（进入前状态，新状态）。以 ``` 或 ~~~ 开头即翻转。
fn fence_state(line: &str, state: bool) -> (bool, bool) {
    let s = py_lstrip(line);
    if s.starts_with("```") || s.starts_with("~~~") {
        (state, !state)
    } else {
        (state, state)
    }
}

fn classify(chars: &[char], idx: usize, in_fence: bool) -> (&'static str, &'static str) {
    let ch = chars[idx];
    let cp = ch as u32;
    let prev = idx.checked_sub(1).map(|i| chars[i]);
    let nxt = chars.get(idx + 1).copied();
    let lead_ws = chars.iter().take_while(|c| py_is_space(**c)).count();
    let all_prefix_space = idx <= lead_ws;
    let has_image_marker = chars.windows(2).any(|w| w[0] == '!' && w[1] == '[');
    let box_ = if in_fence {
        "fence"
    } else if chars.get(lead_ws).copied() == Some('|') {
        "table"
    } else if has_image_marker {
        "image"
    } else {
        "text"
    };
    let mut pos = "";
    if is_zs(cp) && cp != 0x20 {
        pos = if all_prefix_space {
            "line-lead"
        } else if nxt.is_none() {
            "line-trail"
        } else if prev.is_some_and(is_cjk) && nxt.is_some_and(is_cjk) {
            "between-cjk"
        } else if prev.is_some_and(is_cjk) {
            "after-cjk"
        } else if nxt.is_some_and(is_cjk) {
            "before-cjk"
        } else {
            "ascii-side"
        };
    }
    if cp == 0x200D {
        if prev.is_some_and(is_emoji) && nxt.is_some_and(is_emoji) {
            pos = "emoji-zwj";
        } else if prev.is_some_and(is_emoji) {
            pos = "after-emoji";
        }
    }
    if cp == 0xFEFF {
        pos = if idx == 0 {
            "bom"
        } else if all_prefix_space {
            "line-lead"
        } else {
            "inline"
        };
    }
    (box_, pos)
}

/// Unicode `Zs` 类（含 U+0020；调用侧再排除）。
fn is_zs(cp: u32) -> bool {
    matches!(
        cp,
        0x0020 | 0x00A0 | 0x1680 | 0x2000..=0x200A | 0x202F | 0x205F | 0x3000
    )
}

/// Unicode `Cf` 类格式控制符（Unicode 17.0.0 全量 170 码位）。
fn is_cf(cp: u32) -> bool {
    matches!(
        cp,
        0x00AD
            | 0x0600..=0x0605
            | 0x061C
            | 0x06DD
            | 0x070F
            | 0x0890..=0x0891
            | 0x08E2
            | 0x180E
            | 0x200B..=0x200F
            | 0x202A..=0x202E
            | 0x2060..=0x2064
            | 0x2066..=0x206F
            | 0xFEFF
            | 0xFFF9..=0xFFFB
            | 0x110BD
            | 0x110CD
            | 0x13430..=0x1343F
            | 0x1BCA0..=0x1BCA3
            | 0x1D173..=0x1D17A
            | 0xE0001
            | 0xE0020..=0xE007F
    )
}

fn is_specific(cp: u32) -> bool {
    SPECIFIC.contains(&cp)
}

fn is_target(cp: u32) -> bool {
    cp != 0x20 && (is_zs(cp) || is_cf(cp) || is_specific(cp))
}

fn name_of(cp: u32) -> &'static str {
    NAMES
        .binary_search_by_key(&cp, |(c, _)| *c)
        .map(|i| NAMES[i].1)
        .unwrap_or("UNKNOWN")
}

fn is_cjk(c: char) -> bool {
    let cp = c as u32;
    (0x3400..=0x4DBF).contains(&cp)
        || (0x4E00..=0x9FFF).contains(&cp)
        || (0xF900..=0xFAFF).contains(&cp)
        || (0x3000..=0x303F).contains(&cp)
        || (0xFF00..=0xFFEF).contains(&cp)
}

fn is_emoji(c: char) -> bool {
    let cp = c as u32;
    cp >= 0x1F000 || (0x2600..=0x27BF).contains(&cp) || cp == 0x2764 || cp == 0x2665
}

/// Python `str.isspace()` 判定集（含 U+001C—U+001F，`char::is_whitespace` 不含）。
fn py_is_space(c: char) -> bool {
    matches!(
        c as u32,
        0x09..=0x0D
            | 0x1C..=0x1F
            | 0x20
            | 0x85
            | 0xA0
            | 0x1680
            | 0x2000..=0x200A
            | 0x2028
            | 0x2029
            | 0x202F
            | 0x205F
            | 0x3000
    )
}

fn py_lstrip(s: &str) -> &str {
    s.trim_start_matches(py_is_space)
}

fn write_outputs(out: &Path, rep: &Report) -> Result<()> {
    let f = fs::File::create(out.join("detail.jsonl")).context("创建 detail.jsonl 失败")?;
    let mut w = std::io::BufWriter::new(f);
    for d in &rep.details {
        writeln!(w, "{}", detail_json(d))?;
    }
    w.flush()?;

    let mut inv = String::from("codepoint\thex\tcount\tfiles\tname\tbox\tpos\n");
    for st in most_common_cp(&rep.per_cp) {
        inv.push_str(&format!(
            "{}\t{:04X}\t{}\t{}\t{}\t{}\t{}\n",
            cp_display(st.cp),
            st.cp,
            st.count,
            st.files.len(),
            name_of(st.cp),
            json_dict_repr(&st.box_count),
            json_dict_repr(&st.pos_count)
        ));
    }
    fs::write(out.join("inventory.tsv"), inv).context("写 inventory.tsv 失败")?;

    let summary = summary_lines(rep).join("\n");
    fs::write(out.join("summary.txt"), format!("{summary}\n")).context("写 summary.txt 失败")?;
    Ok(())
}

/// `inventory.tsv` 首列：`Cf` 以 `-` 占位，其余输出原字符。
fn cp_display(cp: u32) -> String {
    if is_cf(cp) {
        "-".to_string()
    } else {
        char::from_u32(cp)
            .map(|c| c.to_string())
            .unwrap_or_default()
    }
}

fn most_common_cp(per_cp: &[CpStat]) -> Vec<&CpStat> {
    let mut v: Vec<&CpStat> = per_cp.iter().collect();
    v.sort_by_key(|s| std::cmp::Reverse(s.count)); // 稳定排序：同计数保持首次出现顺序
    v
}

fn most_common_files(per_file: &[(String, u64)]) -> Vec<&(String, u64)> {
    let mut v: Vec<&(String, u64)> = per_file.iter().collect();
    v.sort_by_key(|s| std::cmp::Reverse(s.1));
    v
}

fn print_summary(rep: &Report) {
    for line in summary_lines(rep) {
        println!("{line}");
    }
}

fn summary_lines(rep: &Report) -> Vec<String> {
    let mut lines = Vec::new();
    lines.push(format!("md 文件总数: {}", rep.files));
    lines.push(format!(
        "含 BOM 的 md: {} {}",
        rep.bom_files.len(),
        py_list_repr(&rep.bom_files)
    ));
    let decode_pairs: Vec<String> = rep
        .decode_err
        .iter()
        .map(|(a, b)| format!("({}, {})", py_repr(a), py_repr(b)))
        .collect();
    lines.push(format!(
        "解码失败: {} {}",
        rep.decode_err.len(),
        py_list_repr_raw(&decode_pairs)
    ));
    if !rep.unreadable.is_empty() {
        let pairs: Vec<String> = rep
            .unreadable
            .iter()
            .map(|(a, b)| format!("({}, {})", py_repr(a), py_repr(b)))
            .collect();
        lines.push(format!(
            "读取失败: {} {}",
            rep.unreadable.len(),
            py_list_repr_raw(&pairs)
        ));
    }
    let total = rep.details.len();
    lines.push(format!(
        "命中总数: {total}  涉及文件: {}  不同码位: {}",
        rep.per_file.len(),
        rep.per_cp.len()
    ));
    for st in most_common_cp(&rep.per_cp) {
        let name = name_of(st.cp);
        let short: String = name.chars().take(45).collect();
        lines.push(format!(
            "  U+{:04X} {:<45} {:7} 处  {:5} 文件  box={}  pos={}",
            st.cp,
            short,
            st.count,
            st.files.len(),
            py_dict_repr(&st.box_count),
            py_dict_repr(&st.pos_count)
        ));
    }
    lines.push("文件命中 top25:".to_string());
    for (rel, n) in most_common_files(&rep.per_file).into_iter().take(25) {
        lines.push(format!("  {n:6}  {rel}"));
    }
    lines
}

fn detail_json(d: &Detail) -> String {
    format!(
        "{{\"file\": {}, \"line\": {}, \"col\": {}, \"cp\": \"U+{:04X}\", \"name\": {}, \"box\": {}, \"pos\": {}, \"text\": {}}}",
        jstr(&d.file),
        d.line,
        d.col,
        d.cp,
        jstr(d.name),
        jstr(d.box_),
        jstr(d.pos),
        jstr(&d.text)
    )
}

/// Python `json.dumps(ensure_ascii=False)` 的字符串转义。
fn jstr(s: &str) -> String {
    let mut out = String::with_capacity(s.len() + 2);
    out.push('"');
    for c in s.chars() {
        match c {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            '\u{8}' => out.push_str("\\b"),
            '\u{c}' => out.push_str("\\f"),
            c if (c as u32) < 0x20 => out.push_str(&format!("\\u{:04x}", c as u32)),
            c => out.push(c),
        }
    }
    out.push('"');
    out
}

/// Python `repr(str)`（单引号，非 ASCII 原样）。
fn py_repr(s: &str) -> String {
    let mut out = String::from("'");
    for c in s.chars() {
        match c {
            '\\' => out.push_str("\\\\"),
            '\'' => out.push_str("\\'"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            c if (c as u32) < 0x20 || c as u32 == 0x7F => {
                out.push_str(&format!("\\x{:02x}", c as u32));
            }
            c => out.push(c),
        }
    }
    out.push('\'');
    out
}

/// Python `json.dumps(dict, ensure_ascii=False)` 版式（`inventory.tsv` 的 box／pos 列）。
fn json_dict_repr(counter: &OrderedCounter) -> String {
    let body: Vec<String> = counter
        .items
        .iter()
        .map(|(k, n)| format!("{}: {n}", jstr(k)))
        .collect();
    format!("{{{}}}", body.join(", "))
}

/// Python `repr(dict)`（插入序，单引号键值）。
fn py_dict_repr(counter: &OrderedCounter) -> String {
    let body: Vec<String> = counter
        .items
        .iter()
        .map(|(k, n)| format!("{}: {n}", py_repr(k)))
        .collect();
    format!("{{{}}}", body.join(", "))
}

fn py_list_repr(items: &[String]) -> String {
    let body: Vec<String> = items.iter().map(|s| py_repr(s)).collect();
    py_list_repr_raw(&body)
}

fn py_list_repr_raw(body: &[String]) -> String {
    format!("[{}]", body.join(", "))
}

/// 近似 Python `UnicodeDecodeError.__str__`；多样字节序列的措辞可能与 CPython 略异。
fn utf8_error_msg(e: &std::str::Utf8Error, raw: &[u8]) -> String {
    let pos = e.valid_up_to();
    let byte = raw.get(pos).copied().unwrap_or(0);
    let reason = match e.error_len() {
        None => "unexpected end of data",
        Some(1) => "invalid start byte",
        Some(_) => "invalid continuation byte",
    };
    format!("'utf-8' codec can't decode byte 0x{byte:02x} in position {pos}: {reason}")
}

pub(crate) fn selftest() -> Result<ExitCode> {
    let dir = std::env::temp_dir().join(format!("scaninv_selftest_{}", std::process::id()));
    let _ = fs::remove_dir_all(&dir);
    fs::create_dir_all(&dir)?;
    // 干净件：零命中。
    fs::write(dir.join("clean.md"), "干净件：无不可见字符。\n")?;
    // Cf 命中：零宽空格、行内 BOM、软连字符。
    fs::write(
        dir.join("cf.md"),
        "零宽\u{200B}与\u{FEFF}行内与软连\u{00AD}。\n",
    )?;
    // Zs 命中：CJK 间全角空格、CJK 后不换行空格。
    fs::write(dir.join("zs.md"), "中\u{3000}文\u{00A0}x\n")?;
    // 替换字符：只报不删，名称带说明。
    fs::write(dir.join("ffd.md"), "损坏\u{FFFD}\u{FFFD}\n")?;
    // 文件首 BOM：bom 披露＋pos=bom。
    fs::write(dir.join("bom.md"), "\u{feff}标题\n")?;
    // 表格容器：box=table。
    fs::write(dir.join("table.md"), "| a\u{3000}| b |\n")?;
    // 不可解码：计数披露，不中断。
    fs::write(dir.join("raw.md"), b"\xff\xfe")?;

    let rels: Vec<String> = [
        "clean.md", "cf.md", "zs.md", "ffd.md", "bom.md", "table.md", "raw.md",
    ]
    .iter()
    .map(|s| s.to_string())
    .collect();
    let rep = scan(&dir, &rels)?;
    let count = |cp: u32| {
        rep.per_cp
            .iter()
            .find(|s| s.cp == cp)
            .map(|s| s.count)
            .unwrap_or(0)
    };
    let ok = rep.files == 7
        && rep.decode_err.len() == 1
        && rep.unreadable.is_empty()
        && rep.bom_files == vec!["bom.md".to_string()]
        && rep.details.len() == 9
        && count(0x200B) == 1
        && count(0xFEFF) == 2
        && count(0x00AD) == 1
        && count(0x3000) == 2
        && count(0x00A0) == 1
        && count(0xFFFD) == 2
        && !rep.per_file.iter().any(|(f, _)| f == "clean.md");
    if !ok {
        bail!(
            "selftest 计数不符：files={} dec={} bom={:?} hits={} cp={:?}",
            rep.files,
            rep.decode_err.len(),
            rep.bom_files,
            rep.details.len(),
            rep.per_cp
                .iter()
                .map(|s| (s.cp, s.count))
                .collect::<Vec<_>>()
        );
    }
    let bom = rep
        .details
        .iter()
        .find(|d| d.file == "bom.md")
        .expect("bom.md 应有命中");
    if bom.pos != "bom" || bom.col != 1 {
        bail!("selftest BOM 定位不符：pos={} col={}", bom.pos, bom.col);
    }
    let table = rep
        .details
        .iter()
        .find(|d| d.file == "table.md")
        .expect("table.md 应有命中");
    if table.box_ != "table" {
        bail!("selftest 表格分类不符：box={}", table.box_);
    }
    let ffd = rep
        .details
        .iter()
        .find(|d| d.cp == 0xFFFD)
        .expect("ffd.md 应有命中");
    if !ffd.name.contains("只报不删") {
        bail!("selftest U+FFFD 名称不符：{}", ffd.name);
    }
    let _ = fs::remove_dir_all(&dir);
    println!(
        "[selftest] PASS（Cf 3 处、Zs 3 处、U+FFFD 2 处只报不删、BOM 落 bom、表格分类、干净件零命中）"
    );
    Ok(ExitCode::SUCCESS)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn zs_and_cf_classification_matches_python_ranges() {
        assert!(is_zs(0x3000) && is_zs(0x00A0) && is_zs(0x2007));
        assert!(is_cf(0x200B) && is_cf(0xFEFF) && is_cf(0xE0001));
        assert!(!is_cf(0x3000));
    }

    #[test]
    fn halfwidth_space_is_not_target_but_others_are() {
        assert!(!is_target(0x20));
        assert!(is_target(0x3000));
        assert!(is_target(0x034F));
        assert!(is_target(0xFFFD));
        assert!(!is_target('a' as u32));
    }

    #[test]
    fn name_table_is_sorted_and_covers_targets() {
        assert!(NAMES.windows(2).all(|w| w[0].0 < w[1].0));
        assert_eq!(name_of(0x3000), "IDEOGRAPHIC SPACE");
        assert_eq!(name_of(0x034F), "CGJ 组合字形连接符");
    }

    #[test]
    fn classify_detects_positions_and_boxes() {
        let chars: Vec<char> = "中\u{3000}文".chars().collect();
        assert_eq!(classify(&chars, 1, false), ("text", "between-cjk"));
        let chars: Vec<char> = "\u{3000}前导".chars().collect();
        assert_eq!(classify(&chars, 0, false).1, "line-lead");
        let chars: Vec<char> = "| a| b |".chars().collect();
        assert_eq!(classify(&chars, 3, false).0, "table");
        let chars: Vec<char> = "\u{200D}".chars().collect();
        assert_eq!(classify(&chars, 0, true).0, "fence");
    }

    #[test]
    fn py_space_matches_python_isspace_edge_cases() {
        assert!(py_is_space('\u{3000}') && py_is_space('\u{00A0}'));
        assert!(py_is_space('\u{1c}'));
        assert!(!py_is_space('\u{200B}'));
        assert_eq!(py_lstrip("\u{3000}标题"), "标题");
    }
}
