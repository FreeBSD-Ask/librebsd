# RFC 822: Standard for the Format of ARPA Internet Text Messages 引用卡

- **性质**：Crocker, D. H. 页面（`https://www.rfc-editor.org/rfc/rfc822.txt`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b235；source_url 四键查重见考据注）
- **source_url**：<https://www.rfc-editor.org/rfc/rfc822.txt>
- **quote（逐字，5 处）**：
  1.         Note:  The use of source routing is discouraged.   Unless  the
               sender has special need of path restriction, the choice
               of transmission route should be left to the mail  tran-
               sport service.
  2.           A mailbox receives mail.  It is a  conceptual  entity  which
     does  not necessarily pertain to file storage.  For example, some
     sites may choose to print mail on their line printer and  deliver
     the output to the addressee's desk.
  3.      Note:  This standard is NOT intended to dictate the internal for-
            mats  used  by sites, the specific message system features
            that they are expected to support, or any of  the  charac-
            teristics  of  user interface programs that create or read
            messages.
  4.           In this context, messages are viewed as having  an  envelope
     and  contents.   The  envelope  contains  whatever information is
     needed to accomplish transmission  and  delivery.   The  contents
     compose  the object to be delivered to the recipient.  This stan-
     dard applies only to the format and some of the semantics of mes-
     sage  contents.   It contains no specification of the information
     in the envelope.
  5.           Some message systems may  store  messages  in  formats  that
     differ  from the one specified in this standard.  This specifica-
     tion is intended strictly as a definition of what message content
     format is to be passed BETWEEN hosts.
- **考据注**：本件是 RFC 822 纯文本（rfc-editor 官方文本，1982 年 8 月 13 日，取代 RFC 733）；reference 表按 source_url LIKE '%rfc-editor%822%' 与 '%rfc822%' 查 0 命中（新源）。文本记第 1.1 节信封与内容之分与标准自限、第 6.1 节地址语法（addr-spec = local-part '@' domain）、第 6.2 节邮箱为概念实体、第 6.2.7 节源路由被劝阻。
- **考据日期**：2027-01-02（V60 补证批 b235；official_doc／L3）
