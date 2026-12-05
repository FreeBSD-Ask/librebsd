//! 控制台输出与平台换行（各子命令共用）。
//!
//! Python 版脚本以文本模式 `print` 输出，Windows 上换行写成 CRLF；Rust 版
//! 统一经此模块把逻辑 `\n` 转成平台换行，保持与 Python 版逐字节同构。
//! 此前每个移植模块各带一份 `nl`/`flush`，合并到此处以消除复制粘贴。

pub(crate) fn nl() -> &'static str {
    if cfg!(windows) { "\r\n" } else { "\n" }
}

/// 把逻辑换行 `\n` 转为平台换行后写出（等价 Python print 的文本模式 stdout/stderr）。
pub(crate) fn flush(out: &str, err: &str) {
    use std::io::Write;
    let mut so = std::io::stdout();
    let _ = so.write_all(out.replace('\n', nl()).as_bytes());
    let _ = so.flush();
    let mut se = std::io::stderr();
    let _ = se.write_all(err.replace('\n', nl()).as_bytes());
    let _ = se.flush();
}
