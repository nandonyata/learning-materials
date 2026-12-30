# ON vs. WHERE

`ON` decides which rows match during a join. `WHERE` filters the resulting rows; a condition there can remove the NULL-extended rows that a left join was supposed to preserve.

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

- Using `p.order_id` when no alias `p` exists. Use `o.order_id` with the declared orders alias.
- Missing a comma before `o.amount` in the select list.
- `CASE WHEN o.order_id IS NULL THEN NULL ELSE o.order_id END` is redundant. A left join already supplies NULL for missing right-side details.
- Do not generalize this to "every WHERE turns a left join into an inner join." It is this NULL-rejecting right-side predicate that removes unmatched rows.

## Interview Q&A

**Q: Where should `status = 'completed'` go if all customers must remain?** In `ON`, alongside the customer-key comparison.

**Q: Why does the WHERE version return two rather than five rows here?** It rejects every result row without a completed status, including NULL-extended rows.

**Q: Must I write CASE to produce NULL order details?** No. That is built into the outer join.

## Analogy

`ON` is the rule for attaching a receipt to a customer card. `WHERE` is a final inspection of the cards on the desk. If that inspection throws away every card without a completed receipt, keeping blank cards earlier achieves nothing.

## Related Topics

- [Joins](joins.md)
- [Anti-joins](anti-join.md)
- [Aggregation](aggregation.md)

## Filtering Across Join Types

This fixture has **three customers and two orders**; it is separate from the five-customer example above. Bob has only a pending order here, rather than a completed order.

Customers:

| id | name |
|---:|---|
| 1 | Alice |
| 2 | Bob |
| 3 | Charlie |

Orders:

| customer_id | status |
|---:|---|
| 1 | completed |
| 2 | pending |

Each example below uses these same tables. Compare only the position of `o.status = 'completed'`: in `ON`, it controls matching; in `WHERE`, it removes rows from the joined result. These queries have no ORDER BY, so the tables show row contents, not a guaranteed order.

### INNER JOIN

Keep matching pairs only.

#### INNER JOIN: Filter in ON

```sql
SELECT c.name, o.status
FROM customers c
INNER JOIN orders o
    ON c.id = o.customer_id
    AND o.status = 'completed';
```

| name | status |
|---|---|
| Alice | completed |

**1 row.** Only Alice has a matching completed order.

#### INNER JOIN: Filter in WHERE

```sql
SELECT c.name, o.status
FROM customers c
INNER JOIN orders o
    ON c.id = o.customer_id
WHERE o.status = 'completed';
```

| name | status |
|---|---|
| Alice | completed |

**1 row.** The join matches Alice and Bob to their orders, then WHERE removes Bob's pending order. Both placements give the same result here.

### LEFT JOIN

Keep every row from the left table: **customers**.

#### LEFT JOIN: Filter in ON

```sql
SELECT c.name, o.status
FROM customers c
LEFT JOIN orders o
    ON c.id = o.customer_id
    AND o.status = 'completed';
```

| name | status |
|---|---|
| Alice | completed |
| Bob | NULL |
| Charlie | NULL |

**3 rows.** All customers remain. Bob's pending order does not qualify as a match, and Charlie has no order, so both get NULL order details.

#### LEFT JOIN: Filter in WHERE

```sql
SELECT c.name, o.status
FROM customers c
LEFT JOIN orders o
    ON c.id = o.customer_id
WHERE o.status = 'completed';
```

| name | status |
|---|---|
| Alice | completed |

**1 row.** WHERE removes Bob's pending row and Charlie's NULL-extended row. Only Alice has a completed status.

### RIGHT JOIN

Keep every row from the right table: **orders**.

#### RIGHT JOIN: Filter in ON

```sql
SELECT c.name, o.status
FROM customers c
RIGHT JOIN orders o
    ON c.id = o.customer_id
    AND o.status = 'completed';
```

| name | status |
|---|---|
| Alice | completed |
| NULL | pending |

**2 rows.** Both orders remain. The pending order fails the ON condition, so it stays without a matching customer: its name becomes NULL, even though Bob exists.

#### RIGHT JOIN: Filter in WHERE

```sql
SELECT c.name, o.status
FROM customers c
RIGHT JOIN orders o
    ON c.id = o.customer_id
WHERE o.status = 'completed';
```

| name | status |
|---|---|
| Alice | completed |

**1 row.** WHERE removes the pending order after the join. Only Alice's completed order remains.

### FULL JOIN

Keep matching pairs and unmatched rows from **both tables**.

#### FULL JOIN: Filter in ON

```sql
SELECT c.name, o.status
FROM customers c
FULL JOIN orders o
    ON c.id = o.customer_id
    AND o.status = 'completed';
```

| name | status |
|---|---|
| Alice | completed |
| Bob | NULL |
| Charlie | NULL |
| NULL | pending |

**4 rows.** Alice matches. Bob's customer row and his pending order fail the complete ON condition, so they appear as **two separate unmatched rows**: `(Bob, NULL)` and `(NULL, pending)`. Charlie also remains without an order.

#### FULL JOIN: Filter in WHERE

```sql
SELECT c.name, o.status
FROM customers c
FULL JOIN orders o
    ON c.id = o.customer_id
WHERE o.status = 'completed';
```

| name | status |
|---|---|
| Alice | completed |

**1 row.** WHERE removes Bob's pending row and Charlie's NULL-extended row. Only Alice's completed row remains.

### Row-count Summary

| Join | Filter in ON: row count | Filter in WHERE: row count |
|---|---:|---:|
| INNER | 1 | 1 |
| LEFT | 3 | 1 |
| RIGHT | 2 | 1 |
| FULL | 4 | 1 |

These counts belong to this exact fixture, not every query using these joins. With ordinary equivalent filtering conditions, INNER JOIN placements agree. For outer joins, moving a condition **can** change the result; it does not have to change every possible dataset or predicate.

### Choosing the Clause

| Requirement | Clause |
|---|---|
| Define how tables relate | ON |
| Restrict qualifying matches while preserving rows from the join's preserved side(s) | ON |
| Remove rows from the final joined result | WHERE |
| Filter aggregated groups | HAVING |

Not every WHERE condition turns a LEFT JOIN into an INNER JOIN. A NULL check can deliberately select unmatched rows; see the [complete anti-join example](anti-join.md). That example uses `WHERE o.order_id IS NULL`, but the two-column orders fixture here has **no order_id**. Use the anti-join page's actual non-NULL match key and schema rather than copying that fragment into this fixture.

**Interview answer:** ON controls matching; WHERE controls which joined rows survive. With an outer join, decide which side must remain even without a qualifying match before choosing where to place a filter.

For the join without an ON clause, see [CROSS JOIN](joins.md#cross-join).

### Optional Practice Setup

<details>
<summary>Optional: set up the shared sample tables in PostgreSQL</summary>

Use a fresh practice connection. These TEMP tables contain exactly the three customers and two orders shown above; run the setup once, then any of the eight short queries in the same connection.

```sql
CREATE TEMP TABLE customers (id integer, name text);
INSERT INTO customers VALUES
    (1, 'Alice'), (2, 'Bob'), (3, 'Charlie');

CREATE TEMP TABLE orders (customer_id integer, status text);
INSERT INTO orders VALUES
    (1, 'completed'), (2, 'pending');
```

The tables disappear when the connection closes. Use a different connection for examples elsewhere that also create TEMP tables named customers or orders.

</details>
