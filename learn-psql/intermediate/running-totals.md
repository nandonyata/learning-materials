# Running Totals

A running total adds the current value to the values before it in a chosen order. A window sum keeps every detail row and shows the accumulated amount beside it.

Sources: S10; T 4539-4661 (I14-I15).

## Four-sales Example

The screenshot's sales amounts are 100, 200, 150, and 300 on four consecutive dates. Each date is unique in this sample.

```sql
WITH sales(sale_date, amount) AS (
    VALUES (DATE '2026-01-01', 100),
           (DATE '2026-01-02', 200),
           (DATE '2026-01-03', 150),
           (DATE '2026-01-04', 300)
)
SELECT sale_date, amount,
       SUM(amount) OVER (ORDER BY sale_date) AS running_total
FROM sales
ORDER BY sale_date;
```

| sale_date | amount | running_total | Values included |
|---|---:|---:|---|
| 2026-01-01 | 100 | 100 | 100 |
| 2026-01-02 | 200 | 300 | 100 + 200 |
| 2026-01-03 | 150 | 450 | 100 + 200 + 150 |
| 2026-01-04 | 300 | 750 | 100 + 200 + 150 + 300 |

This source query relies on the ordered default frame. With unique dates it gives the intended accumulation; tied dates require care, as explained in [window frames](window-frames.md).

To restart a total for each customer, add `PARTITION BY customer_id` inside `OVER`. That requires a real `customer_id` column; the screenshot's four-row sales table does not contain one. The next complete source fixture does.

## Per-customer Total with Same-date Orders

The complete six-order transcript sample contains two orders for customer 1 on January 5. Process the smaller `order_id` first.

```sql
WITH orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 1, DATE '2026-01-01', 1000),
           (102, 1, DATE '2026-01-05', 2000),
           (103, 1, DATE '2026-01-05', 1500),
           (104, 1, DATE '2026-01-10', 3000),
           (105, 2, DATE '2026-01-02', 500),
           (106, 2, DATE '2026-01-08', 1200)
)
SELECT order_id, customer_id, order_date, amount,
       SUM(amount) OVER (
           PARTITION BY customer_id
           ORDER BY order_date, order_id
           ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
       ) AS running_total
FROM orders
ORDER BY customer_id, order_date, order_id;
```

| order_id | customer_id | order_date | amount | running_total |
|---:|---:|---|---:|---:|
| 101 | 1 | 2026-01-01 | 1000 | 1000 |
| 102 | 1 | 2026-01-05 | 2000 | 3000 |
| 103 | 1 | 2026-01-05 | 1500 | 4500 |
| 104 | 1 | 2026-01-10 | 3000 | 7500 |
| 105 | 2 | 2026-01-02 | 500 | 500 |
| 106 | 2 | 2026-01-08 | 1200 | 1700 |

## Reading the Window

| Piece | Meaning |
|---|---|
| `PARTITION BY customer_id` | Restart for each customer |
| `ORDER BY order_date, order_id` | Chronological sequence with a unique tie-breaker |
| `ROWS` | Use individual row positions |
| `UNBOUNDED PRECEDING` | Begin at the partition's first row |
| `CURRENT ROW` | Stop at this row |

At customer 1's order 103, the frame looks like this:

```text
101: 1000   included
102: 2000   included
103: 1500   included, current row
104: 3000   not yet included
------------------------------
Total: 4500
```

The ordering includes a unique `order_id`, so the default ordered `RANGE` frame would also give the correct result here. Writing `ROWS` explicitly communicates the row-by-row intent.

## Common Mistakes

- Omitting the partition and accidentally accumulating different customers together.
- Putting `ORDER BY` only at the end of the statement. Presentation ordering does not define the window's sequence.
- Using only a non-unique date with `ROWS`; same-date rows have no defined relative order unless you add a tie-breaker.
- Using a default date-only `RANGE` frame and expecting separate steps for tied dates.
- Confusing a cumulative total, which keeps all earlier rows, with a last-three-row moving total, which drops older rows.

## Interview Q&A

**Q: Why use both date and ID?** The date gives chronology; the ID resolves same-date order deterministically.

**Q: How does the total restart?** `PARTITION BY customer_id` creates independent customer windows.

**Q: What does UNBOUNDED PRECEDING mean?** Start at the first row of the current partition, not the entire table across all customers.

## Extra (not from my sessions)

### Analogy

Imagine a cashier writing a subtotal after each receipt. A running total never clears the earlier receipts. A separate notebook for each customer is partitioning; putting each notebook's receipts in date-and-ID order defines the sequence.

## Related Topics

- [Window functions](window-functions.md)
- [Window frames and moving averages](window-frames.md)
- [LAG and LEAD](lag-lead.md)
