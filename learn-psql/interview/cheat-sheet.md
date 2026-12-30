# PostgreSQL Interview Cheat Sheet

| # | Interview question | Short answer to remember |
|---|---|---|
| 1 | What is a transaction? | A unit of operations that succeeds or rolls back together. |
| 2 | What is ACID? | Atomicity, Consistency, Isolation, Durability. |
| 3 | What is MVCC? | Multiple row versions that support concurrent transactions. |
| 4 | Default PostgreSQL isolation? | READ COMMITTED. |
| 5 | How do you prevent overselling? | Atomic conditional updates or row-level locking within a transaction. |
| 6 | What is a deadlock? | Transactions waiting for each other's locks. |
| 7 | Default index type? | B-tree. |
| 8 | Composite index? | An index on multiple columns; column order matters. |
| 9 | Partial index? | An index containing only qualifying rows. |
| 10 | GIN vs. GiST? | GIN for JSONB, arrays and full-text; GiST commonly for spatial and range queries. |
| 11 | Are indexes always faster? | No. It depends on table size, selectivity, and query patterns. |
| 12 | How do you investigate slow queries? | Use `EXPLAIN (ANALYZE, BUFFERS)`. |

## Interview Tip

Do not immediately answer "add an index" when asked how to optimize a database query. First consider data size, selectivity, query frequency, the execution plan, and read/write trade-offs. Measure before and after; a sequential scan is not inherently bad.

`EXPLAIN ANALYZE` actually executes the statement, including writes. An index also needs storage and maintenance. For overselling, insert the order only if the stock deduction succeeds, inside the same transaction.

## Practice Progress

Levels 1 and 2 are recorded as completed, but Level 1 was advanced at the user's request, not after mastering every question. Level 3 Q1 and Q2 were correct; the streak is **2/3**. Q3 (LAG) and Q4 (overselling) were skipped and remain **not yet tested**. Practice is paused at Q5 (isolation), which was unanswered and remains **not yet tested**. Level 4 is pending as a test despite later explanations.

Only when explicitly asked to continue the test, resume with a fresh isolation-level question at Level 3 Q5, retaining the 2/3 streak.
