-- Query 4: Time-Series Trend Analysis
-- Objective: Track risk and subsidy support changes over time.
-- Privacy Check: Enforces cohort size >= 50.

SELECT 
    b.PERIOD,
    SUM(b.TOTAL_LOANS) as DAILY_LOANS,
    SUM(b.DEFAULTED_LOANS) as DAILY_DEFAULTS,
    SUM(g.BENEFICIARIES_COUNT) as DAILY_BENEFICIARIES
FROM BANK_SCHEMA.BANK_LOANS_SUMMARY b
JOIN GOVERNMENT_SCHEMA.SUBSIDY_SUMMARY g
    ON b.AGE_GROUP = g.AGE_GROUP
    AND b.REGION = g.REGION
    AND b.PERIOD = g.PERIOD
GROUP BY 1
HAVING SUM(b.TOTAL_LOANS) >= 50
ORDER BY 1;
