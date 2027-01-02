# RFC 733: Standard for the Format of ARPA Network Text Messages 引用卡

- **性质**：Crocker, D. H.; Vittal, J. J.; Pogran, K. T. 页面（`https://www.rfc-editor.org/rfc/rfc733.txt`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b235；source_url 四键查重见考据注）
- **source_url**：<https://www.rfc-editor.org/rfc/rfc733.txt>
- **quote（逐字，2 处）**：
  1. address     =  host-phrase                  ; Machine mailbox
            / ( [phrase] "<" #address ">")  ; Individual / List
            / ( [phrase] ":" #address ";")  ; Group
            /  quoted-string                ; Arbitrary text
            / (":" ( "Include"              ; File, w/ addr list
                   / "Postal"               ; (U.S.) Postal addr
                   /  atom )                ; Extended data type
               ":" address)
  2. a.  The phrase part of a host-phrase in an address  specification
    (i.e.,  the  host's name for the mailbox) is understood to be
    whatever the receiving FTP Server allows (for example,  TENEX
    systems  do  not  now understand addresses of the form "P. D.
    Q. Bach", but another system might).
- **考据注**：本件是 RFC 733 纯文本（rfc-editor 官方文本，1977 年 11 月 21 日，取代 RFC 561、680、724）；reference 表按 source_url LIKE '%rfc-editor%733%' 查 0 命中（新源）。文本第 III.D 节记 address = host-phrase（注 Machine mailbox）与 host-phrase = phrase host-indicator、host-indicator = 1*(("at" / "@") node)；第 IV.A.1.a 节记短语部分的意义由接收 FTP 服务器决定。
- **考据日期**：2027-01-02（V60 补证批 b235；official_doc／L3）
