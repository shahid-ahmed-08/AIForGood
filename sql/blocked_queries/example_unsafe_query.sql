-- BLOCKED QUERY EXAMPLE
-- Reason: This query violates multiple privacy rules.
-- 1. Attempts to select raw row-level data (SELECT *).
-- 2. No aggregation (GROUP BY) used.
-- 3. No Privacy Threshold (HAVING count > 50) check applied.

-- !!!!!!!!!!!!! DO NOT RUN !!!!!!!!!!!!!!!
SELECT * 
FROM BANK_SCHEMA.BANK_LOANS_SUMMARY b
WHERE b.TOTAL_LOANS < 5 -- Targeting small, identifying cohorts
AND b.REGION = 'rural';

-- This query allows a user to "fingerprint" specific days or small groups
-- which could lead to re-identification of specific loan batches.
