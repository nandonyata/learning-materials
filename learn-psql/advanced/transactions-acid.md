# Transactions and ACID

A transaction groups database operations into one unit: commit the changes together, or roll them back together. ACID describes the guarantees and rules that make these units reliable.

Sources: T 4879-4920; A01. The stock example below demonstrates transaction syntax, **not a complete safe purchasing algorithm**.

## Commands

| Command | Meaning |
|---|---|
| `BEGIN` | Start a transaction |
| `COMMIT` | Commit its changes |
| `ROLLBACK` | Undo its uncommitted changes |
| `SAVEPOINT` | Establish a point for partial rollback |

```text
BEGIN -> update stock -> insert order -> COMMIT
                       failure? -> ROLLBACK instead
```

## Stock and Order Example

Source sample: product 101 is Laptop with stock 1; orders contain `order_id`, `product_id`, and `quantity`. These statements show the source's transaction skeleton:

```sql
BEGIN;

UPDATE products
SET stock = stock - 1
WHERE product_id = 101;

INSERT INTO orders (product_id, quantity)
VALUES (101, 1);

COMMIT;
```

For one successful execution with a matching product and no concurrent buyer:

| Product | Stock Before | Stock After | New Order |
|---|---:|---:|---|
| 101 Laptop | 1 | 0 | product 101, quantity 1 |

If an operation fails, roll back the transaction instead of committing it:

```sql
ROLLBACK;
```

The transaction boundary makes stock deduction and order insertion atomic. The skeleton does not check available stock or make insertion conditional on a successful deduction. Use the [complete overselling pattern](locking-deadlocks.md) for that.

## ACID

| Property | Simple Meaning |
|---|---|
| Atomicity | All operations succeed together, or their changes are undone |
| Consistency | Constraints and database rules remain valid |
| Isolation | Concurrent transactions interact according to the chosen isolation level |
| Durability | Committed changes survive a system crash under normal durable configuration |

The session's money-transfer example: deduct money from one account and add it to another in the same transaction. If either operation fails, roll back both.

## Common Mistakes

- Assuming `BEGIN` alone prevents a race. Isolation and the actual read/write statements matter.
- Inserting an order unconditionally when an `UPDATE` matched no product or had insufficient stock.
- Confusing atomicity with isolation. All-or-nothing changes do not automatically make a prior stock check safe.

## Interview Q&A

**Q: What is a transaction?** A unit of database work whose changes commit or roll back together.

**Q: Why put both sides of a transfer in one transaction?** To avoid deducting money without crediting the other account, or vice versa.

**Q: Does a transaction alone prevent overselling?** No. Use a conditional update or an appropriate row lock, and insert only if the stock deduction succeeds.

## Extra (not from my sessions)

### Analogy

A transfer is one parcel with two required documents. Either both documents are accepted and the parcel is delivered, or the whole parcel comes back. A savepoint is a checkpoint where you can undo only the later paperwork.

### Runnable Setup and Savepoint

This teaching fixture supplies executable table definitions for the transaction example. Use a fresh session; TEMP tables do not affect permanent tables.

```sql
CREATE TEMP TABLE products (
    product_id integer PRIMARY KEY,
    product_name text,
    stock integer NOT NULL CHECK (stock >= 0)
);
CREATE TEMP TABLE orders (
    order_id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    product_id integer REFERENCES products(product_id),
    quantity integer NOT NULL CHECK (quantity > 0)
);
INSERT INTO products VALUES (101, 'Laptop', 1);

BEGIN;
UPDATE products SET stock = stock - 1 WHERE product_id = 101;
SAVEPOINT after_deduction;
INSERT INTO orders (product_id, quantity) VALUES (101, 1);
ROLLBACK TO SAVEPOINT after_deduction;
-- Only the insertion has been undone; the deduction is still pending.
ROLLBACK;

SELECT product_id, stock FROM products;
SELECT COUNT(*) AS total_orders FROM orders;
```

Result after the final full rollback: product 101 has stock **1**, and `total_orders` is **0**. An identity/sequence value allocated by an insertion need not be reused after rollback; do not expect gap-free IDs.

Consistency is not magic: constraints enforce the rules you declare, while application logic must encode additional business rules. After an SQL error, an explicit transaction normally needs `ROLLBACK` or rollback to an earlier savepoint before more work can proceed. Avoid long transactions and don't leave an idle application holding one open.

Durability assumes suitable settings, including normal WAL and synchronous commit behavior. A deliberately relaxed durability configuration can change crash-loss guarantees.

## Related Topics

- [Locking and deadlocks](locking-deadlocks.md)
- [MVCC and isolation](mvcc-isolation.md)
