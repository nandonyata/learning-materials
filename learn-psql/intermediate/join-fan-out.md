# Join Fan-out

Join fan-out happens when joining independent one-to-many relationships multiplies the detail rows. Summing after that multiplication can double-count both sides; aggregate each detail table to one row per parent before joining.

Sources: T 4188-4377; S08 (I11).

## Complete Billing Sample

**Orders**

| order_id | customer_name |
|---:|---|
| 101 | Alice |
| 102 | Bob |
| 103 | Charlie |
| 104 | David |

**Order items**

| item_id | order_id | quantity | unit_price | quantity * unit_price |
|---:|---:|---:|---:|---:|
| 1 | 101 | 2 | 500 | 1000 |
| 2 | 101 | 1 | 200 | 200 |
| 3 | 102 | 1 | 2000 | 2000 |
| 4 | 104 | 2 | 300 | 600 |

**Payments**

| payment_id | order_id | amount |
|---:|---:|---:|
| 1 | 101 | 600 |
| 2 | 101 | 300 |
| 3 | 104 | 600 |

## Why the Direct Join Is Wrong

Alice has two items and two payments. Joining both on order 101 makes every item match every payment: **2 x 2 = 4 rows**.

| Item total | Payment |
|---:|---:|
| 1000 | 600 |
| 1000 | 300 |
| 200 | 600 |
| 200 | 300 |
| **Wrong sum: 2400** | **Wrong sum: 1800** |

Each item's value appears twice; each payment appears twice. The correct values are 1200 and 900.

This runnable demonstration contains the full sample, not just Alice:

```sql
WITH orders(order_id, customer_name) AS (
    VALUES (101, 'Alice'), (102, 'Bob'), (103, 'Charlie'), (104, 'David')
), order_items(item_id, order_id, quantity, unit_price) AS (
    VALUES (1, 101, 2, 500), (2, 101, 1, 200),
           (3, 102, 1, 2000), (4, 104, 2, 300)
), payments(payment_id, order_id, amount) AS (
    VALUES (1, 101, 600), (2, 101, 300), (3, 104, 600)
)
SELECT o.order_id, i.item_id, p.payment_id,
       i.quantity * i.unit_price AS item_total, p.amount AS payment
FROM orders o
LEFT JOIN order_items i ON i.order_id = o.order_id
LEFT JOIN payments p ON p.order_id = o.order_id
WHERE o.order_id = 101
ORDER BY i.item_id, p.payment_id;
```

| order_id | item_id | payment_id | item_total | payment |
|---:|---:|---:|---:|---:|
| 101 | 1 | 1 | 1000 | 600 |
| 101 | 1 | 2 | 1000 | 300 |
| 101 | 2 | 1 | 200 | 600 |
| 101 | 2 | 2 | 200 | 300 |

## Correct Query: Aggregate Before Joining

```sql
WITH orders(order_id, customer_name) AS (
    VALUES (101, 'Alice'), (102, 'Bob'), (103, 'Charlie'), (104, 'David')
), order_items(item_id, order_id, quantity, unit_price) AS (
    VALUES (1, 101, 2, 500), (2, 101, 1, 200),
           (3, 102, 1, 2000), (4, 104, 2, 300)
), payments(payment_id, order_id, amount) AS (
    VALUES (1, 101, 600), (2, 101, 300), (3, 104, 600)
), item_totals AS (
    SELECT order_id, SUM(quantity * unit_price) AS total_amount
    FROM order_items
    GROUP BY order_id
), payment_totals AS (
    SELECT order_id, SUM(amount) AS total_paid
    FROM payments
    GROUP BY order_id
)
SELECT o.order_id, o.customer_name,
       COALESCE(i.total_amount, 0) AS total_amount,
       COALESCE(p.total_paid, 0) AS total_paid,
       COALESCE(i.total_amount, 0) - COALESCE(p.total_paid, 0) AS balance
FROM orders o
LEFT JOIN item_totals i ON o.order_id = i.order_id
LEFT JOIN payment_totals p ON o.order_id = p.order_id
ORDER BY o.order_id;
```

| order_id | customer_name | total_amount | total_paid | balance |
|---:|---|---:|---:|---:|
| 101 | Alice | 1200 | 900 | 300 |
| 102 | Bob | 2000 | 0 | 2000 |
| 103 | Charlie | 0 | 0 | 0 |
| 104 | David | 600 | 600 | 0 |

```text
order_items -> GROUP BY order_id -> one item total per order --+
                                                             +-> orders report
payments    -> GROUP BY order_id -> one payment total/order --+
```

Bob remains even without payments. Charlie remains even without items or payments. `COALESCE` converts missing totals to zero before subtraction.

## Common Mistakes

- Joining raw items and raw payments, then using `GROUP BY` as if it could undo their multiplication. The duplicated values are already inputs to `SUM`.
- Using inner joins and losing orders with no detail rows.
- Applying `COALESCE` only to the final balance; normalize each missing component so a real amount is not lost through NULL arithmetic.
- Calling the payment-sum CTE `payment_count`. The session's query was correct, but `payment_totals` describes its `SUM(amount)` more accurately.

## Interview Q&A

**Q: What is the intended row level of this report?** One row per order.

**Q: Why are Alice's direct-join totals exactly doubled?** Each of two items matches two payments, so both sets of values are repeated twice.

**Q: How do you prevent it?** Aggregate items and payments independently by `order_id`, then left join those summaries to orders.

## Extra (not from my sessions)

### Analogy

An envelope contains two item slips and two payment slips. Pairing every item slip with every payment slip makes four pairs, but it does not create more purchases or money. Total each pile once before writing the envelope's summary.

### DISTINCT Is Not a General Repair

`SUM(DISTINCT amount)` can hide duplication in one sample but also removes separate legitimate payments with equal amounts. Fix the row relationships, not just repeated numeric values.

## Related Topics

- [Joins](joins.md)
- [Aggregation](aggregation.md)
- [CTEs](cte.md)
