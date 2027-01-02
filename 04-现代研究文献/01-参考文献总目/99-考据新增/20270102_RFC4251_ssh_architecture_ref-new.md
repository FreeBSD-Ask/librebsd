# RFC 4251: The Secure Shell (SSH) Protocol Architecture 引用卡

- **性质**：T. Ylonen; C. Lonvick（Ed.） 页面（`https://www.rfc-editor.org/rfc/rfc4251.txt`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b257；source_url 四键查重见考据注）
- **source_url**：<https://www.rfc-editor.org/rfc/rfc4251.txt>
- **quote（逐字，4 处）**：
  1. The server host key is used during key exchange to verify that the
   client is really talking to the correct server.  For this to be
   possible, the client must have a priori knowledge of the server's
   public host key.

   Two different trust models can be used:
  2. Implementations SHOULD try to make the best effort to check host
   keys.  An example of a possible strategy is to only accept a host key
   without checking the first time a host is connected, save the key in
   a local database, and compare against that key on all future
   connections to that host.
  3. All algorithms are negotiated, and in case some algorithm is
      broken, it is easy to switch to some other algorithm without
      modifying the base protocol.
  4. Anyone can define additional algorithms or methods by using names
      in the format name@domainname, e.g., "ourcipher-cbc@example.com".
- **考据注**：本件是 RFC 4251（SSH 协议架构，2006-01）的文本抓取件（rfc-editor.org，71,750 字节）；库内 source_url 查重 0 行（新源）。记：第 4.1 节 Host Keys 列两种信任模型（本地数据库与受信任 CA 证书）与首次连接策略；第 4.4 节 Security Properties 记所有算法皆经协商、换算法无需改动基础协议；第 6 节记 name@domainname 私有名称空间与 IETF 共识分配两分。
- **考据日期**：2027-01-02（V60 补证批 b257；official_doc／L3）
