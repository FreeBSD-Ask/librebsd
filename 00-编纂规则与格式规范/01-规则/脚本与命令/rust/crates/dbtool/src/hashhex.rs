//! 摘要的十六进制表示。
//!
//! sha2 0.11 起 `finalize()` 返回 `hybrid_array::Array`，不再实现 `LowerHex`，
//! 故统一在下层转小写十六进制，避免各模块各写一份。

/// 小写十六进制。
#[must_use]
pub fn hex(bytes: &[u8]) -> String {
    bytes.iter().map(|b| format!("{b:02x}")).collect()
}
