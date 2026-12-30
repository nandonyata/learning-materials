# Operator Precedence

Operator precedence determines how SQL groups conditions without parentheses. `AND` binds more tightly than `OR`; parentheses make the intended grouping explicit.

Sources: T 293-384, 2244-2547; B02, B19, B20. The first query reuses session employees to demonstrate the IT/Finance requirement.

## Session Requirement: IT or Finance, at Least 60000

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
SELECT name, department, salary
FROM employees
WHERE salary >= 60000
  AND (department = 'IT' OR department = 'Finance')
ORDER BY salary DESC;
```

| name | department | salary |
|---|---|---:|
| Charlie | IT | 80000 |
| Emma | IT | 72000 |
| Alice | IT | 65000 |
| Grace | IT | 60000 |

The membership alternative is the same condition:

```sql
-- WHERE fragment for the same employees query:
salary >= 60000 AND department IN ('IT', 'Finance')
```

| Written condition | Interpreted grouping |
|---|---|
| `A AND B OR C` | `(A AND B) OR C` |
| `A AND (B OR C)` | `A AND (B OR C)` |

```text
intended: salary qualifies AND (IT OR Finance)
not:      (salary qualifies AND IT) OR Finance
```

The second form would allow every Finance row, including David's salary of 55000.

## Gotchas

- `'Finance department'` does not equal the stored value `'Finance'`. Correct grouping cannot fix a wrong literal.
- `>= 60000` includes exactly 60000; `> 60000` does not.
- To retain NULL statuses while applying an amount filter, group `(status <> 'cancelled' OR status IS NULL) AND amount >= 1000`.
- The same pattern applies to excluding the Philippines while retaining NULL countries and requiring active users with emails.

## Interview Q&A

**Q: Which binds first, AND or OR?** `AND`.

**Q: When is IN clearer?** When one column may equal any value in a list. It avoids repeated equality tests and easy-to-miss `OR` grouping.

## Related Topics

- [Filtering](filtering.md)
- [NULL logic](null-logic.md)
- [Booleans](booleans.md)

## Extra (not from my sessions)

### Analogy

A building admits someone with a ticket and either a student card or staff card. Without the right grouping, the rule might accidentally admit every staff-card holder without checking for a ticket.
