# Filtering Rows

`WHERE` keeps rows for which a condition is TRUE. Combine conditions with `AND`, use `IN` for allowed values, and use `IS NULL` or `IS NOT NULL` for missing values.

Sources: T 126-604, 736-980, 1728-1965; B01, B04, B06, B07, B15, B16; S04. Fixtures and expected results below come from the sessions.

## Basic Selection

The [self-contained SELECT example](select.md) retrieves the top three IT employees earning more than 50000: Charlie 80000, Emma 72000, Alice 65000. Omitting the IT condition is wrong even when those happen to be the top three in the whole sample.

```text
all rows -> every required WHERE condition -> TRUE rows only
```

## Electronics With Assigned Discounts

```sql
WITH products(product_id, product_name, category, price, discount) AS (
    VALUES (1, 'Laptop', 'Electronics', 45000, NULL),
           (2, 'Mouse', 'Electronics', 500, 10),
           (3, 'Keyboard', 'Electronics', 1500, NULL),
           (4, 'Chair', 'Furniture', 3000, 5),
           (5, 'Monitor', 'Electronics', 12000, 15),
           (6, 'Headphones', 'Electronics', 2500, 0)
)
SELECT product_name, price, discount
FROM products
WHERE category = 'Electronics'
  AND price BETWEEN 1000 AND 50000
  AND discount IS NOT NULL
ORDER BY price ASC;
```

| product_name | price | discount |
|---|---:|---:|
| Headphones | 2500 | 0 |
| Monitor | 12000 | 15 |

`BETWEEN 1000 AND 50000` includes both endpoints, just like `price >= 1000 AND price <= 50000`. Parentheses around this expression are allowed but unnecessary here.

| Condition | NULL discount | 0 discount | 15 discount |
|---|---|---|---|
| `discount IS NOT NULL` | Excluded | Included | Included |
| `discount > 0` | Excluded | Excluded | Included |
| `discount IS NULL` | Included | Excluded | Excluded |

## Successful March Payments, Page Two

```sql
WITH payments(payment_id, customer_name, amount, status, paid_at) AS (
    VALUES (101, 'Alice', 500, 'success', TIMESTAMP '2026-03-01 09:00'),
           (102, 'Bob', 1500, 'success', TIMESTAMP '2026-03-05 12:00'),
           (103, 'Charlie', 2000, 'failed', TIMESTAMP '2026-03-10 13:00'),
           (104, 'David', 3000, 'success', TIMESTAMP '2026-03-15 14:00'),
           (105, 'Emma', 2500, 'success', TIMESTAMP '2026-03-31 23:59'),
           (106, 'Frank', 4000, 'success', TIMESTAMP '2026-04-01 08:00'),
           (107, 'Grace', 1000, 'success', TIMESTAMP '2026-03-20 10:00')
)
SELECT payment_id, customer_name, amount, paid_at
FROM payments
WHERE status = 'success'
  AND paid_at >= DATE '2026-03-01'
  AND paid_at < DATE '2026-04-01'
  AND amount >= 1000
ORDER BY paid_at DESC, payment_id DESC
LIMIT 2 OFFSET 2;
```

| payment_id | customer_name | amount | paid_at |
|---:|---|---:|---|
| 104 | David | 3000 | 2026-03-15 14:00 |
| 102 | Bob | 1500 | 2026-03-05 12:00 |

Qualifying IDs before pagination are 105, 107, 104, 102. The source's page-two result is consistent with its data.

## Open, High/Urgent, Unassigned June Tickets

```sql
WITH tickets(ticket_id, subject, status, priority, assigned_to, created_at) AS (
    VALUES (1, 'Login error', 'open', 'high', NULL, TIMESTAMP '2026-06-05'),
           (2, 'Payment error', 'open', 'urgent', NULL, TIMESTAMP '2026-06-10'),
           (3, 'UI bug', 'closed', 'high', NULL, TIMESTAMP '2026-06-15'),
           (4, 'Server error', 'open', 'urgent', 10, TIMESTAMP '2026-06-20'),
           (5, 'API timeout', 'open', 'high', NULL, TIMESTAMP '2026-06-25'),
           (6, 'Email error', 'open', 'low', NULL, TIMESTAMP '2026-06-28'),
           (7, 'Database error', 'open', 'urgent', NULL, TIMESTAMP '2026-07-01')
)
SELECT ticket_id, subject, priority
FROM tickets
WHERE status = 'open'
  AND priority IN ('high', 'urgent')
  AND assigned_to IS NULL
  AND created_at >= DATE '2026-06-01'
  AND created_at < DATE '2026-07-01'
ORDER BY created_at DESC
LIMIT 2;
```

| ticket_id | subject | priority |
|---:|---|---|
| 5 | API timeout | high |
| 2 | Payment error | urgent |

The session also suggests `ORDER BY created_at DESC, ticket_id DESC` to make ties deterministic. This is an optional improvement to the original correct answer.

## Gotchas

- Quote strings with single quotes: `'HR'`, not `"HR"`. Double quotes identify a column or other SQL object.
- `!=` and `<>` both mean not equal, but neither retains NULL values automatically.
- Use `salary IS NOT NULL` for an assigned salary, not `salary IS NULL`. The complete hire-date example is in [ORDER BY](order-by.md).
- `amount >= 3000` already excludes NULL amounts. Adding `amount IS NOT NULL` is valid but redundant in that conjunction.
- An unquoted `2026-03-01` is subtraction, not a date literal. The March upper bound must compare `paid_at`, not a numeric expression, with April 1.
- The failed March draft also omitted `amount >= 1000`.
- For timestamp months use `>= start AND < next_start`, not a last-day midnight endpoint. See [date ranges](date-ranges.md) and the [January page-two query](limit-offset.md).

## Interview Q&A

**Q: Does an assigned discount include zero?** Yes. `0` is a known value, not NULL.

**Q: How do I avoid forgetting requirements?** Check the requested columns, all filters, sort directions and tie-breakers, and the row count or page.

**Q: Why use IN?** It expresses membership in a list, such as either high or urgent priority, without repeating the column in several equality tests.

## Related Topics

- [SELECT](select.md)
- [Operator precedence](operator-precedence.md)
- [NULL logic](null-logic.md)
- [Date ranges](date-ranges.md)
- [LIMIT and OFFSET](limit-offset.md)

## Extra (not from my sessions)

### Analogy

A support queue is a set of admission gates: a ticket must pass the open-status gate, priority gate, unassigned gate, and June-date gate. Passing only some gates is not enough when they are joined by `AND`.
