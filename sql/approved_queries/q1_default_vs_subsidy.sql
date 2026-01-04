-- Query 1: Default Rate vs Subsidy Counts
-- Objective: Analyze if segments with high subsidies have lower loan defaults.
-- Privacy Check: Enforces cohort size >= 50.

SELECT 
    b.AGE_GROUP,
    b.REGION,
    g.SUBSIDY_AMOUNT_BUCKET,
    SUM(b.TOTAL_LOANS) as AGG_TOTAL_LOANS,
    SUM(b.DEFAULTED_LOANS) as AGG_DEFAULTED_LOANS,
    SUM(g.BENEFICIARIES_COUNT) as AGG_BENEFICIARIES
FROM BANK_SCHEMA.BANK_LOANS_SUMMARY b
JOIN GOVERNMENT_SCHEMA.SUBSIDY_SUMMARY g
    ON b.AGE_GROUP = g.AGE_GROUP
    AND b.REGION = g.REGION
    AND b.PERIOD = g.PERIOD
GROUP BY 1, 2, 3
HAVING SUM(b.TOTAL_LOANS) >= 50
   AND SUM(g.BENEFICIARIES_COUNT) >= 50;
