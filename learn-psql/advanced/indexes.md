# Indexes

An index is a separate structure that helps PostgreSQL locate matching rows without always reading the whole table. It can speed up reads, but uses storage and adds work to inserts, updates, and deletes.

Session coverage: A06, A08-A11; T 5043-5098, 5121-5198. Composite indexes are covered in [their own note](composite-indexes.md).

## Analogy and Visual

An index works like the index at the back of a textbook: look up a topic, find its page, and go there instead of searching every page.

```text
Sequential scan                  Index scan
Record 101                       Index lookup
Record 102                            |
Record 103                            v
Record 104                       Record 105
Record 105
Read rows and test the filter.    Locate matching records through the index.
```

## B-tree: Equality, Ranges, and Sorting

B-tree is PostgreSQL's default and most common index access method.

```sql
CREATE INDEX idx_users_email
ON users(email);

CREATE INDEX idx_salary
ON employees(salary);
```

The salary index can support these query patterns:

```sql
SELECT * FROM employees WHERE salary = 50000;
SELECT * FROM employees WHERE salary > 50000;
SELECT * FROM employees ORDER BY salary;
```

An index is a candidate, not a promise that the planner will choose it. The planner can prefer a sequential scan when that is cheaper.

## Partial Index: Only Qualifying Rows

A partial index contains only rows satisfying its predicate.

```sql
CREATE INDEX idx_pending_orders
ON orders(customer_id)
WHERE status = 'pending';

SELECT *
FROM orders
WHERE status = 'pending'
  AND customer_id = 101;
```

This indexes the pending subset instead of all orders. Benefits can include a smaller index, less storage, and lower maintenance costs than an equivalent full-table index, but qualifying writes still need maintenance.

The full [slow-query walkthrough](query-optimization.md#slow-query-walkthrough) combines a partial predicate with customer/date keys.

## Covering Index: Carry the Required Columns

The session's covering alternative for the email lookup is:

```sql
CREATE INDEX idx_users_email
ON users(email)
INCLUDE (username);

SELECT username
FROM users
WHERE email = 'user@gmail.com';
```

The email key supports the lookup, and the index also carries `username`. PostgreSQL may use an index-only scan, depending also on row visibility information. Having all the requested columns in an index does not guarantee that no table access occurs.

## GIN: Search Inside Values

GIN is useful for searching JSONB, arrays, and full-text search data.

```sql
CREATE INDEX idx_products_attributes
ON products USING GIN(attributes);

SELECT *
FROM products
WHERE attributes @> '{"color": "red"}';
```

This query finds products whose JSONB attributes contain the key/value pair `"color": "red"`.

## GiST: Ranges and Spatial Searches

GiST is commonly used for range overlap, spatial data, and nearest-neighbor searches.

```sql
CREATE INDEX idx_booking_period
ON bookings USING GIST(booking_period);
```

The session's use case is finding overlapping booking periods. A complete range query and sample result appear in the supplementary fixture below.

## Selectivity

Selectivity describes the fraction of rows matching a condition. In everyday interview language, a *highly selective* filter keeps relatively few rows.

| Session illustration | Matching fraction | Index implication |
|---|---:|---|
| Email lookup, illustrated as a small matching fraction | 1% | Often a good candidate on a large table |
| Common Boolean value | 90% | Reading most of the table may favor a sequential scan |

The session pairs the phrase "unique email" with the illustrative 1% figure. See the correction below rather than treating 1% as an inherent property of uniqueness.

## Common Mistakes

- Assuming every index makes every read faster. Consider table size, selectivity, and the query pattern.
- Ignoring storage and write overhead when adding indexes.
- Assuming a covering index always eliminates table access. Visibility matters too.
- Assuming a partial index helps every status. It contains only qualifying rows.
- Treating a sequential scan as inherently bad when the query needs most records.

## Interview Q&A

**Q: What is an index?** A lookup structure that can avoid scanning the whole table, at the cost of storage and write maintenance.

**Q: What is the default index access method?** B-tree, commonly useful for equality, ranges, and sorting.

**Q: What is a partial index?** An index containing only rows satisfying its predicate.

**Q: What is a covering index?** One that contains the columns a query needs; an index-only scan also depends on visibility.

**Q: GIN or GiST?** GIN is commonly used for JSONB, arrays, and full-text search; GiST for ranges, spatial searches, and suitable nearest-neighbor searches.

**Q: Are indexes always faster?** No. A sequential scan can be faster for a small table or a query returning most rows.

## Related Topics

- [Composite indexes](composite-indexes.md)
- [Query optimization and EXPLAIN](query-optimization.md)
- [Filtering and timestamp ranges](../basic/filtering.md)
- [Ordering](../basic/order-by.md)

## Extra (not from my sessions)

### Access Methods Versus Design Attributes

The session's list mixes two different classifications. They are not six mutually exclusive index types.

| Classification | Examples | What it describes |
|---|---|---|
| Access method | B-tree, GIN, GiST | How the index organizes and searches data |
| Multiple-key design | Composite / multicolumn | More than one search-key column |
| Restricted-row design | Partial | A `WHERE` predicate limits indexed rows |
| Query coverage | Covering, often using `INCLUDE` | The index carries all values a particular query needs |

For example, `ON orders(customer_id, created_at DESC) WHERE status = 'pending'` is simultaneously a B-tree, composite, and partial index. `INCLUDE` payload columns are not additional search keys.

GIN and GiST support particular operators through operator classes. Neither is a universal accelerator for every operation on JSONB, text, geometry, or ranges. Built-in range types support the GiST overlap example below without a spatial extension.

### Corrections and Visibility

- A truly unique non-NULL email equality lookup matches at most one row. One row is 1% only in a 100-row table; it is not always 1%.
- The two session definitions named `idx_users_email` are alternatives. Do not create both under the same name in one schema. The fixture below uses only the covering version.
- The planner must be able to establish that a query implies a partial index predicate. A generic parameterized status condition may not establish that implication at planning time.
- Index-only scans use the visibility map to avoid heap visits for all-visible pages. Otherwise heap visibility checks can still be needed; inspect `Heap Fetches` when an index-only scan is shown.
- Partial indexes do not remove write costs. Entering or leaving the qualifying subset, changing indexed values, and later cleanup can all require work.

### Stand-Alone Sample Data, Queries, and Results

This deliberately small fixture illustrates correctness, not speed. Run it in a fresh connection: temporary tables keep it separate from permanent application data. Tiny tables may use sequential scans even after indexes are created. The SQL is provided for the separate SQL verification pass; no measured plan or runtime is claimed here.

```sql
CREATE TEMP TABLE users (
    user_id integer PRIMARY KEY,
    email text,
    username text
);
INSERT INTO users VALUES
    (1, 'user@gmail.com', 'alice'),
    (2, 'bob@example.com', 'bob');
CREATE INDEX idx_users_email ON users(email) INCLUDE (username);

CREATE TEMP TABLE employees (
    employee_id integer PRIMARY KEY,
    name text,
    salary integer
);
INSERT INTO employees VALUES
    (1, 'Alice', 50000),
    (2, 'Bob', 70000),
    (3, 'Charlie', 40000);
CREATE INDEX idx_salary ON employees(salary);

CREATE TEMP TABLE orders (
    order_id bigint PRIMARY KEY,
    customer_id integer,
    status varchar(20),
    amount numeric(10, 2),
    created_at timestamp
);
INSERT INTO orders VALUES
    (1, 101, 'pending', 100.00, TIMESTAMP '2026-01-01 09:00'),
    (2, 101, 'completed', 200.00, TIMESTAMP '2026-01-02 09:00'),
    (3, 102, 'pending', 300.00, TIMESTAMP '2026-01-03 09:00');
CREATE INDEX idx_pending_orders
ON orders(customer_id) WHERE status = 'pending';

CREATE TEMP TABLE products (
    product_id integer PRIMARY KEY,
    name text,
    attributes jsonb
);
INSERT INTO products VALUES
    (1, 'Red shirt', '{"color": "red", "size": "M"}'),
    (2, 'Blue shirt', '{"color": "blue", "size": "M"}'),
    (3, 'Red mug', '{"color": "red", "material": "ceramic"}');
CREATE INDEX idx_products_attributes
ON products USING GIN(attributes);

CREATE TEMP TABLE bookings (
    booking_id integer PRIMARY KEY,
    booking_period tsrange
);
INSERT INTO bookings VALUES
    (1, tsrange(TIMESTAMP '2026-01-01 09:00',
                TIMESTAMP '2026-01-01 11:00', '[)')),
    (2, tsrange(TIMESTAMP '2026-01-01 11:00',
                TIMESTAMP '2026-01-01 12:00', '[)')),
    (3, tsrange(TIMESTAMP '2026-01-01 10:00',
                TIMESTAMP '2026-01-01 10:30', '[)'));
CREATE INDEX idx_booking_period
ON bookings USING GIST(booking_period);
```

Email lookup:

```sql
SELECT username FROM users WHERE email = 'user@gmail.com';
```

| username |
|---|
| alice |

Salary equality and range:

```sql
SELECT name, salary FROM employees WHERE salary = 50000;
SELECT name, salary FROM employees WHERE salary > 50000;
SELECT name, salary FROM employees ORDER BY salary;
```

| Query | Expected rows, in displayed order |
|---|---|
| Equality | Alice, 50000 |
| Range | Bob, 70000 |
| Ordered salaries | Charlie, 40000; Alice, 50000; Bob, 70000 |

Partial-index query:

```sql
SELECT order_id, customer_id, status
FROM orders
WHERE status = 'pending' AND customer_id = 101;
```

| order_id | customer_id | status |
|---:|---:|---|
| 1 | 101 | pending |

JSONB containment:

```sql
SELECT product_id, name
FROM products
WHERE attributes @> '{"color": "red"}'
ORDER BY product_id;
```

| product_id | name |
|---:|---|
| 1 | Red shirt |
| 3 | Red mug |

Range overlap uses `&&`. These ranges include their start and exclude their end, so a booking starting at 11:00 does not overlap a search ending at 11:00.

```sql
SELECT booking_id
FROM bookings
WHERE booking_period && tsrange(
    TIMESTAMP '2026-01-01 10:00',
    TIMESTAMP '2026-01-01 11:00', '[)'
)
ORDER BY booking_id;
```

| booking_id |
|---:|
| 1 |
| 3 |
