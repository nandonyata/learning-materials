# Anti-joins

An anti-join keeps rows from one table for which **no qualifying match exists** in another. It is an idea, not a PostgreSQL `ANTI JOIN` keyword; write it with `NOT EXISTS` or an appropriate `LEFT JOIN ... IS NULL`.

## Three-customer Example: Charlie

Find customers with no completed orders. In this teaching example, Alice and Bob have completed orders, while Charlie has only cancelled and pending orders. The result is:

| customer_id | name |
|---:|---|
| 3 | Charlie |

Both `NOT EXISTS` and `LEFT JOIN ... WHERE o.order_id IS NULL` can express this check; see the [three-customer queries](#three-customer-example-queries) below. The next example uses five customers with different orders, so it has a different result.

Read `NOT EXISTS` as: "Is there a completed order for this customer? If yes, skip the customer. If no, keep them." `SELECT 1` is a convention because `EXISTS` checks whether a row exists, not the value selected by this simple subquery.

## Five-customer Example: Bob, David, and Emma

This standalone query contains five customers and six orders. Unlike the three-customer example, Bob has only a cancelled order and Charlie has a completed order; David and Emma have no orders. The completed order with a NULL `customer_id` is deliberate; it does not match any customer's ID.

```sql
WITH customers(customer_id, name) AS (
    VALUES (1, 'Alice'), (2, 'Bob'), (3, 'Charlie'),
           (4, 'David'), (5, 'Emma')
), orders(order_id, customer_id, amount, status) AS (
    VALUES (101, 1, 5000, 'completed'),
           (102, 1, 2000, 'pending'),
           (103, 2, 3000, 'cancelled'),
           (104, 3, 4500, 'pending'),
           (105, 3, 1000, 'completed'),
           (106, NULL::integer, 2000, 'completed')
)
SELECT c.customer_id, c.name
FROM customers c
WHERE NOT EXISTS (
    SELECT 1
    FROM orders o
    WHERE o.customer_id = c.customer_id
      AND o.status = 'completed'
)
ORDER BY c.customer_id;
```

| customer_id | name |
|---:|---|
| 2 | Bob |
| 4 | David |
| 5 | Emma |

| Customer | Completed match? | Keep? |
|---|---|---|
| Alice | Yes, 101 | No |
| Bob | No, only cancelled | Yes |
| Charlie | Yes, 105 | No |
| David | No orders | Yes |
| Emma | No orders | Yes |

The equivalent standalone left-join version uses the same data:

```sql
WITH customers(customer_id, name) AS (
    VALUES (1, 'Alice'), (2, 'Bob'), (3, 'Charlie'),
           (4, 'David'), (5, 'Emma')
), orders(order_id, customer_id, amount, status) AS (
    VALUES (101, 1, 5000, 'completed'),
           (102, 1, 2000, 'pending'),
           (103, 2, 3000, 'cancelled'),
           (104, 3, 4500, 'pending'),
           (105, 3, 1000, 'completed'),
           (106, NULL::integer, 2000, 'completed')
)
SELECT c.customer_id, c.name
FROM customers c
LEFT JOIN orders o
    ON c.customer_id = o.customer_id
   AND o.status = 'completed'
WHERE o.order_id IS NULL
ORDER BY c.customer_id;
```

It returns Bob, David, and Emma again. Check a column guaranteed non-NULL for a real matched row, such as `o.order_id` when it is a primary key; every order ID in this example is non-NULL. The completed-status test belongs in `ON`; `WHERE` then keeps the unmatched rows. PostgreSQL may plan either formulation as an anti-join; a particular plan is not guaranteed.

## NOT IN and NULL

```sql
SELECT 2 NOT IN (1, 3) AS no_null,
       2 NOT IN (1, 3, NULL) AS unknown_result,
       1 NOT IN (1, 3, NULL) AS definite_match;
```

| Expression | Result |
|---|---|
| `2 NOT IN (1, 3)` | TRUE |
| `2 NOT IN (1, 3, NULL)` | UNKNOWN (SQL NULL) |
| `1 NOT IN (1, 3, NULL)` | FALSE |

`WHERE` keeps only TRUE. In the five-customer fixture, the completed customer IDs are `1, 3, NULL`: `NOT IN` is FALSE for 1 and 3, UNKNOWN for 2, 4, and 5, and therefore returns **no customers**. `NOT EXISTS` avoids this NULL-in-the-list problem by checking matching rows instead.

## Common Mistakes

- Confusing "no completed orders" with "no orders at all." Cancelled/pending-only customers also qualify.
- Forgetting the correlation `o.customer_id = c.customer_id`, which would ask whether any completed order exists anywhere.
- Testing a nullable detail such as `amount IS NULL` instead of a non-NULL match key.
- Treating the Charlie-only and Bob/David/Emma outputs as contradictory. They belong to different datasets: Charlie has no completed orders in the three-customer example but does in the five-customer example.

## Interview Q&A

**Q: Why SELECT 1?** The selected value is irrelevant to this existence check; it is a clear convention, not a count.

**Q: Why prefer NOT EXISTS over NOT IN here?** The inner customer ID can be NULL, which makes `NOT IN` fail to return otherwise qualifying customers.

**Q: Can the left-join alternative be optimized as an anti-join?** Yes, PostgreSQL may recognize it, as it may with `NOT EXISTS`.

## Analogy

Check a guest list against a list of people who collected a ticket. Keep guests with no matching collection record. The absence of a collection is the point; the contents of a matching receipt are not.

## Three-customer Example: Queries

This teaching fixture has three customers and four orders. Alice and Bob have completed orders, while Charlie has one cancelled and one pending order.

```sql
WITH customers(customer_id, name) AS (
    VALUES (1, 'Alice'), (2, 'Bob'), (3, 'Charlie')
), orders(order_id, customer_id, status) AS (
    VALUES (101, 1, 'completed'), (102, 2, 'completed'),
           (103, 3, 'cancelled'), (104, 3, 'pending')
)
SELECT c.customer_id, c.name
FROM customers c
WHERE NOT EXISTS (
    SELECT 1
    FROM orders o
    WHERE o.customer_id = c.customer_id
      AND o.status = 'completed'
);
```

| customer_id | name |
|---:|---|
| 3 | Charlie |

The equivalent left-join query uses the same three-customer fixture:

```sql
WITH customers(customer_id, name) AS (
    VALUES (1, 'Alice'), (2, 'Bob'), (3, 'Charlie')
), orders(order_id, customer_id, status) AS (
    VALUES (101, 1, 'completed'), (102, 2, 'completed'),
           (103, 3, 'cancelled'), (104, 3, 'pending')
)
SELECT c.customer_id, c.name
FROM customers c
LEFT JOIN orders o
    ON o.customer_id = c.customer_id
   AND o.status = 'completed'
WHERE o.order_id IS NULL;
```

| customer_id | name |
|---:|---|
| 3 | Charlie |

## Related Topics

- [Joins](joins.md)
- [ON vs. WHERE](on-vs-where.md)
- [Correlated subqueries](subqueries.md)
