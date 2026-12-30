# NULL and Three-Valued Logic

`NULL` represents a missing or unknown value, not zero or an empty string. SQL conditions can be TRUE, FALSE, or UNKNOWN; `WHERE` keeps only TRUE rows.

Sources: T 388-495, 1093-1201, 2244-2376; B03, B09, B19. Examples, truth values, and expected results below are session-derived.

## The Six Session Truth Values

| Expression | Result |
|---|---|
| `5 = 5` | TRUE |
| `5 = 10` | FALSE |
| `5 = NULL` | UNKNOWN |
| `NULL = NULL` | UNKNOWN |
| `NULL IS NULL` | TRUE |
| `5 IS NOT NULL` | TRUE |

```text
WHERE condition
  TRUE    -> keep
  FALSE   -> discard
  UNKNOWN -> discard
```

## Employees Without a Manager

```sql
WITH employees(name, department, salary, manager_id) AS (
    VALUES ('Alice', 'IT', 65000, 3),
           ('Bob', 'HR', 45000, NULL),
           ('Charlie', 'IT', 80000, NULL),
           ('David', 'Finance', 55000, 5),
           ('Emma', 'Finance', 72000, NULL)
)
SELECT name, salary
FROM employees
WHERE manager_id IS NULL AND salary > 50000
ORDER BY name ASC;
```

| name | salary |
|---|---:|
| Charlie | 80000 |
| Emma | 72000 |

The original `manager_id = NULL` condition would return zero rows. The draft also omitted the required name sort.

## Exclude Cancelled, Keep Unknown Statuses

```sql
WITH orders(order_id, customer_name, status, amount) AS (
    VALUES (101, 'Alice', 'completed', 5000),
           (102, 'Bob', 'cancelled', 8000),
           (103, 'Charlie', NULL, 6000),
           (104, 'David', 'pending', 5000),
           (105, 'Emma', 'completed', NULL),
           (106, 'Frank', NULL, 3000),
           (107, 'Grace', 'pending', 800)
)
SELECT order_id, customer_name, status, amount
FROM orders
WHERE status IS DISTINCT FROM 'cancelled'
  AND amount >= 1000
ORDER BY amount DESC, order_id ASC
LIMIT 3;
```

| order_id | customer_name | status | amount |
|---:|---|---|---:|
| 103 | Charlie | NULL | 6000 |
| 101 | Alice | completed | 5000 |
| 104 | David | pending | 5000 |

An equivalent WHERE fragment is:

```sql
(status <> 'cancelled' OR status IS NULL) AND amount >= 1000
```

Using only `status != 'cancelled'` returns just Alice 101 and David 104 from this fixture. Charlie and Frank have UNKNOWN comparisons and are excluded; Emma's amount is NULL, and Grace's amount is too small.

| Status | `!= 'cancelled'` | `IS DISTINCT FROM 'cancelled'` |
|---|---|---|
| completed | TRUE | TRUE |
| pending | TRUE | TRUE |
| cancelled | FALSE | FALSE |
| NULL | UNKNOWN | TRUE |

`IS DISTINCT FROM` is NULL-safe inequality. `IS NOT DISTINCT FROM` is NULL-safe equality.

## NULL Sorting

PostgreSQL defaults to `ASC NULLS LAST` and `DESC NULLS FIRST`. Specify `ORDER BY salary DESC NULLS LAST` when highest known salaries should appear first and unknown salaries last. See the [complete product example](coalesce.md) for preserving NULL prices while filling only missing stock quantities.

## Gotchas

- `= NULL`, `!= NULL`, and `<> NULL` do not test for missingness. Use `IS NULL` or `IS NOT NULL`.
- An ordinary not-equal test does not mean "everything except this value, including unknowns."
- NULL stock and stock zero can have different meanings even if one output requirement displays both as zero.
- `amount >= 1000` rejects NULL amounts without needing an additional `IS NOT NULL`.

## Interview Q&A

**Q: Is NULL equal to NULL?** Ordinary equality yields UNKNOWN. Use `IS NOT DISTINCT FROM` when two NULLs should count as equal.

**Q: Why does WHERE drop UNKNOWN?** It selects only rows proven TRUE by its condition.

**Q: How can I exclude one known value but retain NULL?** Use `IS DISTINCT FROM value`, or an explicitly grouped inequality plus `OR column IS NULL`.

## Related Topics

- [COALESCE](coalesce.md)
- [Booleans](booleans.md)
- [ORDER BY](order-by.md)
- [Anti-joins and the NOT IN NULL trap](../intermediate/anti-join.md)

## Extra (not from my sessions)

### Analogy

An unanswered survey question is not a "no." If you do not know someone's age, you cannot prove either that they are 30 or that they are not 30.

### NULL-Safe Equality Details

`NULL IS NOT DISTINCT FROM NULL` is TRUE, while `NULL IS DISTINCT FROM NULL` is FALSE. These comparisons never produce UNKNOWN.
