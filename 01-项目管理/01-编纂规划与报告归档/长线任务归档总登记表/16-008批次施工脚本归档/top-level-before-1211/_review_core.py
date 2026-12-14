# -*- coding: utf-8 -*-
"""007 已完成部分全量复核｜七族 core（只读、串行低内存）。只跑传入 argv 的库。临时脚本不入库。"""
import duckdb, os, sys

ROOT = r"D:\librebsd"
BASE = os.path.join(ROOT, "03-原始史料库/11-邮件列表史料")
LIBS = {
    "freebsd":   ("01-freebsd/freebsd_mail_core.duckdb", 2320600, 140),
    "netbsd":    ("02-netbsd/netbsd_mail_core.duckdb", 393010, 114),
    "openbsd":   ("03-openbsd/duckdb/openbsd_mail.duckdb", 154119, None),
    "dragonfly": ("04-dragonfly/duckdb/dragonfly_mail.duckdb", 72062, None),
    "other-bsd": ("06-other-bsd/duckdb/other-bsd_mail.duckdb", 5315, None),
    "usenet":    ("07-usenet/duckdb/usenet_mail.duckdb", 234573, None),
    "linux":     ("05-linux-kernel/linux_mail_core.duckdb", 9266064, 17),
}

def check(name):
    rel, exp_rows, exp_lists = LIBS[name]
    p = os.path.join(BASE, rel)
    if not os.path.exists(p):
        print(f"[{name}] 库缺失: {p}"); return
    con = duckdb.connect(p, read_only=True)
    con.execute("SET memory_limit='2GB'")
    out = {}
    out["messages"] = con.execute("SELECT count(*) FROM messages").fetchone()[0]
    out["lists"] = con.execute("SELECT count(*) FROM lists").fetchone()[0]
    # PK(id)
    pk = con.execute("SELECT count(*) FROM duckdb_constraints() WHERE table_name='messages' AND constraint_type='PRIMARY KEY'").fetchone()[0]
    out["pk_decl"] = pk
    out["id_dup"] = con.execute("SELECT count(*)-count(DISTINCT id) FROM messages").fetchone()[0]
    out["id_null"] = con.execute("SELECT count(*) FROM messages WHERE id IS NULL").fetchone()[0]
    # UNIQUE(message_id,list_id)
    out["key_dup"] = con.execute("SELECT count(*) FROM (SELECT message_id,list_id FROM messages GROUP BY 1,2 HAVING count(*)>1) t").fetchone()[0]
    uq = con.execute("SELECT count(*) FROM duckdb_constraints() WHERE table_name='messages' AND constraint_type='UNIQUE'").fetchone()[0]
    out["uniq_decl"] = uq
    # FK(list_id)
    fk = con.execute("SELECT count(*) FROM duckdb_constraints() WHERE table_name='messages' AND constraint_type='FOREIGN KEY'").fetchone()[0]
    out["fk_decl"] = fk
    out["fk_orphan"] = con.execute("SELECT count(*) FROM messages m LEFT JOIN lists l ON m.list_id=l.list_id WHERE l.list_id IS NULL").fetchone()[0]
    sv = con.execute("SELECT tags FROM duckdb_databases()").fetchone()[0]
    out["sv"] = sv.get("storage_version") if isinstance(sv, dict) else sv
    con.close()
    dev = out["messages"] - exp_rows
    verdict = "PASS"
    if dev != 0 or out["id_dup"] or out["id_null"] or out["key_dup"] or out["fk_orphan"] or pk == 0:
        verdict = "FAIL/WARN"
    print(f"[{name}] msg={out['messages']}(exp {exp_rows},dev {dev}) lists={out['lists']}(exp {exp_lists}) "
          f"PKdecl={out['pk_decl']} id_dup={out['id_dup']} id_null={out['id_null']} "
          f"UNIQdecl={out['uniq_decl']} key_dup={out['key_dup']} FKdecl={out['fk_decl']} fk_orphan={out['fk_orphan']} "
          f"sv={out['sv']} => {verdict}", flush=True)

for name in sys.argv[1:]:
    check(name)