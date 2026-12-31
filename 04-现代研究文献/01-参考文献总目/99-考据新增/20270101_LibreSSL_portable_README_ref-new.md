# LibreSSL portable（官方 portable 仓库 README） 引用卡

- **性质**：The LibreSSL Project 官方页面（`https://github.com/libressl/portable`）
- **数据库**：新建 ref（2027-01-01 V60 补证批 b204；source_url 四键查重见考据注）
- **source_url**：<https://github.com/libressl/portable>
- **quote（逐字，9 处）**：
  1. LibreSSL is a fork of OpenSSL 1.0.1g developed by the OpenBSD project. Our goal is to modernize the codebase, improve security, and apply best practice development processes from OpenBSD.
  2. LibreSSL provides much of the OpenSSL 1.1 API. The OpenSSL 3 API is not currently supported. Incompatibilities between the projects exist and are unavoidable since both evolve with different goals and priorities.
  3. Important incompatibilities will be addressed if possible and as long as they are not too detrimental to LibreSSL's goals of simplicity, security and sanity.
  4. We do not add new features, ciphers and API without a solid reason and require that new code be clean and of high quality.
  5. LibreSSL is not ABI compatible with any release of OpenSSL, or necessarily earlier releases of LibreSSL. You will need to relink your programs to LibreSSL in order to use it, just as in moving between major versions of OpenSSL. LibreSSL's installed library version numbers are incremented to account for ABI and API changes.
  6. While primarily developed on and taking advantage of APIs available on OpenBSD, the LibreSSL portable project attempts to provide working alternatives for other operating systems, and assists with improving OS-native implementations where possible.
  7. At the time of this writing, LibreSSL is known to build and work on:
  8. LibreSSL also supports the following Windows environments: Microsoft Windows (Windows 7 / Windows Server 2008r2 or later, x86 and x64) Wine (32-bit and 64-bit) MinGW-w64, Cygwin, and Visual Studio
  9. Patch releases are ABI/API compatible and used for bug and security fixes.
- **考据注**：本件是 github.com/libressl/portable 仓库 README 正文抓取件（raw.githubusercontent.com 原文）；记 LibreSSL 为 OpenSSL 1.0.1g 的分叉、与 OpenSSL 的 API／ABI 兼容边界、支持平台与版本方案。
- **考据日期**：2027-01-01（V60 补证批 b204；official_doc／L3）
