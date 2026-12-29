# FreeBSD Porter's Handbook（许可声明要求）引用卡

- **性质**：FreeBSD Porter's Handbook 第 5.8 节 Licenses，官方文档对每个 port 许可声明义务的规定
- **取件**：Tavily extract 2026-11-27，`https://docs.freebsd.org/en/books/porters-handbook/makefiles/#porting-licenses`（快照 209 187 B，UTF-8）
- **许可义务句（V57.6.2.4 A 块）**：Each port must document the license under which it is available. If it is not an OSI approved license it must also document any restrictions on redistribution.
- **口径**：官方文档（official_doc）的规范条文（L3）；ports 组件的许可声明义务是固件组件集受许可关约束的框架依据。
- **考据日期**：2026-11-27

- **补录引文（2026-12-30 b192 补 fulltext，整页文本）**：
  1. Each port must document the license under which it is available. If it is not an OSI approved license it must also document any restrictions on redistribution.
  2. If this is a license that has not been defined in the ports framework (see Predefined License List ), the LICENSE_PERMS and LICENSE_NAME must be set, along with either LICENSE_FILE or LICENSE_TEXT .
  3. For the predefined licenses, the default permissions are dist-mirror dist-sell pkg-mirror pkg-sell auto-accept .
