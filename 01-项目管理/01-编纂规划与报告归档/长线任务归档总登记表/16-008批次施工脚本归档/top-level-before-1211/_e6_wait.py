# -*- coding: utf-8 -*-
"""等待重建进程结束；打印墙钟耗时与 DB 大小。"""
import subprocess, time, os, sys

PID = 19964
DB = r"D:\librebsd\03-原始史料库\11-邮件列表史料\05-linux-kernel\linux_mail_core.duckdb"

def alive(pid):
    out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"],
                         capture_output=True, text=True).stdout
    return str(pid) in out

t0 = time.time()
while alive(PID):
    if time.time() - t0 > 3600:
        print("WAIT_TIMEOUT_1H"); sys.exit(2)
    time.sleep(10)
print(f"EXITED after_wait_s={time.time()-t0:.0f}")
print(f"db_bytes={os.path.getsize(DB)}")
