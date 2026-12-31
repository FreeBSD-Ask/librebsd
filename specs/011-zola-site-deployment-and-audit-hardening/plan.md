# 计划：Zola 部署链审计门禁、主题钉定与缓存治理（011）

1. 源文层：用 pulldown 兼容的转义规则修复 37 个文件（块引 `#`→`\#`、顶层 shell `#`→`\#`、4 个跳级标题改 `##`、4 个坏链绝对化/字面转义）。
2. 生成器：`build_zola.rs` 章索引与首页补 `edit_path`；`site.json` 切 `rss.xml`/`atom.xml`、`feed_url` 置空。
3. 部署链：工作流钉 v1.2.0、最小权限、缓存 dbtool target、`zola check`、Release 资产安装 `zola-sep-audit`、阻断审计、精确体积告警。
4. 工具链：`dbtool cache` 增加 coverage profile 与 Unix exe 识别；`dbtool gc` 保护 release 二进制并覆盖 `llvm-cov-target`；预算说明更新。
5. 文档与治理：README、ADR-0030 修订、ADR-0035、spec 011 四件套与台账增量行。
6. 验证：`cargo test --locked -p dbtool`、`cargo build --release --locked -p dbtool`、推送 main、等待并核验 Pages 部署与线上页面/审计。
