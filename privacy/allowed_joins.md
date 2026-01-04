# Allowed Join Patterns

To ensure data privacy and preventing identity resolution, strict controls are placed on how tables can be joined.

## 1. Allowed Join Keys
Tables may ONLY be joined using the following composite key structure:

1.  **AGE_GROUP** (e.g., '18-25', '26-35')
2.  **REGION** (e.g., 'urban', 'rural')
3.  **PERIOD** (e.g., '2023-01-01')

### Rationale
These three columns defined broad, safe "co cohorts". Joining on these specific columns allows us to correlate trends (e.g., "defaults vs subsidies in rural areas for young adults") without ever mapping a specific bank loan to a specific government beneficiary.

## 2. Disallowed Join Patterns
*   **NO Fuzzy Matching**: Matching on approximate string values is forbidden.
*   **NO Derived Keys**: creating custom keys combining other columns (like `total_loans`) to find unique matches is forbidden.
*   **NO Carteysian Products**: Unbounded cross-joins (`CROSS JOIN`) are strictly prohibited as they explode computational cost and risk leaking informational entropy.

## 3. Example Valid Join

```sql
FROM BANK_SCHEMA.BANK_LOANS_SUMMARY b
JOIN GOVERNMENT_SCHEMA.SUBSIDY_SUMMARY g
  ON b.AGE_GROUP = g.AGE_GROUP
  AND b.REGION = g.REGION
  AND b.PERIOD = g.PERIOD
```
