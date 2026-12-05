//! JSON 字符串转义（与 Python `json.dumps(ensure_ascii=False)` 同口径）。
//!
//! 只转义引号、反斜杠与 C0 控制字符；非 ASCII 字符原样输出。此前 `embed`、
//! `longline_status`、`build_theme_index` 各带一份同样的循环，合并到此处。

pub(crate) fn escape_json(out: &mut String, text: &str) {
    for c in text.chars() {
        match c {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            '\u{08}' => out.push_str("\\b"),
            '\u{0c}' => out.push_str("\\f"),
            c if (c as u32) < 0x20 => out.push_str(&format!("\\u{:04x}", c as u32)),
            c => out.push(c),
        }
    }
}
