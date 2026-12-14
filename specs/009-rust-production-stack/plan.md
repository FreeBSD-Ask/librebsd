# 计划：Rust 生产栈迁移（009）

## 1. 技术路线

### 1.1 A 服务器：`crates/dbtool/src/serve_index.rs`

```text
clap 子命令 serve-index
  ├─ ServeArgs { root, port, bind, pidfile, no_pidfile, selftest }
  ├─ AssetCache（Mutex<HashMap<rel, Asset>>）
  │    Asset { raw: Vec<u8>, gzip: Vec<u8>, mtime: SystemTime, ctype: &'static str }
  ├─ handle_connection(stream, cache, root)
  │    ├─ 解析请求行（方法、目标、版本）
  │    ├─ 解析头（If-Modified-Since、Accept-Encoding，大小写不敏感）
  │    ├─ 方法分派：GET／HEAD → respond；其余 → 501
  │    └─ keep-alive：HTTP/1.1 默认持久，Content-Length 必发
  └─ main loop：TcpListener::bind；错误码 10048／10013 → 退出 0
```

- **日期**：`chrono`（工作区已有）解析 IMF-fixdate，并与 `SystemTime` 比较秒级。
- **gzip**：`flate2::write::GzEncoder`，`Compression::new(6)`，mtime 固定 0（确定性）。
- **线程**：每连接 `std::thread::spawn`，无连接上限（与旧版 daemon_threads 等价）。
- **PID**：`%LOCALAPPDATA%\senseindex\serve_refactor2026_<port>.pid`；`--pidfile` 覆盖路径。
- **错误日志**：`%LOCALAPPDATA%\senseindex\serve_refactor2026.err.log`（UTC 时间戳＋错误摘要）。
- **安全**：白名单查表，不接受任何路径拼接；不解析 `..`。

### 1.2 B 生成器：`crates/dbtool/src/build_zola.rs`

- 解析 `outline.txt`：复用或提取工作区现有 outline 解析逻辑，保持与 TS 版相同的行规则（卷／章／节／小节、`@@` 注、`> ` 导言、`! ` 定位注）。
- 树扫描：卷目录 `第N卷-*`、章 `第M章-*`、节 `A.B-*`、小节 `A.B.C-*.md`，缺失即报错退出 1。
- 输出：与 TS 版相同的文件集合与内容（含 JSON 缩进 2 格、末尾换行、TOML 字符串转义等价）。
- 输出保护：拒绝仓库根、大纲根、目录根与文件系统根。
- 对照：TS 版先跑一次到 `outA`，Rust 版到 `outB`，`diff -r outA outB` 必须为空。

### 1.3 部署工作流

- `deploy-zola-pages.yml`：删除 `setup-bun` 与 `bun add -g pagefind`；改为
  1. 构建 `dbtool`（release，`--locked`）；
  2. `dbtool build-zola --out ... --theme ... --base-url ...`；
  3. 下载 Pagefind 官方二进制并按 SHA-256 校验；
  4. `zola build` 与 `pagefind --site public`。
- 平台 action（checkout、upload-pages-artifact 等）自身由 GitHub 的 Node 运行器执行，属平台事实，不列入本项目运行时。

## 2. 测试策略

| 层 | 内容 |
| -- | ---- |
| 单元 | 请求解析、日期比较、gzip 往返、白名单、outline 解析、TOML 转义、路径保护 |
| selftest | 服务器起临听实例，断言 200／404／304／gzip／501／HEAD |
| 契约 | 第十一件对 Rust 服务器八项 |
| 浏览器 | visual／full_matrix／fullsize 三套指向 Rust 服务器 |
| 生成器对照 | 全量 75 卷 `diff -r` 为空；`--limit-vol 1` 对照；缺参数／坏主题负向 |
| 部署 | 本机以 Rust 生成器重建站点并 `zola build`＋Pagefind |

## 3. 迁移顺序

1. 写 `serve_index.rs`＋单元测试；接线 clap。
2. 第十一件支持对 `dbtool serve-index` 起服务的对照（必要时加 `--server` 参数或临时环境变量）。
3. 双实现契约对照全过后，删 Python 件，更新登记面，提交。
4. 写 `build_zola.rs`；TS 版保留到 `diff -r` 全等。
5. 切换部署工作流；删除 `build.ts`；更新 ADR-0030 的引用面与 README。
6. 例外记录＋收口门禁。

## 4. 回退

- 每步独立提交；服务器切换前 Python 件保持可运行；生成器切换前 TS 版保持可用。
- 回退＝`git revert` 对应提交，不涉及数据。
