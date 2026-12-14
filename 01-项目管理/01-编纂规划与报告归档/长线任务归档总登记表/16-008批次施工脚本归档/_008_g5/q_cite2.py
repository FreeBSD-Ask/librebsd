# -*- coding: utf-8 -*-
import duckdb, glob
mid="CAComcpPC7=HgO3zvBf0wdqrLjmDDYcvv=a9M39Y+V5pRYtfccA"
marc="149119308705465"
hits=[]
for p in glob.glob("03-原始史料库/11-邮件列表史料/**/*.duckdb", recursive=True):
    try:
        con=duckdb.connect(p, read_only=True)
        tabs=[t[0] for t in con.execute("SHOW TABLES").fetchall()]
        if "messages" not in tabs: con.close(); continue
        n1=con.execute("SELECT count(*) FROM messages WHERE message_id LIKE ?", ["%"+mid+"%"]).fetchone()[0]
        n2=con.execute("SELECT count(*) FROM messages WHERE in_reply_to LIKE ? OR thread_refs LIKE ?", ["%"+mid+"%","%"+mid+"%"]).fetchone()[0]
        if n1 or n2:
            hits.append((p,n1,n2))
            print("HIT",p,"self=",n1,"refs=",n2)
        con.close()
    except Exception as e:
        pass
print("total DBs with hits:", len(hits))
