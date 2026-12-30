# Source Coverage

First-build inventory, created 2026-12-30 before writing the notes and completed on the same date. All **70 inventory rows** are accounted for as retained teaching material or explicitly excluded personal test history. Each row tracks source material, not newly invented lessons. Source identifiers below are plain provenance labels, not links or dependencies. The finished notes do not need the original source files.

## Approved Scope Change

On **2026-12-30**, the user requested removal of the personal interview-test record because it was no longer needed. This overrides the original request to preserve the complete interview record and original answers. That history is intentionally omitted, not relocated or reconstructed. Teaching examples, relevant mistakes and corrections, and the cheat-sheet checkpoint remain; descriptions of drafts or feedback below identify teaching context, not a claim that every personal attempt or evaluation is retained.

## Source Register

T = PostgreSQL_Interview_Conversation.md, 5,626 lines, read in full. Line ranges below refer to this transcription, not a verified platform export. All 13 supplied images were visually read and compared with overlapping transcript passages.

| ID | Screenshot timestamp | Material |
|---|---|---|
| S01 | 2026-12-29 10.54.47 | Four COALESCE expressions |
| S02 | 2026-12-29 11.02.01 | Alias clause support |
| S03 | 2026-12-29 12.03.26 | January pagination and timestamp timeline |
| S04 | 2026-12-29 12.11.55 | June tickets and DATE literals |
| S05 | 2026-12-29 12.45.45 | Concatenation and NULL |
| S06 | 2026-12-29 19.26.39 | Anti-join explanation, Charlie example |
| S07 | 2026-12-29 19.36.28 | NOT IN truth values and anti-join alternatives |
| S08 | 2026-12-29 20.14.44 | Fan-out, four rows, incorrect/correct totals |
| S09 | 2026-12-29 23.31.28 | Optional PARTITION BY, department/company totals |
| S10 | 2026-12-29 23.43.26 | Four sales and running totals; frame query starts |
| S11 | 2026-12-29 23.43.38 | Frame query continuation, moving average, ties |
| S12 | 2026-12-30 08.45.00 | Composite date index, WHERE order, dictionary analogy |
| S13 | 2026-12-30 10.26.55 | Twelve cheat-sheet answers, tip, checkpoint |

## Inventory

Each checked row identifies the actual destination files containing its retained teaching material and any needed correction. Four non-checklist entries are explicitly excluded at the user's request. There are no pending items. Paths are relative to this directory; the [reading-order index](README.md) links every topic.

### Basic Concepts and Examples

- [x] B01 T 126-289: SELECT, table/column selection, IT salary filter, DESC, top three, missing department despite coincidentally correct sample output -> basic/select.md; basic/filtering.md.
- [x] B02 T 293-384: IT/Finance >=60000, exact stored string, parentheses, AND before OR, IN alternative -> basic/operator-precedence.md.
- [x] B03 T 388-495: manager sample, = NULL error, IS NULL, missing name sort, six truth-value examples, WHERE keeps TRUE only -> basic/null-logic.md.
- [x] B04 T 499-604: six products, Electronics, inclusive price BETWEEN, zero vs NULL discounts, condition comparison table -> basic/filtering.md.
- [x] B05 T 608-714: six Manila customers, Gmail suffix requires @, wildcards %, _, LIKE/ILIKE -> basic/like-ilike.md.
- [x] B06 T 736-876: hire-date employees, single quotes vs identifiers, !=/<>, salary IS NOT NULL, hire-date tie-breaker -> basic/order-by.md; basic/filtering.md.
- [x] B07 T 880-980: non-cancelled >=3000 orders, top three, missing LIMIT, redundant IS NOT NULL -> basic/limit-offset.md.
- [x] B08 T 984-1089: seven employees, unique non-NULL cities, DISTINCT combinations and five-row city/department output -> basic/distinct.md.
- [x] B09 T 1093-1201 + S01: six products, stock fallback, preserve price NULL, ASC/DESC NULL defaults, four COALESCE expressions -> basic/coalesce.md; basic/null-logic.md.
- [x] B10 T 1205-1315 + S02: discount calculation, decimal division, ROUND numeric, sort computed price, Product A/B counterexample, alias WHERE/GROUP BY/HAVING/ORDER BY table -> basic/column-aliases.md; basic/calculated-columns.md.
- [x] B11 T 1319-1464: salary CASE, complete comparisons, END and alias, first-match simplification, NULL Unknown -> basic/case.md.
- [x] B12 T 1468-1578: six shipping orders, 3000/1000 boundaries, missing ELSE yields NULL, fee/amount sorting -> basic/case.md.
- [x] B13 T 1582-1724 + S03: seven January orders, midnight equality bug, missing status, half-open month, BETWEEN pitfall, timeline, second page David/Charlie -> basic/date-ranges.md; basic/filtering.md; basic/limit-offset.md.
- [x] B14 T 1706-1724: offset formula, page size 2/3/5, ten-record pagination illustration -> basic/limit-offset.md.
- [x] B15 T 1728-1851: seven March payments, unquoted date subtraction, wrong upper-bound operand, missing >=1000, verified page-two output 104/102 -> basic/filtering.md.
- [x] B16 T 1855-1965 + S04: seven June tickets, open/high-or-urgent/unassigned, DATE literals, result 5/2, optional unique tie-breaker -> basic/filtering.md.
- [x] B17 T 1969-2109: catalog final prices and stock categories, missing zero case, round final rather than intermediate discount, 99.95 example -> basic/calculated-columns.md; basic/case.md.
- [x] B18 T 2113-2240: six students, cap final score, preserve missing exam, classify original score, all six LEAST/GREATEST examples and PostgreSQL NULL behavior -> basic/least-greatest.md.
- [x] B19 T 2244-2376: seven nullable-status orders, inequality loses NULL, actual two rows, OR IS NULL alternative, IS DISTINCT FROM truth table/equality counterpart -> basic/null-logic.md.
- [x] B20 T 2380-2547: active users, exclude Philippines but retain NULL, non-NULL emails, corrected prior answer not new streak credit, boolean forms -> basic/booleans.md.
- [x] B21 T 2551-2687: six mixed-case customer emails, incomplete first draft, full names, LOWER output does not change WHERE, missing email alias -> basic/string-functions.md.
- [x] B22 T 2677-2687: LOWER, UPPER, TRIM, CONCAT, LENGTH and LIKE/ILIKE expression results -> basic/string-functions.md.
- [x] B23 T 2691-2804 + S05: seven employees, first-name A and company email case-insensitive, last-name sort, CONCAT/||/CONCAT_WS and three NULL outputs -> basic/string-concatenation.md; basic/like-ilike.md.
- [x] B24 T 2808-2909: five users, optional middle names, phone fallback, active filter, missing comma -> basic/string-concatenation.md.
- [x] B25 T 2913-2969: seven active/salary employees, review question unanswered, requested advance -> basic/booleans.md (review fixture, requirements, expected result, not-tested status; supplementary solution labeled Extra).
- [x] B26 T 277-289, 3695-3713: logical order vs actual plan, full grouping/distinct/pagination sequence -> basic/query-execution-order.md.

### Intermediate Concepts and Examples

- [x] I01 T 51-116: initial unattempted customer summary, four customers/five orders, 800/600/100/0 expected totals -> intermediate/aggregation.md (new worked solution labeled Extra).
- [x] I02 T 2986-3100: five customers/six orders, INNER JOIN Manila completed orders, aliases, result Alice/Charlie, JOIN defaults to INNER, four join types -> intermediate/joins.md.
- [x] I03 T 3103-3286: all customers with completed details, two drafts including p typo/missing comma, redundant CASE, ON preserves five vs WHERE returns two -> intermediate/on-vs-where.md.
- [x] I04 T 3290-3558: completed-order aggregates, correction submitted to prior Q2, missing status, actual 8500/5500/5500, correct 6500/5500/0, COUNT(*) vs key, SUM NULL, COALESCE COUNT unnecessary -> intermediate/aggregation.md.
- [x] I05 T 3540-3558: primary-key functional dependency, GROUP BY ID valid, portable ID/name -> intermediate/aggregation.md.
- [x] I06 T 3562-3713: ten orders, >=2 completed and >=5000 spending, HAVING vs WHERE, LEFT valid/INNER sufficient, correct Alice/Bob -> intermediate/aggregation.md.
- [x] I07 T 3717-3884: eight employees, per-department mean, correlated vs global query, AVG ignores NULL, rounding 100.40/100.60 example, redundant GROUP BY, verified global average display 67857.14 -> intermediate/subqueries.md.
- [x] I08 T 3888-4042: department_avg CTE, join/compare/difference, 15000/10000/5000, three-stage visual, CTE vs subquery table, not automatically faster/inlining -> intermediate/cte.md.
- [x] I09 S06: anti-join is idea not keyword, Charlie-only example, NOT EXISTS + SELECT 1, LEFT JOIN status in ON, NULL-key check, NOT IN warning -> intermediate/anti-join.md.
- [x] I10 T 4046-4184 + S07: distinct five-customer/six-order dataset including NULL customer ID, result Bob/David/Emma, both syntax alternatives, three NOT IN values, possible anti-join plan -> intermediate/anti-join.md.
- [x] I11 T 4188-4377 + S08: all four billing orders, item/payment tables, independent aggregate CTEs, balances 300/2000/0/0, payment_count naming, 2x2 four-row fan-out, wrong 2400/1800 vs 1200/900 -> intermediate/join-fan-out.md.
- [x] I12 T 4404-4535: ten employees, top two distinct salaries per department, DENSE_RANK CTE, tied output, rank comparison 1/2/2/4 vs 1/2/2/3, NULL salary exclusion, no same-query WHERE window filter -> intermediate/ranking-functions.md.
- [x] I13 S09: five employees 40000/60000/60000/90000/90000, department totals 100000/240000/company340000, optional PARTITION BY, per/each/within, GROUP BY collapse -> intermediate/window-functions.md.
- [x] I14 S10: four dated sales 100/200/150/300, running 100/300/450/750, restart customer partition requires column -> intermediate/running-totals.md.
- [x] I15 T 4539-4661: six orders, per-customer running 1000/3000/4500/7500 and500/1700, unique date/ID order, current-row4500 visual -> intermediate/running-totals.md.
- [x] I16 S10-S11: last-three frame 100/300/450/650, rows-added table, AVG moving average, five frame boundary terms, default RANGE ties 300/300 vs ROWS100/300, unique tie-breaker -> intermediate/window-frames.md.
- [x] I17 T 4651-4661: ROWS vs RANGE vs GROUPS, ordered default, unique key makes default equivalent here -> intermediate/window-frames.md.
- [x] I18 T 4665-4734, 4847-4877: seven product sales, LAG prior revenue/change, first NULL, product partition/date/ID, skipped Q3, simple three-row crash-course example, LEAD definition -> intermediate/lag-lead.md (new complete solution labeled Extra).

### Advanced and Performance Concepts

- [x] A01 T 4879-4920: BEGIN/COMMIT/ROLLBACK/SAVEPOINT, stock/order transaction is syntax not safe purchase, ACID table, money transfer -> advanced/transactions-acid.md.
- [x] A02 T 4736-4793, 4922-4949: one laptop/two customers, Q4 requirements and skip, atomic conditional update RETURNING + conditional insert in same transaction, wait/recheck Read Committed -> advanced/locking-deadlocks.md.
- [x] A03 T 4951-4988: SELECT FOR UPDATE, pessimistic vs optimistic/version, two-row deadlock visual, detect/abort, consistent ordering/short transactions/retry -> advanced/locking-deadlocks.md.
- [x] A04 T 4795-4839, 4990-5026: Q5 stock10 then8 scenario, RC10/8 vs RR10/10, four isolation levels, four anomalies and prevention table -> advanced/mvcc-isolation.md.
- [x] A05 T 5028-5037: MVCC old10/new8 versions and ordinary reader/writer concurrency -> advanced/mvcc-isolation.md.
- [x] A06 T 5043-5098: textbook index analogy, sequential vs index visual, email and salary B-tree examples, write/storage overhead -> advanced/indexes.md.
- [x] A07 T 5100-5119: customer/date composite, latest10 example, leading columns -> advanced/composite-indexes.md.
- [x] A08 T 5121-5140: pending-only customer partial index/query, smaller qualifying subset -> advanced/indexes.md.
- [x] A09 T 5142-5160: email INCLUDE username covering index, index-only depends on visibility -> advanced/indexes.md.
- [x] A10 T 5162-5186: GIN JSONB attributes containment, arrays/full text, GiST booking period overlap/spatial/nearest-neighbor -> advanced/indexes.md.
- [x] A11 T 5188-5198: selectivity 1% vs90%, large/small fractions, seq scan may be better -> advanced/indexes.md.
- [x] A12 S12: WHERE condition order does not control plan; (start_date,end_date) three cases, dictionary B/U analogy, end-leading index option, PostgreSQL18 skip-scan nuance -> advanced/composite-indexes.md.
- [x] A13 T 5200-5223: EXPLAIN ANALYZE BUFFERS, nine plan terms, cost not ms, executes DML warning -> advanced/query-optimization.md.
- [x] A14 T 5225-5252: seven optimization practices, EXTRACT year vs timestamp half-open index-friendly range -> advanced/query-optimization.md.
- [x] A15 T 5290-5362: e-commerce schema/query, 10M orders status9M/100k/900k, selectivity8000/80, workload1000/200/300 per minute, small100-row/once-monthly counterexamples -> advanced/query-optimization.md.
- [x] A16 T 5364-5444: before scan-sort-limit vs after index-limit, four candidate indexes, pending(customer_id,created_at DESC) DDL,10M vs100k rows99% fewer not exact storage claim, read/write trade-offs and status maintenance -> advanced/query-optimization.md.
- [x] A17 T 5448-5474: full interview explanation and six-stage optimization workflow -> advanced/query-optimization.md.
- [x] A18 T 5484-5622: translated full simulated before/after plans,784.310ms/0.095ms/~8256x not measured, top-N heapsort26kB, buffers18000/55000 vs12, cost/startup/total/width/rows/loops, six interview inspection priorities, seq scan not inherently bad -> advanced/query-optimization.md.

### Interview Scope and Navigation

- **Excluded R01** T 7-183: personal test setup, self-rating, scoring/progression rules and roadmap -> excluded at the user's request; not retained as personal test history.
- **Excluded R02** T 187-2969: complete Level1 personal question/answer history, drafts, corrections, scores and feedback -> excluded at the user's request; related teaching material remains in B01-B25, not a complete interview record.
- **Excluded R03** T 2986-4390: complete Level2 personal question/answer history, drafts, corrections, scores and feedback -> excluded at the user's request; related teaching material remains in I02-I11, not a complete interview record.
- [x] R04 T 4404-4839 + S13: Level3Q1/Q2 correct, Q3/Q4 skipped not tested, Q5 unanswered, paused2/3, Level4 pending as test -> interview/cheat-sheet.md (Test Checkpoint only, not full attempts).
- [x] R05 T 5256-5273 + S13: all12 cheat-sheet Q&A and do-not-immediately-add-index tip -> interview/cheat-sheet.md.
- [x] R06 T 5277-5279 + S13: resume fresh isolation question when explicitly continuing test; don't confuse this notes request with test resumption -> interview/cheat-sheet.md (Test Checkpoint).
- **Excluded R07** Entire source: personal strengths/weaknesses assessment and dated progress history -> excluded at the user's request; no complete personal progress record retained.
- [x] R08 All topics: standalone reading order and relative-link index, provenance and verification guidance -> README.md.

## Corrections and Verification

### Corrections and Qualifications

Corrections apply to the retained teaching notes. The complete historical answer and score record is intentionally omitted under the approved scope change; these notes do not claim verbatim preservation of personal attempts.

| Source statement or issue | Resolution | Destination |
|---|---|---|
| S05 renders the concatenation operator with stray backslashes | Executable SQL uses `||`; NULL behavior is retained | [Concatenation](basic/string-concatenation.md) |
| S12 suggests second-column-only composite-index searches generally require traversing the whole dictionary | Keep the analogy, but qualify it: an index can already be used without a leading filter; PostgreSQL 18 added cost-based B-tree skip scan, especially useful with few distinct leading values | [Composite indexes](advanced/composite-indexes.md) |
| S12 says both date filters make the composite index useful without explaining range boundaries | Explain leading equalities plus the first range; a later range can filter index entries without necessarily narrowing the scanned region | [Composite indexes](advanced/composite-indexes.md) |
| T 4858 shorthand says `SUM() OVER()` calculates running totals | An empty `OVER ()` gives a whole-window total; accumulation needs ordering and an appropriate frame | [Window functions](intermediate/window-functions.md), [Running totals](intermediate/running-totals.md) |
| T 5192 labels unique email as a 1% match | Keep 1% as an illustration, not a property of uniqueness; the actual fraction depends on table size and data | [Indexes](advanced/indexes.md) |
| T lists B-tree, composite, partial, covering, GIN, GiST together | Distinguish access methods from multicolumn/subset/payload design attributes; the categories can overlap | [Indexes](advanced/indexes.md) |
| S11 illustrates ROWS with tied dates as 100 then 300 | Explicitly require a unique tie-breaker to assign those intermediate row totals deterministically | [Window frames](intermediate/window-frames.md) |
| T 5505-5522 looks like captured EXPLAIN output but omits Sort metrics | Preserve every supplied line, explicitly label it an illustrative simulated plan rather than a complete server capture | [Query optimization](advanced/query-optimization.md) |
| T simulated times could be mistaken for benchmarks | Label both plans, 784.310ms/0.095ms, and the approximately8256x ratio as simulated; no performance guarantee | [Query optimization](advanced/query-optimization.md) |

### Confirmed, Not Errors

- March page two is correctly **104, 102**. Qualifying successful payments >=1000 are ordered 105, 107, 104, 102 before pagination. No source-result correction was necessary.
- The company average display **67,857.14** is correct: the seven non-NULL salaries sum to475,000. Display rounding is different from rounding an average before filtering, which can change eligibility.
- S06's **Charlie** and T Q7's **Bob, David, Emma** are answers to the same kind of question using different data, not contradictory results. S06 does not supply full input tables; its runnable reconstruction is explicitly invented teaching data under Extra.
- Final-price rounding of99.95 with10% discount is89.96; subtracting an already rounded discount instead gives89.95. Both were checked using PostgreSQL numeric arithmetic.
- The existing timestamp, alias-clause, NOT IN, COUNT, and PostgreSQL LEAST/GREATEST NULL teaching claims were verified.

### Added Material

Added analogies, teaching fixtures, complete solutions not actually supplied in the sessions, and technical extensions are marked **Extra (not from my sessions)**. In particular, the initial customer-summary solution, full skipped LAG solution, complete guarded purchase CTE, savepoint exercise, optimistic-version example, and executable index fixtures are supplemental. The personal-record diagnostics were removed with that record; related technical explanations remain in topic notes.

The original interviewer setup and final request to convert the conversation are historical messages, not instructions executed as tasks. No new interactive questions were asked or scored, and the test checkpoint was not advanced.

### Real PostgreSQL Verification

Recorded SQL verification date: **2026-12-30**. Runtime: **PostgreSQL 16.9 (Postgres.app), aarch64 macOS**. Runner: [verification/check_notes.py](verification/check_notes.py). Command:

```sh
python3 verification/check_notes.py --database postgres
```

The runner uses only Python's standard library and `psql`. It creates a unique temporary verification schema, uses a restricted search path and timeouts, and drops its own schema in cleanup. TEMP fixtures disappear with their connections; existing application tables are not touched. Run it only against a disposable practice database.

The full verification command was rerun successfully after the approved removal and related-link cleanup. Historical-answer preservation checks were intentionally removed along with the personal test record and are no longer coverage requirements.

| Check | Scope and Recorded Results |
|---|---|
| Source review | All13 images and all5626 transcript lines read; all70 inventory rows accounted for as retained teaching material or explicit user-requested exclusions |
| Document structure | All39 required Markdown files present:36 topic files, one interview cheat sheet, README and coverage; all39 balanced-fence and ASCII checks passed; all210 local links resolved |
| Standalone SQL | All60 independently runnable read-only topic queries executed;190 result rows and56 nearby expected-result tables checked |
| Schema-dependent examples | 17 additional SQL fences exercised in six reviewed fixture groups: indexes, composite dates, latest orders, optimization results, rollback/savepoint, conditional purchase |
| Pinned regressions | 18 result checks independent of the displayed tables;16 required-example presence checks; six supplemental result checks; two expected alias errors |
| Real concurrency | Four separate-session schedules: RC reads10/8; RR reads10/10; competing last-unit purchases wait/recheck after winner COMMIT and ROLLBACK, ending with stock0 and exactly one order |
| Cleanup and independence | Own schema confirmed absent after testing; forced-failure cleanup and source-unavailable runs also passed |

### Verification Limits and Skipped Execution

- 27 topic SQL fences are illustrative fragments, DDL/control statements, or dependent snippets not executed independently. Related complete examples were exercised where available; this is not a claim that every source fragment is runnable as pasted.
- The personal interview record and its historical SQL fences are intentionally omitted. Their execution exclusions and verbatim-answer preservation checks were removed with that record, not carried forward as retained coverage.
- No10-million-row benchmark was generated. The original EXPLAIN timings remain simulations, and no particular production plan or speedup was established.
- PostgreSQL18 skip scan was checked against the [official documentation](https://www.postgresql.org/docs/18/indexes-multicolumn.html), not executed on the available16.9 server.
- A live deadlock schedule, crash-durability experiment, and all possible application retry/idempotency cases were not tested.
- Repeated teaching material across screenshots and transcript was consolidated into topic notes. Personal test history is intentionally excluded as documented above; no source teaching topic was removed by this scope change. The original source directory was left untouched.
