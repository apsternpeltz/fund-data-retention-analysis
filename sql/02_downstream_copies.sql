-- Q2: Where does that personal data still sit downstream?
-- The lineage table shows investors -> reports_mart (monthly full snapshot).
-- Rule R3: a downstream copy must not outlive its source, so every row below is a deletion gap.
WITH params AS (SELECT '2026-12-31' AS as_of),
overdue AS (
    SELECT i.investor_id
    FROM investors i
    JOIN retention_rules r ON r.rule_id = 'R1'
    CROSS JOIN params p
    WHERE i.relationship_end_date IS NOT NULL
      AND date(i.relationship_end_date, '+' || r.period_years || ' years') <= p.as_of
)
SELECT
    m.investor_id,
    COUNT(*)            AS mart_rows_with_personal_data,
    MIN(m.report_month) AS first_month,
    MAX(m.report_month) AS last_month
FROM reports_mart m
JOIN overdue o USING (investor_id)
GROUP BY m.investor_id
ORDER BY mart_rows_with_personal_data DESC;
