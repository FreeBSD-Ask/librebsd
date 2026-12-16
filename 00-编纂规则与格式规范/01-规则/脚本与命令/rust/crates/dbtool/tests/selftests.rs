//! 集成测试：把门禁自检纳入 `cargo test`（判据非空 + CI 覆盖）。
//!
//! 失败时逐个报出未通过项；全部自检必须返回通过，否则本测试失败。

#[test]
fn all_gate_selftests_pass() {
    let results = dbtool::selftest_registry::all();
    let failed: Vec<&str> = results
        .iter()
        .filter(|(_, ok)| !*ok)
        .map(|(n, _)| *n)
        .collect();
    assert!(
        failed.is_empty(),
        "以下自检未通过：{}（共 {} 项）",
        failed.join("、"),
        results.len()
    );
    assert!(!results.is_empty(), "注册表不应为空");
}
