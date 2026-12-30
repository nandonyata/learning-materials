# Subqueries

A subquery is a query nested inside another query. A correlated subquery references values from the outer query; a non-correlated one can be understood independently.

Source: T 3717-3884 (I07).

## Complete Employee Sample

| employee_id | name | department | salary |
|---:|---|---|---:|
| 1 | Alice | IT | 60000 |
| 2 | Bob | IT | 75000 |
| 3 | Charlie | IT | 90000 |
| 4 | David | HR | 40000 |
| 5 | Emma | HR | 60000 |
| 6 | Frank | Finance | 70000 |
| 7 | Grace | Finance | 80000 |
| 8 | Henry | Finance | NULL |

Find employees earning **strictly more than their own department's average**.

```sql
WITH employees(employee_id, name, department, salary) AS (
    VALUES (1, 'Alice', 'IT', 60000::numeric),
           (2, 'Bob', 'IT', 75000),
           (3, 'Charlie', 'IT', 90000),
           (4, 'David', 'HR', 40000),
           (5, 'Emma', 'HR', 60000),
           (6, 'Frank', 'Finance', 70000),
           (7, 'Grace', 'Finance', 80000),
           (8, 'Henry', 'Finance', NULL)
)
SELECT e.name, e.department, e.salary
FROM employees e
WHERE e.salary > (
    SELECT AVG(e2.salary)
    FROM employees e2
    WHERE e2.department = e.department
)
ORDER BY e.salary DESC;
```

| name | department | salary |
|---|---|---:|
| Charlie | IT | 90000 |
| Grace | Finance | 80000 |
| Emma | HR | 60000 |

```text
Outer row: Emma, HR, 60000
              |
              v
Inner query: average salaries WHERE department = 'HR' -> 50000
              |
              v
Compare: 60000 > 50000 -> keep Emma
```

| department | Average used for its employees |
|---|---:|
| IT | 75000 |
| HR | 50000 |
| Finance | 75000 |

`e2.department = e.department` is the correlation. Bob equals IT's average and is excluded. `AVG` ignores Henry's NULL salary; Henry's own comparison with the average is UNKNOWN and is also excluded.

## Non-correlated Comparison

An overall average is independent of the outer employee's department. It answers a different question.

```sql
WITH employees(employee_id, name, department, salary) AS (
    VALUES (1, 'Alice', 'IT', 60000::numeric),
           (2, 'Bob', 'IT', 75000),
           (3, 'Charlie', 'IT', 90000),
           (4, 'David', 'HR', 40000),
           (5, 'Emma', 'HR', 60000),
           (6, 'Frank', 'Finance', 70000),
           (7, 'Grace', 'Finance', 80000),
           (8, 'Henry', 'Finance', NULL)
)
SELECT ROUND(AVG(salary), 2) AS company_average
FROM employees;
```

| company_average |
|---:|
| 67857.14 |

The seven known salaries total 475000, so the unrounded average is `475000 / 7`, approximately `67857.142857...`. The transcript's two-decimal display is correct. Use the unrounded `AVG` inside a salary comparison; the rounding above is for display only.

## Common Mistakes

- Comparing against the company average when the question asks for the employee's own department.
- Rounding before comparison. In the source counterexample, salaries `100.40` and `100.60` average `100.50`; rounding that numeric average to `101` wrongly excludes the employee earning `100.60`.
- Adding `GROUP BY e2.department` unnecessarily. The correlation already restricts the subquery to that department; one aggregate over those rows supplies the needed scalar average.
- Using `>=` when employees exactly at the average must be excluded.
- Treating the logical per-outer-row explanation as a guarantee of how often PostgreSQL physically executes the subquery. Actual optimization depends on the plan.

## Interview Q&A

**Q: What makes this subquery correlated?** It references `e.department`, a value from the outer query.

**Q: Does AVG count a NULL salary as zero?** No. It ignores NULL inputs.

**Q: Is GROUP BY required in this scalar average subquery?** No. It already filters to the current employee's department.

## Extra (not from my sessions)

### Analogy

For each employee's card, look up the salary benchmark on that employee's department noticeboard. A company-wide benchmark would be one shared noticeboard; a correlated lookup chooses the right department's board for each card.

## Related Topics

- [CTE version of the department comparison](cte.md)
- [Aggregation](aggregation.md)
- [NOT EXISTS: another correlated subquery](anti-join.md)
