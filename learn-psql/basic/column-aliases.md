# Column Aliases

A column alias gives an output column a readable name, using `expression AS name`. In PostgreSQL, that name is available in some clauses of the same query but not all of them.

Sources: T 1205-1315, 2551-2687; B10, B21; S02. The example uses the session's Product A/B counterexample.

## Which Clauses Accept a SELECT Alias?

| Clause | SELECT alias supported? |
|---|---|
| WHERE | No |
| GROUP BY | Yes |
| HAVING | No |
| ORDER BY | Yes |

## Session Example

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

## Extra (not from my sessions)

### Analogy

An alias is a label on the finished package. Some later handling steps can read the label, but it is not a new field stored on every original row.

### PostgreSQL Name Resolution

The clause table describes simple output-name references, not permission to use an alias anywhere inside another expression. Avoid aliases that collide with input-column names: an ambiguous simple name favors the input column in `GROUP BY`, but the output column in `ORDER BY`.

### Aliases Do Not Mutate Input

`LOWER(email) AS email` changes the output expression and label. A same-query `WHERE email ...` still reads the input column, not that transformed output.
