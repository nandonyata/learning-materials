# LAG and LEAD

`LAG(value)` reads the previous row's value in window order; `LEAD(value)` reads the next row's value. They let you compare neighboring records without collapsing the individual rows.

Source: T 4665-4734, 4847-4877 (I18).

## Complete Product-sales Sample

The interview's LAG question was **skipped**, not answered or tested successfully. The worked solution below follows its requirements, but is newly written: neither you nor the interviewer supplied that complete solution during the session.

| sale_id | product_id | sale_date | revenue |
|---:|---:|---|---:|
| 1 | 101 | 2026-01-01 | 1000 |
| 2 | 101 | 2026-01-02 | 1500 |
| 3 | 101 | 2026-01-03 | 1200 |
| 4 | 101 | 2026-01-04 | 1800 |
| 5 | 102 | 2026-01-01 | 500 |
| 6 | 102 | 2026-01-02 | 800 |
| 7 | 102 | 2026-01-03 | 600 |

## Extra (not from my sessions)

### Supplementary Query and Source Expected Result

This added solution uses the original sample above and reproduces the session's supplied expected result. Partition by product, process records by date and then ID, and keep the first row's prior revenue and change as NULL.

```sql
WITH sales(sale_id, product_id, sale_date, revenue) AS (
    VALUES (1, 101, DATE '2026-01-01', 1000),
           (2, 101, DATE '2026-01-02', 1500),
           (3, 101, DATE '2026-01-03', 1200),
           (4, 101, DATE '2026-01-04', 1800),
           (5, 102, DATE '2026-01-01', 500),
           (6, 102, DATE '2026-01-02', 800),
           (7, 102, DATE '2026-01-03', 600)
), compared AS (
    SELECT sale_id, product_id, sale_date, revenue,
           LAG(revenue) OVER (
               PARTITION BY product_id
               ORDER BY sale_date, sale_id
           ) AS previous_revenue
    FROM sales
)
SELECT product_id, sale_date, revenue, previous_revenue,
       revenue - previous_revenue AS revenue_change
FROM compared
ORDER BY product_id, sale_date, sale_id;
```

| product_id | sale_date | revenue | previous_revenue | revenue_change |
|---:|---|---:|---:|---:|
| 101 | 2026-01-01 | 1000 | NULL | NULL |
| 101 | 2026-01-02 | 1500 | 1000 | 500 |
| 101 | 2026-01-03 | 1200 | 1500 | -300 |
| 101 | 2026-01-04 | 1800 | 1200 | 600 |
| 102 | 2026-01-01 | 500 | NULL | NULL |
| 102 | 2026-01-02 | 800 | 500 | 300 |
| 102 | 2026-01-03 | 600 | 800 | -200 |

```text
Product 101: 1000 -> 1500 -> 1200 -> 1800
             NULL    1000    1500    1200  <- LAG values

Product 102:  500 ->  800 ->  600
             NULL     500     800         <- separate partition
```

The first row in each partition has no previous record. NULL subtraction naturally gives NULL, so no `COALESCE` is needed for the requested output.

## Crash-course Three-row Example

The later explanation simplified LAG to one three-record sales sequence. The January dates below use the same 2026 dates as the full source fixture.

```sql
WITH sales(sale_date, revenue) AS (
    VALUES (DATE '2026-01-01', 1000),
           (DATE '2026-01-02', 1500),
           (DATE '2026-01-03', 1200)
)
SELECT sale_date, revenue,
       LAG(revenue) OVER (ORDER BY sale_date) AS previous_revenue
FROM sales
ORDER BY sale_date;
```

| sale_date | revenue | previous_revenue |
|---|---:|---:|
| 2026-01-01 | 1000 | NULL |
| 2026-01-02 | 1500 | 1000 |
| 2026-01-03 | 1200 | 1500 |

`LEAD` looks forward instead of backward. `PARTITION BY` separates groups, while the window `ORDER BY` determines the sequence.

## Common Mistakes

- Omitting `PARTITION BY product_id` and comparing one product's first sale with another product's sale.
- Omitting the ID tie-breaker when multiple records can share a date.
- Replacing the first previous value with zero when the requirement explicitly says NULL.
- Sorting only the displayed output and forgetting window ordering.
- Treating exposure in the crash course as a completed interview test. This question remains not yet tested.

## Interview Q&A

**Q: LAG or LEAD for previous revenue?** `LAG`; `LEAD` reads the next value.

**Q: Why is the first revenue change NULL?** There is no previous revenue in that product's partition.

**Q: Which clause stops comparisons crossing products?** `PARTITION BY product_id`.

## Extra (not from my sessions)

### Analogy

Put one product's receipts in a line. While pointing at a receipt, LAG reads the receipt immediately behind your finger; LEAD reads the one immediately ahead. A new product starts a new line.

### LEAD in a Complete Query

This added query applies the source's LEAD definition to the same three revenue values; the forward-looking result was not shown in the sessions.

```sql
WITH sales(sale_date, revenue) AS (
    VALUES (DATE '2026-01-01', 1000),
           (DATE '2026-01-02', 1500),
           (DATE '2026-01-03', 1200)
)
SELECT sale_date, revenue,
       LEAD(revenue) OVER (ORDER BY sale_date) AS next_revenue
FROM sales
ORDER BY sale_date;
```

| sale_date | revenue | next_revenue |
|---|---:|---:|
| 2026-01-01 | 1000 | 1500 |
| 2026-01-02 | 1500 | 1200 |
| 2026-01-03 | 1200 | NULL |

### Previous Record Is Not Necessarily Yesterday

LAG follows row order, not calendar continuity. If a day has no record, the previous available record can be several days earlier. It also reads relative to the partition rather than being restricted by an aggregate's moving frame.

## Related Topics

- [Window functions](window-functions.md)
- [CTEs](cte.md)
- [Running totals](running-totals.md)
- [Window frames](window-frames.md)
