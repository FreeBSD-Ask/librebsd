# launchd.plist(5) — System wide and per-user daemon/agent configuration files 引用卡

- **性质**：Apple Inc. 页面（`https://keith.github.io/xcode-man-pages/launchd.plist.5.html`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b251；source_url 四键查重见考据注）
- **source_url**：<https://keith.github.io/xcode-man-pages/launchd.plist.5.html>
- **quote（逐字，1 处）**：
  1. The presence of this key specifies that the daemon expects to be run as if it were launched from inetd. For new projects, this key should be avoided.
- **考据注**：本件是 launchd.plist(5) 手册页（macOS Xcode man 页镜像 keith.github.io；页脚 Darwin／30 July, 2019；HTML；2027-01-02 curl 直取；经 script/_008_1_html2txt.py 抽取：块级元素分段、段内空白归并，引文按抽取文本逐字）。查重：库内 source_url 含 launchd.plist 者零条（既有 ref5485 为 launchd 架构论文条目、无 source_url），V60 树内无此 URL，故新建。另核 Apple 开源仓库 apple-oss-distributions/launchd 的 launchd.plist.5（2009-05-01）同有 inetdCompatibility 与 Sockets 两键，但无 For new projects 一句；本卡取其较新版本。页面记：inetdCompatibility 键表示守护进程预期如从 inetd 启动般运行，对新项目此键应避免；Sockets 键指定按需套接字，守护进程须以 launch_activate_socket(3) 取回描述符副本。
- **考据日期**：2027-01-02（V60 补证批 b251；official_doc／L3）
