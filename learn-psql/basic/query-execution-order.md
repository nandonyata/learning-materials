# Logical Query Execution Order

SQL's written clause order is not its logical processing order. The logical sequence explains which rows and names are available at each stage; PostgreSQL's physical execution plan can differ.

Sources: T 277-289, 3695-3713; B26. The example below uses the first basic question's data and ideal answer.

## Session Processing Sequence

```text
FROM / JOIN / ON   retrieve and combine tables
       |
WHERE              filter individual rows
       |
GROUP BY           group the remaining rows
       |
HAVING             filter aggregated groups
       |
SELECT             produce output columns
       |
DISTINCT           remove duplicate output rows
       |
ORDER BY           sort results
       |
LIMIT / OFFSET     restrict returned records
```

For a simple query without grouping or duplicates, the session first taught the shorter sequence: `FROM -> WHERE -> SELECT -> ORDER BY -> LIMIT`.

## Session Example

```sql
WITH employees(name, department, salary) AS (
    VALUES ('Alice', 'IT', 65000),
           ('Bob', 'HR', 45000),
           ('Charlie', 'IT', 80000),
           ('David', 'Finance', 55000),
           ('Emma', 'IT', 72000),
           ('Frank', 'IT', 40000),
           ('Grace', 'IT', 60000)
)
SELECT name, salary
FROM employees
WHERE department = 'IT' AND salary > 50000
ORDER BY salary DESC
LIMIT 3;
```

| name | salary |
|---|---:|
| Charlie | 80000 |
| Emma | 72000 |
| Alice | 65000 |

| Stage | What it means in this query |
|---|---|
| FROM | Start with employees |
| WHERE | Keep Alice, Charlie, Emma, Grace |
| SELECT | Produce name and salary |
| ORDER BY | Charlie, Emma, Alice, Grace |
| LIMIT | Return Charlie, Emma, Alice |

## Gotchas

- Do not take the diagram as a literal description of the database's runtime operators. An optimizer may use indexes, push filters, or choose different join strategies.
- Filtering out a department is not the same as selecting fewer columns. The original answer missed the IT filter despite matching the small sample result.
- `WHERE` filters rows; `HAVING` filters groups after aggregation.
- Alias support follows PostgreSQL's clause rules, not just a simplistic "the alias comes later" explanation. `GROUP BY` can use an output alias, while `WHERE` and `HAVING` cannot; `ORDER BY` can.
- Pagination applies to the filtered, ordered result, not the input table's row positions.

## Interview Q&A

**Q: Does SELECT logically run first because it is written first?** No. Input tables and row filtering come first in the session's logical model.

**Q: Is the logical order the execution plan?** No. A plan describes the physical strategy PostgreSQL chooses to produce the required result.

**Q: Where is duplicate elimination?** `DISTINCT` applies to the selected output before the final ordering and row restriction.

## Related Topics

- [SELECT](select.md)
- [Column aliases](column-aliases.md)
- [DISTINCT](distinct.md)
- [LIMIT and OFFSET](limit-offset.md)
- [Aggregation](../intermediate/aggregation.md)
- [Window functions](../intermediate/window-functions.md)

## Extra (not from my sessions)

### Analogy

A restaurant menu describes the dish first, but the kitchen must gather ingredients and discard unsuitable ones before plating. The menu's order and the cook's physical workflow are different things.

### Window Functions

The source diagram is a basic clause model, not an exhaustive SQL-language specification. Window calculations occur after row filtering, grouping, and `HAVING`, before final duplicate elimination and ordering. To filter on a window result, expose it through a subquery or CTE first.
