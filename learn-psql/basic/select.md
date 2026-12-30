# SELECT

`SELECT` chooses the columns or expressions to return. `FROM` identifies the table supplying the rows; `WHERE`, sorting, and row limits refine the result.

Source: T 126-289, B01. Examples below use session data, not a live database result.

## Session Example

The first presentation had six employees; the repeated question added Grace. This seven-row version includes both presentations' data.

```sql
WITH employees(employee_id, name, department, salary) AS (
    VALUES (1, 'Alice', 'IT', 65000),
           (2, 'Bob', 'HR', 45000),
           (3, 'Charlie', 'IT', 80000),
           (4, 'David', 'Finance', 55000),
           (5, 'Emma', 'IT', 72000),
           (6, 'Frank', 'IT', 40000),
           (7, 'Grace', 'IT', 60000)
)
SELECT name, salary
FROM employees
WHERE department = 'IT' AND salary > 50000
ORDER BY salary DESC
LIMIT 3;
```

Expected result:

| name | salary |
|---|---:|
| Charlie | 80000 |
| Emma | 72000 |
| Alice | 65000 |

```text
employees -> keep IT and salary > 50000 -> choose name/salary
          -> highest salary first -> first three
```

## Gotchas

- Selecting only `name, salary` does not prevent filtering by `department`.
- The original answer omitted `department = 'IT'`. It happened to return the expected three rows, but did not satisfy the requirement.
- Check selected columns, every filter, sorting, and the maximum number of records independently.

## Interview Q&A

**Q: Does matching a sample result prove that a query is correct?** No. The query must encode every requirement for other valid data too.

**Q: Does SQL logically start with SELECT?** No. In this example, it starts with `FROM`, then `WHERE`.

## Related Topics

- [Filtering](filtering.md)
- [Calculated columns](calculated-columns.md)
- [Logical execution order](query-execution-order.md)

## Extra (not from my sessions)

### Analogy

Think of a spreadsheet: `FROM` opens a sheet, `WHERE` hides unwanted rows, and `SELECT` chooses which columns to show.
