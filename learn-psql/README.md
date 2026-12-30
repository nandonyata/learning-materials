# PostgreSQL Study Notes

A personal PostgreSQL handbook for learning, practice, and quick recall. Start with the reading order below, or use the [12-question cheat sheet](interview/cheat-sheet.md) before an interview. Every topic includes the data and explanations needed to study it on its own.

## Suggested Reading Order

Follow each section's numbered list. The individual topic pages contain sample data, SQL, expected results, common mistakes, short interview Q&A, and related links.

### 1. Basic SQL

1. [SELECT](basic/select.md): choose output columns and identify the source table.
2. [Filtering](basic/filtering.md): WHERE, IN, NULL checks, product/payment/ticket examples.
3. [Operator Precedence](basic/operator-precedence.md): AND, OR, and parentheses.
4. [NULL Logic](basic/null-logic.md): UNKNOWN, NULL-safe comparisons, NULL ordering.
5. [Date Ranges](basic/date-ranges.md): timestamps, half-open months, DATE literals.
6. [ORDER BY](basic/order-by.md): sort directions and tie-breakers.
7. [LIMIT and OFFSET](basic/limit-offset.md): top-N and deterministic pagination.
8. [Column Aliases](basic/column-aliases.md): WHERE/GROUP BY/HAVING/ORDER BY rules and [alias scope](basic/column-aliases.md#alias-scope).
9. [COALESCE](basic/coalesce.md): the first non-NULL value.
10. [Calculated Columns](basic/calculated-columns.md): discounts, rounding, and numeric division.
11. [LIKE and ILIKE](basic/like-ilike.md): wildcard and case-insensitive matching.
12. [DISTINCT](basic/distinct.md): unique rows and combinations.
13. [Booleans](basic/booleans.md): true, false, and unknown flags.
14. [CASE](basic/case.md): categories, shipping fees, and missing branches.
15. [LEAST and GREATEST](basic/least-greatest.md): caps, floors, and PostgreSQL NULL behavior.
16. [String Functions](basic/string-functions.md): LOWER, UPPER, TRIM, LENGTH.
17. [String Concatenation](basic/string-concatenation.md): CONCAT, `||`, CONCAT_WS.
18. [Logical Query Order](basic/query-execution-order.md): how clauses fit together.

### 2. Intermediate SQL

1. [Joins](intermediate/joins.md): INNER, LEFT, RIGHT, FULL, and [CROSS JOIN](intermediate/joins.md#cross-join).
2. [ON vs. WHERE](intermediate/on-vs-where.md): preserve unmatched rows correctly and [compare filtering across join types](intermediate/on-vs-where.md#filtering-across-join-types).
3. [Aggregation](intermediate/aggregation.md): GROUP BY, COUNT, SUM, HAVING.
4. [Subqueries](intermediate/subqueries.md): correlated department averages.
5. [CTEs](intermediate/cte.md): named query stages and planner behavior.
6. [Anti-joins](intermediate/anti-join.md): NOT EXISTS, LEFT JOIN, NOT IN and NULL.
7. [Join Fan-out](intermediate/join-fan-out.md): aggregate before joining multiple detail tables.
8. [Window Functions](intermediate/window-functions.md): OVER, optional PARTITION BY, preserve rows.
9. [Ranking Functions](intermediate/ranking-functions.md): ROW_NUMBER, RANK, DENSE_RANK.
10. [LAG and LEAD](intermediate/lag-lead.md): neighboring-row comparisons.
11. [Running Totals](intermediate/running-totals.md): cumulative sums and per-customer restarts.
12. [Window Frames](intermediate/window-frames.md): moving totals/averages, ROWS/RANGE/GROUPS.

### 3. Advanced PostgreSQL

1. [Transactions and ACID](advanced/transactions-acid.md): commit/rollback boundaries.
2. [MVCC and Isolation](advanced/mvcc-isolation.md): snapshots and concurrency anomalies.
3. [Locking and Deadlocks](advanced/locking-deadlocks.md): safe stock deductions and retries.
4. [Indexes](advanced/indexes.md): B-tree, partial, covering, GIN, GiST, selectivity.
5. [Composite Indexes](advanced/composite-indexes.md): column order, leading ranges, skip scan.
6. [Query Optimization](advanced/query-optimization.md): EXPLAIN (ANALYZE, BUFFERS) and the slow e-commerce walkthrough.

### 4. Interview Review

1. [Cheat Sheet](interview/cheat-sheet.md): all 12 short answers and optimization decision process.
2. [Practice Progress](interview/cheat-sheet.md#practice-progress): completed levels and topics still to test.

## Using the Examples

Many topic queries use `WITH ... VALUES` fixtures and can run independently. Other snippets illustrate a clause or assume the schema/data shown directly above. Different examples reuse names such as `employees` and `orders` for different datasets; do not merge them into one table definition.

Performance timings in the before/after EXPLAIN walkthrough are **simulated**, not benchmark results. A small local test does not validate the hypothetical 10-million-row workload or promise an index choice. PostgreSQL 18 skip scan is documented separately from checks run on the available PostgreSQL 16.9 server.

## Practice and Verification

Use a practice database, preferably TEMP tables for one-session examples. Multi-session concurrency demonstrations need a shared table in an isolated practice database. `EXPLAIN ANALYZE` executes its query, including writes, so do not run unfamiliar DML against real application data.

The verification runner in [verification/check_notes.py](verification/check_notes.py) checks Markdown links, standalone SQL blocks, query outputs, and two-session concurrency behavior. It creates a uniquely named schema inside the selected database, uses a restricted search path, and removes that schema after testing. Run it against a **disposable practice database**, not production:

```sh
python3 verification/check_notes.py --database postgres
```

It requires Python 3 and `psql`; it has no third-party Python dependencies. Exact verification scope and results are recorded in [coverage.md](coverage.md).
