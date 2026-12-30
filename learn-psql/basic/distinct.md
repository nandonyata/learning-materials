# DISTINCT

`SELECT DISTINCT` removes duplicate output rows. With multiple selected columns, it removes duplicate combinations, not duplicates from each column separately.

Source: T 984-1089, B08. This is the session's seven-employee fixture.

## Unique Non-NULL Cities

```sql
WITH employees(employee_id, name, department, city, salary) AS (
    VALUES (1, 'Alice', 'IT', 'Manila', 65000),
           (2, 'Bob', 'IT', 'Manila', 75000),
           (3, 'Charlie', 'Finance', 'Makati', 80000),
           (4, 'David', 'HR', 'Pasig', 45000),
           (5, 'Emma', 'Finance', 'Manila', 72000),
           (6, 'Frank', 'IT', NULL, 60000),
           (7, 'Grace', 'Finance', 'Makati', 55000)
)
SELECT DISTINCT city
FROM employees
WHERE department IN ('IT', 'Finance')
  AND salary >= 60000
  AND city IS NOT NULL
ORDER BY city ASC;
```

| city |
|---|
| Makati |
| Manila |

```text
qualifying cities: Manila, Manila, Makati, Manila
DISTINCT:          Makati, Manila  (ordered alphabetically)
```

## Unique Combinations

This second self-contained query uses the same city/department pairs, without the previous salary or NULL filters:

```sql
WITH employees(city, department) AS (
    VALUES ('Manila', 'IT'), ('Manila', 'IT'),
           ('Makati', 'Finance'), ('Pasig', 'HR'),
           ('Manila', 'Finance'), (NULL, 'IT'), ('Makati', 'Finance')
)
SELECT DISTINCT city, department
FROM employees;
```

| city | department |
|---|---|
| Manila | IT |
| Manila | Finance |
| Makati | Finance |
| Pasig | HR |
| NULL | IT |

These are the five output combinations; their row order is not specified by this query. Manila appears twice because the department values differ.

## Gotchas

- `DISTINCT city, department` does not mean one row per city.
- `DISTINCT` does not remove the NULL city automatically. Use `city IS NOT NULL` when the requirement excludes it.
- Filtering and deduplication solve different problems: the qualifying department and salary requirements still need `WHERE`.

## Interview Q&A

**Q: Why does Manila appear twice in the second result?** `(Manila, IT)` and `(Manila, Finance)` are different output rows.

**Q: Does DISTINCT replace ORDER BY?** No. Use `ORDER BY` for an alphabetical result.

## Related Topics

- [Filtering](filtering.md)
- [Query execution order](query-execution-order.md)
- [Aggregation](../intermediate/aggregation.md)

## Extra (not from my sessions)

### Analogy

Removing duplicate mailing labels means comparing the whole label. Two labels with the same city but different departments are not identical labels.

### NULL Deduplication

For duplicate elimination, repeated identical output rows containing NULL collapse to one row. That behavior is different from the UNKNOWN result of ordinary `NULL = NULL` comparisons.
