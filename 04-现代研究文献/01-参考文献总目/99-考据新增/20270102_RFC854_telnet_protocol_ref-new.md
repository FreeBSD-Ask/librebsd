# RFC 854: TELNET PROTOCOL SPECIFICATION（Postel & Reynolds，1983） 引用卡

- **性质**：Postel J, Reynolds J 页面（`https://www.rfc-editor.org/rfc/rfc854.txt`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b232；source_url 四键查重见考据注）
- **source_url**：<https://www.rfc-editor.org/rfc/rfc854.txt>
- **quote（逐字，3 处）**：
  1. The Network Virtual Terminal (NVT) is a bi-directional character
   device.  The NVT has a printer and a keyboard.  The printer responds
   to incoming data and the keyboard produces outgoing data which is
   sent over the TELNET connection and, if "echoes" are desired, to the
   NVT's printer as well.
  2. Since
   the NVT is what is left when no options are enabled, the DON'T and
   WON'T responses are guaranteed to leave the connection in a state
   which both ends can handle.
  3. The code
   set is seven-bit USASCII in an eight-bit field, except as modified
   herein.  Any code conversion and timing considerations are local
   problems and do not affect the NVT.
- **考据注**：本件是 RFC 854 全文（IETF 托管文本）的抓取件；文记 TELNET 协议三大想法（网络虚拟终端、协商选项、对称观）、NVT 为双向字符设备、代码集为八位字段中的七位 USASCII、选项未启用时即 NVT。库内 source_url 与题名查重 0 行（新源）。
- **考据日期**：2027-01-02（V60 补证批 b232；official_doc／L3）
