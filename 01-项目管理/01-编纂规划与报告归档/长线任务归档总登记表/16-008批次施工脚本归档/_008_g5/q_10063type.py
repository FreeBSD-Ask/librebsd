# -*- coding: utf-8 -*-
import duckdb
c=duckdb.connect("04-现代研究文献/historical_claims.duckdb",read_only=True)
print("raw_source 10063:", c.execute("SELECT source_id,source_type,source_date FROM raw_source WHERE source_id='SRC-ref:10063'").fetchone())
c.close()
