-- Query 2: High Risk Age Groups Analysis
-- Objective: Identify age groups with disproportionately high defaults.
-- Privacy Check: Enforces cohort size >= 50.

SELECT 
    b.AGE_GROUP,
    SUM(b.TOTAL_LOANS) as TOTAL_LOANS_VOL,
    SUM(b.DEFAULTED_LOANS) as TOTAL_DEFAULTS,
    (SUM(b.DEFAULTED_LOANS) / NULLIF(SUM(b.TOTAL_LOANS), 0)) * 100 as DEFAULT_RATE_PCT
FROM BANK_SCHEMA.BANK_LOANS_SUMMARY b
GROUP BY 1
HAVING SUM(b.TOTAL_LOANS) >= 50
ORDER BY DEFAULT_RATE_PCT DESC;
