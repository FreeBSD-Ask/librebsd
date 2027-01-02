# An overview of NSS internals（Mozilla NSS 旧文档，mozilla/nss 仓库 doc/rst/legacy） 引用卡

- **性质**：Mozilla Foundation 页面（`https://raw.githubusercontent.com/mozilla/nss/main/doc/rst/legacy/an_overview_of_nss_internals/index.rst`）
- **数据库**：新建 ref（2027-01-01 V60 补证批 b211；source_url 四键查重见考据注）
- **source_url**：<https://raw.githubusercontent.com/mozilla/nss/main/doc/rst/legacy/an_overview_of_nss_internals/index.rst>
- **quote（逐字，4 处）**：
  1. Storage consists of multiple files: a key database file, which contains your secret keys, and a certificate database file which contains the public portion of your own certificates, the certificates of peers or CAs, and a list of trust decisions (such as to not trust a built-in CA, or to explicitly trust other CAs). Examples for the database files are key3.db and cert8.db, where the numbers are file version numbers.
  2. a DBM library that implements the classic database storage, and finally a core NSS library for the big set of “everything else”. Newer generations of the database use the SQLite database to allow concurrent access by multiple applications.
  3. A third file contains the list of external PKCS#11 modules that have been registered to be used by NSS. The file could be named secmod.db, but in newer database generations a file named pkcs11.txt is used.
  4. Only NSS is allowed to access and manipulate these database files directly; a programmer using NSS must go through the APIs offered by NSS to manipulate the data stored in these files.
- **考据注**：查重：库内无 mozilla/nss 仓库来源。本件为 Mozilla NSS 仓库的旧文档 an_overview_of_nss_internals（reStructuredText 原文，raw.githubusercontent.com），逐字取自原文（空白归一）。文记 NSS 数据库文件为 key3.db 与 cert8.db、另件为 secmod.db 或 pkcs11.txt、NSS 有实现经典数据库存储的 DBM 库、新版数据库代际改用 SQLite。
- **考据日期**：2027-01-01（V60 补证批 b211；official_doc／L3）
