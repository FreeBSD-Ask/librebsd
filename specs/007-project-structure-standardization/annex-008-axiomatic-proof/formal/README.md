# 复现指南（P4）

**性质**：007 annex 008 的 P4 复现文件（T042）；证书 `certificate.json` 的命令、依赖与版本依据。

## 一、目录

| 路径 | 内容 |
| ---- | ---- |
| `公理化体系.md` | 签名 Σ、A01—A30、D1—D8、T1—T20 |
| `traceability.tsv` | 目标→公理→定理→证据 |
| `versions.tsv` | 工具版本、命令、退出码、状态 |
| `corpus.md` | 声明语料域与映射约定 |
| `extract_corpus.py` | 只读抽取器：DB→`data/*.tsv`＋`snapshot.json` |
| `data/` | 语料域 TSV 与快照指纹 |
| `verify_axioms_008.py` | P1 自检 ＋ P3 闭包检查 ＋ 夹具 ＋ 证书 |
| `fixtures/` | T024 六类负向夹具 |
| `Axioms.tla`／`tlc-run/` | TLC 审阅状态机模型、输出、收据 |
| `axioms.als`／`alloy-run/` | Alloy 关系反例搜索与收据 |
| `Axioms.lean`／`Proofs.lean`／`lakefile.lean`／`lean-toolchain` | Lean 形式模型与核心引理 |
| `lean-build/` | Lean 构建输出（构建后生成；可再生，按体积预算不入库） |
| `certificate.json`／`verification_output.txt` | 证书与可读输出 |
| `limitations.md`／`review.md` | 边界与独立复核 |

## 二、依赖与版本

| 工具 | 版本 | 获取 | 校验 |
| ---- | ---- | ---- | ---- |
| Python | 3.15.2 | 本机 | `python --version` |
| DuckDB（Python 包） | 2.0.1 | 本机 user site | `python -c "import duckdb; print(duckdb.__version__)"` |
| Java | 25.0.5.1 | 本机 | `java -version` |
| Alloy | 6.2.0（`alloy.jar`） | Maven：`org.alloytools.alloy.dist-6.2.0.jar`；本地存 `%USERPROFILE%\lean-work\jars\alloy.jar`（不入库） | sha256 `6037cbeee0e8423c1c468447ed10f5fcf2f2743a2ffc39cb1c81f2905c0fdb9d` |
| TLA+ TLC | tla2tools v1.7.4（TLC 2.19） | `https://github.com/tlaplus/tlaplus/releases/download/v1.7.4/tla2tools.jar` | sha256 `936a262061c914694dfd669a543be24573c45d5aa0ff20a8b96b23d01e050e88` |
| Lean | 4.37.0-rc1 | `https://github.com/leanprover/lean4/releases/download/v4.37.0-rc1/lean-4.37.0-rc1-windows.zip` | 见 `lean-build/build.txt` |
| mathlib4 | commit `b45695272517b829e78c16232d72630858fcf690` | `lake update` 按 `lakefile.lean` 拉取 | 同上 |

TLC jar 与 Alloy jar 为二进制，按项目规则不入库；复跑时放回 `%USERPROFILE%\lean-work\jars\`，或按上表 URL 重取并按 sha256 核对。Lean 工具链解包在 `%USERPROFILE%\lean-work\lean4\`，`bin/` 加入 `PATH` 后使用。`_tmp/` 有清理机制，不放长期依赖。

## 三、复跑

```bash
cd specs/007-project-structure-standardization/annex-008-axiomatic-proof/formal

# 1) P1 形式系统自检（正负夹具）
"C:/Program Files/Python315/python.exe" verify_axioms_008.py --selftest

# 2) 语料域抽取（只读；写 data/ 与 snapshot.json）
"C:/Program Files/Python315/python.exe" extract_corpus.py

# 3) P3 全量检查
"C:/Program Files/Python315/python.exe" verify_axioms_008.py --all

# 4) 六类负向夹具
"C:/Program Files/Python315/python.exe" verify_axioms_008.py --fixtures

# 5) 证书与可读输出
"C:/Program Files/Python315/python.exe" verify_axioms_008.py --certificate

# 6) 证书是否过期
"C:/Program Files/Python315/python.exe" verify_axioms_008.py --stale

# 7) TLC（在 formal/ 下）
java -XX:+UseParallelGC -cp "$USERPROFILE/lean-work/jars/tla2tools-1.7.4.jar" \
  tlc2.TLC -config tlc-run/Axioms.cfg -workers 1 -metadir tlc-run/states Axioms.tla

# 8) Lean（工具链 bin 在 PATH；首跑先 lake update）
export PATH="$USERPROFILE/lean-work/lean4/lean-4.37.0-rc1-windows/bin:$PATH"
lake update
lake build 2>&1 | tee lean-build/build.txt
```

## 四、退出码

| 命令 | 0 | 非 0 |
| ---- | ---- | ---- |
| `--selftest` | 基线与 7 个负向夹具全命中 | 有未命中 |
| `--all` | 判决 `PASS`／`PASS_WITH_GAPS` | `FAIL` |
| `--fixtures` | 6／6 命中 | 有 MISS |
| `--certificate` | 同 `--all` | `FAIL` |
| `--stale` | 指纹一致 | 证书过期 |

## 五、证书口径

- 证书绑定 `data/snapshot.json` 的指纹；指纹＝各 TSV sha256 按文件名排序拼接后再 sha256。
- `snapshot.json` 同时记录两库 sha256；库变更即指纹变更，证书过期。
- 判决 `PASS_WITH_GAPS` 表示：无未解释违反，但有已登记缺口（见 `limitations.md` §五）。
- 未运行层（A08 逐字保真；Lean 未跑时）不写入结论。

## 六、常态复跑（T050）

- **季度重跑**：每季末执行 §三 第 1—8 步；连续两季零引用则按 `13-软件工程/00-philosophy.md` §9 降级。
- **对象变更即重证**：两库 sha256 或任一 TSV 变化后，`--stale` 返回非 0，须重抽取、重验证、重出证书。
- **证书过期不冒充现行**：旧证书保留作历史记录，但不得引用为当前证据。
- **变更留痕**：`certificate.json` 的 `generated_at`、`corpus.fingerprint` 与 `versions` 构成一次重跑的三元组；三次元组任一变化即新证书。

