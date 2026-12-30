# Ranking Functions

Ranking window functions assign positions within an ordered set without collapsing the original rows. Choose `ROW_NUMBER`, `RANK`, or `DENSE_RANK` according to how ties should behave.

Source: T 4404-4535, 4847-4855 (I12).

## How Ties Work

| Salary in one department | ROW_NUMBER | RANK | DENSE_RANK |
|---:|---:|---:|---:|
| 90000 | 1 | 1 | 1 |
| 80000 | 2 | 2 | 2 |
| 80000 | 3 | 2 | 2 |
| 70000 | 4 | 4 | 3 |

| Function | Tied values share a rank? | Gaps after ties? |
|---|---|---|
| `ROW_NUMBER()` | No; each row has a unique number | No |
| `RANK()` | Yes | Yes |
| `DENSE_RANK()` | Yes | No |

## Complete Ten-employee Sample

The question asks for the **top two distinct salary levels in each department**, not exactly two people per department.

| employee_id | name | department | salary |
|---:|---|---|---:|
| 1 | Alice | IT | 90000 |
| 2 | Bob | IT | 80000 |
| 3 | Charlie | IT | 80000 |
| 4 | David | IT | 70000 |
| 5 | Emma | Finance | 85000 |
| 6 | Frank | Finance | 85000 |
| 7 | Grace | Finance | 75000 |
| 8 | Henry | Finance | 60000 |
| 9 | Isabel | HR | 65000 |
| 10 | Jack | HR | 55000 |

## Query and Result

```sql
WITH employees(employee_id, name, department, salary) AS (
    VALUES (1, 'Alice', 'IT', 90000),
           (2, 'Bob', 'IT', 80000),
           (3, 'Charlie', 'IT', 80000),
           (4, 'David', 'IT', 70000),
           (5, 'Emma', 'Finance', 85000),
           (6, 'Frank', 'Finance', 85000),
           (7, 'Grace', 'Finance', 75000),
           (8, 'Henry', 'Finance', 60000),
           (9, 'Isabel', 'HR', 65000),
           (10, 'Jack', 'HR', 55000)
), ranked AS (
    SELECT employee_id, name, department, salary,
           DENSE_RANK() OVER (
               PARTITION BY department
               ORDER BY salary DESC
           ) AS salary_rank
    FROM employees
    WHERE salary IS NOT NULL
)
SELECT name, department, salary, salary_rank
FROM ranked
WHERE salary_rank IN (1, 2)
ORDER BY department, salary_rank, employee_id;
```

| name | department | salary | salary_rank |
|---|---|---:|---:|
| Emma | Finance | 85000 | 1 |
| Frank | Finance | 85000 | 1 |
| Grace | Finance | 75000 | 2 |
| Isabel | HR | 65000 | 1 |
| Jack | HR | 55000 | 2 |
| Alice | IT | 90000 | 1 |
| Bob | IT | 80000 | 2 |
| Charlie | IT | 80000 | 2 |

`PARTITION BY department` restarts the ranks for each department. `ORDER BY salary DESC` defines salary levels. The CTE lets the outer query filter the calculated rank: a window result cannot be filtered in the same query level's `WHERE`.

The source's ten rows contain no NULL salaries. The source also recommends the included `WHERE salary IS NOT NULL` guard if unknown salaries should not qualify in production; it does not change this sample's result.

## Common Mistakes

- Using `ROW_NUMBER() <= 2` and losing employees tied at a qualifying salary level.
- Using `RANK() <= 2` when the requirement is two **distinct levels**. In Finance, two employees share rank 1, so the next salary gets rank 3 and would be wrongly excluded.

## Interview Q&A

**Q: Which function gives 1, 2, 2, 3?** `DENSE_RANK`.

**Q: Which gives 1, 2, 2, 4?** `RANK`.

**Q: Why use a CTE?** Calculate the ranks first, then filter them at the outer query level.

**Q: Can top two salary levels return three employees?** Yes. Tied employees share the same qualifying level.

## Extra (not from my sessions)

### Analogy

Think of salary shelves. `DENSE_RANK` labels occupied shelves 1, 2, 3, even if two people stand on shelf 2. `RANK` behaves like competition places, leaving a gap after a tie. `ROW_NUMBER` hands out a different numbered ticket to every person.

### Deterministic Row Numbers

If the task instead asks for exactly two employees per department, a unique tie-breaker can make `ROW_NUMBER` deterministic. This is a different requirement from the source's top-two-levels task.

The expression would be `ROW_NUMBER() OVER (PARTITION BY department ORDER BY salary DESC, employee_id)`, followed by filtering its result in an outer query.

Do not add that ID to the source query's `DENSE_RANK` ordering: it would break salary ties because peers must tie on all window ordering expressions. Keep the ID in the final output ordering instead. A window's ordering defines the calculation, not a guaranteed presentation order; the outer `ORDER BY` controls the displayed rows.

## Related Topics

- [Window functions](window-functions.md)
- [CTEs](cte.md)
- [Window frames and peers](window-frames.md)
