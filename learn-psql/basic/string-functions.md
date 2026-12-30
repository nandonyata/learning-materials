# String Functions

String functions transform or inspect text, such as changing case, trimming spaces, joining names, or counting characters. A transformation in `SELECT` affects the output, not the original value used by `WHERE`.

Source: T 2551-2687; B21, B22. All scalar expressions and customer data below come from the sessions.

## Session Function Reference

| Function or operator | Example | Result |
|---|---|---|
| `LOWER` | `LOWER('HELLO')` | hello |
| `UPPER` | `UPPER('hello')` | HELLO |
| `TRIM` | `TRIM(' hello ')` | hello |
| `CONCAT` | `CONCAT('John', ' ', 'Doe')` | John Doe |
| `LENGTH` | `LENGTH('hello')` | 5 |
| `LIKE` | `'ABC' LIKE 'abc'` | FALSE |
| `ILIKE` | `'ABC' ILIKE 'abc'` | TRUE |

```sql
SELECT LOWER('HELLO') AS lowercase,
       UPPER('hello') AS uppercase,
       TRIM(' hello ') AS trimmed,
       CONCAT('John', ' ', 'Doe') AS full_name,
       LENGTH('hello') AS text_length,
       'ABC' LIKE 'abc' AS same_case,
       'ABC' ILIKE 'abc' AS ignore_case;
```

Expected row, in column order: `hello`, `HELLO`, `hello`, `John Doe`, `5`, `FALSE`, `TRUE`.

## Full Names and Lowercase Gmail Output

```sql
WITH customers(customer_id, first_name, last_name, email, city) AS (
    VALUES (1, 'Alice', 'Reyes', 'Alice@GMAIL.COM', 'Manila'),
           (2, 'Bob', 'Santos', 'bob@yahoo.com', 'Manila'),
           (3, 'Charlie', 'Cruz', 'charlie@gmail.com', 'Makati'),
           (4, 'David', 'Garcia', 'David@gmail.com', 'Manila'),
           (5, 'Emma', 'Lopez', NULL, 'Manila'),
           (6, 'Frank', 'Ramos', 'FRANK@GMAIL.COM', 'Manila')
)
SELECT customer_id,
       CONCAT(first_name, ' ', last_name) AS full_name,
       LOWER(email) AS email
FROM customers
WHERE city = 'Manila' AND email ILIKE '%@gmail.com'
ORDER BY full_name ASC;
```

| customer_id | full_name | email |
|---:|---|---|
| 1 | Alice Reyes | alice@gmail.com |
| 4 | David Garcia | david@gmail.com |
| 6 | Frank Ramos | frank@gmail.com |

```text
input email       WHERE ILIKE?    SELECT LOWER(email)
Alice@GMAIL.COM    yes            alice@gmail.com
FRANK@GMAIL.COM    yes            frank@gmail.com
```

An equivalent WHERE fragment is `city = 'Manila' AND LOWER(email) LIKE '%@gmail.com'`.

## Gotchas

- The first draft stopped after the name expression, with a trailing comma before `FROM`, and had not yet added the requested email, filters, or ordering.
- The second draft used `email LIKE '%@gmail.com'`; that rejects Alice and Frank's uppercase domains. Lowercasing only the SELECT output cannot fix the filter.
- Write `LOWER(email) AS email`; without the alias, the output column is normally named `lower`, not the requested `email`.
- Use a comma between SELECT expressions, but no trailing comma before `FROM`.
- Joining text has different NULL behavior depending on the method; see [string concatenation](string-concatenation.md).

## Interview Q&A

**Q: Why use both ILIKE and LOWER?** `ILIKE` controls which source rows qualify; `LOWER` controls how selected emails are displayed.

**Q: What does LENGTH('hello') return?** Five.

**Q: How does TRIM(' hello ') change the value?** It removes the surrounding spaces, producing `hello`.

## Related Topics

- [LIKE and ILIKE](like-ilike.md)
- [String concatenation](string-concatenation.md)
- [Column aliases](column-aliases.md)
- [Query execution order](query-execution-order.md)

## Extra (not from my sessions)

### Analogy

Filtering is choosing which envelopes to open. Lowercasing the printed address on your report afterward does not change which envelopes passed the earlier selection rule.

### Default TRIM Scope

The default `TRIM` removes spaces at the edges, not spaces inside a name, and is not a general removal of every possible whitespace character. `LENGTH(text)` counts characters, not encoded bytes.
