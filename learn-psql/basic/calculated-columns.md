# Calculated Columns

A calculated column is a value produced by an expression in `SELECT`, such as a discounted price. Give it an alias so the output has the requested name and can be sorted clearly.

Sources: T 1205-1315, 1969-2109; B10, B17. Data and expected results below are session-derived.

## Discounted Prices

```sql
WITH products(product_name, price, discount) AS (
    VALUES ('Laptop', 45000::numeric, 10::numeric),
           ('Mouse', 500, NULL),
           ('Keyboard', 1500, 20),
           ('Monitor', 12000, 15),
           ('Headphones', 2500, NULL)
)
SELECT product_name, price,
       ROUND(price - price * COALESCE(discount, 0) / 100.0, 2) AS final_price
FROM products
ORDER BY final_price ASC;
```

| product_name | price | final_price |
|---|---:|---:|
| Mouse | 500 | 500.00 |
| Keyboard | 1500 | 1200.00 |
| Headphones | 2500 | 2500.00 |
| Monitor | 12000 | 10200.00 |
| Laptop | 45000 | 40500.00 |

```text
NULL discount -> COALESCE to 0 -> percentage / 100.0
             -> subtract discount from price -> ROUND final value
```

## Catalog With Stock Categories

```sql
WITH products(product_name, price, discount, stock_quantity) AS (
    VALUES ('Laptop', 45000::numeric, 10::numeric, 5),
           ('Mouse', 500, NULL, 0),
           ('Keyboard', 1500, 20, 3),
           ('Monitor', 12000, 15, 12),
           ('Headphones', 2500, NULL, NULL),
           ('Webcam', 3000, 50, 8)
)
SELECT product_name,
       ROUND(price - price * COALESCE(discount, 0) / 100.0, 2) AS final_price,
       CASE
           WHEN stock_quantity IS NULL THEN 'Unknown'
           WHEN stock_quantity = 0 THEN 'Out of Stock'
           WHEN stock_quantity BETWEEN 1 AND 5 THEN 'Low Stock'
           WHEN stock_quantity > 5 THEN 'In Stock'
       END AS stock_status
FROM products
ORDER BY final_price ASC;
```

| product_name | final_price | stock_status |
|---|---:|---|
| Mouse | 500.00 | Out of Stock |
| Keyboard | 1200.00 | Low Stock |
| Webcam | 1500.00 | In Stock |
| Headphones | 2500.00 | Unknown |
| Monitor | 10200.00 | In Stock |
| Laptop | 40500.00 | Low Stock |

## Rounding Location Matters

Session counterexample: price 99.95, discount 10%.

```sql
SELECT 99.95 - ROUND(99.95 * 10 / 100.0, 2) AS round_discount_first,
       ROUND(99.95 - 99.95 * 10 / 100.0, 2) AS round_final_price;
```

| round_discount_first | round_final_price |
|---:|---:|
| 89.95 | 89.96 |

The exact discount is 9.995. Rounding it first makes it 10.00; subtracting first gives 89.955, which rounds to 89.96 for `numeric`.

## Gotchas

- Treat only NULL discounts as 0%. Do not replace other missing values unless requested.
- Use decimal arithmetic. `100.0` avoids integer division if the other operands are integers; the original decimal-schema examples already use numeric arithmetic.
- The two-argument `ROUND(value, 2)` form expects `numeric`, as in these fixtures and the session's `DECIMAL` columns.
- Sort by `final_price`, not original price. The [Product A/B counterexample](column-aliases.md) shows why matching sample output can be misleading.
- Omitting `stock_quantity = 0` leaves Mouse's stock status NULL because no other branch matches.
- Round the final price, not an intermediate discount. Monetary rounding rules are part of the requirement.

## Interview Q&A

**Q: Why COALESCE the discount?** The requirement defines a missing discount as zero, allowing the expression to retain the original price.

**Q: Why not round every intermediate step?** Early rounding can change the final monetary result, as the 99.95 example demonstrates.

## Related Topics

- [Column aliases](column-aliases.md)
- [COALESCE](coalesce.md)
- [CASE](case.md)
- [ORDER BY](order-by.md)

## Extra (not from my sessions)

### Analogy

A calculated output is like a receipt's total-after-discount column: the receipt displays a derived value without rewriting the original price tag.

### Not a Stored Generated Column

These examples calculate values for one query result. They do not create a PostgreSQL stored or virtual generated column in the table schema. If a calculation arrives as `double precision`, explicitly convert to `numeric` before using `ROUND(value, 2)` and choose precision deliberately.
