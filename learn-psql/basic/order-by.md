# ORDER BY

`ORDER BY` sorts returned rows. `ASC` means ascending; `DESC` means descending, and additional sort keys decide the order when earlier keys tie.

Sources: T 736-980, 1093-1201, 1582-1724; B06, B07, B09, B13. Data and expected results below are session-derived.

## Salary, Then Hire Date

```sql
WITH employees(employee_id, name, department, salary, hire_date) AS (
    VALUES (1, 'Alice', 'IT', 70000, DATE '2025-01-15'),
           (2, 'Bob', 'HR', 60000, DATE '2025-02-20'),
           (3, 'Charlie', 'IT', 70000, DATE '2025-06-10'),
           (4, 'David', 'Finance', 80000, DATE '2024-04-10'),
           (5, 'Emma', 'Finance', 65000, DATE '2025-03-25'),
           (6, 'Frank', 'IT', NULL, DATE '2025-08-12')
)
SELECT name, department, salary, hire_date
FROM employees
WHERE hire_date >= DATE '2025-01-01'
  AND department <> 'HR'
  AND salary IS NOT NULL
ORDER BY salary DESC, hire_date DESC;
```

| name | department | salary | hire_date |
|---|---|---:|---|
| Charlie | IT | 70000 | 2025-06-10 |
| Alice | IT | 70000 | 2025-01-15 |
| Emma | Finance | 65000 | 2025-03-25 |

```text
salary: 70000                 65000
        Charlie -> Alice     Emma
        newer      older
```

## NULL Placement

PostgreSQL's default is `ASC NULLS LAST` and `DESC NULLS FIRST`.

| ASC default | DESC default |
|---:|---:|
| 500 | NULL |
| 1500 | 45000 |
| 2500 | 12000 |
| 12000 | 2500 |
| 45000 | 1500 |
| NULL | 500 |

To sort highest price first but keep unknown prices last, use `ORDER BY price DESC NULLS LAST`. The [COALESCE product example](coalesce.md) shows the complete query and result.

## Gotchas

- `ORDER BY salary DESC, salary` repeats the same information. It cannot break a salary tie; use `hire_date DESC` for the session requirement.
- `department <> 'HR'` uses a string literal. `"HR"` would refer to an identifier.
- The hire-date question requires `salary IS NOT NULL`, not `IS NULL`.
- Pagination with timestamp ties needs a unique final key, such as `created_at DESC, order_id DESC`.
- For a calculated-price requirement, sort by `final_price`, not the original `price`.
- Sorting alone does not implement top three: add `LIMIT 3`.

## Interview Q&A

**Q: What happens when salaries tie?** PostgreSQL compares the next sort key, here the hire date.

**Q: Does DESC put NULL last?** Not by default in PostgreSQL. Specify `NULLS LAST` explicitly.

## Related Topics

- [LIMIT and OFFSET](limit-offset.md)
- [NULL logic](null-logic.md)
- [Calculated columns](calculated-columns.md)
- [COALESCE](coalesce.md)

## Extra (not from my sessions)

### Analogy

Sort a stack of job applications by score. If two scores match, compare application dates. If both match and their exact order matters, compare a unique application number.

### No Implicit Ordering

Without `ORDER BY`, a query does not guarantee a row order. A unique last key fixes ties for a given dataset, but does not freeze data across separate page requests.
