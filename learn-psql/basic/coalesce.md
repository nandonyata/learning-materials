# COALESCE

`COALESCE` returns the first non-NULL argument, reading from left to right. If all its arguments are NULL, its result is NULL.

Sources: T 1093-1201, 1205-1315, 2808-2909; B09, B10, B24; S01. Examples and expected results below are session-derived.

## All Four Session Examples

```sql
SELECT COALESCE(NULL, 0) AS first_example,
       COALESCE(10, 0) AS second_example,
       COALESCE(NULL, NULL, 5) AS third_example,
       COALESCE(NULL, NULL) AS fourth_example;
```

| first_example | second_example | third_example | fourth_example |
|---:|---:|---:|---|
| 0 | 10 | 5 | NULL |

```text
COALESCE(NULL, NULL, 5)
         skip  skip  use -> 5
```

## Fill Missing Stock, Preserve Missing Price

```sql
WITH products(product_id, product_name, price, stock_quantity) AS (
    VALUES (1, 'Laptop', 45000, 10),
           (2, 'Mouse', 500, NULL),
           (3, 'Keyboard', 1500, 0),
           (4, 'Monitor', 12000, 15),
           (5, 'Headphones', NULL, 20),
           (6, 'Webcam', 2500, NULL)
)
SELECT product_name, price,
       COALESCE(stock_quantity, 0) AS stock_quantity
FROM products
ORDER BY price DESC NULLS LAST;
```

| product_name | price | stock_quantity |
|---|---:|---:|
| Laptop | 45000 | 10 |
| Monitor | 12000 | 15 |
| Webcam | 2500 | 0 |
| Keyboard | 1500 | 0 |
| Mouse | 500 | 0 |
| Headphones | NULL | 20 |

## Gotchas

- PostgreSQL's descending sort puts NULL first by default. The original draft forgot `NULLS LAST`.
- Do not replace NULL prices with zero here: the requirement only replaces missing stock.
- Zero stock is already non-NULL; `COALESCE` keeps it.
- `COALESCE(discount, 0)` makes a missing percentage act as 0%, as required in [calculated columns](calculated-columns.md).
- `COALESCE(phone_number, 'Not provided')` supplies the session's display text for missing phone numbers; see [concatenation](string-concatenation.md).

## Interview Q&A

**Q: Does COALESCE return the last non-NULL value?** No, the first one.

**Q: What if every argument is NULL?** The result is NULL.

**Q: Can COALESCE distinguish missing stock from known zero stock after both are displayed as zero?** Not in that output column. Keep the original value if that distinction is needed elsewhere.

## Related Topics

- [NULL logic](null-logic.md)
- [Calculated columns](calculated-columns.md)
- [String concatenation](string-concatenation.md)
- [Aggregation](../intermediate/aggregation.md)

## Extra (not from my sessions)

### Analogy

Read a contact list in priority order: use the first phone number that is actually filled in. A filled-in value of zero is still filled in; a blank answer is missing.

### Types and Storage

Arguments need compatible types. This expression changes the query's displayed value, not the stored row. Empty text is not NULL, so `COALESCE('', 'fallback')` returns empty text, not the fallback.
