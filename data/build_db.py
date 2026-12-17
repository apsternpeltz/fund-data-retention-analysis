"""Builds a small synthetic fund administration warehouse (SQLite).

All people, dates and amounts are invented. No real investor or client data.
Run from the repository root:  python data/build_db.py
"""
import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

SEED = 42
AS_OF = date(2026, 12, 31)
N_INVESTORS = 50
DB_PATH = Path(__file__).parent / "fund_dw.db"

FIRST = ["Anna", "Mads", "Sofie", "Lars", "Emma", "Jens", "Ida", "Peter", "Freja", "Henrik",
         "Maja", "Thomas", "Clara", "Søren", "Laura", "Niels", "Julie", "Anders", "Mette", "Kasper"]
LAST = ["Hansen", "Nielsen", "Jensen", "Pedersen", "Andersen", "Christensen", "Larsen", "Sørensen",
        "Rasmussen", "Jørgensen", "Petersen", "Madsen", "Kristensen", "Olsen", "Thomsen"]
INSTRUMENTS = ["Equity fund A", "Equity fund B", "Bond fund A", "Bond fund B", "Mixed fund A"]

SCHEMA = """
DROP TABLE IF EXISTS retention_rules;
DROP TABLE IF EXISTS data_lineage;
DROP TABLE IF EXISTS investors;
DROP TABLE IF EXISTS transactions;
DROP TABLE IF EXISTS reports_mart;

CREATE TABLE retention_rules (
    rule_id        TEXT PRIMARY KEY,
    data_domain    TEXT NOT NULL,
    legal_basis    TEXT NOT NULL,
    trigger_event  TEXT NOT NULL,
    period_years   INTEGER NOT NULL,
    action_at_end  TEXT NOT NULL,
    note           TEXT
);

CREATE TABLE data_lineage (
    source_table   TEXT NOT NULL,
    target_table   TEXT NOT NULL,
    columns_copied TEXT NOT NULL,
    load_type      TEXT NOT NULL,
    owner          TEXT
);

CREATE TABLE investors (
    investor_id            INTEGER PRIMARY KEY,
    name                   TEXT NOT NULL,
    email                  TEXT NOT NULL,
    national_id            TEXT NOT NULL,
    onboarded_date         TEXT NOT NULL,
    relationship_end_date  TEXT
);

CREATE TABLE transactions (
    txn_id           INTEGER PRIMARY KEY,
    investor_id      INTEGER NOT NULL REFERENCES investors(investor_id),
    trade_date       TEXT NOT NULL,
    settlement_date  TEXT NOT NULL,
    instrument       TEXT NOT NULL,
    amount_dkk       REAL NOT NULL,
    fiscal_year      INTEGER NOT NULL
);

CREATE TABLE reports_mart (
    report_row_id    INTEGER PRIMARY KEY,
    investor_id      INTEGER NOT NULL,
    investor_name    TEXT NOT NULL,
    investor_email   TEXT NOT NULL,
    report_month     TEXT NOT NULL,
    nav_dkk          REAL NOT NULL
);
"""

RULES = [
    ("R1", "Investor identity and due diligence data", "Danish AML Act (Hvidvaskloven) section 30",
     "relationship_end", 5, "Delete personal data",
     "Illustrative. Keep for at least 5 years after the business relationship ends, then delete personal data."),
    ("R2", "Transaction and accounting records", "Danish Bookkeeping Act (Bogforingsloven)",
     "end_of_fiscal_year", 5, "Delete or anonymise record",
     "Illustrative. Keep for 5 years from the end of the fiscal year the record relates to."),
    ("R3", "Reporting mart copies of personal data", "Derived copy, no own legal basis",
     "follows_source", 0, "Delete together with source",
     "Illustrative. A downstream copy should not outlive the source record."),
]

LINEAGE = [
    ("investors", "reports_mart", "investor_id, name, email", "Monthly full snapshot", "Reporting team"),
    ("transactions", "reports_mart", "investor_id, amount_dkk (aggregated to nav_dkk)", "Monthly aggregate", "Reporting team"),
]


def months_between(start: date, end: date):
    y, m = start.year, start.month
    while (y, m) <= (end.year, end.month):
        yield date(y, m, 1)
        m += 1
        if m == 13:
            y, m = y + 1, 1


def build():
    rng = random.Random(SEED)
    con = sqlite3.connect(DB_PATH)
    con.executescript(SCHEMA)
    con.executemany("INSERT INTO retention_rules VALUES (?,?,?,?,?,?,?)", RULES)
    con.executemany("INSERT INTO data_lineage VALUES (?,?,?,?,?)", LINEAGE)

    txn_id, row_id = 1, 1
    for inv_id in range(1, N_INVESTORS + 1):
        name = f"{rng.choice(FIRST)} {rng.choice(LAST)}"
        email = f"investor{inv_id:03d}@example.com"
        national_id = f"SYN-{inv_id:06d}"
        onboarded = date(2012, 1, 1) + timedelta(days=rng.randint(0, 365 * 10))
        ended = None
        if rng.random() < 0.45:
            earliest = onboarded + timedelta(days=365)
            latest = date(2026, 6, 30)
            if earliest < latest:
                ended = earliest + timedelta(days=rng.randint(0, (latest - earliest).days))
        con.execute(
            "INSERT INTO investors VALUES (?,?,?,?,?,?)",
            (inv_id, name, email, national_id, onboarded.isoformat(), ended.isoformat() if ended else None),
        )

        last_active = ended or AS_OF
        span_days = max((last_active - onboarded).days, 30)
        for _ in range(rng.randint(3, 12)):
            trade = onboarded + timedelta(days=rng.randint(0, span_days))
            if trade > last_active:
                trade = last_active
            settle = trade + timedelta(days=2)
            con.execute(
                "INSERT INTO transactions VALUES (?,?,?,?,?,?,?)",
                (txn_id, inv_id, trade.isoformat(), settle.isoformat(), rng.choice(INSTRUMENTS),
                 round(rng.uniform(5_000, 750_000), 2), trade.year),
            )
            txn_id += 1

        # The monthly snapshot keeps loading every investor row, including ended
        # relationships (NAV is zero after the end date). This is the gap the
        # analysis is meant to find.
        mart_start = max(onboarded, date(2023, 1, 1))
        for month in months_between(mart_start, AS_OF):
            active = ended is None or month <= ended
            nav = round(rng.uniform(20_000, 2_000_000), 2) if active else 0.0
            con.execute(
                "INSERT INTO reports_mart VALUES (?,?,?,?,?,?)",
                (row_id, inv_id, name, email, month.strftime("%Y-%m"), nav),
            )
            row_id += 1

    con.commit()
    counts = {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
              for t in ("investors", "transactions", "reports_mart", "retention_rules", "data_lineage")}
    con.close()
    return counts


if __name__ == "__main__":
    for table, n in build().items():
        print(f"{table}: {n} rows")
    print(f"Database written to {DB_PATH}")
