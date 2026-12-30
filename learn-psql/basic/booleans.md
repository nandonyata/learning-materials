# Boolean Columns

A PostgreSQL boolean column can contain TRUE, FALSE, or NULL. A `WHERE` condition keeps only TRUE, so unknown boolean values are not automatically treated as active or inactive.

Sources: T 2380-2547, 2913-2969; B20, B25. The active-user example and unanswered review fixture are from the sessions.

## Boolean Filter Forms

| WHERE form | Rows selected |
|---|---|
| `WHERE is_active = TRUE` | TRUE |
| `WHERE is_active IS TRUE` | TRUE |
| `WHERE is_active` | TRUE |
| `WHERE NOT is_active` | FALSE |
| `WHERE is_active IS NULL` | NULL |

The first three select the same rows when used individually in `WHERE`. SQL keywords and boolean literals are case-insensitive, so `true` is valid too.

## Active Users Outside the Philippines, Including Unknown Countries

```sql
WITH users(user_id, username, email, country, is_active, created_at) AS (
    VALUES (1, 'Alice', 'a@gmail.com', 'Philippines', TRUE, DATE '2026-01-10'),
           (2, 'Bob', 'b@gmail.com', 'Japan', TRUE, DATE '2026-02-15'),
           (3, 'Charlie', 'c@gmail.com', NULL, TRUE, DATE '2026-03-20'),
           (4, 'David', NULL, 'Korea', TRUE, DATE '2026-04-12'),
           (5, 'Emma', 'e@gmail.com', 'Japan', FALSE, DATE '2026-05-18'),
           (6, 'Frank', 'f@gmail.com', 'Korea', TRUE, DATE '2026-06-25'),
           (7, 'Grace', 'g@gmail.com', NULL, TRUE, DATE '2026-07-01')
)
SELECT user_id, username, email, country
FROM users
WHERE is_active
  AND country IS DISTINCT FROM 'Philippines'
  AND email IS NOT NULL
ORDER BY created_at DESC
LIMIT 3;
```

| user_id | username | email | country |
|---:|---|---|---|
| 7 | Grace | g@gmail.com | NULL |
| 6 | Frank | f@gmail.com | Korea |
| 3 | Charlie | c@gmail.com | NULL |

The submitted, also correct, WHERE form was:

```sql
is_active = true
AND (country != 'Philippines' OR country IS NULL)
AND email IS NOT NULL
```

## Unanswered Fundamentals Review

Question 23 supplied these employees:

| employee_id | name | department | salary | is_active |
|---:|---|---|---:|---|
| 1 | Alice | IT | 70000 | TRUE |
| 2 | Bob | HR | 80000 | TRUE |
| 3 | Charlie | Finance | 85000 | TRUE |
| 4 | David | IT | NULL | TRUE |
| 5 | Emma | Finance | 90000 | FALSE |
| 6 | Frank | IT | 70000 | TRUE |
| 7 | Grace | Finance | 60000 | TRUE |

Requirements: active only, IT or Finance, salary at least 60000, return `employee_id`, `name`, `salary`, sort salary descending then employee ID ascending, top three. The source's expected result is Charlie 3 / 85000, Alice 1 / 70000, Frank 6 / 70000.

The user requested advancement instead of answering. This question was **not tested**; the solution below is added study material, not a historical user answer.

## Gotchas

- `country != 'Philippines'` alone discards NULL countries. Use `IS DISTINCT FROM`, or the grouped `OR country IS NULL` alternative.
- David in the user example is active and outside the Philippines, but has no email, so he must be excluded.
- `NOT is_active` selects FALSE, not NULL.
- The earlier resubmission of the cancelled-order query corrected Question 18; it was not an answer to the active-user question or new streak credit.

## Interview Q&A

**Q: Is WHERE is_active valid SQL?** Yes. A boolean column can be used directly as a condition.

**Q: How can I retain unknown countries while excluding the Philippines?** Use `country IS DISTINCT FROM 'Philippines'`, or the grouped inequality plus `OR country IS NULL` form.

## Related Topics

- [NULL logic](null-logic.md)
- [Operator precedence](operator-precedence.md)
- [Filtering](filtering.md)

## Extra (not from my sessions)

### Analogy

A status form has three possibilities: the active box is checked, it is explicitly unchecked, or nobody has answered yet. "Not answered" is not proof that the person is inactive.

### Same Selected Rows, Different Expression Values

The first three active-user forms select the same rows in `WHERE`, but are not identical expressions for NULL input. `IS TRUE` is FALSE for NULL, while `= TRUE` and the bare column are UNKNOWN/NULL.

### Supplementary Review Solution

```sql
WITH employees(employee_id, name, department, salary, is_active) AS (
    VALUES (1, 'Alice', 'IT', 70000, TRUE),
           (2, 'Bob', 'HR', 80000, TRUE),
           (3, 'Charlie', 'Finance', 85000, TRUE),
           (4, 'David', 'IT', NULL, TRUE),
           (5, 'Emma', 'Finance', 90000, FALSE),
           (6, 'Frank', 'IT', 70000, TRUE),
           (7, 'Grace', 'Finance', 60000, TRUE)
)
SELECT employee_id, name, salary
FROM employees
WHERE is_active
  AND department IN ('IT', 'Finance')
  AND salary >= 60000
ORDER BY salary DESC, employee_id ASC
LIMIT 3;
```

| employee_id | name | salary |
|---:|---|---:|
| 3 | Charlie | 85000 |
| 1 | Alice | 70000 |
| 6 | Frank | 70000 |
