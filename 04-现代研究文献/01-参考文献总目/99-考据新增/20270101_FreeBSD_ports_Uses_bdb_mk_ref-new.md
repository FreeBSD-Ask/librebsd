# FreeBSD ports Mk/Uses/bdb.mk（USES=bdb 框架：Berkeley DB 版本选择） 引用卡

- **性质**：The FreeBSD Project 页面（`https://cgit.freebsd.org/ports/plain/Mk/Uses/bdb.mk`）
- **数据库**：新建 ref（2027-01-01 V60 补证批 b212；source_url 四键查重见考据注）
- **source_url**：<https://cgit.freebsd.org/ports/plain/Mk/Uses/bdb.mk>
- **quote（逐字，4 处）**：
  1. _DB_PORTS=		5 18
_DB_DEFAULTS=	5
#
#   Since 2020-12-02, this name is not fitting too much but
#   retained for now for compatibility. The name of this variable
#   is subject to change especially once db6 were removed.
  2. # WITH_BDB6_PERMITTED
# 			- If defined, BerkeleyDB 6 is added to the
# 			  default version set, making it eligible even
# 			  if not already installed. This is due to its
# 			  stricter Affero GNU Public License.
  3. # INVALID_BDB_VER
#			- This variable can be defined when the port does not
#			  support one or more versions of Berkeley DB.
  4. # Compatiblity hack:
# upgrade older plussed versions to 5+
_BDB_OLDPLUSVERS=4+ 40+ 41+ 42+ 43+ 44+ 45+ 46+ 47+ 48+
- **考据注**：查重：库内无 Mk/Uses/bdb.mk（仅有 Mk/bsd.port.mk ref11224）。本件为 FreeBSD ports 树的 USES=bdb 框架文件，记可选版本 _DB_PORTS=5 18、默认 _DB_DEFAULTS=5、WITH_BDB6_PERMITTED 与 AGPL 之注、INVALID_BDB_VER 与旧版升 5+ 之制。
- **考据日期**：2027-01-01（V60 补证批 b212；official_doc／L3）
