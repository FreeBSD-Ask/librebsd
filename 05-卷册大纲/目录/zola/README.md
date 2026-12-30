# 目录站生成器（Zola）

把 `05-卷册大纲/` 的卷册大纲与卷树生成一个 Zola 站点，主题使用
[zola-vitepress-theme](https://github.com/FreeBSD-Ask/zola-vitepress-theme)。
生成器只读大纲、卷树、站点资源与 `site.json` 配置；站点内容、侧栏、上一页／下一页都在构建期派生，不向源树回写。

## 数据源（只读）

- `05-卷册大纲/目录/data/outline.txt`：显示真值，提供卷／章／节／小节四级题名、卷导言、节注与卷级定位注。
- `05-卷册大纲/第NN卷-…/第M章-…/A.B-…/`：卷树，一个小节一个 Markdown 文件，正文原样进入站点。
- `05-卷册大纲/目录/assets/`：站点图标（`logo.svg`、`favicon.ico`、`apple-touch-icon.png`）；复制哪些文件由站点配置的 `site_assets` 决定。
- `05-卷册大纲/目录/zola/site.json`：站点配置（标题、描述、默认语言、主题选项、Zola 顶层设置、站内文案模板与站点资源文件名）。生成器里不再硬编码书名、图标名、主题名与站内文案。

`outline.txt` 与卷树必须一一对应；缺文件、节号重复或题名对不上时生成器直接报错退出，不产出半成品。

## 站点配置（`zola/site.json`）

```json
{
  "title": "站点标题",
  "description": "站点描述",
  "default_language": "zh-CN",
  "site_assets": ["logo.svg", "favicon.ico", "apple-touch-icon.png"],
  "extra": { "site_title": "…", "logo": "logo.svg", "nav": [], "social_links": [] },
  "zola": { "minify_html": true, "feed_limit": 20, "markdown": { "highlighting": { "light_theme": "github-light" } } },
  "content": { "volume_heading": "第 {no} 卷 {title}", "home_body": "…" }
}
```

- 顶层 `title`、`description`、`default_language` 写入生成 `zola.toml`；`theme` 名从 `--theme` 的 `theme.toml` 顶层 `name` 读取，`themes/<name>/` 目录名随之同步。
- `extra` 是主题选项表，全部键通用透传到生成站点 `zola.toml` 的 `[extra]`（支持嵌套对象与对象数组；字符串里的 `{base_url}` 会替换为命令行基址，例如 `feed_url`）。
- `zola` 可选，覆盖生成器写出的 Zola 顶层默认值（`minify_html`、`feed_limit`、`feed_filenames`、`generate_sitemap`、`generate_robots_txt`、`skip_content_templating`、`slugify`、`markdown.highlighting`、`link_checker` 等；不支持的键直接报错）。`markdown`、`highlighting`、`slugify`、`link_checker`、`search` 的子键与取值按 Zola 0.23.6 源码严格校验（含 `highlighting.theme` 与 `light_theme`/`dark_theme` 互斥），写错在生成阶段报出，不再等到 `zola build` 才失败。
- `content` 是站内文案模板：`volume_heading`、`chapter_heading`、`volume_summary`、`chapter_index_heading`、`volume_description`、`chapter_description`、`volume_toc_label`、`chapter_toc_label`、`root_toc_label` 与 `home_body`；占位符如 `{no}`、`{title}`、`{vol_title}`、`{chapter_title}`、`{ch_count}`、`{sec_count}`、`{sub_count}`、`{vol_count}`、`{volume_rows}` 由生成器代入。
- `site_assets` 列出从 `目录/assets/` 复制到生成站点 `static/` 的文件名（只接受单段文件名，拒绝目录分隔符）。

## 生成

```sh
cd 05-卷册大纲/目录/zola

"../../../00-编纂规则与格式规范/01-规则/脚本与命令/rust/target/release/dbtool" build-zola \
  --out ../../../_tmp/zola-site \
  --theme ../../../zola-vitepress-theme \
  --base-url https://docs.bsdcn.org/librebsd \
  --site-config site.json
```

构建前用主题仓库的统一脚本装一次 Pagefind（官方 Rust 扩展版二进制，不经
npm／bun，校验 SHA-256）：

```sh
bash <zola-vitepress-theme>/scripts/install-pagefind.sh
# 脚本把 pagefind_extended 与 pagefind 链接装到主题仓库的 .local/bin；
# CI 会写入 GITHUB_PATH，本地把该目录加入 PATH 即可。
cd ../../../_tmp/zola-site
sh build.sh
```

参数：

- `--out`：输出目录，必须为空或可安全重建；脚本会拒绝把仓库根、`05-卷册大纲/` 或 `目录/` 当输出目录。
- `--theme`：zola-vitepress-theme 的仓库路径。CI 检出到 `theme/`，本地指向工作副本；生成器读取其 `theme.toml` 顶层 `name` 并只复制运行期需要的 `templates/`、`sass/`、`static/` 与主题声明文件到 `themes/<name>/`。
- `--base-url`：站点绝对地址，不带末尾斜杠；项目页必须包含 `/librebsd`。
- `--site-config`：站点配置 JSON；缺省时读 `05-卷册大纲/目录/zola/site.json`。
- `--limit-vol N`：只生成前 N 卷，供本地试构建，不作为部署产物。

生成器写出以下内容：

- `content/_index.md`：首页，含全书指标与卷目表。
- `content/vNN/_index.md`：卷页，含卷导言、定位注与章目。
- `content/vNN/cMM/_index.md`：章页，含节标题锚点与小节链接。
- `content/vNN/cMM/A-B-C.md`：小节页，正文取自卷树同名文件。
- `toc.json`：首页与根侧栏（全部卷）。
- `toc.doc.vNN.json`：卷页侧栏（章目）。
- `toc.doc.vNN.cMM.json`：章页与小节页侧栏数据（本章树）。
- `zola.toml`、`build.sh`、`pagefind.yml`、`static/` 图标、`themes/<主题名>/` 主题运行期文件。

`build.sh` 是主题仓库 `scripts/build-site.sh` 的逐字节副本；侧栏顶边与顶栏长标题
由站点配置 `extra` 里的 `sidebar_offset` 与 `nav_title_fit` 控制，生成器不再
输出站点级 CSS 覆盖，首页卷目表沿用主题的 Markdown 表格样式。

## 构建

```sh
cd ../../../_tmp/zola-site
sh build.sh
```

`build.sh` 依次执行 `zola build`、把 `public/feed.xml` 复制为 `public/feed.rss`、优先用
`pagefind_extended`（缺失时回退标准版并告警）生成搜索索引。Zola 版本 0.23.6，Pagefind
固定 1.6.0（官方扩展版二进制），仓库内不保存包管理清单。

## 部署

`.github/workflows/deploy-zola-pages.yml` 在以下情况下触发：

- `05-卷册大纲/目录/**`、`05-卷册大纲/SUMMARY.md` 或工作流文件本身发生变动；
- 每日 18:00 UTC（北京时间次日 02:00）定时构建，收取卷树正文改动；
- 手动 `workflow_dispatch`。

不在每次卷树提交时部署：全书 19 363 页、产物约 970 MB（2026-12-30 实测 970,167,114 字节，距 1 GB 十进制上限 1,000,000,000 仅余 29,832,886 字节，约 2.98%），逐次提交会连续触发全量重建与
重复上传。目录结构变动时立即部署，正文改动由每日定时任务收口；需要即时发布时手动触发。

流程：检出书稿 → 检出主题（固定到 `v1.2.0` 提交 SHA，见下节） → 安装 Zola 0.23.6 →
构建 `dbtool` → 运行主题 `scripts/install-pagefind.sh` 安装扩展版 Pagefind →
`dbtool build-zola` 生成站点 → `sh build.sh` → 上传 `public/` → 部署 GitHub Pages。
`base_url` 取 `configure-pages` 的输出并归一化为 HTTPS；缺失时回退到
`https://docs.bsdcn.org/librebsd`。工作流内所有第三方 action 按 40 位提交 SHA 钉定。

## 主题版本固定 {#theme-pin}

部署工作流检出主题仓库时固定到 `v1.2.0` 的完整提交 SHA
`64dd6f6385d92c4f887203fee27f8e4cb74403a0`，不使用可移动的 `main` 分支：
标签（`v1`、`v1.x.y`）在服务端可以被移动，只有提交 SHA 与执行的渲染文件一一对应，
可避免分支移动或误推带来的渲染漂移与供应链风险。标签只用于解析提交，核对后仍写 40 位 SHA。

升级主题时：

1. 阅读主题仓库的 CHANGELOG 与 GitHub Release，选定目标版本 `vX.Y.Z`。
2. 解析并核对发布标签对应的提交 SHA（`commits/<ref>` 对轻量标签与附注标签都适用）：

   ```sh
   gh api repos/FreeBSD-Ask/zola-vitepress-theme/commits/v1.2.0 --jq .sha
   # 64dd6f6385d92c4f887203fee27f8e4cb74403a0
   ```

   把 `v1.2.0` 换成目标版本，确认输出与主题仓库 Tags 页面一致；也可以用
   `git ls-remote https://github.com/FreeBSD-Ask/zola-vitepress-theme.git refs/tags/<版本>` 复核。
3. 禁止回选 `v1.1.0`（早于 2026-12-30 审计修复，会撤销阻断审计与渲染修复）；只选经回归验证的 `v1.2.0` 或更新版本。修改 `.github/workflows/deploy-zola-pages.yml` 的 `ref:` 与行尾版本注释，同步更新本文件
   与 ADR-0030 中的 SHA，提交后用 `workflow_dispatch` 手动运行一次部署工作流确认通过。

## 站点约定

- 路由：`/vNN/`、`/vNN/cMM/`、`/vNN/cMM/A-B-C/`；章页保留旧站锚点
  `{#vol-<卷>-ch-<章>-sec-<节>}`，便于旧链接继续定位。
- 侧栏：首页只列卷（`toc.json`），卷页只列本章目（`toc.doc.vNN.json`），章页与小节页显示
  本章树（`toc.doc.vNN.cMM.json`）：主题按 `toc.doc.<卷>.<章>.json` 自动取章级数据，
  第一卷第 1 章实测 38 项，即章组、“本卷目录”与“本章目录”两个入口、5 个节、30 个小节。
  整卷树不进侧栏是产物体积所限，实测外推会让全书多出约 1.5 GB，超过 GitHub Pages 上限。
- 搜索：Pagefind 静态索引，首页与各内容页共用顶部搜索框。
- 体积：全书 19 363 个小节页，本地全量 `public/` 2026-12-30 实测 970,167,114 字节（约 970 MB，含 Pagefind 索引），
  低于 GitHub Pages 1 GB 上限。

## 实测基线（2026-12-09，本地）

- 规模：75 卷、539 章、3 918 节、19 363 小节，与 `outline.txt` 全量对齐，零差异。
- 构建：Zola 生成 19 363 页与 614 个 section，约 15.6 s；Pagefind 索引约 17.8 s。
- 浏览器验证：首页、卷页、章页、小节页、搜索、暗色模式、移动端抽屉与横向溢出检查全部通过。
- 主题兼容：以 zola-vitepress-theme `main`（`git archive` 导出的干净副本；2026-12-23 起
  部署固定到发布提交，2026-12-30 起为 `v1.2.0` 提交 `64dd6f63…`）构建通过；部署工作流先执行 `zola check --skip-external-links`，构建后运行阻断式 `zola-sep-audit`（普通模式，缺二进制即失败），站内链接与产物资源均由门禁覆盖。
- 线上：2026-12-09 部署到 `https://docs.bsdcn.org/librebsd/` 成功，首页、卷页、章页、
  小节页、`feed.rss` 与 Pagefind 索引均返回 200；站点经 Cloudflare 前置，自动化浏览器
  访问会被挑战页阻断，线上以状态码与产物哈希核对，交互行为用本机构建验证。
