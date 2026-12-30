# Common Table Expressions

A Common Table Expression (CTE) names a query result with `WITH name AS (...)` so the rest of the statement can reference it like a table. It lets a multi-stage query describe its intermediate results clearly.

Source: T 3888-4042 (I08).

## Sample Data and Query

The full eight-employee sample is included below. The source schema has an employee primary key, a non-NULL department, and a nullable numeric salary.

Calculate department averages, join them to employees, then return employees strictly above their own average with the salary difference.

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
), department_avg AS (
    SELECT department, AVG(salary) AS avg_salary
    FROM employees
    GROUP BY department
)
SELECT e.name, e.department, e.salary, da.avg_salary,
       e.salary - da.avg_salary AS salary_difference
FROM employees e
JOIN department_avg da ON e.department = da.department
WHERE e.salary > da.avg_salary
ORDER BY salary_difference DESC;
```

| name | department | salary | avg_salary | salary_difference |
|---|---|---:|---:|---:|
| Charlie | IT | 90000 | 75000 | 15000 |
| Emma | HR | 60000 | 50000 | 10000 |
| Grace | Finance | 80000 | 75000 | 5000 |

Numeric results are shown without insignificant trailing decimal zeros.

## Three Stages

```text
1. GROUP BY department -> department_avg
                  |
2. JOIN employees to their department's average
                  |
3. WHERE salary > avg_salary, then calculate salary_difference
```

**Stage 1: `department_avg`**

| department | avg_salary |
|---|---:|
| Finance | 75000 |
| HR | 50000 |
| IT | 75000 |

**Stage 2: joined rows**

| name | salary | avg_salary |
|---|---:|---:|
| Alice | 60000 | 75000 |
| Bob | 75000 | 75000 |
| Charlie | 90000 | 75000 |
| David | 40000 | 50000 |
| Emma | 60000 | 50000 |
| Frank | 70000 | 75000 |
| Grace | 80000 | 75000 |
| Henry | NULL | 75000 |

**Stage 3:** Charlie, Emma, and Grace remain. Sorting by the **difference** puts Emma ahead of Grace even though Grace's salary is higher.

## CTE vs. Correlated Subquery

| Feature | CTE approach here | Correlated subquery approach |
|---|---|---|
| Readability | Named stages help complex queries | Concise for a simple comparison |
| Reference | Can reference the named result multiple times in the statement | Embedded in its expression |
| Syntax | `WITH department_avg AS (...)` | Nested `SELECT` referencing the outer row |
| Performance | Depends on the plan | Depends on the plan |

A CTE is **not automatically faster**. Modern PostgreSQL may inline eligible CTEs during optimization; the written stages explain the logic, not mandatory physical execution steps.

## Common Mistakes

- Forgetting to group department averages, producing one company average instead.
- Joining without the department condition, pairing employees with unrelated averages.
- Rounding the average before deciding who earns above it.
- Using `>=` instead of strict `>` and retaining Bob, who earns exactly the IT average.
- Sorting by salary instead of the required `salary_difference`.

## Interview Q&A

**Q: Why use the CTE here?** It gives the department-average step a name and makes the join, comparison, and difference easy to follow.

**Q: Is the CTE necessarily materialized or faster?** No. Eligible CTEs may be inlined; compare actual execution plans rather than assuming a speed advantage.

**Q: Why is Henry absent?** `AVG` ignores his NULL input, and `NULL > avg_salary` is UNKNOWN rather than TRUE.

## Extra (not from my sessions)

### Analogy

Make a small reference sheet with each department's average, then attach the relevant figure to each employee's card. `department_avg` is the name on that reference sheet, not a new permanent filing cabinet.

### Scope

A CTE belongs to its one SQL statement. It is not a persistent table or a session-wide temporary table; a following statement must define it again if needed.

## Related Topics

- [Correlated subquery version](subqueries.md)
- [Aggregation](aggregation.md)
- [Pre-aggregate before joining](join-fan-out.md)
- [Filter window rankings with a CTE](ranking-functions.md)
