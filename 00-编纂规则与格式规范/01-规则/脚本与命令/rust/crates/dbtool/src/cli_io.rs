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

/// 子命令参数解析结果（`parse()` 返回，`dispatch()` 消费）。
pub(crate) enum Parsed<T> {
    Opts(T),
    Help,
    Err(String),
}

/// 统一处理 `parse()` 结果：`Help` 打印帮助并返回 0；`Err` 按 argparse 口径打印
/// `<usage>\n<prog>: error: <msg>` 并返回 2；`Opts` 原样交回。
///
/// 返回 `Err(exit_code)` 表示调用方应直接 `return Ok(exit_code)`。此前各模块
/// `run()` 各抄一份同样的分派序言，合并到此处以消除重复。
pub(crate) fn dispatch<T>(
    parsed: Parsed<T>,
    help: &str,
    usage: &str,
    prog: &str,
) -> Result<T, std::process::ExitCode> {
    match parsed {
        Parsed::Opts(o) => Ok(o),
        Parsed::Help => {
            flush(help, "");
            Err(std::process::ExitCode::SUCCESS)
        }
        Parsed::Err(msg) => {
            let err = format!("{usage}\n{prog}: error: {msg}\n");
            flush("", &err);
            Err(std::process::ExitCode::from(2))
        }
    }
}
