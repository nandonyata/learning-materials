# Window Functions and PARTITION BY

A window function calculates across related rows while keeping the individual rows in the result. `OVER (...)` describes the window; `PARTITION BY` optionally splits it into independent groups.

Sources: S09; T 4531-4535, 4847-4877 (I13 and window-function context).

## Is PARTITION BY Required?

No. `OVER ()` treats all input rows as one partition. `OVER (PARTITION BY department)` performs the calculation separately for each department.

Look for the words **"per"**, **"each"**, and **"within"**:

- "Top earner in each department" suggests `PARTITION BY department`.
- "Top earner in the company" does not need a department partition.
- "Running spending per customer" suggests `PARTITION BY customer_id`.

## Complete Screenshot Sample

These are S09's five employees, not the eight-employee average sample or the ten-employee ranking sample used elsewhere.

```sql
WITH employees(name, department, salary) AS (
    VALUES ('David', 'HR', 40000),
           ('Emma', 'HR', 60000),
           ('Alice', 'IT', 60000),
           ('Bob', 'IT', 90000),
           ('Charlie', 'IT', 90000)
)
SELECT name, department, salary,
       SUM(salary) OVER (PARTITION BY department) AS dept_total,
       SUM(salary) OVER () AS company_total
FROM employees
ORDER BY department, name;
```

| name | department | salary | dept_total | company_total |
|---|---|---:|---:|---:|
| David | HR | 40000 | 100000 | 340000 |
| Emma | HR | 60000 | 100000 | 340000 |
| Alice | IT | 60000 | 240000 | 340000 |
| Bob | IT | 90000 | 240000 | 340000 |
| Charlie | IT | 90000 | 240000 | 340000 |

```text
HR window: David 40000 + Emma 60000                = 100000
IT window: Alice 60000 + Bob 90000 + Charlie 90000  = 240000
Company window: all five rows                     = 340000

Each original employee row stays in the output.
```

## Difference from GROUP BY

The aggregate version below collapses the same five inputs to two department rows:

```sql
WITH employees(name, department, salary) AS (
    VALUES ('David', 'HR', 40000),
           ('Emma', 'HR', 60000),
           ('Alice', 'IT', 60000),
           ('Bob', 'IT', 90000),
           ('Charlie', 'IT', 90000)
)
SELECT department, SUM(salary) AS dept_total
FROM employees
GROUP BY department
ORDER BY department;
```

| department | dept_total |
|---|---:|
| HR | 100000 |
| IT | 240000 |

`GROUP BY` creates one row per group. A window calculation adds context to each retained detail row.

## Functions from the Sessions

| Function | Purpose |
|---|---|
| `ROW_NUMBER()` | Unique sequential row number |
| `RANK()` | Ranking with ties and gaps |
| `DENSE_RANK()` | Ranking with ties, without gaps |
| `LAG(value)` | Previous row's value in window order |
| `LEAD(value)` | Next row's value in window order |
| `SUM(value) OVER (...)` | Sum over the applicable frame |
| `AVG(value) OVER (...)` | Average over the applicable frame |

`PARTITION BY` selects the independent groups; window `ORDER BY` defines sequence; a frame specifies which rows around the current row an aggregate uses.

## Common Mistakes and Source Clarification

- Thinking `PARTITION BY` is mandatory. Without it, the rows form one partition.
- Thinking partitioning collapses employees into department rows. That is what grouped aggregation does, not this window query.
- Calling `SUM(amount) OVER ()` a running total. The crash-course summary abbreviated this too far: an empty `OVER ()` gives a whole-window total. A running total needs window ordering and a suitable cumulative frame.
- Confusing the window's ordering with the final output ordering; use an outer `ORDER BY` for presentation.
- Trying to filter a newly calculated window result in the same query level's `WHERE`; use a CTE or subquery first.

## Interview Q&A

**Q: What does OVER () mean?** Use all rows reaching the window calculation as one partition, with no window ordering specified.

**Q: What changes with PARTITION BY department?** Calculations are independent for HR and IT, but all five employee rows remain.

**Q: When do I reach for partitioning?** When the question asks for a calculation per customer, in each department, or within another group while retaining detail rows.

## Extra (not from my sessions)

### Analogy

Give every employee a copy of their department's total payroll, plus a copy of the company's total payroll. Nobody loses their own employee card. `GROUP BY` instead replaces the employee cards with one summary card per department.

### Which Rows Are Visible?

Windows operate on the rows remaining after this query level's `FROM`, `WHERE`, grouping, and `HAVING`. For example, filtering to IT before calculating `SUM(salary) OVER ()` would give 240000, not the original whole-company 340000.

## Related Topics

- [Aggregation](aggregation.md)
- [Ranking functions](ranking-functions.md)
- [LAG and LEAD](lag-lead.md)
- [Running totals](running-totals.md)
- [Window frames](window-frames.md)
