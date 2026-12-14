# -*- coding: utf-8 -*-
import duckdb
con=duckdb.connect("03-原始史料库/11-邮件列表史料/03-openbsd/duckdb/openbsd_mail.duckdb",read_only=True)
# 该帖 message-id: CAComcpPC7=HgO3zvBf0wdqrLjmDDYcvv=a9M39Y+V5pRYtfccA
mid="CAComcpPC7=HgO3zvBf0wdqrLjmDDYcvv=a9M39Y+V5pRYtfccA"
# 1) 原帖本身
r=con.execute("SELECT id,subject,from_name,CAST(date AS VARCHAR) FROM messages WHERE message_id LIKE ?", ["%"+mid+"%"]).fetchall()
print("原帖 by mid:", r)
# 2) 该 thread 的回复（in_reply_to 含该 mid）
reps=con.execute("SELECT id,subject,from_name,CAST(date AS VARCHAR) FROM messages WHERE in_reply_to LIKE ? OR thread_refs LIKE ? ORDER BY date LIMIT 40", ["%"+mid+"%","%"+mid+"%"]).fetchall()
print("replies referencing mid:", len(reps))
for x in reps: print("  ",x[0],x[3][:10],x[2],"|",x[1][:50])
# 3) 之后提及 bureaucracy/too much effort 的邮件（2017-04 之后）
q=con.execute("""SELECT id,subject,from_name,CAST(date AS VARCHAR) FROM messages 
 WHERE (body LIKE '%too much effort%' OR body LIKE '%bureaucracy%') AND CAST(date AS VARCHAR) >= '2017-04'
 ORDER BY date LIMIT 20""").fetchall()
print("later mentions of effort/bureaucracy:", len(q))
for x in q: print("  ",x[0],x[3][:10],x[2],"|",x[1][:45])
con.close()
