# T123 全局防垃圾入库规格（FR-034）

**性质**：`specs/008-claim-doubt-evidence-base/` 扩展件，落实 FR-034（T123，008-1 Wave 0，**规格层**）。执行（改 `.gitignore`／CI）为 T901／T902，留待明示启动；本文件只定规格。

## 一、禁止入库的构建垃圾与二进制

| 类 | 模式 |
| -- | ---- |
| Rust 构建目录 | `rust/target/`（及其下 `debug/`、`release/`） |
| Windows 二进制 | `*.exe`／`*.dll`／`*.pdb`／`*.obj`／`*.lib` |
| Unix 二进制／库 | `*.o`／`*.a`／`*.so`／`*.dylib`／`*.rlib`／`*.rmeta` |
| 临时与旁路 | `_tmp/`、`script/`（一律不入库）、`*.bak*`／`*.pre`／`*.orig`／`*.rej`／`*~` |

## 二、CI 门禁方案（T902 落地）

- 新增 `tracked-binary`／`artifact` 扫描作业：对 `git ls-files` 命中上述模式即 `fail`。
- 与既有 docs 门禁、markdownlint、duckdb 版本钉定并行；不替代第五十件（Rust unsafe）。
- 旁路副本沿用第三十六件 `dbtool audit-sidecar-backup` 常态扫描。

## 三、纪律

- 已有 tracked 二进制按批 `git rm --cached` 清理并留痕。
- 新增路径仍受“根目录禁新建”红线约束。
- 本规格不实际改 `.gitignore` 或 CI；T901／T902 执行须显式启动。