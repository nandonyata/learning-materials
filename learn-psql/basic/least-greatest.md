# LEAST and GREATEST

`LEAST` chooses the smallest of its arguments; `GREATEST` chooses the largest. PostgreSQL ignores NULL arguments unless every argument is NULL.

Source: T 2113-2240, B18. All six scalar examples and the student fixture are from the sessions.

## All Six Session Examples

| Expression | Result |
|---|---:|
| `LEAST(50, 100)` | 50 |
| `LEAST(105, 100)` | 100 |
| `GREATEST(50, 100)` | 100 |
| `GREATEST(-5, 0)` | 0 |
| `LEAST(NULL, 100)` | 100 |
| `GREATEST(NULL, 0)` | 0 |

```sql
SELECT LEAST(50, 100) AS example_1,
       LEAST(105, 100) AS example_2,
       GREATEST(50, 100) AS example_3,
       GREATEST(-5, 0) AS example_4,
       LEAST(NULL, 100) AS example_5,
       GREATEST(NULL, 0) AS example_6;
```

Expected row: `50, 100, 100, 0, 100, 0` in that column order.

## Student Scores With an Upper Cap

```sql
WITH students(student_id, name, exam_score, bonus_score) AS (
    VALUES (1, 'Alice', 85, 5),
           (2, 'Bob', 55, NULL),
           (3, 'Charlie', 95, 10),
           (4, 'David', NULL, 5),
           (5, 'Emma', 60, NULL),
           (6, 'Frank', 75, 5)
)
SELECT name,
       CASE
           WHEN exam_score IS NULL THEN NULL
           ELSE LEAST(exam_score + COALESCE(bonus_score, 0), 100)
       END AS final_score,
       CASE
           WHEN exam_score IS NULL THEN 'Incomplete'
           WHEN exam_score >= 90 THEN 'Excellent'
           WHEN exam_score >= 60 THEN 'Passed'
           ELSE 'Failed'
       END AS result
FROM students
ORDER BY final_score DESC NULLS LAST;
```

| name | final_score | result |
|---|---:|---|
| Charlie | 100 | Excellent |
| Alice | 90 | Passed |
| Frank | 80 | Passed |
| Emma | 60 | Passed |
| Bob | 55 | Failed |
| David | NULL | Incomplete |

```text
Charlie: 95 + 10 = 105 -> LEAST(105, 100) = 100
David:   missing exam -> explicit CASE -> NULL
```

## Gotchas

- Without the explicit missing-exam check, David's arithmetic is NULL and `LEAST(NULL, 100)` becomes 100. That violates the requirement.
- Only missing bonuses should become zero; missing exams must remain missing.
- Classify the original exam score, not the bonus-adjusted or capped final score.
- The PostgreSQL NULL behavior is not portable to every database system.
- `ORDER BY final_score DESC NULLS LAST` keeps incomplete exams at the bottom.

## Interview Q&A

**Q: How do I cap a score at 100?** `LEAST(score, 100)`, with an explicit NULL guard when missing scores must remain missing.

**Q: How do I prevent a known value from going below zero?** `GREATEST(value, 0)` chooses at least zero.

**Q: What if every argument is NULL?** The result is NULL.

## Related Topics

- [CASE](case.md)
- [COALESCE](coalesce.md)
- [NULL logic](null-logic.md)
- [Calculated columns](calculated-columns.md)

## Extra (not from my sessions)

### Analogy

`LEAST(score, 100)` is a ceiling that stops a score going too high. `GREATEST(value, 0)` is a floor that stops a known number going below zero. A missing measurement still needs a separate business rule.
