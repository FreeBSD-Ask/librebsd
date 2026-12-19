//! 门禁自检注册表：把各模块的 `--selftest`（正负夹具）纳入 `cargo test`。
//!
//! 目的：让“判据非空”在 CI 的单元测试作业内也跑一遍，而不是只靠命令行手工触发；
//! 覆盖率统计随之覆盖这些路径。只收录**自包含**（临时夹具、不依赖真实数据库／网络）
//! 且返回值可直接判定（`u8`／`bool`）的自检；返回 `ExitCode` 的模块仍由 CLI 触发
//! （`ExitCode` 无稳定内省接口，不在此强读）。

/// 逐个执行自检并返回 (名称, 是否通过)。
pub fn all() -> Vec<(&'static str, bool)> {
    vec![
        ("serve_index", crate::serve_index::selftest() == 0),
        ("proofread_forms", crate::proofread_forms::selftest() == 0),
        ("rule_dup", crate::rule_dup::selftest() == 0),
        ("anchor_pairs", crate::anchor_pairs::selftest() == 0),
        (
            "anchor_pair_order",
            crate::anchor_pair_order::selftest() == 0,
        ),
        (
            "page_budget",
            crate::page_budget::selftest()
                .map(|c| c == 0)
                .unwrap_or(false),
        ),
        ("wo007_idempotency", crate::wo007_idempotency::selftest().0),
        ("audit_memory", crate::audit_memory::selftest() == 0),
    ]
}
