# Column Aliases

A column alias gives an output column a readable name, using `expression AS name`. In PostgreSQL, that name is available in some clauses of the same query but not all of them.

## Which Clauses Accept a SELECT Alias?

| Clause | SELECT alias supported? |
|---|---|
| WHERE | No |
| GROUP BY | Yes |
| HAVING | No |
| ORDER BY | Yes |

## Sorting by a Calculated Price

```sql
WITH products(product_name, price, discount) AS (
    VALUES ('Product A', 1000::numeric, 0),
           ('Product B', 1200::numeric, 50)
)
SELECT product_name, price,
       ROUND(price - price * COALESCE(discount, 0) / 100.0, 2) AS final_price
FROM products
ORDER BY final_price ASC;
```

| product_name | price | final_price |
|---|---:|---:|
| Product B | 1200 | 600.00 |
| Product A | 1000 | 1000.00 |

Sorting by `price` would reverse these rows, despite the requirement to sort by the final price.

```text
SELECT expression AS final_price -> output name: final_price
ORDER BY final_price            -> sorts that calculated value
```

## Gotchas

- `WHERE final_price < 1000` cannot refer to a SELECT alias defined by that same query. Repeat the expression or expose the alias through a subquery/CTE first.
- `HAVING` also cannot use that same-query SELECT alias.
- `LOWER(email)` without an alias is normally labeled `lower`. Use `LOWER(email) AS email` when the requested output column is named email.
- A correct calculation can still have an incorrect sort column.

## Interview Q&A

**Q: Can ORDER BY use final_price?** Yes, when it is the SELECT alias.

**Q: Can GROUP BY use an output alias in PostgreSQL?** Yes. Do not assume the same permission applies to `HAVING`.

## Related Topics

- [Calculated columns](calculated-columns.md)
- [Query execution order](query-execution-order.md)
- [String functions](string-functions.md)
- [Aggregation](../intermediate/aggregation.md)
- [CTEs](../intermediate/cte.md)

## Analogy

An alias is a label on the finished package. Some later handling steps can read the label, but it is not a new field stored on every original row.

## PostgreSQL Name Resolution

The clause table describes simple output-name references, not permission to use an alias anywhere inside another expression. Avoid aliases that collide with input-column names: an ambiguous simple name favors the input column in `GROUP BY`, but the output column in `ORDER BY`.

## Aliases Do Not Mutate Input

`LOWER(email) AS email` changes the output expression and label. A same-query `WHERE email ...` still reads the input column, not that transformed output.

## Alias Scope

Two additional places cannot reference a SELECT output alias from the same query level:

| Location | SELECT alias supported? |
|---|---|
| JOIN ON | No |
| Another expression in the same SELECT list | No |

These restrictions concern **column aliases created by SELECT**, not table aliases introduced in FROM, such as `customers c`. The latter can qualify input columns in `ON` or `WHERE`.

### Multiplication Example

This deliberately invalid query uses `order_items` with `price` and `quantity`, assuming no input column named `total` exists:

```sql
SELECT price * quantity AS total
FROM order_items
WHERE total > 1000;
```

`WHERE` cannot see the output alias. If the table already has an input column named `total`, the name can instead resolve to that input column, not the multiplication result; see the name-resolution notes above.

There are two remedies. Repeat the expression:

```sql
SELECT price * quantity AS total
FROM order_items
WHERE price * quantity > 1000;
```

Or expose the calculated column through a CTE:

```sql
WITH calculated AS (
    SELECT price * quantity AS total
    FROM order_items
)
SELECT total
FROM calculated
WHERE total > 1000;
```

At the outer query level, `total` is an input column supplied by `calculated`, so `WHERE` can use it. A derived-table subquery can expose it in the same way.

### Interview Follow-up

**Q: Can I calculate total and then use that alias in the next SELECT expression?** Not at the same query level. Repeat the expression, or make the calculation an input column of an outer query.

**Q: Does this prohibit WHERE c.name when c is a table alias?** No. `c.name` refers to an input column through a FROM/table alias, not a new SELECT output alias.

### Worked Example

These sample `order_items` rows make the two remedies runnable; the final `ORDER BY` gives a stable displayed result.

| price | quantity | price * quantity |
|---:|---:|---:|
| 500 | 2 | 1000 |
| 600 | 2 | 1200 |
| 250 | 5 | 1250 |

```sql
WITH order_items(price, quantity) AS (
    VALUES (500, 2), (600, 2), (250, 5)
)
SELECT price * quantity AS total
FROM order_items
WHERE price * quantity > 1000
ORDER BY total;
```

| total |
|---:|
| 1200 |
| 1250 |

The CTE remedy with the same input:

```sql
WITH order_items(price, quantity) AS (
    VALUES (500, 2), (600, 2), (250, 5)
), calculated AS (
    SELECT price * quantity AS total
    FROM order_items
)
SELECT total
FROM calculated
WHERE total > 1000
ORDER BY total;
```

| total |
|---:|
| 1200 |
| 1250 |
