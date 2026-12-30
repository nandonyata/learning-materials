# String Concatenation

Concatenation combines text into one value. PostgreSQL offers `CONCAT`, the `||` operator, and `CONCAT_WS`; their NULL handling is different.

Sources: T 2691-2909; B23, B24; S05. Fixtures, queries, and expected results below are session-derived. The source's escaped operator was a rendering artifact; executable SQL uses `||`.

## Three Methods and NULL Behavior

```sql
-- Three ways to build a full name:
CONCAT(first_name, ' ', last_name)
first_name || ' ' || last_name
CONCAT_WS(' ', first_name, last_name)
```

These are expression fragments. `CONCAT_WS` means concatenate with separator.

```sql
SELECT CONCAT('John', ' ', NULL) AS concat_result,
       'John' || ' ' || NULL AS operator_result,
       CONCAT_WS(' ', 'John', NULL) AS with_separator_result;
```

```text
concat_result          = 'John '  (trailing space retained)
operator_result        = NULL
with_separator_result  = 'John'   (no trailing space)
```

`CONCAT` ignores NULL arguments but retains literal spaces you supply. `||` propagates NULL. `CONCAT_WS` skips NULL value arguments and inserts the separator only between remaining values.

## IT Employees Starting With A

```sql
WITH employees(employee_id, first_name, last_name, email, department) AS (
    VALUES (1, 'Alice', 'Reyes', 'ALICE@company.com', 'IT'),
           (2, 'Bob', 'Santos', 'bob@company.com', 'HR'),
           (3, 'Andrew', 'Cruz', 'andrew@COMPANY.COM', 'IT'),
           (4, 'Angela', 'Garcia', 'angela@gmail.com', 'IT'),
           (5, 'Adam', 'Lopez', NULL, 'IT'),
           (6, 'Frank', 'Ramos', 'frank@company.com', 'IT'),
           (7, 'anna', 'Lim', 'ANNA@COMPANY.COM', 'IT')
)
SELECT employee_id,
       CONCAT(first_name, ' ', last_name) AS full_name,
       LOWER(email) AS email
FROM employees
WHERE department = 'IT'
  AND first_name ILIKE 'A%'
  AND email ILIKE '%@company.com'
ORDER BY last_name ASC;
```

| employee_id | full_name | email |
|---:|---|---|
| 3 | Andrew Cruz | andrew@company.com |
| 7 | anna Lim | anna@company.com |
| 1 | Alice Reyes | alice@company.com |

Both patterns are case-insensitive. The result is ordered by last name, not the newly constructed full name.

## Optional Middle Names and Phone Fallbacks

```sql
WITH users(user_id, first_name, middle_name, last_name, phone_number, is_active) AS (
    VALUES (1, 'Alice', 'Marie', 'Reyes', '09171234567', TRUE),
           (2, 'Bob', NULL, 'Santos', NULL, TRUE),
           (3, 'Charlie', 'James', 'Cruz', '09281234567', FALSE),
           (4, 'David', NULL, 'Garcia', '09391234567', TRUE),
           (5, 'Emma', 'Rose', 'Lopez', NULL, TRUE)
)
SELECT user_id,
       CONCAT_WS(' ', first_name, middle_name, last_name) AS full_name,
       COALESCE(phone_number, 'Not provided') AS phone_number
FROM users
WHERE is_active IS TRUE
ORDER BY last_name ASC;
```

| user_id | full_name | phone_number |
|---:|---|---|
| 4 | David Garcia | 09391234567 |
| 5 | Emma Rose Lopez | Not provided |
| 1 | Alice Marie Reyes | 09171234567 |
| 2 | Bob Santos | Not provided |

```text
David + NULL + Garcia
CONCAT_WS(' ', ...) -> David Garcia
                     one separator, not two
```

## Gotchas

- The optional-middle-name answer omitted the comma after `user_id`; the logic was right but the SQL had a syntax error.
- `CONCAT(first_name, ' ', middle_name, ' ', last_name)` leaves two spaces when the middle name is NULL. `CONCAT_WS` avoids that issue for NULL fields.
- Do not expect `||` to ignore NULL like `CONCAT` does.
- The session's user schema also listed `created_at`, but the provided data and this question do not use it.

## Interview Q&A

**Q: Which method suits optional name parts?** `CONCAT_WS(' ', ...)`, because NULL value arguments are skipped without leaving their separators behind.

**Q: What does 'John' concatenated with NULL using || return?** NULL.

**Q: Does CONCAT remove supplied spaces when a name is NULL?** No. It skips NULL arguments, not literal spaces.

## Related Topics

- [String functions](string-functions.md)
- [LIKE and ILIKE](like-ilike.md)
- [COALESCE](coalesce.md)
- [Booleans](booleans.md)

## Extra (not from my sessions)

### Analogy

`CONCAT` tapes together all available pieces, including any separate space pieces. `||` stops with an unknown result if a required piece is missing. `CONCAT_WS` lays out the available pieces first, then places spaces between them.

### Empty Strings and Separators

Empty text is not NULL: `CONCAT_WS` does not skip empty strings, so empty middle names can still create extra spaces. Its NULL-skipping rule applies to value arguments; a NULL separator makes the result NULL.

### Phone Number Types

Keep phone numbers as text so leading zeros survive, as in the session's `VARCHAR` schema. They are identifiers to display, not numbers to add or divide.
