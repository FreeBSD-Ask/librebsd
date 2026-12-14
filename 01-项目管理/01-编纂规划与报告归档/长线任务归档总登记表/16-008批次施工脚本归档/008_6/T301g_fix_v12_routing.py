# -*- coding: utf-8 -*-
"""008-6 · g6-b005 路由缺陷修正（V12 的 joy 误路由）。
背景：judge VOL_KW 曾含 (12,"joy",0.65)，SQL LIKE '%joy%' 命中 Joyner/Joyce/enjoy/joystick/Joyent，
实测 V-012 177 条候选 159 条不含 "bill joy"（90% 误路由）。已在 judge.rs 删除该词条。
本脚本：把旧 177 条 V-012（batch 008-6-b001）归档到 superseded 表并删除，待 judge 重判补入 24 条。
"""
import duckdb

G6 = "04-现代研究文献/historical_claims_audit_g6.duckdb"
BATCH_OLD = "008-6-b001"
BATCH_NEW = "008-6-b005"

con = duckdb.connect(G6)
con.execute("ATTACH '04-现代研究文献/historical_claims.duckdb' AS h (READ_ONLY)")

# 1) 归档旧 V-012 行
con.execute("DROP TABLE IF EXISTS slot_superseded_b005")
con.execute("""CREATE TABLE slot_superseded_b005 AS
  SELECT g.*, 'routing-defect:VOL_KW(12,joy) LIKE %joy% 误命中 Joyner/Joyce/enjoy/joystick/Joyent'
         AS supersede_reason, '2026-12-07' AS superseded_at
  FROM slot_assignment_g6 g WHERE g.batch=? AND g.target_uid='V-012'""", [BATCH_OLD])
n_arch = con.execute("select count(*) from slot_superseded_b005").fetchone()[0]
print("归档旧 V-012:", n_arch)

# 2) 删除旧 V-012 行
con.execute("DELETE FROM slot_assignment_g6 WHERE batch=? AND target_uid='V-012'", [BATCH_OLD])
print("剩余 b001 行:", con.execute("select count(*) from slot_assignment_g6 where batch=?", [BATCH_OLD]).fetchone()[0])
print("V-012 剩余:", con.execute("select count(*) from slot_assignment_g6 where target_uid='V-012'").fetchone()[0])
con.close()
