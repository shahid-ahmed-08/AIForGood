-- Query 3: Regional Comparison (Rural vs Urban)
-- Objective: Compare subsidy density and loan defaults by region.
-- Privacy Check: Enforces cohort size >= 50.

SELECT 
    b.REGION,
    SUM(b.TOTAL_LOANS) as TOTAL_LOANS_VOL,
    SUM(b.DEFAULTED_LOANS) as TOTAL_DEFAULTS,
    SUM(g.BENEFICIARIES_COUNT) as TOTAL_SUBSIDY_RECIPIENTS
FROM BANK_SCHEMA.BANK_LOANS_SUMMARY b
JOIN GOVERNMENT_SCHEMA.SUBSIDY_SUMMARY g
    ON b.AGE_GROUP = g.AGE_GROUP
    AND b.REGION = g.REGION
    AND b.PERIOD = g.PERIOD
GROUP BY 1
HAVING SUM(b.TOTAL_LOANS) >= 50;
