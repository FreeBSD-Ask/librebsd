# OpenBSD 5.6（发行说明页） 引用卡

- **性质**：The OpenBSD Project 官方页面（`https://www.openbsd.org/56.html`）
- **数据库**：新建 ref（2027-01-01 V60 补证批 b204；source_url 四键查重见考据注）
- **source_url**：<https://www.openbsd.org/56.html>
- **quote（逐字，20 处）**：
  1. This release forks OpenSSL into LibreSSL, a version of the TLS/crypto stack with goals of modernizing the codebase, improving security, and applying best practice development processes.
  2. No support for legacy MacOS, Netware, OS/2, VMS and Windows platforms, as well as antique compilers.
  3. Removal of the IBM 4758, Broadcom ubsec, Sureware, Nuron, GOST, GMP, CSwift, CHIL, CAPI, Atalla and AEP engines, either because the hardware is irrelevant, or because they require external non-free libraries to work.
  4. Remove the old OpenSSL PRNG, and rely upon arc4random_buf from libc for all the entropy needs.
  5. Remove the MD2 and SEED algorithms.
  6. Remove J-PAKE, PSK and SRP (mis)features.
  7. No support for Kerberos.
  8. No support for SSLv2.
  9. No support for the questionable DTLS heartbeat extension.
  10. No support for TLS compression.
  11. No support for US-Export SSL ciphers.
  12. Do not use the current time as a random seed in libssl.
  13. Support for ChaCha and Poly1305 algorithm.
  14. Support for Brainpool and ANSSI elliptic curves.
  15. Support for AES-GCM and ChaCha20-Poly1305 AEAD modes.
  16. Aggressive cleaning of BN memory when no longer used.
  17. No support for FIPS-140 compliance.
  18. No EBCDIC support.
  19. No support for big-endian i386 and amd64 platforms.
  20. Use standard routines from the C library (malloc, strdup, snprintf...) instead of rolling our own, sometimes badly.
- **考据注**：本件是 OpenBSD 5.6 发行说明页（openbsd.org/56.html）正文抓取件；页面 LibreSSL 段记 5.6 将 OpenSSL 分叉为 LibreSSL 及其目标，并逐条列清理条目（平台支持、引擎、算法、协议等）。查重注：库内 ref2055 同 URL 但 fulltext 仅著录（占位件，无正文），本件另建。
- **考据日期**：2027-01-01（V60 补证批 b204；official_doc／L3）
