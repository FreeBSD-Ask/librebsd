# OpenBSD FAQ 第 5 章（新登记）（V47-c1 批引文卡，2026-11-25）

- **来源**：OpenBSD. FAQ: Building the System From Source[EB/OL]. https://www.openbsd.org/faq/faq5.html [2026-11-25].
- **性质**：官方项目网页的成文自述；本卡供 V47 第 1 章证据块逐字取用。
- **取文途径**：2026-11-25 直连实抓（script/_g5_v47_src/），引文按页面原文逐字照录。
- **四键查重**：新登记（URL／三元组／sha 待库内预检）。
- **tier 依据**：官方文档，source_tier=primary；claim 取 L3。
- **用途**：V47-c1（V47.1.4.3）。

## 逐字引文池

- Only the two most recent OpenBSD releases receive security and reliability fixes for the base system.

## 补录（2026-12-29，w2g2-b150；curl 直取 https://www.openbsd.org/faq/faq5.html，HTTP 200）

“Preparing a Diff”一节原文：

> If you have made changes to the source code that you want to share with developers, follow these conventions:   Base your diff on a -current checkout.   Use cvs diff -uNp to generate the diff.   Send your diff inline in an email to the tech mailing list.   Make sure your email client does not mangle the whitespace.
