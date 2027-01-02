# A Berkeley DB primer（SearchEnterpriseLinux.com 访谈，2005-03-28） 引用卡

- **性质**：Mark Brunelli（访谈 Sleepycat Software 首席执行官 Mike Olson） 页面（`https://web.archive.org/web/20080906125402/http://searchenterpriselinux.techtarget.com/originalContent/0,289142,sid39_gci1071880,00.html`）
- **数据库**：新建 ref（2027-01-01 V60 补证批 b211；source_url 四键查重见考据注）
- **source_url**：<https://web.archive.org/web/20080906125402/http://searchenterpriselinux.techtarget.com/originalContent/0,289142,sid39_gci1071880,00.html>
- **quote（逐字，14 处）**：
  1. In 1996, Netscape Communications was building some enterprise infrastructure applications, specifically something called an NLDAP server. The code from which they started used the academic version of Berkeley DB. But it wasn't very good because you couldn't have multiple people making updates at the same time. If the power was lost at an inopportune moment, your database would be corrupt. As a result, Netscape approached [Berkeley DB developers] about adding features that would make it enterprise grade. As a result of that conversation, Sleepycat was formed.
  2. In 1996, Netscape Communications was building some enterprise infrastructure applications, specifically something called an NLDAP server. The code from which they started used the academic version of Berkeley DB.
  3. Berkeley DB is meant to be dropped into applications that either run on a server or distributed to end users.
  4. Messaging systems from SendMail and Sun Microsystems use Berkeley DB internally to store and forward the email messages that you read everyday. But you don't know about that because you're an email consumer.
  5. You actually hit the Berkeley DB database more than 800 times to fetch the data that personalizes that page and delivers it to you. None of those looks to you, the consumer, like a relational application or like a database application at all.
  6. We aim at a different market. We talk to different customers building different things, and we're an ingredient.
  7. We added a bunch of new features and new services that we wrote the source code for. We have the standing to write a different license for anybody that needs one.
  8. If you're not willing to do that, you can merely pay us a license fee, and we'll write you a proprietary license.
  9. But the data management part isn't the key value that the end user sees.
  10. Another example is Google. When you use services at Google where you sign on, you're talking to a Berkeley DB database.
  11. What we mean specifically by 'developer database' is that our software is aimed at professional software developers building applications that they're going to deliver to end users.
  12. You can download and use the software under the Sleepycat public license for free. It costs you nothing. You get no warranties and you have to give your source code away, but lots of people are willing to do that.
  13. Of course, proprietary vendors [like Cisco and Sun Microsystems] that use Berkeley DB can't make all of their source code available on those terms. They just can't do it.
  14. We have three different products in the Berkeley DB product family.
- **考据注**：查重：库内无 techtarget.com／该 web.archive 快照来源。本件为 SearchEnterpriseLinux.com 2005-03-28 对 Sleepycat 首席执行官 Mike Olson 的访谈（Wayback Machine 2008-09-06 快照），逐字取自页面抽取文本（页面含原稿与清洗副本两份，取清洗副本的 [ ] 形态）。访谈记 1996 年 Netscape 的 NLDAP 服务器用学术版 Berkeley DB、Netscape 找开发者加企业级特性而 Sleepycat 成立、嵌入式定位与“使用者不知其存在”诸例、双许可与自写新特性等。
- **考据日期**：2027-01-01（V60 补证批 b211；web_archive／L3）
