# Window Frames

A window frame selects which rows around the current row participate in a frame-sensitive calculation, such as a window sum or average. It can grow from the start or slide over a limited number of neighboring rows.

Sources: S10-S11; T 4628-4661 (I16-I17).

## Last Three Rows and Moving Average

Use the screenshot's complete four-sale sample. `2 PRECEDING` plus the current row means **up to three rows**, not three earlier rows plus the current one.

```sql
WITH sales(sale_date, amount) AS (
    VALUES (DATE '2026-01-01', 100),
           (DATE '2026-01-02', 200),
           (DATE '2026-01-03', 150),
           (DATE '2026-01-04', 300)
)
SELECT sale_date, amount,
       SUM(amount) OVER (
           ORDER BY sale_date
           ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
       ) AS last_3_total,
       AVG(amount) OVER (
           ORDER BY sale_date
           ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
       ) AS moving_average
FROM sales
ORDER BY sale_date;
```

| sale_date | amount | last_3_total | moving_average (shown to 2 decimals) | Rows added |
|---|---:|---:|---:|---|
| 2026-01-01 | 100 | 100 | 100.00 | 100 |
| 2026-01-02 | 200 | 300 | 150.00 | 100 + 200 |
| 2026-01-03 | 150 | 450 | 150.00 | 100 + 200 + 150 |
| 2026-01-04 | 300 | **650** | 216.67 | 200 + 150 + 300 |

`AVG` uses the same frame as `SUM`; it averages the available inputs. PostgreSQL returns more decimal places than displayed here. The first two frames contain only one and two rows because the frame cannot reach before the start of the partition.

```text
At Jan 3: [100  200  150] 300     -> 450
At Jan 4:  100 [200  150  300]    -> 650

Running total at Jan 4: [100 200 150 300] -> 750, a different frame
```

## Five Frame Boundary Terms

These meanings describe `ROWS` mode; other frame modes interpret offsets differently.

| Term | Meaning |
|---|---|
| `UNBOUNDED PRECEDING` | From the partition's first row |
| `2 PRECEDING` | Two row positions before the current row |
| `CURRENT ROW` | The current row |
| `1 FOLLOWING` | One row position after the current row |
| `UNBOUNDED FOLLOWING` | Through the partition's last row |

For a cumulative total, use `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`. For the moving total above, use `ROWS BETWEEN 2 PRECEDING AND CURRENT ROW`.

## ROWS, RANGE, and GROUPS

| Mode | Unit or behavior |
|---|---|
| `ROWS` | Individual ordered row positions |
| `RANGE` | Ordering values; a `CURRENT ROW` boundary includes tied peers |
| `GROUPS` | Groups of rows tied on the window ordering values |

Peers have equal values for **all** window `ORDER BY` expressions. With window ordering but no explicit frame, PostgreSQL uses `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`. A sum therefore includes all peers at the current ordering value, not just one physical row.

The screenshot's two same-date sales illustrate the difference:

| amount | Default date-only RANGE total | ROWS total with 100 ordered before 200 |
|---:|---:|---:|
| 100 | 300 | 100 |
| 200 | 300 | 300 |

`ROWS` alone does not tell PostgreSQL which tied row comes first. For a stable row-by-row running total, use both `ROWS` and a unique tie-breaker such as `sale_id` in the window ordering. The six-order transcript example already orders by `order_date, order_id`, so even the default frame works there: no two rows tie on that full ordering.

## Common Mistakes

- Reading `2 PRECEDING` as a two-day interval. In `ROWS` mode it means two rows, even if dates have gaps.
- Expecting `ROWS BETWEEN 2 PRECEDING AND CURRENT ROW` to produce 750 on the last sale. It excludes the earliest 100, producing 650.
- Assuming the implicit frame is `ROWS`. An ordered window defaults to `RANGE`.
- Thinking a final `ORDER BY sale_id` resolves ties inside the window. The unique key must appear in the window ordering too.
- Applying the same frame interpretation to every window function. These frame examples concern aggregates such as `SUM` and `AVG`; LAG/LEAD are relative-row lookups.

## Interview Q&A

**Q: Which frame gives a cumulative sum?** `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`, with deterministic window ordering.

**Q: Which frame gives the current row and previous two rows?** `ROWS BETWEEN 2 PRECEDING AND CURRENT ROW`.

**Q: Why can two same-date rows both show 300 under the default frame?** Date-only `RANGE` includes both peers at its current-row boundary.

**Q: How does GROUPS differ from ROWS?** Its offsets count peer groups instead of individual rows.

## Extra (not from my sessions)

### Analogy

Slide a three-slot viewing strip across a line of receipts. The current receipt occupies the rightmost slot, and at most two earlier receipts fit beside it. A cumulative frame is a strip whose left edge stays fixed at the first receipt while the right edge moves forward.

### Runnable Ties Comparison

This teaching fixture supplies explicit sale IDs for the source's two same-date amounts. The IDs are added to make the `ROWS` order deterministic, not recovered from an unseen source table.

```sql
WITH sales(sale_id, sale_date, amount) AS (
    VALUES (1, DATE '2026-01-01', 100),
           (2, DATE '2026-01-01', 200)
)
SELECT sale_id, amount,
       SUM(amount) OVER (ORDER BY sale_date) AS default_range_total,
       SUM(amount) OVER (
           ORDER BY sale_date, sale_id
           ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
       ) AS rows_total,
       SUM(amount) OVER (
           ORDER BY sale_date
           GROUPS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
       ) AS groups_total
FROM sales
ORDER BY sale_id;
```

| sale_id | amount | default_range_total | rows_total | groups_total |
|---:|---:|---:|---:|---:|
| 1 | 100 | 300 | 100 | 300 |
| 2 | 200 | 300 | 300 | 300 |

Both sales belong to the same date peer group. Adding a unique ID to the `RANGE` or `GROUPS` ordering would split that date peer group, so choose the ordering according to the intended meaning.

### GROUPS Offset Example

This added third sale makes the difference between counting one preceding **row** and one preceding **date peer group** visible. The extra row is teaching data, not a session fixture.

```sql
WITH sales(sale_id, sale_date, amount) AS (
    VALUES (1, DATE '2026-01-01', 100),
           (2, DATE '2026-01-01', 200),
           (3, DATE '2026-01-02', 150)
)
SELECT sale_id, amount,
       SUM(amount) OVER (
           ORDER BY sale_date, sale_id
           ROWS BETWEEN 1 PRECEDING AND CURRENT ROW
       ) AS current_and_previous_row,
       SUM(amount) OVER (
           ORDER BY sale_date
           GROUPS BETWEEN 1 PRECEDING AND CURRENT ROW
       ) AS current_and_previous_date_group
FROM sales
ORDER BY sale_id;
```

| sale_id | amount | current_and_previous_row | current_and_previous_date_group |
|---:|---:|---:|---:|
| 1 | 100 | 100 | 300 |
| 2 | 200 | 300 | 300 |
| 3 | 150 | 350 | 450 |

For sale 3, the previous row is only the 200 sale; the previous date group contains both 100 and 200.

## Related Topics

- [Window functions and partitions](window-functions.md)
- [Running totals](running-totals.md)
- [Ranking and peers](ranking-functions.md)
- [LAG and LEAD](lag-lead.md)
