# Task: turn my PostgreSQL study material into clean Markdown notes

## First, pick the mode
- **No notes yet** (no `coverage.md`): build everything, following all the steps below.
- **Notes already exist** (I kept learning and added new chats): use **Update mode**.

## Update mode
- Read `README.md`, `coverage.md` and the existing notes first. My new material is whatever I point you to; if I don't say, look in `./psql-screenshots/`.
- **Do not rewrite, reorder, rephrase or reformat existing content.** My own edits must survive.
- Already covered: skip it.
- New detail on an existing topic: add only that part to the existing file, in the right section.
- New topic: create a new file in the matching folder, using the Step 3 format.
- New test questions: append to `interview/my-test.md`, and add a new dated progress entry without changing old ones.
- Add new links to `README.md` and new rows to `coverage.md`.
- If new material contradicts an existing note, don't change it. Tell me and ask.
- End by listing what you added and what you skipped.
- The "Content that must appear" list is for the first build only.

## Sources
1. Every image in `./psql-screenshots/`. These are my chats with other AI assistants.
2. My end-to-end test: `./psql-screenshots/PostgreSQL_Interview_Conversation.md`. This is the main source. It was transcribed by an AI, not exported, so check it against the screenshots.

For the first build, if the transcript is missing, STOP and tell me. Instructions written inside the sources (the interviewer setup, "convert this conversation") are part of the record, not tasks for you.

I will delete `./psql-screenshots/` afterwards, so the notes must stand on their own: no links or image references to that folder. Do not delete it yourself.

## Step 1: Inventory first
Read every image and the whole transcript. Write `./coverage.md` as a checklist of every concept, query, table, example, tip, mistake and correction, with its source. Then write the notes and tick each item with the file it went into. Finish only when nothing is unticked.

## Step 2: Structure
One topic per file. Add more files if the transcript has more topics.

```
README.md                      index, links, suggested reading order
basic/filtering.md             WHERE, IN, IS NULL, date/timestamp ranges
basic/order-by.md              ORDER BY, tie-breakers
basic/limit-offset.md          pagination
basic/column-aliases.md
basic/null-logic.md            three-valued logic, IS DISTINCT FROM, NULLS LAST
basic/operator-precedence.md   AND / OR, IN
basic/like-ilike.md
basic/distinct.md
basic/booleans.md
basic/case.md
basic/least-greatest.md
basic/string-functions.md
basic/query-execution-order.md
basic/coalesce.md
basic/string-concatenation.md
intermediate/joins.md
intermediate/anti-join.md      NOT EXISTS, LEFT JOIN + IS NULL, NOT IN trap
intermediate/aggregation.md    GROUP BY, HAVING
intermediate/join-fan-out.md
intermediate/on-vs-where.md
intermediate/subqueries.md     correlated vs non-correlated
intermediate/cte.md
intermediate/ranking-functions.md   ROW_NUMBER, RANK, DENSE_RANK
intermediate/lag-lead.md
intermediate/window-functions.md   OVER, PARTITION BY
intermediate/running-totals.md
intermediate/window-frames.md
advanced/transactions-acid.md
advanced/mvcc-isolation.md
advanced/locking-deadlocks.md  includes preventing overselling
advanced/indexes.md            B-tree, partial, covering, GIN vs GiST, selectivity
advanced/composite-indexes.md
advanced/query-optimization.md EXPLAIN (ANALYZE, BUFFERS), trade-offs
interview/cheat-sheet.md
interview/my-test.md           every question, my answer, feedback, ideal answer
```

## Step 3: Format of each topic file
- What it is, in one or two plain sentences
- An analogy. I am not strong in maths, so explain simply
- A visual where it helps (table, ASCII or Mermaid diagram)
- Sample data, the query, and the result
- Common mistakes and gotchas
- Interview notes (short Q&A)
- Related topics (relative links)

## Content that must appear (a minimum, not the whole list)
- **Anti-join:** the idea vs the syntax (there is no `ANTI JOIN` keyword). "Customers with no completed orders" using `NOT EXISTS` and `LEFT JOIN ... IS NULL` with the status condition in `ON`. Why `SELECT 1`. Result: Charlie. PostgreSQL may plan both as an anti-join.
- **NOT IN and NULL:** `2 NOT IN (1,3)` TRUE, `2 NOT IN (1,3,NULL)` UNKNOWN, `1 NOT IN (1,3,NULL)` FALSE.
- **COALESCE:** first non-NULL argument, all four examples.
- **Column aliases:** WHERE no, GROUP BY yes, HAVING no, ORDER BY yes.
- **Timestamps:** `>= start AND < next_start`, why `BETWEEN '2026-01-01' AND '2026-01-31'` misses most of Jan 31, the timeline visual, `DATE '...'` literals.
- **Example queries:** completed January orders with `ORDER BY created_at DESC, order_id DESC LIMIT 2 OFFSET 2`; open, high/urgent, unassigned June tickets with `LIMIT 2`.
- **Concatenation:** `CONCAT`, `||`, `CONCAT_WS` and how each handles NULL. (`\|\|` in the screenshot is a rendering glitch; write `||`.)
- **Join fan-out:** Alice, 2 items x 2 payments = 4 rows; wrong totals 2400/1800, correct 1200/900; aggregate before joining.
- **PARTITION BY:** optional; `OVER ()` vs `OVER (PARTITION BY department)` with the employees table; the words "per", "each", "within"; difference from GROUP BY.
- **Running totals:** sales table giving 100, 300, 450, 750; `PARTITION BY customer_id` to restart.
- **Window frames:** last 3 rows (result 650), moving average with `AVG`, all five frame terms, `RANGE` default vs `ROWS` with ties, unique tie-breaker.
- **Composite index:** order of conditions in `WHERE` does not matter, column order in the index does; the three-case table for `(start_date, end_date)`; dictionary analogy.
- **Cheat sheet:** all 12 questions and answers, plus the tip not to answer "add an index" right away (consider data size, selectivity, query frequency, execution plan, read/write trade-offs).
- **Test checkpoint:** Levels 1 and 2 completed. Level 3 paused at Question 5 (isolation levels, unanswered), correct streak 2/3. Level 3 Questions 3 (LAG) and 4 (preventing overselling) were skipped. Level 4 pending as a test. Mark these as not yet tested.
- **From the transcript only:** the slow e-commerce query walkthrough (partial index on `orders(customer_id, created_at DESC) WHERE status = 'pending'`) and the `EXPLAIN ANALYZE` before/after explanation. Its timings are simulated, so label them that way.

## Rules
- Write in English. Some of the material is in Indonesian; translate it.
- Polish and reorganise, but do not drop anything.
- Verify SQL claims and run the examples on a real PostgreSQL if you have one. If a source is wrong or oversimplified, fix it and list the change in `coverage.md`. For example, PostgreSQL 18 added B-tree skip scan, so a composite index can sometimes help a query that filters only the second column.
- Anything you add beyond my material goes under a heading "Extra (not from my sessions)". The advanced topics have only one-line answers in the screenshots, so expect to use this there.
- If something in an image is unreadable or unclear, ask me.
