# ON vs. WHERE

`ON` decides which rows match during a join. `WHERE` filters the resulting rows; a condition there can remove the NULL-extended rows that a left join was supposed to preserve.

Source: T 3103-3286 (I03).

## Sample Data and Correct Query

The task is to keep **all customers**, but show only completed order details. Alice has a completed and a pending order; Bob has a completed order; Charlie has only cancelled/pending orders; David and Emma have none.

```sql
WITH customers(customer_id, name) AS (
    VALUES (1, 'Alice'), (2, 'Bob'), (3, 'Charlie'),
           (4, 'David'), (5, 'Emma')
), orders(order_id, customer_id, amount, status) AS (
    VALUES (101, 1, 5000, 'completed'),
           (102, 1, 2000, 'pending'),
           (103, 2, 3000, 'completed'),
           (104, 3, 4500, 'cancelled'),
           (105, 3, 1000, 'pending')
)
SELECT c.customer_id, c.name, o.order_id, o.amount
FROM customers c
LEFT JOIN orders o
    ON c.customer_id = o.customer_id
   AND o.status = 'completed'
ORDER BY c.customer_id;
```

| customer_id | name | order_id | amount |
|---:|---|---:|---:|
| 1 | Alice | 101 | 5000 |
| 2 | Bob | 103 | 3000 |
| 3 | Charlie | NULL | NULL |
| 4 | David | NULL | NULL |
| 5 | Emma | NULL | NULL |

```text
ON: match customer + completed status
    -> no completed match? keep customer, add NULL order columns
WHERE: evaluate a condition on rows already produced
    -> keep only TRUE; discard FALSE and UNKNOWN
```

## Moving the Filter to WHERE

This is a separate, runnable comparison using the same complete sample.

```sql
WITH customers(customer_id, name) AS (
    VALUES (1, 'Alice'), (2, 'Bob'), (3, 'Charlie'),
           (4, 'David'), (5, 'Emma')
), orders(order_id, customer_id, amount, status) AS (
    VALUES (101, 1, 5000, 'completed'),
           (102, 1, 2000, 'pending'),
           (103, 2, 3000, 'completed'),
           (104, 3, 4500, 'cancelled'),
           (105, 3, 1000, 'pending')
)
SELECT c.customer_id, c.name, o.order_id, o.amount
FROM customers c
LEFT JOIN orders o ON c.customer_id = o.customer_id
WHERE o.status = 'completed'
ORDER BY c.customer_id;
```

| customer_id | name | order_id | amount |
|---:|---|---:|---:|
| 1 | Alice | 101 | 5000 |
| 2 | Bob | 103 | 3000 |

Charlie has matches, but none passes `WHERE`. David and Emma receive NULL order columns, and `NULL = 'completed'` is UNKNOWN. This particular predicate makes the result equivalent to an inner join with the same completed-status filter.

## Common Mistakes

- The first session draft used `p.order_id`, but no alias `p` existed. Use `o.order_id`.
- Both early drafts missed a comma before `o.amount`.
- `CASE WHEN o.order_id IS NULL THEN NULL ELSE o.order_id END` is redundant. A left join already supplies NULL for missing right-side details.
- Do not generalize this to "every WHERE turns a left join into an inner join." It is this NULL-rejecting right-side predicate that removes unmatched rows.

## Interview Q&A

**Q: Where should `status = 'completed'` go if all customers must remain?** In `ON`, alongside the customer-key comparison.

**Q: Why does the WHERE version return two rather than five rows here?** It rejects every result row without a completed status, including NULL-extended rows.

**Q: Must I write CASE to produce NULL order details?** No. That is built into the outer join.

## Extra (not from my sessions)

### Analogy

`ON` is the rule for attaching a receipt to a customer card. `WHERE` is a final inspection of the cards on the desk. If that inspection throws away every card without a completed receipt, keeping blank cards earlier achieves nothing.

## Related Topics

- [Joins](joins.md)
- [Anti-joins](anti-join.md)
- [Aggregation](aggregation.md)
