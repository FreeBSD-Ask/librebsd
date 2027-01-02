# BIND 8.4.7 源码发行包（src/LICENSE、src/bin/named/ns_main.c） 引用卡

- **性质**：Internet Systems Consortium 页面（`https://downloads.isc.org/isc/bind8/src/8.4.7/bind-src.tar.gz`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b245；source_url 四键查重见考据注）
- **source_url**：<https://downloads.isc.org/isc/bind8/src/8.4.7/bind-src.tar.gz>
- **quote（逐字，3 处）**：
  1. Permission to use, copy, modify, and distribute this software for any
# purpose with or without fee is hereby granted, provided that the above
# copyright notice and this permission notice appear in all copies.
  2. # Copyright (c) 2004 by Internet Systems Consortium, Inc. ("ISC")
# Copyright (c) 1996,1999 by Internet Software Consortium
  3. 	while (!needs_exit) {
		evEvent event;

		ns_debug(ns_log_default, 15, "main loop");
		if (needs != 0)
			handle_needs();
		else if (evGetNext(ev, &event, EV_WAIT) != -1)
			INSIST_ERR(evDispatch(ev, event) != -1);
		else
			INSIST_ERR(errno == EINTR);
	}
- **考据注**：本件是 BIND 8.4.7 源码发行包（BIND 8 末版，发布 2005-12-13，见 8.4.7-REL 发布说明）。查重：库内 source_url 无此 URL（新源）。取证文件为包内 src/LICENSE（ISC 许可文句）与 src/bin/named/ns_main.c（named 主循环以 evCreate 建立事件上下文、以 evGetNext 取事件、以 evDispatch 分派）。
- **考据日期**：2027-01-02（V60 补证批 b245；official_doc／L3）
