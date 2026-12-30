# LIMIT and OFFSET

`LIMIT` caps the number of returned rows. `OFFSET` skips rows in the ordered result, letting a query return a particular page.

Sources: T 880-980, 1582-1851; B07, B13, B14, B15; S03. All fixtures and expected results here are from the sessions.

## January Orders: Page Two

```sql
WITH orders(order_id, customer_name, status, amount, created_at) AS (
    VALUES (101, 'Alice', 'completed', 5000, TIMESTAMP '2026-01-05 09:00'),
           (102, 'Bob', 'pending', 3000, TIMESTAMP '2026-01-10 10:00'),
           (103, 'Charlie', 'completed', 7000, TIMESTAMP '2026-01-15 11:00'),
           (104, 'David', 'completed', 2500, TIMESTAMP '2026-01-20 12:00'),
           (105, 'Emma', 'completed', 4000, TIMESTAMP '2026-01-31 18:30'),
           (106, 'Frank', 'completed', 6000, TIMESTAMP '2026-02-01 08:00'),
           (107, 'Grace', 'completed', 3500, TIMESTAMP '2026-01-25 14:00')
)
SELECT order_id, customer_name, amount, created_at
FROM orders
WHERE created_at >= DATE '2026-01-01'
  AND created_at < DATE '2026-02-01'
  AND status = 'completed'
ORDER BY created_at DESC, order_id DESC
LIMIT 2 OFFSET 2;
```

| order_id | customer_name | amount | created_at |
|---:|---|---:|---|
| 104 | David | 2500 | 2026-01-20 12:00 |
| 103 | Charlie | 7000 | 2026-01-15 11:00 |

```text
ordered January completed IDs: 105  107 | 104  103 | 101
                               skip 2 | take 2  |
                                 page 1  page 2    page 3
```

The failed draft used `created_at = '2026-01-01'` and omitted completed status. Equality matches only midnight, not January. A last-day `BETWEEN` upper endpoint also misses most of January 31; see [date ranges](date-ranges.md).

## Offset Formula

For page numbers starting at one:

```text
offset = (page_number - 1) * page_size
```

The session's ten-record illustration supports page sizes 2, 3, and 5:

| Page size | Page-two OFFSET | Page-two positions | Total pages for 10 rows |
|---:|---:|---|---:|
| 2 | 2 | 3, 4 | 5 |
| 3 | 3 | 4, 5, 6 | 4 |
| 5 | 5 | 6, 7, 8, 9, 10 | 2 |

## Top Three Non-Cancelled Orders

```sql
WITH orders(order_id, customer_name, status, amount, order_date) AS (
    VALUES (101, 'Alice', 'completed', 5000, DATE '2026-01-10'),
           (102, 'Bob', 'cancelled', 8000, DATE '2026-02-15'),
           (103, 'Charlie', 'pending', 5000, DATE '2026-03-20'),
           (104, 'David', 'completed', NULL, DATE '2026-04-12'),
           (105, 'Emma', 'completed', 3000, DATE '2026-05-18'),
           (106, 'Frank', 'pending', 7000, DATE '2026-06-25')
)
SELECT order_id, customer_name, amount, order_date
FROM orders
WHERE status <> 'cancelled'
  AND amount IS NOT NULL
  AND amount >= 3000
ORDER BY amount DESC, order_date DESC
LIMIT 3;
```

| order_id | customer_name | amount | order_date |
|---:|---|---:|---|
| 106 | Frank | 7000 | 2026-06-25 |
| 103 | Charlie | 5000 | 2026-03-20 |
| 101 | Alice | 5000 | 2026-01-10 |

## Gotchas

- Forgetting `LIMIT 3` returns four qualifying orders in this second example, including Emma.
- `amount IS NOT NULL` is redundant alongside `amount >= 3000`, but valid.
- Apply all filters before counting page positions.
- The [March example](filtering.md) has qualifying IDs 105, 107, 104, 102; page two is 104, 102, not 107, 104.
- Include a unique tie-breaker when timestamp values can tie.

## Interview Q&A

**Q: What does LIMIT 2 OFFSET 2 do?** Skip the first two ordered rows and return up to the next two.

**Q: Is OFFSET the page number?** No. It is the number of rows to skip, computed using the page size.

## Related Topics

- [ORDER BY](order-by.md)
- [Date ranges](date-ranges.md)
- [Filtering](filtering.md)

## Extra (not from my sessions)

### Analogy

Imagine numbered seats in an already sorted queue. Page two with two seats per page walks past seats one and two, then reads seats three and four.

### Changing Data

Separate page requests can shift when rows are inserted or deleted between requests. A deterministic sort solves ties, not that concurrency problem. Very large offsets can also be expensive because skipped rows still need to be processed.
