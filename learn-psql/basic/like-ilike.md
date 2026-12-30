# LIKE and ILIKE

`LIKE` matches a text pattern using wildcards. `ILIKE` is PostgreSQL's case-insensitive version, useful when capitalization should not change which rows qualify.

Sources: T 608-714, 2551-2804; B05, B21, B22, B23. Examples and expected results below are session-derived.

## Pattern Meanings

| Pattern | Meaning |
|---|---|
| `LIKE 'A%'` | Starts with capital A |
| `LIKE '%A'` | Ends with capital A |
| `LIKE '%A%'` | Contains capital A |
| `LIKE 'A_'` | Capital A followed by exactly one character |
| `ILIKE 'A%'` | Starts with A or a, ignoring case |

`%` matches zero or more characters. `_` matches exactly one character.

## Two Newest Manila Gmail Customers

```sql
WITH customers(customer_id, name, email, city, created_at) AS (
    VALUES (1, 'Alice', 'alice@gmail.com', 'Manila', DATE '2026-01-10'),
           (2, 'Bob', 'bob@yahoo.com', 'Manila', DATE '2026-02-15'),
           (3, 'Charlie', 'charlie@gmail.com', 'Quezon City', DATE '2026-03-20'),
           (4, 'David', 'david@gmail.com', 'Manila', DATE '2026-04-12'),
           (5, 'Emma', NULL, 'Manila', DATE '2026-05-18'),
           (6, 'Frank', 'frank@gmail.com', 'Manila', DATE '2026-06-25')
)
SELECT name, email, created_at
FROM customers
WHERE city = 'Manila' AND email LIKE '%@gmail.com'
ORDER BY created_at DESC
LIMIT 2;
```

| name | email | created_at |
|---|---|---|
| Frank | frank@gmail.com | 2026-06-25 |
| David | david@gmail.com | 2026-04-12 |

```text
email suffix required: @gmail.com
user@gmail.com     -> matches
user@notgmail.com  -> does not match
```

## Case-Sensitive Versus Case-Insensitive

```sql
SELECT 'ABC' LIKE 'abc' AS case_sensitive,
       'ABC' ILIKE 'abc' AS case_insensitive;
```

| case_sensitive | case_insensitive |
|---|---|
| FALSE | TRUE |

The [mixed-case email example](string-functions.md) uses `email ILIKE '%@gmail.com'` and displays `LOWER(email) AS email`. Its equivalent filter is `LOWER(email) LIKE '%@gmail.com'`.

The [company employee example](string-concatenation.md) combines `department = 'IT'`, `first_name ILIKE 'A%'`, and `email ILIKE '%@company.com'`, sorting by last name. Its result is Andrew Cruz, anna Lim, Alice Reyes.

## Gotchas

- `'%gmail.com'` is too broad: it also matches `user@notgmail.com`. Include the `@` for the requested domain suffix.
- `LOWER(email)` in `SELECT` changes output only. It does not make a same-query `WHERE email LIKE ...` case-insensitive.
- NULL emails do not pass these pattern conditions; their comparison is UNKNOWN.
- Sorting by `full_name` and sorting by `last_name` are different requirements. Read which one the question asks for.

## Interview Q&A

**Q: What is the difference between % and _?** `%` matches any-length text, including empty text; `_` matches exactly one character.

**Q: How can I match Gmail addresses regardless of case?** Use `ILIKE '%@gmail.com'`, or lowercase the input in the filter and use a lowercase `LIKE` pattern.

## Related Topics

- [String functions](string-functions.md)
- [String concatenation](string-concatenation.md)
- [Filtering](filtering.md)
- [NULL logic](null-logic.md)

## Extra (not from my sessions)

### Analogy

A pattern is a stencil: literal letters must line up, `%` leaves a flexible gap, and `_` leaves a gap exactly one character wide. `ILIKE` ignores upper/lowercase differences when lining up letters.

### Matching Is Not Validation

A suffix pattern tests the requested suffix; it is not a complete email-address validator. Text matching also depends on database collation and locale settings, so test the relevant language rules in the target environment.
