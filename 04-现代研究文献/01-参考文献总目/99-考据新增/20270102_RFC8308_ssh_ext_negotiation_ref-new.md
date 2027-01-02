# RFC 8308: Extension Negotiation in the Secure Shell (SSH) Protocol 引用卡

- **性质**：D. Bider 页面（`https://www.rfc-editor.org/rfc/rfc8308.txt`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b257；source_url 四键查重见考据注）
- **source_url**：<https://www.rfc-editor.org/rfc/rfc8308.txt>
- **quote（逐字，1 处）**：
  1. The original design of the SSH transport layer
   [RFC4253] lacks proper extension negotiation.  Meanwhile, diverse
   implementations take steps to ensure that known message types contain
   no unrecognized information.  This makes it difficult for
   implementations to signal capabilities and negotiate extensions
   without risking disconnection.
- **考据注**：本件是 RFC 8308（SSH 扩展协商，2018-03）的文本抓取件（rfc-editor.org，29,204 字节）；库内 source_url 查重 0 行（新源）。记：第 1 节记 SSH 传输层原始设计（RFC 4253）缺少恰当的扩展协商机制；第 2 节记 kex_algorithms 中的 ext-info-c／ext-info-s 指示名与 SSH_MSG_EXT_INFO 报文，并更新 RFC 4251—4254。
- **考据日期**：2027-01-02（V60 补证批 b257；official_doc／L3）
