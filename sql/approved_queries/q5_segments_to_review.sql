-- Query 5: Intersection Segments for Review
-- Objective: Find specific segments (Age + Region + Subsidy Bucket) with unusually high defaults.
-- Privacy Check: Enforces cohort size >= 50.

SELECT 
    b.AGE_GROUP,
    b.REGION,
    g.SUBSIDY_AMOUNT_BUCKET,
    count(DISTINCT b.PERIOD) as DAYS_OBSERVED,
    SUM(b.DEFAULTED_LOANS) as TOTAL_DEFAULTS,
    SUM(b.TOTAL_LOANS) as TOTAL_VOLUME
FROM BANK_SCHEMA.BANK_LOANS_SUMMARY b
JOIN GOVERNMENT_SCHEMA.SUBSIDY_SUMMARY g
    ON b.AGE_GROUP = g.AGE_GROUP
    AND b.REGION = g.REGION
    AND b.PERIOD = g.PERIOD
GROUP BY 1, 2, 3
HAVING SUM(b.TOTAL_LOANS) >= 50
   AND (SUM(b.DEFAULTED_LOANS) / SUM(b.TOTAL_LOANS)) > 0.10 -- Example threshold for 'high risk'
ORDER BY TOTAL_DEFAULTS DESC;
