# 检查清单：Zola 部署链审计门禁、主题钉定与缓存治理（011）

- [x] Check 001 spec 011 与建议书同号配对，`specs/README.md` 有 011 行。
- [x] Check 002 `cargo test --locked -p dbtool` 通过。
- [x] Check 003 `cargo build --release --locked -p dbtool` 成功。
- [x] Check 004 37 个源文文件无残留块引标题、无顶层多余 H1、无跳级标题、无 4 个坏 URL。
- [x] Check 005 章索引与首页 `edit_path` 指向仓库中真实存在的文件。
- [x] Check 006 `site.json` 使用 `["rss.xml","atom.xml"]` 且 `feed_url` 为空。
- [x] Check 007 工作流 `ref` 为 v1.2.0 提交 SHA；`build` 作业不含 `pages: write`。
- [x] Check 008 工作流包含 `zola check --skip-external-links` 与阻断 `zola-sep-audit` 步骤。
- [x] Check 009 体积告警按 1e9 字节输出实际余量与百分比。
- [x] Check 010 `dbtool cache clean --profile coverage --dry-run` 列出 `llvm-cov-target`；`dbtool gc` 默认不含 `rust/target/release`。
- [x] Check 011 README 与 ADR-0030/ADR-0035 口径一致。
- [ ] Check 012 Pages 部署运行 success 且线上站点/审计复核通过（待推送后验证）。
