# CASE Expressions

`CASE` chooses a value using conditions. It checks `WHEN` branches from top to bottom and returns the value from the first TRUE branch; no match and no `ELSE` produces NULL.

Sources: T 1319-1578, 1969-2240; B11, B12, B17, B18. Examples and expected results below are session-derived.

## Salary Categories

```sql
WITH employees(name, salary) AS (
    VALUES ('Alice', 65000), ('Bob', 35000), ('Charlie', 80000),
           ('David', NULL), ('Emma', 50000), ('Frank', 40000)
)
SELECT name, salary,
       CASE
           WHEN salary IS NULL THEN 'Unknown'
           WHEN salary >= 70000 THEN 'High'
           WHEN salary >= 40000 THEN 'Medium'
           ELSE 'Low'
       END AS salary_category
FROM employees
ORDER BY salary DESC NULLS LAST;
```

| name | salary | salary_category |
|---|---:|---|
| Charlie | 80000 | High |
| Alice | 65000 | Medium |
| Emma | 50000 | Medium |
| Frank | 40000 | Medium |
| Bob | 35000 | Low |
| David | NULL | Unknown |

```text
salary NULL?    yes -> Unknown
       no
salary >=70000? yes -> High
       no
salary >=40000? yes -> Medium
       no             Low
```

The original explicit middle condition, `salary >= 40000 AND salary < 70000`, is correct. The upper check is unnecessary after the earlier `>= 70000` branch has failed.

## Shipping Fees and Boundary Values

```sql
WITH orders(order_id, customer_name, amount) AS (
    VALUES (101, 'Alice', 5000), (102, 'Bob', 800),
           (103, 'Charlie', 3000), (104, 'David', 1500),
           (105, 'Emma', 2999), (106, 'Frank', 1000)
)
SELECT customer_name, amount,
       CASE
           WHEN amount >= 3000 THEN 0
           WHEN amount >= 1000 THEN 100
           WHEN amount < 1000 THEN 200
       END AS shipping_fee
FROM orders
ORDER BY shipping_fee ASC, amount DESC;
```

| customer_name | amount | shipping_fee |
|---|---:|---:|
| Alice | 5000 | 0 |
| Charlie | 3000 | 0 |
| Emma | 2999 | 100 |
| David | 1500 | 100 |
| Frank | 1000 | 100 |
| Bob | 800 | 200 |

The full middle condition `amount < 3000 AND amount >= 1000` is also valid. Exactly 3000 gets free shipping; exactly 1000 gets fee 100. With a NULL amount, every condition is UNKNOWN, so the omitted `ELSE` preserves a NULL shipping fee.

## Other Session Classifications

The [catalog query](calculated-columns.md) uses stock categories: NULL -> Unknown; 0 -> Out of Stock; 1 through 5 -> Low Stock; greater than 5 -> In Stock. Missing the zero branch incorrectly gives Mouse a NULL category.

The [student query](least-greatest.md) preserves missing exams, caps the final score at 100, and classifies using the **original** exam score: NULL -> Incomplete; at least 90 -> Excellent; at least 60 -> Passed; otherwise Failed. Alice's final score is 90 but her original exam score is 85, so her result is Passed, not Excellent.

## Gotchas

- Each comparison needs its column: `salary >= 40000 AND salary < 70000`, not `salary >= 40000 AND < 70000`.
- Every `CASE` needs `END`; use `END AS salary_category` for the requested output name.
- Put high thresholds before lower thresholds when using first-match simplification.
- Handle NULL explicitly before an `ELSE` that otherwise classifies all remaining rows.
- Omitting `ELSE` can be intentional, as in the shipping example, or accidental, as in the missing zero-stock branch.

## Interview Q&A

**Q: Does CASE return every matching branch?** No, only the first TRUE branch's value.

**Q: What happens if nothing matches?** It returns `ELSE`, or NULL if `ELSE` is absent.

**Q: Why can the middle salary check omit the upper bound?** The prior branch already captured all salaries at or above 70000.

## Related Topics

- [NULL logic](null-logic.md)
- [Calculated columns](calculated-columns.md)
- [LEAST and GREATEST](least-greatest.md)
- [Column aliases](column-aliases.md)

## Extra (not from my sessions)

### Analogy

A receptionist follows a decision checklist and stops at the first instruction that applies. If "all visitors" appears first, a later "VIP visitors" rule never gets a chance.
