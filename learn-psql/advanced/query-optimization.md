# Query Optimization

Query optimization means finding why a query is expensive and choosing a change that improves the actual workload. Start with data size, selectivity, query frequency, and the execution plan, not an automatic "add an index."

Session coverage: A13-A18; T 5200-5252, 5290-5622. The Indonesian plan walkthrough is translated into English. All workload figures and before/after plans here are hypothetical session examples, not measured local results.

## Inspect the Plan

```sql
EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM orders
WHERE customer_id = 101;
```

`EXPLAIN` shows the estimated plan. `EXPLAIN ANALYZE` actually executes the query, so it also performs modifications when used with `INSERT`, `UPDATE`, or `DELETE`.

| Term | Meaning |
|---|---|
| `Seq Scan` | Sequential table scan |
| `Index Scan` | Uses an index to locate and retrieve rows |
| `Index Only Scan` | Can retrieve requested values from the index, subject to visibility checks |
| `Bitmap Heap Scan` | Retrieves table rows using a bitmap of matching locations |
| `Cost` | Planner's estimated execution cost, not milliseconds |
| `Actual time` | Execution timing in milliseconds in a real analyzed plan |
| `Rows` | Estimated or actual rows, depending on the part of the output |
| `Loops` | How many times a plan node executed |
| `Buffers` | Information about database block accesses |

## Seven Practices from the Sessions

1. Select only necessary columns rather than always using `SELECT *`.
2. Choose indexes based on actual query patterns.
3. Filter rows that are not needed.
4. Avoid accidental row multiplication in joins.
5. Use index-friendly conditions.
6. Examine execution plans before and after a change.
7. Avoid unnecessary indexes.

### Index-Friendly Year Filtering

With an ordinary B-tree on `created_at`, this expression is less index-friendly:

```sql
WHERE EXTRACT(YEAR FROM created_at) = 2026
```

A half-open timestamp range gives the planner a direct condition on the indexed column:

```sql
WHERE created_at >= '2026-01-01'
  AND created_at < '2027-01-01'
```

This includes all of 2026 without depending on the timestamp precision of its final instant.

## Slow Query Walkthrough

Customers of an e-commerce application complain that their pending-orders page loads slowly.

### Schema and Query

The session's table definition, written as executable DDL:

```sql
CREATE TABLE orders (
    order_id BIGSERIAL PRIMARY KEY,
    customer_id INT,
    status VARCHAR(20),
    amount DECIMAL(10, 2),
    created_at TIMESTAMP
);
```

The slow query asks for the customer's latest ten pending orders:

```sql
SELECT order_id, amount, created_at
FROM orders
WHERE customer_id = 101
  AND status = 'pending'
ORDER BY created_at DESC
LIMIT 10;
```

### 1. Data Size

Assume **10,000,000 orders**:

| Status | Rows | Percentage |
|---|---:|---:|
| Completed | 9,000,000 | 90% |
| Pending | 100,000 | 1% |
| Cancelled | 900,000 | 9% |

Without a suitable index, PostgreSQL may scan millions of rows. If the table held only **100 rows**, an index might not make a meaningful difference.

### 2. Selectivity

| Condition | Matching rows | Percentage of all orders |
|---|---:|---:|
| `status = 'completed'` | 9,000,000 | 90% |
| `status = 'pending'` | 100,000 | 1% |
| `customer_id = 101` | 8,000 | 0.08% |
| Customer 101 AND pending | 80 | 0.0008% |

Only a tiny fraction matches the combined filter, and the query returns just the newest ten of those 80. This is a strong indexing candidate, not proof that every possible index is useful.

### 3. Query Frequency

| Operation | Frequency |
|---|---:|
| Retrieve pending orders | 1,000/minute |
| Insert new orders | 200/minute |
| Update order status | 300/minute |

Optimizing a frequent read can matter substantially. If this query ran **only once a month**, a dedicated index might not justify its storage and ongoing maintenance.

### 4. Execution Plan

Inspect the exact query:

```sql
EXPLAIN (ANALYZE, BUFFERS)
SELECT order_id, amount, created_at
FROM orders
WHERE customer_id = 101
  AND status = 'pending'
ORDER BY created_at DESC
LIMIT 10;
```

A possible before/after execution flow is:

```text
BEFORE                                AFTER
Sequential scan and filter            Index scan in requested order
              |                                     |
              v                                     v
Sort matching rows                    Stop after first 10 matches
              |
              v
Limit to 10
```

The suspected opportunities are filtering and sorting. The full simulated plans below make that concrete.

### 5. Compare Candidate Indexes

| Candidate | What it helps | Limitation for this query |
|---|---|---|
| `status` | Locate pending orders | Still needs the customer filter and requested ordering |
| `customer_id` | Locate one customer's orders | Still needs the pending filter and requested ordering |
| `(customer_id, status, created_at)` | Supports the equality filters and date ordering | Covers the whole table rather than only the pending subset |
| Partial composite index | Supports this query's filtering and ordering while covering fewer rows | Specialized to queries compatible with the pending predicate |

For the assumed workload, consider:

```sql
CREATE INDEX idx_pending_customer_orders
ON orders(customer_id, created_at DESC)
WHERE status = 'pending';
```

- `customer_id` supports the customer equality filter.
- `created_at DESC` supports newest-first ordering within that customer.
- The predicate means only pending orders are indexed.

| Index scope | Qualifying table rows covered |
|---|---:|
| Full composite index | 10,000,000 |
| Pending-only composite index | 100,000 |

That is **99% fewer indexed table rows**, not a guarantee of exactly 99% less index storage. Actual storage savings depend on index structure and data.

Rerun the same analyzed query after adding the candidate index. An index scan can now supply ordered matches and stop after ten, potentially removing the separate sort.

### 6. Read/Write Trade-offs

| Potential benefit | Cost or limitation |
|---|---|
| Faster pending-order retrieval | Additional storage |
| Fewer rows examined | Additional write overhead |
| No separate sort for this access path | Index maintenance |
| Smaller scope than a full composite index | Limited to compatible queries |

Changing an order from pending to completed also requires partial-index maintenance. Keep the index only after considering both the read improvement and the write/storage cost.

## Full Simulated Before Plan

**Simulation, not a measured benchmark.** This is the complete illustrative before output supplied in the session, translated surrounding explanation included. The supplied output omits numeric metrics on its `Sort` line; no missing metrics have been invented.

```text
Limit  (cost=223001.73..223001.75 rows=10 width=22)
       (actual time=784.250..784.253 rows=10 loops=1)
  Buffers: shared hit=18000 read=55000
  -> Sort
       Sort Key: created_at DESC
       Sort Method: top-N heapsort  Memory: 26kB
       -> Seq Scan on orders
            (cost=0.00..223000.00 rows=80 width=22)
            (actual time=13.500..784.200 rows=80 loops=1)
            Filter: ((customer_id = 101)
                AND (status = 'pending'))
            Rows Removed by Filter: 9999920
            Buffers: shared hit=18000 read=55000

Planning Time: 0.250 ms
Execution Time: 784.310 ms
```

### Read the Before Plan

| Part | Interpretation |
|---|---|
| `Seq Scan on orders` | Reads the table sequentially and applies the filter |
| `Filter` | Both customer and pending status must match |
| `Rows Removed by Filter: 9999920` | Rejects 9,999,920 examined rows |
| Scan `rows=80` estimate and actual | Estimates 80 matches and, in this simulation, produces 80 |
| `Sort Key: created_at DESC` | Orders matches newest first |
| `top-N heapsort`, `Memory: 26kB` | Uses a top-N sorting strategy for the limited result |
| `Limit`, actual `rows=10` | Returns only ten rows |
| `shared hit=18000 read=55000` | Reports many database block accesses; see buffer details below |
| `Planning Time: 0.250 ms` | Simulated planning time |
| `Execution Time: 784.310 ms` | Simulated total execution time |

The central problem is examining ten million rows to return ten, not simply seeing the words `Seq Scan`.

## Full Simulated After Plan

After creating `idx_pending_customer_orders`, run the same `EXPLAIN (ANALYZE, BUFFERS)` query. The session's complete illustrative after output is:

**Simulation, not a measured benchmark.**

```text
Limit  (cost=0.29..40.37 rows=10 width=22)
       (actual time=0.035..0.070 rows=10 loops=1)
  Buffers: shared hit=12
  -> Index Scan using idx_pending_customer_orders on orders
       (cost=0.29..320.90 rows=80 width=22)
       (actual time=0.034..0.068 rows=10 loops=1)
       Index Cond: (customer_id = 101)
       Buffers: shared hit=12

Planning Time: 0.180 ms
Execution Time: 0.095 ms
```

### Read the After Plan

| Part | Interpretation |
|---|---|
| `Index Scan using idx_pending_customer_orders` | Uses the pending-only customer/date index |
| `Index Cond: (customer_id = 101)` | Searches the customer's entries in that index |
| No separate `Sort` node | The chosen index path supplies the requested date ordering |
| Estimate `rows=80`, actual `rows=10` | Estimates all matches for a complete scan, but the parent stops after ten |
| `Limit` | Stops requesting more rows once ten are returned |
| `shared hit=12` | Far fewer reported block accesses in this simulation |
| `Planning Time: 0.180 ms` | Simulated planning time |
| `Execution Time: 0.095 ms` | Simulated total execution time |

The status condition is already enforced by the index's predicate; the scan finds the customer's entries within the pending subset.

### Simulated Comparison

| Metric | Before | After |
|---|---:|---:|
| Execution time | 784.310 ms | 0.095 ms |
| Access path | Sequential scan | Index scan |
| Separate sort | Yes | No |
| Shared buffer hits | 18,000 | 12 |
| Shared buffer reads shown | 55,000 | None shown |

`784.310 / 0.095` is approximately **8,256**, so the ratio is **~8256x faster in the simulation**. These timings and the ratio are **not measured results**, expected production performance, or a speedup guarantee.

## Explain Every Plan Field

The session uses this example:

```text
(cost=0.29..320.90 rows=80 width=22)
(actual time=0.034..0.068 rows=10 loops=1)
```

| Field | Meaning |
|---|---|
| `cost=0.29` | Estimated startup cost before producing the first row |
| `..320.90` | Estimated total cost if this node runs to completion |
| Estimated `rows=80` | Expected rows produced if the node completes, not all table rows it might examine |
| `width=22` | Estimated average output-row size in bytes |
| `actual time=0.034` | Time to produce the first row, in milliseconds in a real execution |
| `..0.068` | Time until the node finishes or is stopped, in milliseconds |
| Actual `rows=10` | Rows actually produced per loop |
| `loops=1` | Number of executions of this node |

`cost` is in planner cost units, **not milliseconds**. The fields labeled `actual` above are still invented values because the supplied plans are simulations.

## Six Interview Inspection Priorities

1. **Scan type:** What access path was chosen, and why might it fit the query?
2. **Rows removed by filter:** Is a large amount of examined data discarded?
3. **Estimated versus actual rows:** Are planner estimates close to what happens?
4. **Loops:** Is a costly operation repeated many times?
5. **Buffers:** How many database block accesses are reported?
6. **Execution time:** Did the optimization actually improve measured execution?

A sequential scan is not always bad, and an index scan is not always faster. The right choice depends on the amount of data the query needs.

## Interview Explanation and Workflow

**Q: How would you optimize the slow pending-orders query?**

> First, I would examine the execution plan using `EXPLAIN ANALYZE` to identify the bottleneck. I would then consider the table size, filter selectivity, and how frequently the query is executed.
>
> Since the table contains millions of records but only a small percentage of orders are pending, I would consider a partial composite index on `customer_id` and `created_at` for pending orders. This could improve filtering and sorting while keeping the index relatively small.
>
> Finally, I would measure the performance improvement and consider the additional storage and write overhead before keeping the index.

```text
Identify the slow query
          |
          v
Check data size and selectivity
          |
          v
Analyze the execution plan
          |
          v
Choose an appropriate optimization
          |
          v
Measure before and after
          |
          v
Evaluate trade-offs
```

**Q: Why not immediately say "add an index"?** The table may be tiny, the filter may return most rows, the query may be rare, or maintenance costs may exceed the read benefit.

**Q: Does `EXPLAIN ANALYZE` change data?** It executes its statement, including data-changing statements. Plain `EXPLAIN` only estimates.

**Q: Is the shown ~8256x improvement a benchmark?** No. It is a ratio calculated from simulated session timings, 784.310 ms and 0.095 ms.

## Common Mistakes

- Treating the simulated timings as measured local or production results.
- Assuming 99% fewer indexed rows guarantees 99% less storage.
- Comparing cost units directly with milliseconds.
- Running `EXPLAIN ANALYZE` on writes without accounting for their effects.
- Assuming any index on a filtered column also satisfies the requested sort.
- Ignoring write traffic or status-transition maintenance.
- Calling every sequential scan a problem.
- Ignoring accidental join fan-out before adding indexes.

## Related Topics

- [Indexes and selectivity](indexes.md)
- [Composite indexes and column order](composite-indexes.md)
- [Filtering and half-open timestamp ranges](../basic/filtering.md)
- [Join fan-out](../intermediate/join-fan-out.md)
- [LIMIT and OFFSET](../basic/limit-offset.md)

## Extra (not from my sessions)

### Analogy

Optimizing a query is like improving a delivery route. First find out whether the driver is visiting too many streets, carrying unnecessary parcels, or repeatedly returning to the same stop. A new street map is like an index: useful when it avoids wasted travel, but not automatically worth maintaining for a tiny route used once a month.

### Reading Plans Without Double-Counting

- `Buffers: shared hit` counts accesses satisfied from PostgreSQL shared buffers. `shared read` counts blocks read into those buffers; the operating system may have cached the data, so this is not necessarily physical disk I/O.
- Buffer counts are accesses, not necessarily distinct blocks. Parent-node buffer statistics include child work, so do not add the repeated 18,000/55,000 counts at `Limit` and `Seq Scan` as separate totals.
- Node timing includes child work. Do not sum every node's time as if the nodes were independent stopwatch intervals.
- With multiple loops, displayed actual rows and node times are per-loop averages. Loops matter when assessing repeated work.
- Planning time is reported separately from execution time. Neither is the same as an application's full end-to-end request time.
- A top-N sort keeps a limited set of best candidates, but still has to consume the scan's candidate rows. It does not let an unordered table scan stop after ten matches.
- Estimated 80 versus actual ten in the after index scan is not by itself evidence of bad estimates: `LIMIT` stopped the scan before completion.
- The supplied before plan lacks the cost/time/row fields normally printed on its `Sort` line. It is preserved as supplied rather than fabricated into a complete captured server plan.

### Candidate DDL and Ordering Detail

The session names four candidates but supplies DDL only for the chosen partial index. Here are the other three alternatives, for comparison rather than automatic installation:

```sql
CREATE INDEX idx_orders_status ON orders(status);
CREATE INDEX idx_orders_customer ON orders(customer_id);
CREATE INDEX idx_orders_customer_status_created
ON orders(customer_id, status, created_at);
```

With equality on both `customer_id` and `status`, PostgreSQL can scan the full composite B-tree backward to produce `created_at DESC`, even though that candidate declares the date key ascending. It still indexes all statuses, which may be useful for a broader workload but costs more scope than the pending-only design.

The selected partial index is **not covering** for the original query: `amount` is not stored in it, and the table's primary key is not automatically carried as an output payload in every secondary index. The supplied after plan is an `Index Scan`, not an `Index Only Scan`.

No particular candidate is automatically best for all customers, statuses, or workloads. Check representative parameters and the other queries sharing the table.

### Small, Stand-Alone Result Fixture

This supplementary fixture demonstrates query results only. It does not recreate the ten-million-row workload or reproduce the simulated timings. Use a fresh connection so this temporary `orders` does not conflict with another example's temporary table.

```sql
CREATE TEMP TABLE orders (
    order_id BIGSERIAL PRIMARY KEY,
    customer_id INT,
    status VARCHAR(20),
    amount DECIMAL(10, 2),
    created_at TIMESTAMP
);
INSERT INTO orders(order_id, customer_id, status, amount, created_at)
VALUES
    (1, 101, 'pending', 100.00, TIMESTAMP '2026-01-01 09:00'),
    (2, 101, 'completed', 200.00, TIMESTAMP '2026-01-02 09:00'),
    (3, 101, 'pending', 300.00, TIMESTAMP '2026-01-03 09:00'),
    (4, 102, 'pending', 400.00, TIMESTAMP '2026-01-04 09:00'),
    (5, 101, 'pending', 500.00, TIMESTAMP '2025-12-31 09:00'),
    (6, 101, 'pending', 600.00, TIMESTAMP '2027-01-01 00:00');

CREATE INDEX idx_pending_customer_orders
ON orders(customer_id, created_at DESC)
WHERE status = 'pending';

SELECT order_id, amount, created_at
FROM orders
WHERE customer_id = 101 AND status = 'pending'
ORDER BY created_at DESC
LIMIT 10;
```

| order_id | amount | created_at |
|---:|---:|---|
| 6 | 600.00 | 2027-01-01 00:00:00 |
| 3 | 300.00 | 2026-01-03 09:00:00 |
| 1 | 100.00 | 2026-01-01 09:00:00 |
| 5 | 500.00 | 2025-12-31 09:00:00 |

There are only four matches, so the limit returns four rows. Rows with equal timestamps would need an explicit unique tie-breaker for deterministic pagination or selection at the limit boundary.

The same fixture demonstrates the year filter:

```sql
SELECT order_id
FROM orders
WHERE EXTRACT(YEAR FROM created_at) = 2026
ORDER BY order_id;

SELECT order_id
FROM orders
WHERE created_at >= TIMESTAMP '2026-01-01'
  AND created_at < TIMESTAMP '2027-01-01'
ORDER BY order_id;
```

Both return:

| order_id |
|---:|
| 1 |
| 2 |
| 3 |
| 4 |

This equivalence is demonstrated for the session's `timestamp` column. For `timestamptz`, choose the intended business time zone and corresponding boundaries explicitly. "Less index-friendly" refers to an ordinary index on the raw column, not a claim that expression indexes can never support expression filters.

### Verification Scope

The session's schema sketch is completed with `CREATE TABLE` above without changing its columns. Added fixture data and expected outputs are supplementary, not historical session data.

The supplemental verification runner executes the small result fixtures and checks their expected rows on PostgreSQL 16.9; see the [verification record](../coverage.md). No local benchmark, generated ten-million-row dataset, or runtime validation of PostgreSQL 18 skip scan is claimed by this note. PostgreSQL 16.9 cannot verify the latter feature.

For a real before/after comparison, use representative data and parameters, refresh planner statistics when appropriate, run the same query under comparable cache and load conditions, and measure write impact as well as reads. Do not try to validate an index choice with this tiny correctness fixture alone.
