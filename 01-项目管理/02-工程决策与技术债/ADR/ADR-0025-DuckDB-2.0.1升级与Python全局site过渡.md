# ADR-0025：DuckDB 2.0.1 升级与 Python 全局 site 过渡

- **状态**：已接受（2026-11-30，ykla 全权接管期间执行）
- **日期**：2026-11-30
- **裁决人**：用户（ykla，2026-11-30 令：全量 DuckDB 2.0.1 实际升级）
- **执行者**：主代理
- **复审日期**：2027-01-23
- **替代关系**：不替代 ADR-0017；ADR-0017 的“2.0.0 迁移与逻辑导出导入”继续有效，本 ADR 只把运行时版本从 2.0.0 抬到 2.0.1，并记录 Python 全局 site 的过渡安排。

## 1. 形式

- **决策**：DuckDB 运行时由 **2.0.0 升至 2.0.1 LTS**。存储格式仍为 **69**（2.0 家族），2.0.1 可读 2.0.0 写的库；1.5 及更早不可读 69。
- **执行面**：
  - **DuckDB CLI v2.0.1**：`C:\Users\ykla\AppData\Local\Microsoft\WinGet\Links\duckdb`，作为正式 SQL 执行面（`dbtool` Rust 编排调用）。
  - **Python duckdb 2.0.1**：装于 user site（`C:\Users\ykla\AppData\Roaming\Python\Python315\site-packages`），普通模式生效；三备份计划任务（pythonw 普通模式）使用 2.0.1。
  - **Python 全局 site 仍为 2.0.0**：`C:\Program Files\Python315\Lib\site-packages` 只读（当前会话无管理员权限），故 `-I` 隔离模式仍解析 2.0.0。这是**过渡遗留**，不是正式执行面；T14 Rust/CLI 工具链接管后 Python DB 入口全部退出。
- **基线**：`duckdb-version-baseline.txt` 由 `2.0.0` 改为 `2.0.1`；Python 侧以普通模式运行版本校验，Rust `dbtool version --strict` 以 CLI 2.0.1 为准。

## 2. 矛盾

不作升级：2.0.0 已非最新补丁版；2.0.1 含 SECRET 作用域、`enable_external_access` 远程路径遍历、Brotli CVE-2026-111497、内核 CVE-2026-97945 等安全修复。继续停留在 2.0.0 会把已知安全问题带入长期运行。

## 3. 正面

- 安全修复与补丁级行为修正到位；存储格式不变，无需全库重写。
- CLI 与 Python user site 同步 2.0.1；三备份任务普通模式即用 2.0.1。
- Rust/CLI 正式执行面不依赖 Python 全局 site，T14 后 `-I` 遗留自然消失。

## 4. 负面

- **全局 site 只读**：无法把 2.0.1 装入全局 site；`-I` 仍为 2.0.0，形成“同一机器两个 Python 版本”的过渡态。
- **混版本风险**：`-I` 与普通模式可能分别用 2.0.0／2.0.1 打开同一库；两者存储格式同为 69，数据安全，但版本校验口径会分叉。
- **管理员依赖**：若需彻底消除 `-I` 遗留，须管理员提权安装全局 2.0.1，或等 T14 完成 Python 淘汰。

## 5. 行为变化核对（2.0.1）

| 项 | 2.0.1 变化 | 本项目核对 |
| -- | ---------- | ---------- |
| `SECRET` 作用域 | 不再按前缀误匹配 | `rg "CREATE SECRET"` 无命中，登记“不适用” |
| `UPDATE ... FROM`／`MERGE` | 恢复 1.x 语义；同目标多源匹配结果可能不确定 | 唯一使用点 `_full_ingest_all.py` 的 `MERGE INTO reference_duplicates`，ON 为 `primary_reference_id+duplicate_reference_id+duplicate_type`，源为单行，目标最多一组；幂等性不变 |
| 扩展仓库 | `allow_extension_repositories` 默认 `hosts` | 未使用扩展仓库配置，登记“不适用” |
| 安全修复 | SECRET／external access／Brotli／内核 | 升级即覆盖；内核项按官方环境要求处理 |

## 6. 验收

| 判据 | 结果 |
| ---- | ---- |
| CLI 版本 | `duckdb --version` = v2.0.1 |
| Python 普通模式 | `duckdb.__version__` = 2.0.1 |
| Python `-I` | 2.0.0（已知过渡遗留，非正式执行面） |
| 基线 | `duckdb==2.0.1` |
| 全库可读 | Rust/CLI 扫描 336 库；storage 69（v2）／64（v1）均可读 |
| 抽样审计 | `dbtool audit metadata`、`claimdb_guard` 抽样 PASS |
| 备份任务 | 下次 06:51／07:05／07:26 正常使用 2.0.1 普通模式 |

## 7. 回退

- Python：`pip install --user duckdb==2.0.0`（user site），或管理员全局回退。
- CLI：WinGet 安装 2.0.1 之前的版本；不影响库文件。
- 库：存储格式未变，无需回灌；若未来写入格式变化，按 ADR-0017 用既有归档 `IMPORT DATABASE`。

## 8. 将来失效条件

1. 全局 site 获得管理员提权并装入 2.0.1，`-I` 遗留消失；
2. T14 Rust/CLI 完成 Python DB 入口清零，Python 版本不再进入正式路径；
3. 2.0.1 发现存储格式或行为回归，需回退 2.0.0；
4. 上游发布 2.0.2 或更高补丁版，按新 ADR 复审。

## 9. 承担者

| 负面 | 承担者 | 承担时点 |
| ---- | ------ | -------- |
| 全局 site 2.0.0 过渡遗留 | 主代理 | 2026-11-30 起登记；T14 完成后消除 |
| Python 普通模式／`-I` 版本分叉 | 主代理 | 每次写库与备份前核版本 |
| CLI 2.0.1 与 Rust/CLI 工具链接管 | 主代理 | T14 批次 |
| 2.0.1 行为回归与回退 | 主代理＋ykla | 发现回归时立即 |

## 10. 过去依据

- 2026-10-24 ADR-0017：DuckDB 1.5.5→2.0.0 采用逻辑导出导入；存储格式 69；既有归档回退。
- 2026-11-17 1.4 LTS 结束支持；2.0 LTS 成为最低受支持线。
- 2026-11-29 数据库重构任务书 v1.0 与 T1—T12 执行；工具链仍以 Python 为主。

## 11. 现在依据

- DuckDB 2.0.1 LTS 于 2026-11-20 发布，为 2.0 LTS 首个补丁版；未宣布存储格式变更。
- 本机实测：CLI `duckdb --version` = v2.0.1；Python 普通模式 `duckdb.__version__` = 2.0.1；`-I` 仍为 2.0.0（全局 site 只读）。
- 基线 `duckdb-version-baseline.txt` 已于 2026-11-30 改为 `duckdb==2.0.1`；ADR-0025 与本条互为证据。
- 安全修复：SECRET 作用域、`enable_external_access=false` 远程路径遍历、Brotli CVE-2026-111497、内核 CVE-2026-97945。

## 12. 0 信任校验

- **独立复现**：CLI 版本取 `duckdb --version`；Python 版本取普通模式与 `-I` 两路；基线取文件首行 `版本锁定：duckdb==`；存储版本取 `SELECT tags FROM duckdb_databases()` 的 `storage_version`。
- **交叉验证**：Rust `dbtool version --strict` 以 CLI 2.0.1 为准；Python 门禁普通模式 2.0.1；`-I` 2.0.0 仅作过渡披露，不作正式校验。
- **证据位置**：本 ADR §6、`duckdb-version-baseline.txt`、`12-数据库备份/backup_log.jsonl`、T13 执行记录。

## 13. 自由影响

- 不影响读者可见界面与目录页离线打开。
- CLI/Rust 接管后，数据库工具链不再依赖 Python 全局 site；`-I` 遗留随 T14 消失。
- 仍保留 ADR-0017 的库回退通道；存储格式未变，回退成本低于 2.0.0 迁移。

## 14. 安全和解

- 升级覆盖已知安全修复；接受“全局 site 2.0.0 过渡”作为短期风险，条件是：正式写库/备份走普通模式或 Rust/CLI 2.0.1，`-I` 不作正式路径，T14 完成后清除。
- 不接受长期双版本；若 2027-02-28 前 T14 未完成，复审并升级为管理员提权或另立 ADR。

## 15. 复审触发

- 上游发布 2.0.2 或更高补丁版；
- 全局 site 提权并装入 2.0.1；
- T14 完成 Python DB 入口清零；
- 存储格式或 2.0.1 行为回归；
- 2027-02-28 定期复审。
