## 改了什么

<!-- 一句话说明本 PR 的目的与范围 -->

## 为什么

<!-- 关联 Issue，说明问题与依据 -->

## 改动面

- [ ] 规则／模板／号文（`00-编纂规则与格式规范/`、`05-卷册大纲/目录/` 号文）
- [ ] 门禁脚本（`rust/crates/*`）
- [ ] CI／工作流（`.github/`）
- [ ] 大纲内容树（`05-卷册大纲/`）
- [ ] 目录页装配源（`data/outline.txt`、`data/ui-strings.json`、`src/`、`assets/`）
- [ ] 数据库相关
- [ ] 仅文档

## 跑过的门禁

<!-- 逐条列出命令与结果；未过的项请如实写出并说明原因 -->

```text
cargo fmt --all -- --check                 → 
cargo clippy --workspace --all-targets -- -D warnings → 
cargo test --workspace                     → 
dbtool <相关子命令>                        → 
```

## 检查项

- [ ] 未手改 `05-卷册大纲/目录/index.html`（装配产物走 `dbtool assemble-index`）
- [ ] 未提交 `*.duckdb` 工作副本
- [ ] 文本为 UTF-8 无 BOM、LF 换行，无直角引号、无 AI 不可见字符
- [ ] 未在根目录新建路径（或已获维护者同意并在 Issue 中留痕）
- [ ] 涉及结构／计数变动时，已同步本文中受其影响的周边文件与夹具
