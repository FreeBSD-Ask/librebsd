# sshd(8) - OpenBSD manual pages（OpenSSH daemon） 引用卡

- **性质**：The OpenBSD Project 页面（`https://man.openbsd.org/sshd.8`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b257；source_url 四键查重见考据注）
- **source_url**：<https://man.openbsd.org/sshd.8>
- **quote（逐字，2 处）**：
  1. Can be used to give options in the format used in the configuration file.
      This is useful for specifying options for which there is no separate
      command-line flag. For full details of the options, and their values, see
      sshd_config(5).
  2. The global file should be prepared by the administrator
    (optional), and the per-user file is maintained automatically: whenever the
    user connects to an unknown host, its key is added to the per-user file.
- **考据注**：本件是 OpenBSD 手册页服务 sshd(8) 的页面文本抽取件（OpenBSD-current，页脚署 December 31, 2026）；库内 source_url 查重 0 行（新源）。记：SSH_KNOWN_HOSTS FILE FORMAT 一节列 marker、hostnames、keytype、base64 编码密钥、comment 五字段，并记全局文件由管理员准备（可选）、每用户文件自动维护；-o 选项记可以配置文件所用格式给出选项；-f 选项记指定配置文件、默认 /etc/ssh/sshd_config。
- **考据日期**：2027-01-02（V60 补证批 b257；official_doc／L3）
