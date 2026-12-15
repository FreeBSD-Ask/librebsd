# 复用卡 ref11805

- 题名：Removing ROP Gadgets from OpenBSD（AsiaBSDCon 2019 幻灯片）
- 著录：Mortimer T. Removing ROP Gadgets from OpenBSD[EB/OL]. AsiaBSDCon 2019, (2019)[2026-12-16]. https://www.openbsd.org/papers/asiabsdcon2019-rop-slides.pdf.
- 来源：https://www.openbsd.org/papers/asiabsdcon2019-rop-slides.pdf
- 取源日期：2026-12-16
- 引文（逐字）：

> Alternate Code Generation
• Performance cost: ~1%
• xchg is cheap
• Code side cost: Small
• 6 bytes per xchg pair
• Between 4 and 11 bytes per alignment sled
• ~2.5% larger kernel
• Results: Removes ~60% of unique gadgets from kernel
