# MVCC and Isolation

Multi-Version Concurrency Control (MVCC) keeps row versions so each query can see data appropriate to its snapshot. Isolation levels determine which committed changes become visible during a transaction and which concurrency anomalies are prevented.

Sources: T 4795-4839, 4990-5037; A04-A05. This material was explained after the interactive interview paused; it is **not a tested answer from you**.

## The Paused Question

Table: `products(product_id INT PRIMARY KEY, stock INT NOT NULL)`. Initial data: `(101, 10)`.

| Step | Transaction A | Transaction B |
|---:|---|---|
| 1 | `BEGIN;` | |
| 2 | `SELECT stock FROM products WHERE product_id = 101;` | |
| 3 | | `BEGIN;` |
| 4 | | `UPDATE products SET stock = 8 WHERE product_id = 101;` |
| 5 | | `COMMIT;` |
| 6 | `SELECT stock FROM products WHERE product_id = 101;` | |
| 7 | `COMMIT;` | |

| Isolation Level of A | First SELECT | Second SELECT | Why |
|---|---:|---:|---|
| READ COMMITTED | 10 | 8 | The second statement takes a new snapshot after B committed |
| REPEATABLE READ | 10 | 10 | A keeps its transaction snapshot |

The READ COMMITTED case demonstrates a **non-repeatable read**: the same row has a different value on the second read.

```text
row versions:     old stock 10  --------> new stock 8, committed by B
Repeatable Read:  A's snapshot sees 10 ---------> still 10
Read Committed:   first statement 10 ----------> next statement 8
```

An ordinary `SELECT` can continue reading a visible row version while another transaction updates it. This improves concurrency; MVCC does not eliminate locks or every kind of blocking.

## Isolation Levels

| Level | PostgreSQL Behavior |
|---|---|
| READ UNCOMMITTED | Treated as READ COMMITTED; no dirty reads |
| READ COMMITTED | Default; a normal statement sees a snapshot of data committed before it began |
| REPEATABLE READ | A consistent transaction snapshot |
| SERIALIZABLE | Successful committed transactions behave as if run sequentially; conflicts may require retries |

## Concurrency Anomalies

| Problem | Meaning |
|---|---|
| Dirty read | Seeing another transaction's uncommitted changes |
| Non-repeatable read | Reading the same row twice and getting different committed values |
| Phantom read | Repeating a predicate query and finding different matching rows because another transaction changed data |
| Serialization anomaly | The combined concurrent result cannot arise from any sequential transaction order |

| PostgreSQL Level | Dirty Read | Non-repeatable Read | Phantom Read |
|---|---|---|---|
| READ COMMITTED | Prevented | Possible | Possible |
| REPEATABLE READ | Prevented | Prevented | Prevented |
| SERIALIZABLE | Prevented | Prevented | Prevented |

PostgreSQL's REPEATABLE READ prevents phantom reads, even though the SQL standard allows that anomaly at this level. It still does not provide all the guarantees of SERIALIZABLE.

## Common Mistakes

- Saying READ COMMITTED reuses one snapshot for the whole transaction. The ordinary SELECT snapshot is per statement.
- Saying PostgreSQL READ UNCOMMITTED allows dirty reads. PostgreSQL maps it to READ COMMITTED.
- Assuming stronger isolation means no application retries. A conflict can abort a transaction.
- Describing an ordinary SELECT as a row lock. Use an explicit locking clause when you need one.

## Interview Q&A

**Q: What is PostgreSQL's default isolation?** READ COMMITTED.

**Q: What is MVCC?** Multiple row versions that let concurrent transactions read versions appropriate to their snapshots.

**Q: Why does A see 10 twice at REPEATABLE READ?** B's later committed version is outside A's snapshot.

**Q: Are readers and writers completely nonblocking?** No. MVCC reduces ordinary read/write blocking, but conflicting writes and explicit locks can still block.

## Extra (not from my sessions)

### Analogy

READ COMMITTED is like opening a fresh news page for each statement. REPEATABLE READ is like keeping the same printed edition for the transaction. SERIALIZABLE adds checks so the complete set of decisions is consistent with some one-at-a-time ordering.

### Run the Scenario in Two Sessions

Use an isolated practice database and a table visible to both sessions, not TEMP tables. Create `products` with the schema/data above. In session A, replace its first command with one of:

```sql
BEGIN ISOLATION LEVEL READ COMMITTED;
```

```sql
BEGIN ISOLATION LEVEL REPEATABLE READ;
```

Then execute the numbered schedule above, resetting stock to 10 between trials. The transaction snapshot at REPEATABLE READ is established by its first non-transaction-control statement, not necessarily at the time `BEGIN` was issued. A transaction also sees its own writes, so a stable external snapshot does not hide its own changes.

At REPEATABLE READ, serialization anomalies such as write skew remain possible. SERIALIZABLE can reject a transaction to prevent such anomalies; retry the **entire transaction**, not just its last statement. Serialization failures use SQLSTATE `40001`. A deadlock uses `40P01` and also requires rolling back/retrying the transaction as appropriate.

MVCC leaves obsolete row versions for later cleanup by `VACUUM`. Long-running snapshots can delay that cleanup, one reason to keep transactions short.

## Related Topics

- [Transactions and ACID](transactions-acid.md)
- [Locking and deadlocks](locking-deadlocks.md)
