# socket — Low-level networking interface (Python 3.15 documentation) 引用卡

- **性质**：Python Software Foundation 页面（`https://docs.python.org/3/library/socket.html`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b229；source_url 四键查重见考据注）
- **source_url**：<https://docs.python.org/3/library/socket.html>
- **quote（逐字，2 处）**：
  1. The Python interface is a straightforward transliteration of the Unix system
call and library interface for sockets to Python’s object-oriented style: the
socket() function returns a socket object whose methods implement
the various socket system calls. Parameter types are somewhat higher-level than
in the C interface: as with read() and write() operations on Python
files, buffer allocation on receive operations is automatic, and buffer length
is implicit on send operations.
  2. This module provides access to the BSD socket interface. It is available on
all modern Unix systems, Windows, MacOS, and probably additional platforms.
Note
Some behavior may be platform dependent, since calls are made to the operating
system socket APIs.
- **考据注**：本件是 Python 3.15.3 标准库 socket 模块文档页文本抽取件；卡目录与树内 grep 该 URL 0 命中（新源）。页面开篇自陈“This module provides access to the BSD socket interface.”并记 Python 接口是 Unix 系统调用与库接口的直译、socket() 返回对象、参数类型较 C 更高级；另记地址族与地址格式、平台差异。
- **考据日期**：2027-01-02（V60 补证批 b229；official_doc／L3）
