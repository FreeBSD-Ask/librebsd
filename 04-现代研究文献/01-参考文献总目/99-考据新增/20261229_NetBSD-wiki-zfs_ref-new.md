# ZFS on NetBSD（NetBSD wiki 页） 引用卡

- 性质：wiki 页正文（约 11.5 KB，按段落分块）
- source_url：https://wiki.netbsd.org/zfs/
- 取回：2026-12-29，UTF-8；HTML 标签剥离与空白归一
- 用途：V41 第 6 章 6.7.x（ZFS）；官方文档（wiki.netbsd.org）

---

ZFS on NetBSD Status of ZFS in NetBSD NetBSD-10 NetBSD-9 NetBSD-8 and older NetBSD/xen special issues Architectures Known Problems Quick Start Documentation Pointers NetBSD-specific information rc.conf pool locations pool native blocksize mismatch pool importing problems with disklabel partitions mountpoint conventions

mount order NFS zvol Memory usage Interoperability with other systems Sources of ZFS code ZFS on NetBSD This page attempts to do two things: provide enough orientation and pointers to standard ZFS documentation for NetBSD users who are new to ZFS, and to describe NetBSD-specific ZFS information. It is emphatically not a tutorial or an introduction to ZFS.

This HOWTO describes the most recent state of branches, and does not attempt to describe formal releases. This is a clue; if you are using a release with ZFS, you should update to the latest version of the stable branch. This HOWTO errs on the side of saying things if they seem 90-95% true. Feel free to complain if you think something is wrong!

Status of ZFS in NetBSD Open PRs: PR #58556 : zfs extattr support isn't wired up PR #59885 : zfs: unlink/rm is slow to delete last link because it always zil_commits PR #56944 : swap to zvol is allowed but doesn't work (\todo This PR has other issues that were fixed; should file a separate one for the zvol issue if it is still applicable.)

Enabled by default on: aarch64 amd64 sparc64 NetBSD-10 NetBSD-10 (as of 2023-07) has similar ZFS code to 9. There are some enhancements: initial support for ZFS root , via booting from ffs and pivoting, and improved support for using ZFS on Xen. Enabled by default on: aarch64 amd64 sparc64 NetBSD-9 PR #55707 : ZFS seems to trigger a lot of xcalls

PR #55402 : amd64/9.99.68/GENERIC: xen/zfs - kernel: double fault trap, code=0 Enabled by default on: aarch64 amd64 NetBSD-8 and older NetBSD-8 and older are no longer supported, and hence not addressed. NetBSD/xen special issues Summary: if you are using NetBSD, xen and zfs, use NetBSD-10 or newer. In NetBSD-9, MAXPHYS is 64KB in most places, but because of

xbd(4) it is set to 32KB for XEN kernels. Thus the standard zfs kernel modules do not work under xen. In NetBSD-10 and newer, xbd(4) supports 64 KB MAXPHYS and this is no longer an issue. Xen and zfs on 10 (and post-10 current) work well (except for lockups, which happen without Xen). Architectures ZFS is built by default only on some architectures.

Using it on other architectures requires a full release build with MKZFS=yes. zfs requires that architecture kernel stack size is at least 12KB or more -- some operations cause stack overflow with 8KB kernel stack. On NetBSD, the architectures with 16KB kernel stack are amd64, sparc64, powerpc, and experimental ia64, hppa. mac68k and sh3

have 12KB kernel stack. All others use only 8KB stack, which is not enough to run zfs. \todo Was this just PR #55402 ? More or less, it is acceptable to commit enabling zfs on an architecture when it is known to build and run as reliably as it does on amd64. (Of course, anyone is welcome to build it and use it, and

reports of success or unexpected failure are welcome.) Known Problems See https://codeberg.org/gdt/netbsd-zfs/ for a patch to reduce ARC usage and add debug output, scripts to monitor memory usage, and scripts to stress zfs and memory. Not enough sysctls Many knobs and statistics should be exposed as sysctls but aren't.

Excessive ARC usage The upstream code sets the max ARC size (and hence the initial target) to all but 1 GB. This results in consuming excessive amounts of memory on systems with less than about 8 GB, and systems of 4 GB and lower have been observed to lock up. It is far from clear that using all spare RAM for ARC is the real cause.

See the section "Memory Usage", below. Difficulty freeing metadata, vnodes FreeBSD has a function arc_dnlc_evicts_thread . This has something to do with freeing objects not in ZFS that refer to metadata entries in the ARC, which keeps them from being evictable. A work item is to understand this and adapt it to NetBSD.

Quick Start See the FreeBSD Quickstart Guide ; only the first item is NetBSD specific. Put zfs=YES in rc.conf. Create a pool as "zpool create pool1 /dev/dk0". df and see /pool1 Create a filesystem mounted on /n0 as "zfs create -o mountpoint=/n0 pool1/n0". Read the documentation referenced in the next section.

Documentation Pointers See the man pages for zfs(8) and zpool(8) . Also see zdb(8) . if only for seeing pool config info when run with no arguments. OpenZFS Documentation OpenZFS admin docs index page FreeBSD Handbook ZFS Chapter Oracle ZFS Administration Manual Wikipedia NetBSD-specific information rc.conf The main configuration is to put zfs=YES in rc.conf, so that the rc.d

scripts bring up ZFS and mount ZFS file systems. pool locations One can add disks or parts of disks into pools. Methods of specifying areas to be included include: entire disks (e.g., /dev/wd0d on amd64, or /dev/wd0 which has the same major/minor) disklabel partitions (e.g., /dev/sd0e) wedges (e.g., /dev/dk0)

Conventional wisdom is that a pool that is more than 80% used gets unhappy; so far there is not NetBSD-specific wisdom to confirm or refute that. pool native blocksize mismatch ZFS attempts to find out the native blocksize for a disk when using it in a pool; this is almost always 512 or 4096. Somewhere between 9.0

and 9.1, at least some disks on some controllers that used to report 512 now report 4096. This provokes a blocksize mismatch warning. Given that the native blocksize of the disk didn't change, and things seemed OK using the 512 emulated blocks, the warning is likely not critical. However, it is also likely that rebuilding the pool with

the 4096 blocksize is likely to result in better behavior because ZFS will only try to do 4096-byte writes. \todo Verify this and find the actual change and explain better. pool importing problems with disklabel partitions While one can "zpool pool0 /dev/wd0f" and have a working pool, this pool cannot (after having been exported) be imported

straigthforwardly. "zpool export" works fine, and deletes zpool.cache. "zpool import", however, only looks at entire disks (e.g. /dev/wd0), and wedges (e.g. /dev/dk0). It does not look at partitions like /dev/wd0f. One an mkdir e.g. /etc/zfs/pool0 and in it have a symlink to /dev/wd0f . Then, zpool import -d /etc/zfs/pool0 will scan

/etc/zfs/pool0/wd0f and succeed. The resulting zpool.cache will have that path, but having symlinks in /etc/zfs/POOLNAME seems acceptable. PR kern/57583 zpool import will not find pools on disklabel partitions mountpoint conventions By default, datasets are mounted as /poolname/datasetname. One can also set a mountpoint; see zfs(8) .

There does not appear to be any reason to choose explicit mountpoints vs the default (and either using data in place or symlinking to it). mount order NetBSD-9 mounts other file systems and then ZFS file systems. This can be a problem if /usr/pkgsrc is on ZFS and /usr/pkgsrc/distfiles is on NFS. A workaround is to use noauto and do the mounts in

/etc/rc.local. NetBSD current after 20200301, and thus NetBSD-10 mounts ZFS first. The same issues and workarounds apply in different circumstances. NFS zfs filesystems can be exported via NFS, simply by placing them in /etc/exports like any other filesystem. The "zfs share" command adds a line for each filesystem with the

sharenfs property set to /etc/zfs/exports, and "zfs unshare" removes it. This file is ignored on NetBSD-9 and current before 20210216; on current after 20210216 and thus also 10, those filesystems should be exported (assuming NFS is enabled). It does not appear to be possible to set options like maproot and network restrictions via this method.

zvol Within a ZFS pool, the standard approach is to have file systems, but one can also create a zvol, which is a block device of a certain size. As an example, "zfs create -V 16G tank0/xen-netbsd-9-amd64" creates a zvol (intended to be a virtual disk for a domU). The zvol in the example will appear as /dev/zvol/rdsk/tank0/xen-netbsd-9-amd64 and

/dev/zvol/dsk/tank0/xen-netbsd-9-amd64 and can be used like a disklabel partition or wedge. However, the system will not read disklabels and gpt labels from a zvol. Doing "swapctl -a" on a zvol device node fails. Using a zvol as swap is known to cause deadlocks . \todo Explain that one can export a zvol via iscsi.

One can use ccd to create a normal-looking disk from a zvol. This allows reading a GPT label from the zvol, which is useful in case the zvol had been exported via iscsi and some other system created a label. Memory usage Basically, ZFS uses lots of memory and most people run it on systems with large amounts of memory. This is not specifically about NetBSD;

the same "ZFS is piggy" issues arise with other operating systems as well. NetBSD works well on systems with comparatively small amounts of memory. So a natural question is how well ZFS works on one's VAX with 2 MB of RAM :-). More seriously, one might ask if it is reasonable to run ZFS on a RPI3 with 1G of RAM, or if it is reasonable on an amd64

system with 4G. ZFS uses memory for various things, but a particularly significant use is ARC, or "Adaptive Replacement Cache". A limit on ARC is set in the kernel at boot. Enough memory can be consumed that the system deadlocks. NetBSD does not have a mechanism to see or set this limit. FreeBSD has tunables, described in FreeBSD Handbook ZFS Advanced

section . ARC usage manifests as pool usage. A system with 8 GB maxes out around 4 GB pool usage (not just ZFS). Anecdata is that systems with 32 GB never have problems and are entirely safe in production. Problems have not been reported on 16 GB systems and they are believed safe. 8 GB systems seem ok, but

confidence is lower. 4 GB systems are known to lock up. Several changes would improve behavior: - expose the limit as a sysctl so that an admin can tune it - set the limit based on RAM, to avoid using large fractions of lower-memory machines - enable the system, when under memory pressure, to ask ARC to free

memory NetBSD has many statistics provided via sysctl; see "sysctl kstat.zfs". Interoperability with other systems Modern ZFS uses pool version 5000 and feature flags. It is in general possible to export a pool and them import the pool on some other system, as long as the other system supports all the used

features. \todo Explain how to do this and what is known to work. \todo Explain feature flags relationship to FreeBSD, Linux, iIllumos, macOS. Sources of ZFS code Currently, there are multiple ZFS projects and codebases: OpenZFS openzfs repository zfsonlinux (merged into openzfs) OpenZFS on OS X repo ZFS on illumos

proprietary ZFS in Solaris (not relevant in open source) ZFS as released under the CDDL (common ancestor, now of historical interest) OpenZFS is a coordinating project to align open ZFS codebases. There is a notion of a shared core codebase and OS-specific adaptation code. zfsonlinux relationship to OpenZFS

FreeBSD more or less imports code from openzfs and pushes back fixes. NetBSD has imported code from FreeBSD. The status of ZFS on macOS is unclear (2021-02). Last edited Saturday night, January 3rd, 2026 at teatime on Sunday, March 1st, 2020 --> Preferences | Logout Contact | Disclaimer | Copyright © 1994-2026 The NetBSD Foundation, Inc.

ALL RIGHTS RESERVED. NetBSD ® is a registered trademark of The NetBSD Foundation, Inc.
