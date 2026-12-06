# T121 改题台账置空准备（FR-030）

**性质**：`specs/008-claim-doubt-evidence-base/` 扩展件，落实 FR-030（T121，008-1 Wave 0，**准备**）。实际置空在各卷进入作业前**惰性执行**（属 Wave 1 各组），本文件定操作口径。

## 一、按卷惰性置空步骤（单卷进入作业前）

1. 读 `05-卷册大纲/映射/title-design/V{NN}.tsv`。
2. 新列 `status_pre008` 存入当前 `status` 值（保留原状态，可回退）。
3. `status` 列置空（`title`／`thesis` 旧稿保留，不删）。
4. 同批重签 `05-卷册大纲/映射/title-design/approved/V{NN}.title.ok` 与 `approvals.tsv` 重批行，避免 `ledger_sha256` 失效阻断合并器。
5. 置空后按 FR-029 重拟：每子节先拟 5 候选（T≥4、S≥4 门槛）再五维择优，写 `title_candidate`，键 `target_uid`。

## 二、回退

- `status_pre008` 保留原值，可整卷回退。
- `title`／`thesis` 旧稿不删，改题只写新版本（`title_version` 留史）。

## 三、执行状态

- T121 本批仅**准备**（规则就绪）；不实际置空任何卷。首卷 V75 第 1 章样本先行供审（FR-029），再全量。
- 置空须与改题同批，避免台账与树不一致。