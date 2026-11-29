# ADR-0023：SonarCloud 静态分析接入——内建 Sonar way 门、代码面取源与覆盖率留白

- **状态**：已接受（2026-11-29 ykla 令“必须过 SonarCloud Code Analysis Quality Gate”）
- **日期**：2026-11-29
- **裁决人**：ykla
- **执行者**：主代理
- **复审日期**：2027-02-28
- **替代关系**：无（与 CodeQL `codeql.yml`、Mimosa／Semgrep 安全线并列，不替代任何既有门禁）

## 1. 形式

- 新增 `.github/workflows/sonarcloud.yml`：`push`（仅 `main`）、`pull_request`、`workflow_dispatch` 三种触发；`actions/checkout` 全历史检出；`SonarSource/sonarqube-scan-action@v8.5.1`（40 位 SHA 钉定）执行扫描；令牌取仓库 secret `SONAR_TOKEN`（Analysis 权限 user token）。
- 新增 `.github/sonar-project.properties`（根目录禁新建文件，见 AGENTS.md 红线 8；由工作流 `-Dproject.settings` 显式指定）：项目键 `FreeBSD-Ask_librebsd`、组织 `freebsd-ask`；`sonar.sources=.` 全树取源后排除非代码面与第三方／生成物（`旧大纲-20261023/`、`03-原始史料库/`、`_tmp/`、`script/`、`dvd6/`、`login-db/`、`.trae/`、`axe.min.js`、`*.min.js`、`*.min.css`、装配产物 `05-卷册大纲/目录/index.html`、历史 HTML 归档、平行语料 HTML）；`sonar.python.version=3.14`；`sonar.qualitygate.wait=true`（门不过即工作流失败）。
- 新代码基线：`sonar.projectVersion=2026.11.29-baseline`。首次 main 分析（e301ee7dd）把全量代码当新代码，存量 45 bug／189 漏洞使内建 Sonar way 门红；以该版本建立 `previous_version` 基线，此后质量门只判该分析之后的增量，存量问题保留在 Overall Code 供逐步偿还。
- 质量门＝SonarCloud 内建 **Sonar way**（免费版不允许自定义门；实测 `qualitygates/select` 返回 403“Organization … is not allowed to modify Quality gates”）。
- 覆盖率：`sonar.coverage.exclusions=**/*`，显式声明本项目不采集覆盖率；Sonar way 的“新代码覆盖率 ≥80%”在无“lines to cover”时由平台按无数据忽略。

## 2. 矛盾

- 不做的后果：SonarCloud 项目 2026-11-28 建库后从未分析，`quality_gates/project_status` 长期为 `NONE`；PR 列表没有 `@sonarqubecloud` 检查，安全与质量面只有 CodeQL／Semgrep／Mimosa 三家，缺一家独立 SAST 复核。
- 受影响者：维护者（合并前少一道独立判据）；评审流程（用户 2026-11-29 明令该检查为合并前置）。

## 3. 正面

- 能力：PR 与 main 都有独立静态分析结论，`SonarCloud Code Analysis` 检查成为可见门；Python／JS／CSS／HTML 的可靠性、安全热点、重复率与可维护性评级进入机器判据。
- 受益者：维护者与评审者；后续安全线（Mimosa／Semgrep）可与 Sonar 结论交叉。
- 验证方式：`gh pr checks`／`gh api repos/.../commits/<sha>/check-runs` 同时可见 `SonarCloud Code Analysis`（App 装饰）与 `SonarCloud 静态分析`（workflow）；**以 workflow 的 success 作为门禁结论**，App 的 neutral／not computed 不算通过。PR 的 `/api/qualitygates/project_status` 应为 `OK`；main 首次分析为 `not computed`，完成第二次分析或手动 dispatch/重跑后才可计算。

## 4. 负面

- 成本：每次 push／PR 增加约 2—5 分钟分析；SonarCloud 免费版仅内建门，无法按项目调整条件；`sonar.qualitygate.wait=true` 会让门红直接表现为工作流失败。
- 风险：①免费版对自定义门的限制使“覆盖率留白”只能靠 `sonar.coverage.exclusions` 表达，若日后误删该行，存量无测试代码会让新代码覆盖率判据恒红；GitHub check 摘要中的 `0.0% Coverage on New Code` 是“未采集”而非“达标通过”，判读时须结合本 ADR；②`sonar.sources=.` 会把一次性脚本与历史工具一并纳入，存量问题形成基线噪声（`script/**` 已在 `sonar.exclusions` 排除，ADR 早前“一并纳入”的表述按当前配置修正）；③`SONAR_TOKEN` 的实际 scope 未从仓库侧证实为独立 Analysis 权限，轮换与撤销需人工跟进；④fork PR 与 Dependabot PR 拿不到仓库 secret，工作流已显式跳过，不能把其 skipped 当作 Sonar 通过。
- 存量债务：首次 main 分析实测 45 bug／189 漏洞／132 code smell（54 719 ncloc）；基线只把质量门的作用面限定为新增代码，不等于债务已清，偿还随各脚本线触碰时推进。
- 边界：不替代 `ci.yml` 的离线门禁套件（Sonar 结果依赖外部服务，不可离线复现）；不承担文档语料（Markdown／TSV）的质量判定；不承担依赖漏洞（SCA 在当前计划不可用）。

## 5. 承担者

| 负面 | 承担者 | 承担时点 |
| ---- | ------ | -------- |
| 免费版门条件不可调 | 主代理 | 每次改 `.github/sonar-project.properties` 前复核计划能力 |
| 存量问题基线噪声 | 各脚本线 | 触碰相应脚本时按 Sonar 新代码判据处置 |
| `SONAR_TOKEN` 轮换 | ykla／主代理 | 令牌泄露或人员变动时 |

## 6. 过去依据

- 2026-11-28 安全工具补充扫描：Sonar Secrets 已跑 1 356 件，但项目从未做过完整分析（`project_analyses/search` total=0）。
- 2026-11-28 ykla 令：安全扫描三工具（Mimosa／Semgrep／Sonar）结论应可复核；Sonar 缺分析面属未闭环项。
- `流程规则/06-门禁体系.md`“工具与门禁的接线”：工具已文档化 ≠ 工具已生效——本 ADR 把 Sonar 从“手工 CLI 扫描”接到 PR 检查面。

## 7. 现在依据

- 2026-11-29 实测：组织 `freebsd-ask` 默认新代码口径 `previous_version`；内建门 id 9；`qualitygates/copy` 可建副本但 `delete_condition`／`select` 均 403。
- 2026-11-29 实测：`/api/authentication/validate` 通过；`SONAR_TOKEN` 已写入仓库 secret（`gh secret list` 可见）。
- 2026-11-29 首次 main 分析（e301ee7dd）：`new code = 全量`，`QUALITY GATE STATUS: FAILED`（存量 45 bug／189 漏洞／132 code smell，54 719 ncloc，0 hotspot）；随后以 `sonar.projectVersion=2026.11.29-baseline` 建基线，后续只判增量。
- Sonar 文档：质量门对“新代码行数 <20”的覆盖率与重复率条件有 fudge factor；无 “lines to cover” 时覆盖率条件不成立。

## 8. 将来失效条件

- 组织升级到 Team／Enterprise 计划——可建自定义门，应重审“覆盖率留白”并优先恢复覆盖率条件。
- 项目建立可复现的单测与覆盖率产物（如 `coverage.xml`）——删除 `sonar.coverage.exclusions=**/*`，在 CI 生成并上传覆盖率。
- SonarCloud 改为 GitHub App 自动分析（Automatic Analysis）且能力等价——本工作流可退役，但需重新验证 PR 装饰与门禁等待语义。

## 9. 0 信任校验

- “免费版不可自定义门”不采信文档推断：以 `qualitygates/select` 与 `delete_condition` 的实际 403 响应为准（响应原文已留在本 ADR §7）。
- 分析范围不采信“Sonar 只认代码文件”的默认行为：显式列出排除项，避免历史 HTML 归档与平行语料 HTML 误入。
- 门槛结论不采信本地 CLI：以 PR 上 `SonarCloud Code Analysis` 检查与 `project_status` API 的双源结果为准。

## 10. 自由影响

- 不改变读者可见交付物与目录页行为；分析产物只进 SonarCloud 项目页，不回写仓库。
- 不引入账户、遥测或私有格式锁定；`SONAR_TOKEN` 只存于 GitHub 仓库 secret，不落入任何提交与产物。
- 公开仓库的 SonarCloud 项目为 public 可见（与 GitHub 仓库公开性一致），分析结论可导出、可复核。

## 11. 安全和解

- 资产：仓库源码（Python／JS／CSS／HTML）、`SONAR_TOKEN`、SonarCloud 项目设置。
- 对手：误配置、令牌泄露、第三方 action 供应链篡改、外部服务不可用。
- 攻击面：GitHub Actions 第三方 action、仓库 secret、SonarCloud SaaS 接口。
- 信任边界：SonarCloud 服务侧执行分析；仓库侧只提供只读源码与 secret；工作流 `permissions` 仅 `contents: read` 与 `pull-requests: read`。
- 现有控制：action 40 位 SHA 钉定；`SONAR_TOKEN` 仅放入仓库 secret，fork／Dependabot PR 跳过；`sonar.qualitygate.wait=true` 使门红可见；排除项防止第三方与生成物进入分析面。
- 残余风险：免费版门条件不可调；`SONAR_TOKEN` 的实际 scope 未能从仓库侧证实为最小权限，需人工轮换与审计；SonarCloud 规则集升级可能引入新告警。
- 证据：PR 的 `SonarCloud 静态分析` workflow 结论为 success、`SonarCloud Code Analysis` App 装饰为 success；`/api/qualitygates/project_status?pullRequest=<n>` 为 `OK`；main 首次分析为 `not computed`，重跑后转 success；`gh secret list` 可见令牌名（值不可见）。
- 代价：每次分析 2—5 分钟；令牌管理与计划能力跟踪。
- 失效条件：SonarCloud 计划升级／降级、GitHub App 断开、令牌撤销。

## 12. 复审触发

- 时间：2027-02-28（季度）。
- 事件：组织计划升级到 Team／Enterprise、首次质量门红、`SONAR_TOKEN` 轮换、SonarCloud 规则集或默认门变更、仓库转为私有。
- 复审动作：复核 §4 负面清单与技术债，确认覆盖率留白是否仍必要，更新本 ADR 状态与复审日期。
