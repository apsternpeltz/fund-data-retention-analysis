-- Q3: Where do the AML clock (R1) and the bookkeeping clock (R2) disagree?
-- R1: personal data due 5 years after the relationship ends.
-- R2: transaction records due 5 years after the end of the fiscal year of the last transaction.
-- Where R2 is later than R1, there is a window in which the identity data is due for deletion
-- but the linked transaction records still have to be kept. A decision is needed on how to
-- handle that window (for example, pseudonymise the link). This is illustrative, not legal advice.
WITH last_txn AS (
    SELECT investor_id, MAX(fiscal_year) AS last_fiscal_year, COUNT(*) AS txn_count
    FROM transactions
    GROUP BY investor_id
),
clocks AS (
    SELECT
        i.investor_id,
        i.relationship_end_date,
        date(i.relationship_end_date, '+' || r1.period_years || ' years')       AS aml_due,
        date((l.last_fiscal_year + r2.period_years) || '-12-31')                 AS bookkeeping_due,
        l.txn_count
    FROM investors i
    JOIN last_txn l USING (investor_id)
    JOIN retention_rules r1 ON r1.rule_id = 'R1'
    JOIN retention_rules r2 ON r2.rule_id = 'R2'
    WHERE i.relationship_end_date IS NOT NULL
)
SELECT
    investor_id, relationship_end_date, aml_due, bookkeeping_due, txn_count,
    CAST(julianday(bookkeeping_due) - julianday(aml_due) AS INTEGER) AS conflict_window_days
FROM clocks
WHERE bookkeeping_due > aml_due
ORDER BY conflict_window_days DESC;
