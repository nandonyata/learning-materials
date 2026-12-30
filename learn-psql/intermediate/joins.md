# Joins

A join combines rows from two tables using a matching condition. `JOIN` without a type means `INNER JOIN` in PostgreSQL.

## Join Types

| Join of A and B | Rows retained | Missing side |
|---|---|---|
| `INNER JOIN` | Matching pairs only | No unmatched rows retained |
| `LEFT JOIN` | Every A row and its matching B rows | B columns become NULL |
| `RIGHT JOIN` | Every B row and its matching A rows | A columns become NULL |
| `FULL OUTER JOIN` | Matches and unmatched rows from both tables | Missing side becomes NULL |

```text
customers.customer_id <-- match --> orders.customer_id
Alice (1)                          order 101 (1)
                                   order 103 (1)
Emma  (5)                          no order
```

The result contains one row for each matching pair, not necessarily one row per customer. Alice can appear twice; Emma is absent from an inner join.

## Sample Data and Query

Find completed orders belonging to Manila customers, highest amount first. The `VALUES` clauses contain the complete sample, so this statement runs without pre-existing tables.

```sql
WITH customers(customer_id, name, city) AS (
    VALUES (1, 'Alice', 'Manila'),
           (2, 'Bob', 'Makati'),
           (3, 'Charlie', 'Manila'),
           (4, 'David', 'Pasig'),
           (5, 'Emma', 'Manila')
), orders(order_id, customer_id, amount, status) AS (
    VALUES (101, 1, 5000, 'completed'),
           (102, 2, 3000, 'completed'),
           (103, 1, 2000, 'pending'),
           (104, 3, 4500, 'completed'),
           (105, 4, 6000, 'completed'),
           (106, 3, 1000, 'cancelled')
)
SELECT o.order_id, c.name, o.amount
FROM orders o
INNER JOIN customers c ON o.customer_id = c.customer_id
WHERE c.city = 'Manila'
  AND o.status = 'completed'
ORDER BY o.amount DESC;
```

| order_id | name | amount |
|---:|---|---:|
| 101 | Alice | 5000 |
| 104 | Charlie | 4500 |

`o` and `c` are table aliases. Qualifying columns, such as `o.customer_id`, makes it clear which table supplies them and avoids ambiguous-column errors.

## Common Mistakes

- Joining on unrelated columns instead of the customer key.
- Forgetting either requirement: Manila customers **and** completed orders.
- Expecting a join to remove repeated customer names. Multiple matching orders legitimately produce multiple rows.
- Using an inner join when the task says to retain customers without orders. Use a left join instead.
- Moving a right-table filter between `ON` and `WHERE` without considering outer-join semantics.

## Interview Q&A

**Q: Is `JOIN` different from `INNER JOIN`?** No. They are equivalent here.

**Q: Which join keeps all customers, even without an order?** Start from `customers` and `LEFT JOIN orders`.

**Q: Does `FULL OUTER JOIN` mean every possible pair?** No. It returns matching pairs plus unmatched rows from either side.

## Analogy

Imagine matching customer cards to receipts by customer number. An inner join lays out only card-receipt matches. A left join keeps every customer card on the desk, leaving the receipt space blank when no receipt matches.

## Related Topics

- [ON vs. WHERE](on-vs-where.md)
- [Anti-joins](anti-join.md)
- [Aggregation](aggregation.md)
- [Join fan-out](join-fan-out.md)

## CROSS JOIN

A `CROSS JOIN` has **no ON clause**; use `WHERE` when you want to filter its result. For an INNER/LEFT/RIGHT/FULL comparison, see [filtering across join types](on-vs-where.md#filtering-across-join-types).

A CROSS JOIN forms every possible left/right pair, unlike a FULL OUTER JOIN, which returns matches and unmatched rows. Think of pairing each customer card with every receipt before a filter decides which pairs to keep.

With the three customers and two orders below, an unfiltered CROSS JOIN produces six pairs. This query filters those pairs to the matching completed order:

```sql
WITH customers(id, name) AS (
    VALUES (1, 'Alice'), (2, 'Bob'), (3, 'Charlie')
), orders(customer_id, status) AS (
    VALUES (1, 'completed'), (2, 'pending')
)
SELECT c.name, o.status
FROM customers c CROSS JOIN orders o
WHERE c.id = o.customer_id
  AND o.status = 'completed';
```

| name | status |
|---|---|
| Alice | completed |

This illustrates the WHERE rule, not a recommendation to replace ordinary relationship joins with CROSS JOIN. Omitting the relationship filter would keep each completed order paired with every customer.

**Q: Can I write CROSS JOIN orders ON ...?** Not with CROSS JOIN syntax. Use an ordinary INNER JOIN with ON when expressing that matching relationship.
