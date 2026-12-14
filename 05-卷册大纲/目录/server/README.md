# 05-卷册大纲/目录 · 服务器说明

> **2026-12-14 起服务器为 Rust 实现**：`dbtool serve-index`（`rust/crates/dbtool/src/serve_index.rs`，009）。
> 原 Python 固定脚本 `serve_refactor2026.py` 同日退役；CLI 参数、PID 文件与错误日志路径、八项行为契约全部保持不变。
> 本目录只保留本说明文件。

## 启动

```bat
00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe serve-index
```

默认 `0.0.0.0:8090`（局域网可达）。常用变体：

```bat
dbtool.exe serve-index --port 8080
dbtool.exe serve-index --bind 127.0.0.1
dbtool.exe serve-index --root D:\某个其他目录
dbtool.exe serve-index --no-pidfile
dbtool.exe serve-index --pidfile D:\librebsd\_tmp\senseindex_80.pid
```

`--root` 缺省为仓库根下的 `05-卷册大纲/目录`（自当前目录向上查找 `AGENTS.md`）。

## 停止

精确停止（推荐）：pid 写在 `%LOCALAPPDATA%\senseindex\serve_refactor2026_<port>.pid`：

```bat
taskkill /F /PID <pid>
```

不要用 `taskkill /F /IM dbtool.exe`，它会杀掉本机所有 dbtool 进程。

## 访问

- 本机：`http://127.0.0.1:8090/`
- 局域网：`http://<本机IP>:8090/`（启动时脚本会打印实际 IP）

局域网需先放行入站（管理员命令行，一次即可）：

```bat
netsh advfirewall firewall add rule name=senseindex-8090 dir=in action=allow protocol=TCP localport=8090
```

删除该规则：

```bat
netsh advfirewall firewall delete rule name=senseindex-8090
```

## 行为契约

由**第十一件门禁** `dbtool audit-server-contract`（实现 `rust/crates/dbtool/src/audit_server_contract.rs`）逐项核验（八项断言，全部走真实 HTTP；被测服务器以进程内实例启动，不派生子进程）：

| 项 | 行为 |
| -- | ---- |
| **docroot 白名单** | 只服务 `/`、`/index.html`、`/favicon.ico`；其余一律 404。`data/`、`tests/`、`script/`、`_prep_*`、备份件、`catalog.json` **均不可获取** |
| **目录列表** | **结构上不存在**：实现只做白名单查表，不解析请求路径、不读目录 |
| **传输压缩** | 按需读盘并预压 gzip 缓存；`Accept-Encoding: gzip` 时发送 |
| **缓存** | `Cache-Control: no-cache`（允许存储 ＋ 强制再验证）。磁盘未变 → **304、正文 0 字节** |
| **新鲜度** | 资产 **mtime 变即重读重压** → 重装配后**无需重启服务**即拿到新版 |
| **安全响应头** | `X-Content-Type-Options: nosniff`／`Referrer-Policy: no-referrer`／`X-Frame-Options: DENY`／`Permissions-Policy`／`COOP: same-origin`／`CORP: same-origin` |
| **方法** | 仅 GET/HEAD；POST/PUT/DELETE/PATCH/OPTIONS → 501 |
| **幂等** | 端口被占用即静默退出（退出码 0），重复拉起不产生重复实例 |

### 两处刻意的取舍

1. **HSTS 不发送**：`Strict-Transport-Security` 仅在 HTTPS 下有意义，本服务为 HTTP。
2. **不设地址复用**：Windows 上 `SO_REUSEADDR` 的语义是“允许多个进程共享同一地址:端口”，开着它幂等守卫就形同虚设，会开出多个实例同时监听。监听 socket 在 `close()` 后不进入 TIME_WAIT，故此处不需要复用地址。

### 相对旧版的取舍变化（历史）

| 项 | 旧 `serve_index.py` | 现版 |
| -- | ------------------- | ---- |
| 并发 | 单线程 `HTTPServer`（省内存） | 每连接一线程（HTTP/1.1 keep-alive 下单线程会被慢客户端阻塞） |
| 协议 | `HTTP/1.0`（每请求关连接） | `HTTP/1.1`（keep-alive；`Content-Length` 必发） |
| docroot | 整棵树 | 白名单三路径 |
| 端口 | 80 | 8090（80 需管理员权限，且与 IIS／其他服务冲突面大） |

## 排错

| 现象 | 处置 |
| ---- | ---- |
| 启动没反应 | 端口被占用时**静默退出（退出码 0）**。先确认是否已有实例：`netstat -ano \| findstr :8090` |
| 启动报“白名单资产缺失” | docroot 下缺 `index.html` 或 `assets/favicon.ico`；用 `--root` 指定正确目录 |
| 无控制台看不到错误 | 看 `%LOCALAPPDATA%\senseindex\serve_refactor2026.err.log` |
| 想验证行为契约 | `dbtool audit-server-contract`（进程内起临时实例、绑 127.0.0.1、跑完即止；`--base` 测外部目标） |
