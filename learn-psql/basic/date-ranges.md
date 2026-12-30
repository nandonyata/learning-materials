# Date and Timestamp Ranges

A timestamp contains a date and a time. To include an entire month, compare it with an inclusive month start and an exclusive start of the next month.

Sources: T 1582-1965; B13, B15, B16; S03, S04. The January sample below is a session-derived boundary illustration.

## The Half-Open Range

```text
2026-01-01 00:00                         2026-02-01 00:00
[================ all of January ================)
included                 Jan 31 18:30 included   excluded
```

```sql
WITH orders(order_id, customer_name, created_at) AS (
    VALUES (101, 'Alice', TIMESTAMP '2026-01-05 09:00'),
           (105, 'Emma', TIMESTAMP '2026-01-31 18:30'),
           (106, 'Frank', TIMESTAMP '2026-02-01 08:00')
)
SELECT order_id, customer_name, created_at
FROM orders
WHERE created_at >= DATE '2026-01-01'
  AND created_at < DATE '2026-02-01'
ORDER BY created_at;
```

| order_id | customer_name | created_at |
|---:|---|---|
| 101 | Alice | 2026-01-05 09:00 |
| 105 | Emma | 2026-01-31 18:30 |

The [complete January pagination example](limit-offset.md) also filters `status = 'completed'` and returns David 104, then Charlie 103 on page two.

## Boundary Mistakes From the Sessions

```sql
-- Matches only exactly midnight at the start of January 1.
created_at = '2026-01-01'

-- Inclusive BETWEEN, but the upper timestamp is January 31 at midnight.
-- It misses the rest of January 31, including Emma's 18:30 order.
created_at BETWEEN '2026-01-01' AND '2026-01-31'

-- Correct complete month.
created_at >= DATE '2026-01-01'
AND created_at < DATE '2026-02-01'
```

These are predicate fragments, not standalone statements.

`DATE '2026-06-01'` explicitly declares a date literal. A quoted string can also be converted by PostgreSQL when compared with a typed date/timestamp column; explicit literals make intent clearer.

The March payment draft used `2026-03-01 < '2026-04-01'`. The left side is arithmetic subtraction, and the wrong operand is being compared. Use `paid_at < DATE '2026-04-01'`; also include the required success status and minimum amount.

## Gotchas

- `BETWEEN` is inclusive. That is useful for numeric prices, but an end-of-month date is not the end of that date's timestamp values.
- A correct time range does not replace other conditions such as status or amount.
- Repeat the timestamp column in both comparisons.

## Interview Q&A

**Q: How do you include the whole last day?** Use `<` the next month's start, instead of guessing a final time on the last day.

**Q: Why not compare the timestamp with just January 1 using equality?** That tests one instant, not the entire month or even the entire day.

## Related Topics

- [Filtering and June/March queries](filtering.md)
- [January pagination](limit-offset.md)
- [ORDER BY](order-by.md)

## Extra (not from my sessions)

### Analogy

A monthly folder accepts everything from the moment January opens until the moment February opens. February's opening instant belongs to the next folder, so the folders never overlap.

### Time Zones

The session schemas use `TIMESTAMP` without a time zone. For `timestamptz`, define which business time zone determines a month and construct its boundaries accordingly; implicit conversions can depend on the session time zone.
