# 任务：Rust 生产栈迁移（009）

- [ ] **T001** 建 `specs/009-rust-production-stack/` 四件套与建议书，跑第四十九件。
- [ ] **T002** 实现 `crates/dbtool/src/serve_index.rs`（白名单、gzip、304、安全头、501、PID、日志、selftest）＋单元测试。
- [ ] **T003** clap 接线 `serve-index`，`--selftest` 通过。
- [ ] **T004** 第十一件对 Rust 服务器跑契约对照（八项 PASS）；三套浏览器回归指向 Rust 服务全过。
- [ ] **T005** 退役 `serve_refactor2026.py`，同步 `gate_registry.rs`、`脚本与命令/README.md`、`AGENTS.md`、TD-030、目录 server README。
- [ ] **T006** 实现 `crates/dbtool/src/build_zola.rs`（outline 解析、树扫描、全量输出、参数与保护）＋单元测试。
- [ ] **T007** 全量 75 卷 Rust 与 TS 输出 `diff -r` 为空；`--limit-vol 1` 对照；负向参数用例。
- [ ] **T008** 切换 `deploy-zola-pages.yml` 去 bun，Pagefind 改二进制校验；本机模拟构建成功。
- [ ] **T009** 退役 `05-卷册大纲/目录/zola/build.ts`，更新 ADR-0030 引用面与 README。
- [ ] **T010** 记录 Playwright／`node --check` 例外（规则或 ADR）。
- [ ] **T011** 收口门禁：fmt／clippy／test、四层门禁、三套回归、`audit-spec-pairing`、`audit-engineering-practice`、`audit-gate-registry`。
