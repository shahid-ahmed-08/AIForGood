# Privacy Rules for Cross-Company Insights

This document defines the STRICT privacy rules that must be enforced for all queries running in the Data Clean Room between the Bank and the Government.

## 1. Allowed Data
- **Aggregated Metrics**: Only counts, sums, and averages are allowed.
- **Granularity**: Data must be aggregated to at least the level of `AGE_GROUP`, `REGION`, and `PERIOD`.
- **Synthetic Keys**: Joins are only permitted on pre-defined cohort keys.

## 2. Never Allowed
- **Row-Level Access**: No query shall ever return individual rows from the base tables.
- **PII Excursions**: No columns containing names, IDs, addresses, or precise timestamps are allowed in the schema (schema enforcement).
- **Small Cohorts**: No result set row shall represent fewer than 50 individuals.

## 3. Minimum Cohort Threshold
- **Rule**: `HAVING SUM(TOTAL_LOANS) >= 50` AND `HAVING SUM(BENEFICIARIES_COUNT) >= 50`.
- **Enforcement**: Every SQL query must include a `HAVING` clause checking the underlying population size.
- **Rationale**: Prevents "reconstruction attacks" where an adversary isolates a single individual by filtering for unique attributes.

## 4. Join Restrictions
- **Allowed Keys**: `AGE_GROUP`, `REGION`, `PERIOD`.
- **Restricted**: Cross-joins or joins on derived high-cardinality columns are prohibited.

## 5. Output Restrictions
- Result sets must be limited to aggregated statistical outputs.
- No `SELECT *` allowed.
