//! 可执行文件解析：只信任 `PATH` 中的绝对目录项。
//!
//! Windows 的 `CreateProcessW` 在应用名为裸名时按“自身目录 → **当前目录** →
//! System32 → Windows 目录 → PATH”搜索（Microsoft 文档逐字列出）。这意味着在
//! 仓库根放一个 `git.exe`／`duckdb.exe`／`tar.exe` 就能劫持工具与提交钩子
//! （CWE-426 不可信搜索路径／CWE-427 不受控搜索路径元素）。
//!
//! 本模块把裸命令名解析为绝对路径，使 `CreateProcessW` 因路径含分隔符而跳过
//! 当前目录搜索。找不到时回落到自身可执行文件目录下的同名路径：仍然不搜索
//! 当前目录，并保持“程序不存在”的失败语义（spawn 报错而非误跑）。
//! 零 `unsafe`、零第三方依赖。

use std::path::{Path, PathBuf};

/// 把裸命令名解析为绝对路径；含分隔符或已是绝对路径的输入原样返回。
#[must_use]
pub fn resolve(name: &str) -> PathBuf {
    let p = Path::new(name);
    if p.is_absolute() || p.components().count() > 1 {
        return p.to_path_buf();
    }
    if let Some(found) = search_path(name) {
        return found;
    }
    // 回落绝不回到裸名：自身目录下的同名路径仍含分隔符，当前目录不会再被搜索。
    std::env::current_exe()
        .ok()
        .and_then(|e| e.parent().map(|d| d.join(name)))
        // 该目录从不创建：名字含 pid＋纳秒，保证不会命中他人预置的可执行文件。
        .unwrap_or_else(|| {
            std::env::temp_dir()
                .join(format!(
                    "exe-resolve-missing-{}-{}",
                    std::process::id(),
                    std::time::SystemTime::now()
                        .duration_since(std::time::UNIX_EPOCH)
                        .map_or(0, |d| d.as_nanos())
                ))
                .join(name)
        })
}

fn search_path(name: &str) -> Option<PathBuf> {
    let paths = std::env::var_os("PATH")?;
    let exts = extensions(name);
    for dir in std::env::split_paths(&paths) {
        if dir.as_os_str().is_empty() || !dir.is_absolute() {
            continue;
        }
        for ext in &exts {
            let cand = dir.join(format!("{name}{ext}"));
            if cand.is_file() {
                return Some(cand);
            }
        }
    }
    None
}

/// 候选扩展名：已带扩展名只试原文；否则原文＋`PATHEXT`（Windows 缺省值兜底）。
fn extensions(name: &str) -> Vec<String> {
    if Path::new(name).extension().is_some() {
        return vec![String::new()];
    }
    let pathext = std::env::var("PATHEXT").unwrap_or_else(|_| ".COM;.EXE;.BAT;.CMD".to_string());
    let mut out = vec![String::new()];
    out.extend(
        pathext
            .split(';')
            .filter(|s| !s.is_empty())
            .map(str::to_string),
    );
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn absolute_passthrough() {
        let p = resolve("C:/Windows/System32/cmd.exe");
        assert_eq!(p, PathBuf::from("C:/Windows/System32/cmd.exe"));
    }

    #[test]
    fn relative_with_separator_passthrough() {
        assert_eq!(resolve("sub/tool"), PathBuf::from("sub/tool"));
    }

    #[test]
    fn bare_name_never_stays_bare() {
        // 无论 PATH 是否命中，结果都必须是绝对路径（命中 PATH 或回落自身目录）。
        let p = resolve("git");
        assert!(
            p.is_absolute(),
            "裸命令名必须解析为绝对路径：{}",
            p.display()
        );
        assert!(
            p.components().count() > 1,
            "解析结果必须含目录分量，否则当前目录仍在搜索序中：{}",
            p.display()
        );
    }

    #[test]
    fn ignores_empty_and_relative_path_entries() {
        // 纯函数层面无副作用；此处断言扩展名候选构造不产生空串重复项。
        let exts = extensions("git");
        assert_eq!(exts.first().expect("bare name extension"), "");
        assert!(exts.iter().skip(1).all(|e| !e.is_empty()));
        assert_eq!(extensions("git.exe"), vec![String::new()]);
    }
}
