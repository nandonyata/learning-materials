# Aggregation, GROUP BY, and HAVING

Aggregate functions summarize rows: `COUNT` counts, `SUM` adds, and `AVG` averages. `GROUP BY` forms groups to summarize, while `HAVING` filters those groups after aggregation.

Sources: T 51-116, 3290-3713 (I01, I04-I06).

## Initial Customer Summary

This was an initial, unattempted question before the interview restarted at Level 1. Its four-customer/five-order fixture is separate from the completed-status questions below. No status filter was requested. The source schema also declared `order_date`, but supplied no date values; this query uses only the supplied columns.

## Extra (not from my sessions)

### Supplementary Initial-summary Solution

No solution to this exact introductory question was supplied in the session. The SQL below is newly written using its original input rows and expected result; it does not represent an attempted or scored answer.

```sql
WITH customers(customer_id, name) AS (
    VALUES (1, 'Alice'), (2, 'Bob'), (3, 'Charlie'), (4, 'David')
), orders(order_id, customer_id, amount) AS (
    VALUES (101, 1, 500), (102, 1, 300), (103, 2, 200),
           (104, 2, 400), (105, 3, 100)
)
SELECT c.name, COUNT(o.order_id) AS total_orders,
       COALESCE(SUM(o.amount), 0) AS total_spent
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
GROUP BY c.customer_id, c.name
ORDER BY total_spent DESC;
```

| name | total_orders | total_spent |
|---|---:|---:|
| Alice | 2 | 800 |
| Bob | 2 | 600 |
| Charlie | 1 | 100 |
| David | 0 | 0 |

## Completed-order Report

The later fixture has five customers and seven orders. Preserve all customers, but count and sum **only completed orders**.

```sql
WITH customers(customer_id, name) AS (
    VALUES (1, 'Alice'), (2, 'Bob'), (3, 'Charlie'),
           (4, 'David'), (5, 'Emma')
), orders(order_id, customer_id, amount, status) AS (
    VALUES (101, 1, 5000, 'completed'),
           (102, 1, 2000, 'pending'),
           (103, 2, 3000, 'completed'),
           (104, 3, 4500, 'cancelled'),
           (105, 3, 1000, 'pending'),
           (106, 1, 1500, 'completed'),
           (107, 2, 2500, 'completed')
)
SELECT c.customer_id, c.name,
       COUNT(o.order_id) AS total_orders,
       COALESCE(SUM(o.amount), 0) AS total_spent
FROM customers c
LEFT JOIN orders o
    ON c.customer_id = o.customer_id
   AND o.status = 'completed'
GROUP BY c.customer_id, c.name
ORDER BY total_spent DESC, c.customer_id;
```

| customer_id | name | total_orders | total_spent |
|---:|---|---:|---:|
| 1 | Alice | 2 | 6500 |
| 2 | Bob | 2 | 5500 |
| 3 | Charlie | 0 | 0 |
| 4 | David | 0 | 0 |
| 5 | Emma | 0 | 0 |

The session answer omitted `AND o.status = 'completed'`. Without that filter, the actual report is:

| customer_id | name | total_orders | total_spent |
|---:|---|---:|---:|
| 1 | Alice | 3 | 8500 |
| 2 | Bob | 2 | 5500 |
| 3 | Charlie | 2 | 5500 |
| 4 | David | 0 | 0 |
| 5 | Emma | 0 | 0 |

That mistakenly includes pending and cancelled amounts. A correction submitted immediately before this attempt actually fixed the prior left-join question, not this aggregation requirement.

### COUNT and NULL

A left join still produces one NULL-extended row for David:

| customer_id | name | order_id | amount |
|---:|---|---:|---:|
| 4 | David | NULL | NULL |

| Expression on David's joined group | Result | Why |
|---|---:|---|
| `COUNT(*)` | 1 | Counts the retained row |
| `COUNT(o.order_id)` | 0 | Counts non-NULL order IDs |
| `SUM(o.amount)` | NULL | No non-NULL amounts |
| `COALESCE(SUM(o.amount), 0)` | 0 | Replaces the missing sum |

`COUNT` does not return NULL, so `COALESCE(COUNT(o.order_id), 0)` is unnecessary.

### Primary-key Functional Dependency

The session schema declares `customers.customer_id` as a primary key. When grouping that base table by its primary key, PostgreSQL permits selecting `c.name` without grouping it separately: the ID uniquely determines the name.

`GROUP BY c.customer_id, c.name` is the more portable spelling used by these runnable examples.

## High-value Customers: HAVING

This complete ten-order fixture adds David's 9000 order and Emma's 1000/2000 orders. Require at least two completed orders **and** total completed spending of at least 5000.

```sql
WITH customers(customer_id, name) AS (
    VALUES (1, 'Alice'), (2, 'Bob'), (3, 'Charlie'),
           (4, 'David'), (5, 'Emma')
), orders(order_id, customer_id, amount, status) AS (
    VALUES (101, 1, 5000, 'completed'),
           (102, 1, 2000, 'pending'),
           (103, 2, 3000, 'completed'),
           (104, 3, 4500, 'cancelled'),
           (105, 3, 1000, 'pending'),
           (106, 1, 1500, 'completed'),
           (107, 2, 2500, 'completed'),
           (108, 4, 9000, 'completed'),
           (109, 5, 1000, 'completed'),
           (110, 5, 2000, 'completed')
)
SELECT c.customer_id, c.name,
       COUNT(o.order_id) AS total_orders, SUM(o.amount) AS total_spent
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
WHERE o.status = 'completed'
GROUP BY c.customer_id, c.name
HAVING COUNT(o.order_id) >= 2 AND SUM(o.amount) >= 5000
ORDER BY total_spent DESC;
```

| customer_id | name | total_orders | total_spent |
|---:|---|---:|---:|
| 1 | Alice | 2 | 6500 |
| 2 | Bob | 2 | 5500 |

David fails the count requirement; Emma fails the spending requirement. The session's `LEFT JOIN` with status in `ON` was also correct: these HAVING conditions eliminate groups without qualifying orders, so an inner join suffices.

| Clause | Filters | Logical stage | Example |
|---|---|---|---|
| `WHERE` | Individual input rows | Before grouping | `o.status = 'completed'` |
| `HAVING` | Aggregated groups | After grouping | `SUM(o.amount) >= 5000` |

```text
FROM / JOIN / ON -> WHERE -> GROUP BY -> HAVING
-> SELECT -> DISTINCT -> ORDER BY -> LIMIT / OFFSET
```

This is the logical explanation, not a promise about PostgreSQL's physical execution plan.

## Common Mistakes

- Counting `*` after a left join when the requirement is to count matching orders.
- Putting an aggregate condition directly in the same query level's `WHERE` instead of `HAVING`.
- Replacing NULL sums with zero but forgetting the completed-status filter.
- Joining multiple independent detail tables before summing them, which can multiply values.

## Interview Q&A

**Q: Why COUNT(order_id) rather than COUNT(*)?** A customer without matches still has a joined row, but no non-NULL order ID.

**Q: Why does SUM need COALESCE but COUNT does not?** A sum over no non-NULL inputs is NULL; a count is zero.

**Q: WHERE or HAVING for total spending >= 5000?** `HAVING SUM(o.amount) >= 5000`, after grouping.

## Extra (not from my sessions)

### Analogy

Sort receipts into one envelope per customer. `WHERE` discards unwanted receipts before filling envelopes; `GROUP BY` creates the envelopes; `HAVING` keeps only envelopes whose receipt count and total qualify.

### Grouping Keys in Runnable Fixtures

The `VALUES` CTEs above do not declare a primary key, so they explicitly group both ID and name. Unique-looking sample values alone do not establish a declared primary-key dependency. Also, grouping only by a name can merge different customers with the same name; keep the customer ID in the grouping.

## Related Topics

- [Joins](joins.md)
- [ON vs. WHERE](on-vs-where.md)
- [Join fan-out](join-fan-out.md)
- [Window functions: keep detail rows](window-functions.md)
