# RFC 7489: Domain-based Message Authentication, Reporting, and Conformance (DMARC) 引用卡

- **性质**：M. Kucherawy, E. Zwicky 页面（`https://www.rfc-editor.org/rfc/rfc7489.txt`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b242；source_url 四键查重见考据注）
- **source_url**：<https://www.rfc-editor.org/rfc/rfc7489.txt>
- **quote（逐字，7 处）**：
  1. Domain-based Message Authentication, Reporting, and Conformance
   (DMARC) is a scalable mechanism by which a mail-originating
   organization can express domain-level policies and preferences for
   message validation, disposition, and reporting, that a mail-receiving
   organization can use to improve mail handling.
  2. Over time, one-on-one relationships were established between select
   senders and receivers with privately communicated means to assert
   policy and receive message traffic and authentication disposition
   reporting.  Although these ad hoc practices have been generally
   successful, they require significant manual coordination between
   parties, and this model does not scale for general use on the
   Internet.
  3. Domain Owner DMARC preferences are stored as DNS TXT records in
   subdomains named "_dmarc".  For example, the Domain Owner of
   "example.com" would post DMARC preferences in a TXT record at
   "_dmarc.example.com".
  4. none:  The Domain Owner requests no specific action be taken
         regarding delivery of messages.

      quarantine:  The Domain Owner wishes to have email that fails the
         DMARC mechanism check be treated by Mail Receivers as
         suspicious.  Depending on the capabilities of the Mail
         Receiver, this can mean "place into spam folder", "scrutinize
         with additional intensity", and/or "flag as suspicious".

      reject:  The Domain Owner wishes for Mail Receivers to reject
         email that fails the DMARC mechanism check.  Rejection SHOULD
         occur during the SMTP transaction.
  5. Mail Receivers MAY choose to accept email that fails the DMARC
   mechanism check even if the Domain Owner has published a "reject"
   policy.
  6. Final disposition of a message is always a matter of local policy.
   An operator that wishes to favor DMARC policy over SPF policy, for
   example, will disregard the SPF policy, since enacting an
   SPF-determined rejection prevents evaluation of DKIM; DKIM might
   otherwise pass, satisfying the DMARC evaluation.
  7. Providing Domain Owners with visibility into how Mail Receivers
   implement and enforce the DMARC mechanism in the form of feedback is
   critical to establishing and maintaining accurate authentication
   deployments.  When Domain Owners can see what effect their policies
   and practices are having, they are better willing and able to use
   quarantine and reject policies.
- **考据注**：rfc-editor.org 的 RFC 7489 纯文本（2027-01-02 curl 直取，162,707 字节；Independent Submission，信息类 Informational，2015 年 3 月）。查重：库内无 rfc7489 同 URL 旧 ref，新建。记：摘要 DMARC 为邮件发起组织表达域级策略与偏好的可扩展机制；第 1 节一对一私下协商不能推广；第 6.1 节策略存放在 _dmarc 子域 DNS TXT；第 6.3 节 p= 取 none／quarantine／reject；第 6.7 节收信方可接受未通过检查的邮件、最终处置属本地策略；第 7 节反馈报告使域主看见收信方如何实现与执行。引文保留原文换行与缩进。
- **考据日期**：2027-01-02（V60 补证批 b242；official_doc／L3）
