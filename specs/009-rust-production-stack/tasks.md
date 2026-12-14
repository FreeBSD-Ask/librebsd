# 任务：Rust 生产栈迁移（009）

- [x] **T001** 建 `specs/009-rust-production-stack/` 四件套与建议书，跑第四十九件（PASS）。
- [x] **T002** 实现 `crates/dbtool/src/serve_index.rs`（白名单、gzip、304、安全头、501、PID、日志、selftest）＋单元测试。
- [x] **T003** clap 接线 `serve-index`，`--selftest` 通过（9 项）。
- [x] **T004** 第十一件对 Rust 服务器跑契约对照（八项 PASS）；selftest 对缺陷服务器 A/B/D/F 命中。浏览器回归不依赖生产服务器（夹具自起服务），三套件已全过。
- [x] **T005** 退役 `serve_refactor2026.py`，同步 `gate_registry.rs`、`脚本与命令/README.md`、`AGENTS.md`、目录 server README、流程规则 05／06。
- [x] **T006** 实现 `crates/dbtool/src/build_zola.rs`（outline 解析、树扫描、全量输出、参数与保护）。
- [x] **T007** 全量 75 卷 Rust 与 TS 输出 `diff -r` 为空（23 456 文件）；`--limit-vol 2` 对照为空；负向三例消息与退出码一致。
- [x] **T008** 切换 `deploy-zola-pages.yml` 去 bun，Pagefind 改官方二进制 SHA-256 校验；本机 Zola 0.23.6＋Pagefind 1.6.0 完整构建成功。
- [x] **T009** 退役 `05-卷册大纲/目录/zola/build.ts`，ADR-0030 加迁移注记，zola README 更新。
- [ ] **T010** 记录 Playwright 测试面例外（`tests/README.md` 与 spec FR-010 已记；如需独立 ADR 待批）。
- [ ] **T011** 收口门禁：fmt／clippy／test、门禁、`audit-spec-pairing`、`audit-engineering-practice`、`audit-gate-registry`。
