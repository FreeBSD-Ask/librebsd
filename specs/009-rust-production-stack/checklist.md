# 检查清单：Rust 生产栈迁移（009）

## 规格与登记

- [ ] Check 001 建议书与 spec 同号配对，`specs/README.md` 有 009 行。
- [ ] Check 002 第四十九件 `audit-spec-pairing --check` PASS。
- [ ] Check 003 意图确证含目标、非目标、验收判据。

## A 服务器

- [ ] Check 010 `dbtool serve-index --selftest` 全过（200／404／304／gzip／501／HEAD／白名单／端口占用）。
- [ ] Check 011 第十一件八项全 PASS。
- [ ] Check 012 三套浏览器回归全过（服务由 Rust 提供）。
- [ ] Check 013 PID 文件与错误日志路径与旧版一致。
- [ ] Check 014 `serve_refactor2026.py` 已退役，登记面无悬空引用，`audit-gate-registry` PASS。

## B 生成器

- [ ] Check 020 `dbtool build-zola` 参数与 TS 版一致（缺参、坏主题、输出目录保护）。
- [ ] Check 021 全量 75 卷 `diff -r` 为空。
- [ ] Check 022 `--limit-vol 1` 输出对照为空。
- [ ] Check 023 部署工作流无 bun／node／python 步骤（平台 action 除外）。
- [ ] Check 024 无 bun 环境下 `zola build`＋Pagefind 成功。
- [ ] Check 025 `build.ts` 已退役，ADR-0030／README 引用已更新。

## 质量与例外

- [ ] Check 030 `cargo fmt --check`／`clippy -D warnings`／`test --workspace` 全绿。
- [ ] Check 031 四层门禁（g1—g4）全绿。
- [ ] Check 032 测试面例外有书面记录且不覆盖生产／部署面。
- [ ] Check 033 本批提交说明列出所用门禁与结果。
