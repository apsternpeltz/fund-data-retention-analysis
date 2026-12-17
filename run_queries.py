"""Runs the three analysis queries against data/fund_dw.db and prints the results.

Usage:
    python data/build_db.py
    python run_queries.py
"""
import sqlite3
from pathlib import Path

ROOT = Path(__file__).parent
DB = ROOT / "data" / "fund_dw.db"

con = sqlite3.connect(DB)
for sql_file in sorted((ROOT / "sql").glob("*.sql")):
    cur = con.execute(sql_file.read_text(encoding="utf-8"))
    cols = [c[0] for c in cur.description]
    rows = cur.fetchall()
    print(f"\n== {sql_file.name} ({len(rows)} rows) ==")
    print(" | ".join(cols))
    for row in rows:
        print(" | ".join(str(v) for v in row))
con.close()
