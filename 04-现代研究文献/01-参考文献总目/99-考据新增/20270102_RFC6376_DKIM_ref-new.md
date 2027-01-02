# RFC 6376: DomainKeys Identified Mail (DKIM) Signatures 引用卡

- **性质**：D. Crocker, T. Hansen, M. Kucherawy 页面（`https://www.rfc-editor.org/rfc/rfc6376.txt`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b242；source_url 四键查重见考据注）
- **source_url**：<https://www.rfc-editor.org/rfc/rfc6376.txt>
- **quote（逐字，4 处）**：
  1. DomainKeys Identified Mail (DKIM) permits a person, role, or
   organization that owns the signing domain to claim some
   responsibility for a message by associating the domain with the
   message.  This can be an author's organization, an operational relay,
   or one of their agents.
  2. DKIM separates the question of the identity of the Signer of the
   message from the purported author of the message.  In particular, a
   signature includes the identity of the Signer.  Verifiers can use the
   signing information to decide how they want to process the message.
   The signing identity is included as part of the signature header
   field.
  3. INFORMATIVE RATIONALE: The signing identity specified by a DKIM
      signature is not required to match an address in any particular
      header field because of the broad methods of interpretation by
      recipient mail systems, including MUAs.
  4. d= The SDID claiming responsibility for an introduction of a message
      into the mail stream (plain-text; REQUIRED).  Hence, the SDID
      value is used to form the query for the public key.  The SDID MUST
      correspond to a valid DNS name under which the DKIM key record is
      published.
- **考据注**：rfc-editor.org 的 RFC 6376 纯文本（2027-01-02 curl 直取，176,999 字节；IETF 标准轨，2011 年 9 月，Obsoletes 4871、5672）。查重：库内无 rfc6376 同 URL 旧 ref，新建。记：摘要“DKIM separates the question of the identity of the Signer of the message from the purported author of the message”；签名者可为作者的组织、运营中继或其代理；第 1.2 节签名身份写入签名信头、说明性理由称无须匹配任何特定信头字段地址；第 3.5 节 d= 为对邮件引入邮件流负责的 SDID。引文保留原文换行与缩进。
- **考据日期**：2027-01-02（V60 补证批 b242；official_doc／L3）
