# Locking and Deadlocks

Locks coordinate transactions that might change the same data. A deadlock is a cycle of transactions waiting for locks held by each other, so none can proceed without intervention.

Sources: T 4736-4793, 4922-4988; A02-A03. The overselling interview question was skipped; studying its explanation is not a completed test attempt.

## Why a Stock Check Can Race

Source schema:

```sql
CREATE TEMP TABLE products (
    product_id INT PRIMARY KEY,
    product_name VARCHAR(100),
    stock INT NOT NULL CHECK (stock >= 0)
);
CREATE TEMP TABLE orders (
    order_id SERIAL PRIMARY KEY,
    product_id INT REFERENCES products(product_id),
    quantity INT NOT NULL
);
INSERT INTO products VALUES (101, 'Laptop', 1);
```

The original definitions are shown as TEMP tables here for isolated practice. TEMP tables are private to one connection; use a separate practice database with ordinary tables for the two-session race.

| Customer A | Customer B |
|---|---|
| Reads stock = 1 | Reads stock = 1 |
| Decides to buy | Also decides to buy |

If the application makes both decisions from those unprotected reads, it can promise two purchases when only one unit exists. A database check against negative stock is useful, but is not a substitute for making the stock deduction and order creation conditional and atomic.

## Atomic Conditional Update

The source's essential stock operation:

```sql
UPDATE products
SET stock = stock - 1
WHERE product_id = 101
  AND stock >= 1
RETURNING product_id;
```

Only insert an order **if this returns a row**, and keep both changes in the same transaction. Under default READ COMMITTED, a competing update to the same row waits; after the winner commits, it rechecks the condition against the updated row.

| Attempt | Starting Stock Seen by UPDATE | UPDATE Result | Order Allowed? |
|---|---:|---|---|
| Winner | 1 | Returns 101; stock becomes 0 | Yes |
| Competing buyer after waiting | 0 | Zero rows | No |

If the first transaction rolls back, the waiting transaction can instead find stock 1 and succeed. The application must use the actual update result, not assume success because it previously saw stock.

## Row Locking Alternative

The source shows the lock-acquisition step:

```sql
BEGIN;

SELECT stock
FROM products
WHERE product_id = 101
FOR UPDATE;

-- Check the locked stock, update it, and conditionally insert the order.
-- Commit only when all required work has succeeded; otherwise roll back.

COMMIT;
```

`FOR UPDATE` prevents another transaction from updating or taking a conflicting row lock until the current transaction ends. Ordinary MVCC readers are not excluded by that row lock. The comments above stand for required application logic, not executable purchasing checks.

| Approach | Meaning |
|---|---|
| Pessimistic locking | Acquire a lock before deciding/modifying |
| Optimistic locking | Detect an intervening change, often by checking a version column when updating |

## Deadlocks

```text
Transaction A holds row 1 -> waits for row 2 held by B
Transaction B holds row 2 -> waits for row 1 held by A
                    a circular wait
```

PostgreSQL detects deadlocks and aborts one transaction. Prevent avoidable cycles by acquiring locks in a consistent order, keeping transactions short, and retrying an aborted transaction when appropriate.

## Common Mistakes

- Doing an ordinary SELECT stock check and then inserting regardless of whether a guarded update succeeded.
- Deducting stock and creating the order in separate committed transactions.
- Keeping a row lock while waiting for user input or a network service.
- Assuming a `FOR UPDATE` lock blocks every ordinary reader.
- Using opposite row-lock orders in different transaction paths.

## Interview Q&A

**Q: How do you prevent overselling?** Use an atomic conditional stock update, or lock the row before checking. Create an order only for a successful deduction, in the same transaction.

**Q: What happens when two READ COMMITTED updates target the last unit?** One waits for the other; after a committed deduction it rechecks `stock >= 1` and affects no rows.

**Q: What is a deadlock?** A circular lock wait; PostgreSQL resolves it by aborting a participant.

## Extra (not from my sessions)

### Analogy

An atomic stock update is a ticket dispenser: taking the last ticket and reducing the count are one action. A row lock is holding the dispenser key while checking it. A deadlock is two people each holding the key the other needs.

### Complete Conditional Purchase

This implementation combines the source's conditional update and insert requirements using a data-modifying CTE. Use the TEMP setup above in a fresh session for a single-session demonstration.

```sql
BEGIN;
WITH deducted AS (
    UPDATE products
    SET stock = stock - 1
    WHERE product_id = 101
      AND stock >= 1
    RETURNING product_id
)
INSERT INTO orders (product_id, quantity)
SELECT product_id, 1
FROM deducted
RETURNING order_id, product_id, quantity;
COMMIT;

SELECT product_id, stock FROM products;
SELECT product_id, quantity FROM orders;
```

Result: one inserted order for product 101, quantity 1, and stock 0. Running the purchase transaction a second time inserts **zero rows** and leaves stock 0. If the insert fails, roll back the transaction; the stock change must not be committed separately.

For a parameterized quantity, require a strictly positive quantity, compare `stock >= requested_quantity`, and subtract that same quantity. The original schema did not constrain positive order quantities; consider adding that business constraint. Retry deadlock/serialization failures at the transaction boundary. Idempotency for retried HTTP requests is a separate application concern, not solved merely by a row lock.

### Optimistic Version Check

For a table with an added integer `version` column, a conceptual update is:

```sql
UPDATE products
SET stock = stock - 1,
    version = version + 1
WHERE product_id = 101
  AND version = 7
  AND stock >= 1
RETURNING product_id, version;
```

Zero returned rows means the expected version or availability did not match. This example needs that additional column; it is not runnable against the source's unmodified schema. It still takes database write locks; "optimistic" refers to application conflict detection, not absence of all locking.

## Related Topics

- [Transactions and ACID](transactions-acid.md)
- [MVCC and isolation](mvcc-isolation.md)
