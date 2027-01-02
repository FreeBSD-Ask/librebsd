# freebsd-src: usr.bin/netstat/main.c（FreeBSD netstat 主程序源码） 引用卡

- **性质**：The FreeBSD Project 页面（`https://raw.githubusercontent.com/freebsd/freebsd-src/main/usr.bin/netstat/main.c`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b233；source_url 四键查重见考据注）
- **source_url**：<https://raw.githubusercontent.com/freebsd/freebsd-src/main/usr.bin/netstat/main.c>
- **quote（逐字，2 处）**：
  1. static int
fetch_stats_internal(const char *sysctlname, u_long off, void *stats,
    size_t len, kreadfn_t kreadfn, int zero)
{
	int error;

	if (live) {
		memset(stats, 0, len);
		if (zero)
			error = sysctlbyname(sysctlname, NULL, NULL, stats,
			    len);
		else
			error = sysctlbyname(sysctlname, stats, &len, NULL, 0);
		if (error == -1 && errno != ENOENT)
			xo_warn("sysctl %s", sysctlname);
	} else {
		if (off == 0)
			return (1);
		error = kreadfn(off, stats, len);
	}
	return (error);
}
  2. int	pr_usesysctl;		/* non-zero if we use sysctl, not kvm */
- **考据注**：本件是 freebsd-src 主分支 usr.bin/netstat/main.c 的原文抽取件；references_fulltext 按该 URL 查重 0 命中（新源）。页面记 protox 的 pr_usesysctl 字段（“non-zero if we use sysctl, not kvm”）与 fetch_stats_internal() 在 live 时走 sysctlbyname()、否则走 kreadfn() 的分支。
- **考据日期**：2027-01-02（V60 补证批 b233；official_doc／L3）
