# Composite Indexes

A composite, or multicolumn, index has more than one key column. For a B-tree, the column order defines the ordering of entries and strongly affects which query patterns it supports efficiently.

Session coverage: A07, A12; T 5100-5119; S12. The date-index discussion is translated into English, with technical qualifications under the supplementary heading below.

## Customer and Date Example

```sql
CREATE INDEX idx_orders_customer_date
ON orders(customer_id, created_at DESC);

SELECT *
FROM orders
WHERE customer_id = 101
ORDER BY created_at DESC
LIMIT 10;
```

The index groups entries by customer, then orders each customer's entries by newest creation time. This fits the query's customer equality filter and newest-ten request.

```text
(customer_id, created_at DESC)
101 -> newest order
       next newest
       ...
102 -> newest order
       next newest
       ...
```

## WHERE Order Is Not Index Column Order

Writing the `end_date` condition first does not disable a composite index on `(start_date, end_date)`. These two ordinary date predicates express the same filter:

```sql
WHERE start_date > :x AND end_date < :y
WHERE end_date < :y AND start_date > :x
```

Here `:x` and `:y` represent supplied values, not literal SQL values. PostgreSQL chooses how to execute the query; the written order of these `AND` conditions does not prescribe the order in which index keys are searched.

What matters is the index definition's column order, not which condition appears first in `WHERE`.

## Three Date-Filter Cases

For a B-tree on `(start_date, end_date)`, the session's practical guidance is:

| Query filters | Guidance |
|---|---|
| `start_date` only | Leading-column constraint can make the index useful |
| `start_date` AND `end_date` | Can use the index; swapping the predicates changes neither index column order nor the filter |
| `end_date` only | Often less efficient than an end-leading index; not automatically unusable |

The exact range-boundary rule and PostgreSQL 18 skip-scan qualification are explained below. Do not read "can use" as a guarantee of a cheap scan.

If queries frequently filter only `end_date`, consider an index beginning with `end_date`, after examining the workload and plans.

## Dictionary Analogy

A dictionary sorts words by the first letter, then by the second letter:

- Find words starting with **B**: go to the B section.
- Find words starting with **B** whose second letter is **U**: go to the BU section. You can state the two requirements in either order.
- Find every word whose second letter is **U**, without knowing the first letter: the matches are spread across first-letter sections, so searching may require looking across the dictionary.

```text
First letter   Second-letter groups
A              AA ... AU ... AZ
B              BA ... BU ... BZ
C              CA ... CU ... CZ

First = B, second = U -> one small section
Second = U only      -> matches across multiple sections
```

This explains why leading keys matter. It is an analogy, not a rule that a second-only search can never use an index.

## Common Mistakes

- Reordering `WHERE` predicates to try to change the index's key order.
- Assuming `(start_date, end_date)` and `(end_date, start_date)` serve the same workloads equally well.
- Saying that a composite B-tree can never help a second-column-only filter.
- Assuming that having both range conditions makes both equally effective at narrowing the scanned index region.
- Adding another index without weighing query frequency, storage, and write maintenance.

## Interview Q&A

**Q: Does `WHERE end_date < :y AND start_date > :x` stop PostgreSQL using `(start_date, end_date)`?** No. Swapping these predicates does not change their meaning or the index's key order.

**Q: Why put `customer_id` before `created_at DESC`?** For this query, entries for one customer are together and ordered newest first, fitting `WHERE customer_id = 101 ORDER BY created_at DESC LIMIT 10`.

**Q: What if most queries filter only `end_date`?** Consider an end-leading index and compare actual plans. The start-leading index is not automatically unusable, but may be less efficient.

## Related Topics

- [Indexes, partial indexes, and covering indexes](indexes.md)
- [Query optimization and EXPLAIN](query-optimization.md)
- [Filtering and date ranges](../basic/filtering.md)
- [ORDER BY](../basic/order-by.md)
- [LIMIT and OFFSET](../basic/limit-offset.md)

## Extra (not from my sessions)

### The Precise B-tree Boundary Rule

For a multicolumn B-tree, equality constraints on leading columns, followed by inequalities on the first column without an equality constraint, bound the scanned index region. Conditions on keys farther to the right can be checked in the index and save table visits, but do not necessarily narrow that region.

For example:

| Index | Filter | Ordinary scan-boundary interpretation |
|---|---|---|
| `(start_date, end_date)` | `start_date = DATE '2026-01-02' AND end_date < DATE '2026-01-08'` | Equality fixes the first key; the end-date range then bounds the second key within that group |
| `(start_date, end_date)` | `start_date > DATE '2026-01-01' AND end_date < DATE '2026-01-08'` | The first-key range bounds the scan; the second-key condition can reject entries but does not guarantee a narrowly bounded scan on both keys |

Thus, "leading equality plus the first range" is more precise than "put every filter in a composite index and both will be equally efficient." A broad leading range can still require substantial scanning.

### PostgreSQL 18 Skip Scan

PostgreSQL 18 added B-tree skip scan. With an index on `(x, y)`, a query filtering only `y` may be served by repeated searches across distinct `x` groups, rather than reading the entire index.

This is especially promising when there are few distinct leading-key values and the later-key filter lets the scan skip most index pages. With many distinct leading values, the planner may prefer a sequential scan instead. Skip scan is cost-based, not guaranteed.

It can also help some scans that already have a leading restriction: later conditions may allow repositioning past unwanted portions of individual key groups. That does not mean that a leading range always makes both range filters efficient.

Even before PostgreSQL 18, a second-column-only condition could use a multicolumn B-tree, potentially scanning the whole index. The correction is not "unusable before 18, usable after 18"; it is "potentially usable already, with a new way to make some such searches efficient in 18."

The dictionary analogy for skip scan is to revisit each first-letter section and jump to its U subgroup. Whether that beats reading everything depends on how many sections there are and how much can be skipped.

Verified against the [official PostgreSQL 18 multicolumn-index documentation](https://www.postgresql.org/docs/18/indexes-multicolumn.html). The local PostgreSQL version available to the verification workflow is 16.9, so local tests cannot verify PostgreSQL 18 skip-scan runtime behavior. This is a documentation-verified explanation, not a local skip-scan benchmark.

### Stand-Alone Date Fixture

Use a fresh connection for this temporary-table example. It demonstrates matching rows, not whether a tiny table's planner will choose the index.

```sql
CREATE TEMP TABLE date_windows (
    window_id integer PRIMARY KEY,
    start_date date,
    end_date date
);
INSERT INTO date_windows VALUES
    (1, DATE '2026-01-01', DATE '2026-01-03'),
    (2, DATE '2026-01-02', DATE '2026-01-05'),
    (3, DATE '2026-01-02', DATE '2026-01-10'),
    (4, DATE '2026-01-04', DATE '2026-01-06');

CREATE INDEX idx_date_windows_start_end
ON date_windows(start_date, end_date);
```

Both of these return the same rows in the same requested output order:

```sql
SELECT window_id, start_date, end_date
FROM date_windows
WHERE start_date > DATE '2026-01-01'
  AND end_date < DATE '2026-01-08'
ORDER BY window_id;

SELECT window_id, start_date, end_date
FROM date_windows
WHERE end_date < DATE '2026-01-08'
  AND start_date > DATE '2026-01-01'
ORDER BY window_id;
```

| window_id | start_date | end_date |
|---:|---|---|
| 2 | 2026-01-02 | 2026-01-05 |
| 4 | 2026-01-04 | 2026-01-06 |

All three filter cases, using the same data:

```sql
SELECT window_id FROM date_windows
WHERE start_date > DATE '2026-01-01' ORDER BY window_id;

SELECT window_id FROM date_windows
WHERE start_date > DATE '2026-01-01'
  AND end_date < DATE '2026-01-08' ORDER BY window_id;

SELECT window_id FROM date_windows
WHERE end_date < DATE '2026-01-08' ORDER BY window_id;
```

| Case | Resulting window IDs |
|---|---|
| Start only | 2, 3, 4 |
| Both | 2, 4 |
| End only | 1, 2, 4 |

An end-leading alternative for a workload dominated by end-date filters is:

```sql
CREATE INDEX idx_date_windows_end_start
ON date_windows(end_date, start_date);
```

This is a candidate to evaluate, not an instruction to keep both indexes automatically.

### Stand-Alone Latest-Orders Fixture

```sql
CREATE TEMP TABLE orders (
    order_id bigint PRIMARY KEY,
    customer_id integer,
    created_at timestamp
);
INSERT INTO orders VALUES
    (1, 101, TIMESTAMP '2026-01-01 09:00'),
    (2, 101, TIMESTAMP '2026-01-03 09:00'),
    (3, 102, TIMESTAMP '2026-01-04 09:00'),
    (4, 101, TIMESTAMP '2026-01-02 09:00');

CREATE INDEX idx_orders_customer_date
ON orders(customer_id, created_at DESC);

SELECT * FROM orders
WHERE customer_id = 101
ORDER BY created_at DESC
LIMIT 10;
```

| order_id | customer_id | created_at |
|---:|---:|---|
| 2 | 101 | 2026-01-03 09:00:00 |
| 4 | 101 | 2026-01-02 09:00:00 |
| 1 | 101 | 2026-01-01 09:00:00 |

There are only three qualifying rows, so `LIMIT 10` returns three. For deterministic ordering when timestamps can tie, add a unique tie-breaker such as `order_id DESC`; consider matching the index to that fuller ordering when the workload needs it.
