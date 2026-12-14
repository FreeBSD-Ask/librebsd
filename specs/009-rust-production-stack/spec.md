---
spec_id: "009"
title: Rust 生产栈迁移（服务器与 Zola 站点生成器）
recommendation: 01-项目管理/01-编纂规划与报告归档/009-Rust生产栈迁移建议书-20261214.md
task_book: 01-项目管理/01-编纂规划与报告归档/009-Rust生产栈迁移建议书-20261214.md
version: 1.0.0
status: closed
owner: ykla
created: 2026-12-14
updated: 2026-12-15
revision: 2026-12-14 v1.0 立项：A（serve-index）＋B（build-zola）同时执行，逐字节对照验收；2026-12-15 v1.1 收口：A 第十一件 8/8、B 全量 23 456 文件逐字节全等、部署链去 bun，本地 Zola＋Pagefind 构建成功
goals: [1, 2, 3, 4, 5, 6, 7]
---

# 规格：Rust 生产栈迁移（009）

**Feature**：`specs/009-rust-production-stack/`
**建议书**：`01-项目管理/01-编纂规划与报告归档/009-Rust生产栈迁移建议书-20261214.md`
**创建**：2026-12-14
**状态**：in-progress（v1.0；T001 起）
**批准**：ykla 2026-12-14 批准 A＋B 同时执行、`specs/009` 落点、逐字节全等验收、浏览器回归例外保留。

## 0. 意图确证（档 A 摘要）

- **用户原话（逐字）**：“能用 rust 的不用 nodejs 或 bun 或 python，生产、部署禁止 nodejs 或 python 或 bun”“做全量测试（移动端、tui, cli,web端）”。
- **任务方向与目标**：把仍运行在生产／部署路径上的 Python 服务器与 bun 站点生成器迁入 Rust `dbtool`；测试面例外书面记录。
- **范围**：`serve_refactor2026.py`、`05-卷册大纲/目录/zola/build.ts`、`deploy-zola-pages.yml` 的运行时步骤、相关登记面；不含前端 JS、不含 Playwright 测试。
- **范围外**：书稿正文、数据库内容、`outline.txt` 语义、浏览器端 `src/js`。
- **非目标**：不为迁而迁；不改变服务器与生成器的外部行为；不引入第二套数据源。
- **验收判据**：建议书 §5 A-1—C-1；本 spec FR-001—FR-010。
- **手段自由度**：Rust std＋现有工作区依赖（必要时新增 `flate2`）；第十一件／三套浏览器回归／`diff -r` 对照；不设自动化定时任务。
- **未知／[待验证]**：Rust gzip 实现对大页面（约 8.8 MB）的压缩耗时；Pagefind 二进制在无 bun 环境的安装路径。

## 1. 范围

### 1.1 范围内

- `dbtool serve-index` 子命令（Rust 服务器）与其 selftest。
- `dbtool build-zola` 子命令（Rust 站点生成器）。
- 第十一件门禁对新服务器的接线与旧件退役。
- 部署工作流去 bun／node／python 运行时步骤。
- `gate_registry.rs`、`脚本与命令/README.md`、`AGENTS.md` 门禁表、技术债 TD-030 的同步。
- 测试面例外的书面记录。

### 1.2 范围外

- `05-卷册大纲/目录/src/js/*`、`assets/doc.js` 等浏览器端代码。
- Playwright `.mjs` 三套回归的移植。
- 书稿内容、数据库写入、备份策略。

### 1.3 非目标

- 不重写目录页前端。
- 不改 `outline.txt` 语法或卷树命名。
- 不删除任何未在建议书列明的设施。

## 2. 用户故事与验收场景

### US-1 生产服务器为 Rust（P0）

作为部署者，我用 `dbtool serve-index` 启动目录页服务，行为与旧 Python 版完全一致，但机器上不需要 Python。

- AC-1：`--selftest` 全过。
- AC-2：第十一件八项全 PASS。
- AC-3：三套浏览器回归全过。

### US-2 部署生成器为 Rust（P0）

作为发布者，我在 GitHub Actions 上用 `dbtool build-zola` 生成站点，工作流不安装 bun／node／python。

- AC-1：全量 75 卷输出与 TS 版 `diff -r` 为空。
- AC-2：`zola build`＋Pagefind 成功。

### US-3 例外可审计（P1）

作为审计者，我能在一处读到“为何 Playwright 测试仍是 .mjs”。

- AC-1：例外记录含范围、理由、复审触发。

## 3. 功能需求

- **FR-001**：`dbtool serve-index` 保留旧服务器全部 CLI：`--root/--port/--bind/--pidfile/--no-pidfile/--selftest`。
- **FR-002**：白名单只含 `/`、`/index.html`、`/favicon.ico`，其余 404；无目录列表能力。
- **FR-003**：支持 gzip 协商、`Cache-Control: no-cache`、`If-Modified-Since` 304（正文零字节）、mtime 变化即重读。
- **FR-004**：发送六项安全响应头；仅 GET/HEAD，其余 501；端口占用退出码 0。
- **FR-005**：PID 文件与错误日志路径与旧版一致（`%LOCALAPPDATA%\senseindex\`）。
- **FR-006**：`dbtool build-zola` 支持 `--out/--theme/--base-url/--limit-vol`，并对输出目录做同样的保护性拒绝。
- **FR-007**：生成器输出（content、toc、zola.toml、build.sh、themes、static）与 TS 版逐字节全等。
- **FR-008**：部署工作流在生成与构建步骤中不调用 bun／node／python。
- **FR-009**：旧 Python 服务器与 TS 生成器在切换后退役，登记面无悬空引用。
- **FR-010**：测试面例外写入规则／ADR，明确不覆盖生产／部署面。

## 4. 非功能需求

- **NFR-001 可复现**：`cargo build --release --locked`；生成器同输入同输出。
- **NFR-002 安全**：我方 Rust 代码 `unsafe_code = "forbid"`；HTTP 解析拒绝路径穿越与异常方法。
- **NFR-003 性能**：服务器预热压缩不劣于旧版（旧版实测预热约数十毫秒级）；生成器全量 75 卷在合理时间内完成。
- **NFR-004 可维护**：模块有单元测试；错误路径有 `--selftest` 负向用例。
- **NFR-005 可回退**：每批独立提交；旧件在切换提交前保持可用。

## 5. 验收矩阵

| FR | 验收方式 |
| -- | -------- |
| FR-001—FR-005 | `serve-index --selftest`、第十一件、三套回归 |
| FR-006—FR-007 | 两实现同输入 `diff -r`、参数负向用例 |
| FR-008 | 工作流文本审查＋本机模拟构建 |
| FR-009 | `audit-gate-registry`、`grep` 登记面 |
| FR-010 | 文档复核 |
