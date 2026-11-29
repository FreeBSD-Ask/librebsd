# ADR-0024：目录页 JSON-LD 转义与备份归档解包过滤——两项安全加固的威胁模型与判据

- **状态**：已接受（2026-11-28 Semgrep／Mimosa 补扫提出，2026-11-29 补测试、ADR 与 CI 接线）
- **日期**：2026-11-29
- **裁决人**：ykla
- **执行者**：主代理
- **复审日期**：2027-02-28
- **替代关系**：无（承接 ADR-0012 写盘后校验、ADR-0016 备份留痕纪律的安全面）

## 1. 形式

- **目录页 JSON-LD 转义**：`assemble_index.py` 新增 `_escape_script_json()`，把注入 `<script>` 的 JSON 文本中的 `</` 统一替换为 `<\/`；JSON-LD（hasPart 卷名）与 UI 文案（`UI_JSON`）同口径。只替换 `</`，其余 `/` 原样；JSON 语义不变（RFC 8259：`\/` 与 `/` 等价）。
- **备份归档解包过滤**：`backup_databases.py` 新增 `_extract_members()`，对已打开的 tar 调 `extractall(dst, filter="data")`（PEP 706）；`_extract_archive()` 为按路径打开的薄包装，`verify_archive()` 阶段三改走该函数。
- **判据**：`assemble_index.py --selftest` 由 3 例扩到 6 例（新增 `</script>` 载荷转义、普通 JSON 不改写、迷你 script 块只剩 1 个真实结束标签）；`backup_databases.py --selftest` 新增 6 例（普通成员可解、FIFO 被拒、字符设备被拒、表数不足判 `archive_incomplete`、gzip 截断判 `archive_open_failed`、完整归档 PASS）。
- **CI 接线**：`ci.yml` 安装 `duckdb==2.0.0`（运行时基线，cp312-abi3 wheel 兼容 3.14 runner），新增非 `continue-on-error` 的“安全加固自检”步，两项 `--selftest` 不过即整轮失败。

## 2. 矛盾

- 不做 JSON-LD 转义的后果：卷名等数据若含 `</script>`，目录页的 `<script type="application/ld+json">` 会被提前闭合，后续内容被解析为 HTML——构成存储型 XSS 面（数据来自大纲与注文，属本仓可控但非恒定可信的输入）。
- 不做解包过滤的后果：`verify_archive()` 会解包来自历史备份槽或人工放置的归档；`extractall` 默认信任成员路径，`..`、绝对路径、符号链接与设备文件可写出目的目录之外，或创建特殊文件。
- 受影响者：目录页读者（脚本注入面）；备份主机（任意写／特殊文件）；备份校验结论的可信度。

## 3. 正面

- 能力：两项注入面在数据进入 HTML／文件系统之前被关闭；判据从“代码看起来安全”变为“可执行的负路径自检”。
- 受益者：目录页读者、备份主机、后续维护者（回归有 CI 拦）。
- 验证方式：本机 `assemble_index.py --selftest` 6/6、`backup_databases.py --selftest` 6/6；CI 的“安全加固自检”步；`assemble_index.py --check` 产物零漂移（当前数据无 `</`）。

## 4. 负面

- 成本：JSON-LD 输出在含 `</` 时多一个反斜杠（字节略增，解析结果不变）；`filter="data"` 会拒绝符号链接与特殊成员，若未来归档格式引入链接，`verify_archive` 将判失败。
- 风险：①转义只覆盖 `</`，若未来把 JSON 注入非 script 上下文（如属性或注释），需要另一套转义；②`--selftest` 的负路径样本用 stdlib 构造，规则若随 Python 版本变化需同步复核；③CI 新增 duckdb 依赖，安装失败会让整轮红。
- 边界：不改变归档格式与备份轮换策略；不替代 `claimdb_guard.py` 的写库门禁；不覆盖目录页其它注入点（CSS／JS 源文件为仓内固定件，不由数据注入）。

## 5. 承担者

| 负面 | 承担者 | 承担时点 |
| ---- | ------ | -------- |
| 转义面只覆盖 script 上下文 | 主代理 | 新增注入点时同批复核 |
| `filter="data"` 拒绝链接型归档 | 备份线 | 归档格式变更时评估 |
| CI duckdb 安装失败 | 主代理 | 依赖升级或 runner 变更时 |

## 6. 过去依据

- 2026-11-28 Mimosa 全树深扫：`tarfile.extractall` 未加过滤与 `.replace("</", "<\\/")` 的缺失被列为待修项（台账 `Mimosa深扫处置台账-20261128.tsv`）。
- 2026-11-28 Semgrep 补扫：同两项被独立复现（`Semgrep处置台账-20261128.tsv`，FIXED）。
- Sourcery PR #2 复核：要求为两项安全改动补正／负路径测试与 ADR＋威胁模型（2026-11-28 行级评论）。

## 7. 现在依据

- 本机实测：`assemble_index.py --selftest` 6 例全过；`backup_databases.py --selftest` 6 例全过（含真 parquet 的正路径）。
- 负路径实测：FIFO 与字符设备成员在 `filter="data"` 下抛 `SpecialFileError`；gzip 尾部截断走 `archive_open_failed`；表数不足走 `archive_incomplete`。
- 产物实测：`assemble_index.py --check` 无漂移（现有数据不含 `</`，转义为恒等变换）。

## 8. 将来失效条件

- 目录页不再内嵌 JSON-LD 或 UI 文案改走外部 JSON 文件——JSON-LD 转义失效，应删该分支并重审本 ADR。
- 归档格式改为非 tar（如 zstd＋目录树）或引入合法链接成员——`data` 过滤器判据需重写。
- Python 移除 `filter` 参数或改变 `data` 过滤器语义——负路径自检会先红，按新语义更新。

## 9. 0 信任校验

- 不采信“数据都是自己写的”：卷名与注文经多批机器写入，按不可信输入处理。
- 不采信“归档都是计划任务产的”：历史槽与人工放置件同样会被 `verify_archive` 打开，按不可信归档处理。
- 不采信“测试跑过即安全”：自检只证明过滤器被调用与基本拒绝行为，不证明 stdlib 无漏洞；残余风险由 Python 安全更新承担。

## 10. 自由影响

- 不改变读者可见界面与交互；转义后的 JSON 仍可被标准解析器读取。
- 不引入账户、遥测或外部服务；两项改动均在本地进程内完成。
- 归档校验仍可离线执行，不依赖网络。

## 11. 安全和解

- 资产：目录页公开 HTML（XSS 面）、备份归档与主机文件系统。
- 对手：向大纲／注文注入 `</script>` 的数据写入者；向备份目录放置恶意归档者；误操作。
- 攻击面：`<script>` 内嵌 JSON 的结束标签解析；`tarfile.extractall` 的成员路径与类型。
- 信任边界：数据进入装配器前不设信任；归档进入 `verify_archive` 前不设信任。
- 现有控制：`_escape_script_json()`（`</`→`<\/`）；`filter="data"`（拒绝绝对路径、越界、外链、特殊文件）；两项 `--selftest` 与 CI 接线。
- 残余风险：stdlib 过滤器自身漏洞；未来新增注入点未覆盖；含合法链接的归档被误拒。
- 证据：自检输出（6/6＋6/6）、`assemble_index.py --check` 零漂移、CI 步骤日志。
- 代价：每次装配多一次字符串替换；每次归档校验多一次过滤器判定；CI 多装一个 wheel。
- 失效条件：Python 版本低于 3.12（`filter` 不可用）；归档格式变更；注入上下文变更。

## 12. 复审触发

- 时间：2027-02-28（季度）。
- 事件：目录页新增数据注入点、归档格式变更、Python 安全公告涉及 tarfile／HTML 解析、CI 依赖升级、ykla 要求复审。
- 复审动作：复核 §4 负面与 §11 残余风险，补负路径样本，更新本 ADR 状态与复审日期。
