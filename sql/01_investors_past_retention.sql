-- Q1: Which investors have passed the AML retention period?
-- Question: whose personal data should already have been deleted at the reporting date?
-- Rule R1 supplies the period (5 years after the relationship ends), so nothing is hardcoded.
WITH params AS (SELECT '2026-12-31' AS as_of)
SELECT
    i.investor_id,
    i.relationship_end_date,
    date(i.relationship_end_date, '+' || r.period_years || ' years') AS personal_data_delete_due
FROM investors i
JOIN retention_rules r ON r.rule_id = 'R1'
CROSS JOIN params p
WHERE i.relationship_end_date IS NOT NULL
  AND date(i.relationship_end_date, '+' || r.period_years || ' years') <= p.as_of
ORDER BY i.relationship_end_date;
