#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""为 ref 10532（SIGOPS History 官网页）补建 fulltext_blocks（网页参考正文入库）"""
import duckdb

TEXT = """History – ACM SIGOPS
A Chronological History of SIGOPS: its Officers, Conferences, and Awards

# 1965
- Special Interest Committee on Time-Sharing (SICTIME) founded by Henriette Avram.
- Arthur M. Rosenberg, Scientific Data Systems, becomes first SIGTIME (i.e. later SIGOPS) Chairman

# 1967
- First Symposium on Operating Systems Principles (SOSP) held October 1-4, 1967 in Gatlinburg, TN at the Mountain View Hotel.
- Maurice V. Wilkes receives ACM Turing Award

# 1968
- Peter J. Denning, Princeton University, appointed Editor of quarterly SIGTIME newsletter.
- SIGTIME becomes SIGOPS, the ACM Special Interest Group on Operating Systems, after ACM approval at the Fall Joint Computer Conference.

# 1969
- SIGOPS starts the year with about 400 members and reaches nearly 1000 members by year's end.
- Peter J. Denning appointed Vice-Chairman of SIGOPS.
- New SIGOPS officers are appointed on July 1 for a two-year period: Chairman: Peter J. Denning, Princeton University Vice Chairman: William Konigsford, Virtual Time Sharing, Inc. Secretary-Treasurer: Marc A. Auslander, IBM T. J. Watson Research Center Newsletter Editor: Michael M. Gold, University of Pittsburg
- SIGTIME Bulletin becomes SIGOPS Bulletin effective February 1969; newsletter changed from SIGOPS Bulletin to Operating Systems Review, effective with the November issue (volume 3, no. 4).
- Workshop on Systems Reliability and Recovery held July 14-15 in Pacific Palisades, CA. Chair: Algirdis Avizieznis, UCLA.
- Second Symposium on Operating Systems Principles (SOSP) held October 20-22 at Princeton University, Princeton, NJ. General chair: Peter Denning, Princeton University. Program chairs: Edward G. Coffman and Stanley M. Altman, Princeton University.
"""

TEXT1 = """# 1970
- Ted J. Jardine, Computer Sciences Corp, takes over as newsletter Editor.
- Marc Auslander, IBM Research, takes over as Chairman for Peter Denning (who is promoted to ACM SIG/SIC Chairman).
- J. Richard Swenson, University of Toronto, takes over as OSR Editor.
- SIGOPS ends the year with over 1,800 members, second in size only to SIGPLAN.

# 1971
- Edsger W. Dijkstra receives ACM Turing Award
- SIGOPS sponsored Workshop on System Performance Evaluation held at Harvard University, Cambridge, MA, April 5-7. Program Coordinator: Robert P. Goldberg, MIT. Co-Chairman: Robert M. Graham, U. C. Berkeley, and Ugo Gagliardi, Harvard University.
- Third Symposium on Operating Systems Principles (SOSP) held October 18-20 at Stanford University, Palo Alto, CA. General Chair: Edward J. McCluskey, Stanford University. Program Chairs: Thomas Bredt, Stanford University, and Butler Lampson, Xerox Palo Alto Research Center.

# 1972
- New SIGOPS officers appointed: Chairman: R. Stockton Gaines, Institute for Defense Analyses Vice Chairman: Butler Lampson, Xerox Palo Alto Research Center Secretary-Treasurer: Marc Auslander, IBM Research Center Newsletter Editor: William M. Waite, University of Colorado

# 1973
- Workshop on Virtual Computer Systems held at Harvard University, March 26-27. Chair: Barbara Solomon, Honeywell Information Systems
- SIGPLAN/SIGOPS Workshop on Programming Languages and Operating Systems held in Savannah, Georgia, on April 9-12. Chair: Robert M. Graham, The City College
- Fourth Symposium on Operating Systems Principles (SOSP) held October 15-17 in Yorktown Heights, New York. General Chairs: Herbert Schorr and Alan Perlis Program Chairs: Peter Weiner, Yale University, and Don Frazer, IBM Research
"""

TEXT2 = """# 1974
- William C. Lynch, Case Western Reserve University, takes over as Secretary-Treasurer.

# 1975
- J. C. Browne, University of Texas, takes over as Chairman.
- SIGCOMM/SIGOPS Workshop on Interprocess Communications held in March in Santa Monica, CA. Chairs: Wesley W. Chu, Vinton Cerf, T. C. Chen, R. Stockton Gains, and Butler Lampson
- Fifth Symposium on Operating Systems Principles (SOSP) held November 19-21 in Austin, Texas. General Chair: J. C. Browne, University of Texas Program Chairs: J. C. Browne, University of Texas, and Juan Rodrigues-Rosell, IBM Research

# 1979
- Seventh Symposium on Operating Systems Principles (SOSP) held on December 10-12 at Asilomar, Pacific Grove, CA. General Chair: Michael D. Schroeder, Xerox Palo Alto Research Center Program Chair: Anita K. Jones, Carnegie Mellon University
- SIGOPS-SIGSOFT Anecdotal History of Computer Systems held in conjunction with SOSP. Chair: Peter G. Neumann, SRI International

# 1981
- Transactions on Computer Systems (TOCS) proposed, rather than Transactions on Operating Systems (TOPS), and approved by ACM Publications Planning Committee.
- Eighth Symposium on Operating Systems Principles (SOSP) held December 13-16 at Asilomar, Pacific Grove, CA. General Chair: John Howard, IBM San Jose Program Chair: David P. Reed, MIT
"""

BLOCKS = [(0, TEXT), (1, TEXT1), (2, TEXT2)]
con = duckdb.connect('04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb')
try:
    con.execute('begin')
    exists = con.execute("select count(*) from fulltext_blocks where reference_id='10532'").fetchone()[0]
    if exists:
        print('skip: blocks exist', exists)
    else:
        maxid = con.execute("select coalesce(max(cast(id as bigint)),0) from fulltext_blocks").fetchone()[0]
        for bi, txt in BLOCKS:
            maxid += 1
            con.execute(
                "insert into fulltext_blocks (id, reference_id, block_index, block_index_raw, block_type, block_level, block_content) "
                "values (?, '10532', ?, ?, 'paragraph', '1', ?)",
                [str(maxid), str(bi), str(bi), txt],
            )
        con.execute('commit')
        print('blocks inserted, last id', maxid)
except Exception:
    con.execute('rollback'); raise
finally:
    con.close()