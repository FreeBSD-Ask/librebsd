# puffs(4) — Pass-to-Userspace Framework File System（NetBSD 手册页） 引用卡

- 性质：手册页正文（NAME 至 SEE ALSO 前）
- source_url：https://man.netbsd.org/puffs.4
- 取回：2026-12-29，UTF-8；HTML <pre> 内正文，标签剥离与空白归一
- 用途：V41 第 6 章 6.6.3—6.6.5（扩展文件系统挂接）；官方文档（man.netbsd.org）

---

PUFFS(4)                NetBSD Kernel Interfaces Manual               PUFFS(4)

NAME

     puffs -- Pass-to-Userspace Framework File System

SYNOPSIS

     file-system PUFFS
     pseudo-device putter

DESCRIPTION

     puffs provides a framework for creating file systems as userspace
     servers.  The in-kernel VFS attachment is controlled through a special
     device node, /dev/puffs.  People looking to implement file systems should
     use the system through the convenience library described in puffs(3).

   Termination
     A puffs file system can be unmounted regularly using umount(8).  The file
     system will automatically be unmounted in case the userspace server is
     killed or the control file descriptor closed.

SEE ALSO

     puffs(3)

HISTORY

     An unsupported experimental version of puffs first appeared in
     NetBSD 4.0.  A stable version appeared in NetBSD 5.0.

AUTHORS

     Antti Kantee <pooka@iki.fi>

NetBSD 11.99                   November 22, 2009                  NetBSD 11.99
