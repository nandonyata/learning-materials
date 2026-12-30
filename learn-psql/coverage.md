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

## Update: Checkpoint C1 (2026-12-30)

### Source and Scope

C1 = PostgreSQL_Interview_Conversation.md, **Checkpoint 1**, 228 lines, read in full for this update. It replaces the source file's previous contents rather than extending the original transcript. **T continues to identify the earlier 5,626-line version** used in the first build; its line references have not been reassigned to C1. No images are present in the supplied update, so there is no new screenshot evidence against which to check this transcription. The historical S01-S13 register above is unchanged.

Existing notes were read before planning additions. No contradiction with them was found: C1's three-customer fixture differs from the earlier five-customer fixture, rather than correcting its values. All pre-existing note content was preserved; no personal interview record was recreated.

### New-material Inventory

All nine update items below are complete. The original notes and first-build inventory above were not rewritten or reformatted.

- [x] C1-01 C1 26-65, 89: SELECT output aliases are unavailable in JOIN ON and sibling SELECT expressions; distinguish column aliases from FROM/table aliases -> basic/column-aliases.md.
- [x] C1-02 C1 26-87: price * quantity AS total, invalid WHERE alias, repeat-expression fix and calculated CTE fix; expose total as an outer input column; original source has no input rows -> basic/column-aliases.md, with added runnable fixtures explicitly under Extra.
- [x] C1-03 C1 100-151: independent customers Alice1/Bob2/Charlie3 and orders (1,completed)/(2,pending), LEFT ON result Alice/Bob/Charlie versus WHERE Alice -> intermediate/on-vs-where.md.
- [x] C1-04 C1 153-193: all eight INNER/LEFT/RIGHT/FULL and ON/WHERE combinations, every output row, counts ON1/3/2/4 versus WHERE1/1/1/1 -> intermediate/on-vs-where.md.
- [x] C1-05 C1 179-208: RIGHT preserves the pending order with NULL customer; FULL ON leaves Bob's customer row and pending order as separate unmatched rows; preservation captions belong to specific join types -> intermediate/on-vs-where.md.
- [x] C1-06 C1 201-209: CROSS JOIN has no ON clause; filter its result with WHERE -> intermediate/joins.md.
- [x] C1-07 C1 211-224: relationship/matching/final-row/group-filter decision table; outer-join placement can change results, not always; NULL-rejecting exception linked to existing anti-join fixture -> intermediate/on-vs-where.md.
- [x] C1-08 C1 34, 65, 195-220: qualify error claim when an input total column exists; retain name-resolution caveats; no guaranteed output order without ORDER BY; do not invent order_id for C1's two-column orders fixture -> basic/column-aliases.md; intermediate/on-vs-where.md; qualifications below.
- [x] C1-09 C1 additions: new README section links and source-aware coverage; execute new valid examples, assert all join variants/counts and three alias-scope errors; rerun existing verification -> README.md; verification/check_notes.py.

### Already Covered or Not Tasks

- C1 34-65: logical query order and the existing WHERE/GROUP BY/HAVING/ORDER BY alias rules are already covered in basic/query-execution-order.md and basic/column-aliases.md; do not duplicate those lessons.
- C1 67-87: the general repeat-expression and CTE/subquery remedies already exist; retain only the new multiplication example, not another general CTE lesson.
- C1 93-98, 201-208, 224: matching versus post-join filtering and general outer-join preservation already exist; add only their new worked cross-type comparison.
- C1 218, 220: HAVING and anti-join NULL checks are already covered. C1's orders sample has no order_id column, so link the existing complete anti-join example rather than present that hypothetical fragment as runnable here.
- C1 7-13, 226-228: checkpoint acknowledgement and conversation-export requests are source record, not tasks to execute. No interview question was answered, graded, or advanced.

### Source Qualifications

| Source wording or omission | Treatment in the additions |
|---|---|
| C1 34 says the WHERE alias query errors | State the assumed absence of an input total column. A real input total can resolve successfully while still not referring to the SELECT expression; verified both cases |
| C1 65 explains alias visibility using logical clause order | Retain existing PostgreSQL name-resolution caveats; add only the two newly explicit unsupported locations rather than replace the existing explanation |
| C1 195-199 contains detached interactive captions | Attach each preserved-side explanation to its particular join and status-filter placement instead of treating every caption as universally applicable |
| C1 206-208 says outer-join placement is different | Qualify as can change the result; the supplied eight results are correct, but differences are not inevitable for every dataset or predicate |
| C1 220 uses order_id despite omitting it from the sample | Treat it as a hypothetical reference to the existing anti-join lesson, not an executable column in C1's fixture |
| C1's example SELECT statements omit ORDER BY | Preserve result contents; explicitly order the supplementary combined display rather than promise source row order |

### Update Verification

Command: `python3 verification/check_notes.py --database postgres`. Passed on **PostgreSQL 16.9 (Postgres.app)** on **2026-12-30**. Verification runs in the runner's isolated schema; cleanup confirmed that schema was removed. No source files were edited or deleted.

| Check | Result after C1 additions |
|---|---|
| Notes and links | All39 required Markdown files,39 fence checks,39 ASCII checks and216 local-link checks passed |
| Standalone SQL | All64 queries passed, including four added C1 queries;209 result rows and60 result tables checked |
| C1 multiplication fixes | Both added runnable fixtures return1200 and1250; new independent expected-result assertions passed |
| C1 join comparison | All14 output rows across eight choices match the transcript; independent counts verified INNER1/1, LEFT3/1, RIGHT2/1, FULL4/1 |
| C1 alias errors | WHERE, JOIN ON and sibling SELECT each raise undefined-column SQLSTATE42703 when no input total exists; input-name collision and table-alias qualification also verified |
| C1 CROSS JOIN | Filtered result Alice/completed; separate unfiltered six-pair check passed |
| Total regression scope | 22 pinned result checks,19 required-example checks,nine supplemental checks and five expected SQL errors passed |
| Existing fixture/concurrency scope | All six reviewed fixture groups using17 SQL fences and all four two-session concurrency schedules passed unchanged |

The113 topic SQL fences include32 illustrative/dependent fragments not executed independently, up from27 before C1. The five added fragments are the original alias queries and LEFT JOIN formulations; their valid behavior is exercised in the complete runnable examples, and the intentionally invalid WHERE form is checked as an expected error. The supplemental multiplication rows, combined-query wrapper and CROSS JOIN exercise are labeled Extra. No production-performance or PostgreSQL18 runtime claims were added.

## Readability Revision: Eight Separate Join Examples (2026-12-30)

The user supplied eight visual states of the interactive comparison and explicitly requested replacement of the long combined query. These images were read directly from the conversation: INNER ON/WHERE, LEFT ON/WHERE, RIGHT ON/WHERE, and FULL ON/WHERE, in that order. They confirm the same input rows and outputs already recorded for C1; no SQL-result contradiction was found. The prior C1 entry above records the earlier packaging and verification, not the current layout.

- [x] C1-V01 All eight images: replace the supplemental UNION ALL wrapper and combined output table with four join sections, each containing separate ON/WHERE queries, result tables, row counts, and explanations -> intermediate/on-vs-where.md.
- [x] C1-V02 Images5 and7: retain the pending order with NULL customer under RIGHT ON, and retain Bob's customer and pending order as two separate unmatched rows under FULL ON -> intermediate/on-vs-where.md.
- [x] C1-V03 Keep the shared sample tables once and the small row-count summary; provide optional collapsed TEMP setup under Extra for running the short queries -> intermediate/on-vs-where.md.
- [x] C1-V04 Test all eight short queries independently with the shared setup, compare every result to both the note table and independent expected rows, and rerun the full verification -> verification/check_notes.py.

Only the affected checkpoint comparison was reorganized with the user's approval. The earlier five-customer examples, source transcript, other topic notes, and existing README links were left unchanged. The long combined query was an added teaching wrapper, not source SQL; removing it drops no source example or result.

Verification: `python3 verification/check_notes.py --database postgres` passed on PostgreSQL16.9. All eight short join queries were executed independently, and all14 result rows matched both their nearby tables and independent expected results. Row counts remain INNER1/1, LEFT3/1, RIGHT2/1, FULL4/1. Result ordering is compared without assuming an ORDER BY that the examples do not contain.

The full run also passed all63 remaining standalone queries,67 Markdown result-table checks,216 local links,39 document/fence/ASCII checks, six existing reviewed fixture groups, five expected alias errors, and four concurrency schedules. The63 standalone queries exclude the removed combined wrapper; the eight short joins are now counted separately as shared-fixture examples. In total,26 SQL fences were exercised through reviewed fixtures;30 of119 topic SQL fences remain illustrative fragments not executed independently. Cleanup confirmed the isolated verification schema was removed. `git diff --check` passed.

## Handbook Presentation (2026-12-30)

The user approved a presentation cleanup across all reader-facing notes. The handbook is a standalone learning reference, not a conversation archive. This supersedes the earlier requirement to display source checkpoints and "Extra (not from my sessions)" headings in topic pages. Historical entries above describe earlier layouts; their source mappings remain valid, but their old heading labels are not current navigation.

Source attribution, transcript version identifiers and line ranges, screenshot registers, update chronology, and added-material provenance now belong only in this coverage file. Incoming transcripts remain replaceable, disposable inputs, not dependencies of the handbook. No source file was modified or deleted during this cleanup.

### Presentation Inventory

- [x] H01 All18 basic topic files: remove source citations and conversation-history prose; retain explanations, analogies, exercises, fixtures and results under subject-based headings -> basic/.
- [x] H02 All12 intermediate topic files: replace source-based section names; distinguish different datasets by their rows and purpose; preserve every SQL fence, result table and the eight short join-comparison cards -> intermediate/.
- [x] H03 All six advanced topic files: integrate added explanations under natural headings; preserve both simulated plans, index caveats, numerical workload examples, SQL and result data -> advanced/.
- [x] H04 Interview cheat sheet: retain all12 answers and actual practice progress under Practice Progress; remove source citations and generation-process prose -> interview/cheat-sheet.md.
- [x] H05 Reading index: integrate alias scope, cross-type filtering and CROSS JOIN links into normal reading order; keep actual progress linked separately from lessons; remove source-checkpoint appendices -> README.md.
- [x] H06 Future updates: natural topic headings, provenance only in coverage, distinct versions for replaced transcript files, short query/result/explanation comparisons, and continued protection of personal edits -> prompt.md.
- [x] H07 Update source-label checks without rejecting ordinary SQL aliases; verify renamed anchors and all retained SQL/results -> verification/check_notes.py.

### Current Navigation

| Material | Natural section or location |
|---|---|
| Column-alias rules added in C1 | basic/column-aliases.md, Alias Scope |
| Eight ON/WHERE comparison cards | intermediate/on-vs-where.md, Filtering Across Join Types |
| CROSS JOIN explanation | intermediate/joins.md, CROSS JOIN |
| Runtime snapshots | advanced/mvcc-isolation.md, Snapshot Visibility Example |
| Personally completed/skipped test topics | interview/cheat-sheet.md, Practice Progress |

### Added-material Provenance

Removing origin labels from reader-facing pages does not turn added examples into historical answers or actual measurements. The following distinctions remain part of the coverage record:

| Material retained in the handbook | Source-derived material | Added teaching material or qualification |
|---|---|---|
| Analogies and technical clarifications across topic files | The concepts inventoried in B01-B26, I01-I18, A01-A18 and C1 | Analogies, name-resolution caveats, edge cases and explanatory extensions previously grouped under Extra are now integrated under topical headings |
| Column-alias multiplication | C1's expression, invalid alias reference and two fixes | The three order_items rows (500,2), (600,2), (250,5), stable output ordering and executable fixture wrappers |
| Active employee review | T Q23 fixture, requirements and expected result | Worked SQL solution; the original review question was unanswered and is not a completed test attempt |
| Initial customer summary | T's four customers, five orders and expected totals | Complete worked query; the introductory question had no supplied or evaluated answer |
| Charlie anti-join | S06 scenario, query bodies and Charlie-only result | Reconstructed three-customer/four-order input; it is not the missing original input. The separate five-customer Q7 dataset still returns Bob, David and Emma |
| LAG and LEAD | Original seven product-sales rows, requested LAG output and later simple explanation | Complete partitioned LAG solution and full LEAD query; the skipped test question remains untested |
| Window-frame examples | S10-S11 sale amounts, moving totals, boundaries and tie explanation | Explicit IDs for deterministic two-sale ordering and the additional third row used in the GROUPS example |
| Join comparison | C1's three customers, two orders, eight query variants and outputs; all eight visual states | CROSS JOIN worked query and optional TEMP setup are practice helpers, not additional source records |
| Transactions and concurrency | Atomicity, commands, guarded update and locking/isolation requirements | Complete purchase CTE, savepoint practice fixture, optimistic-version example and executable test schedules |
| Index practice and optimization | Original index concepts, example queries, hypothetical workload, full simulated plans | Executable schema completion, small fixtures, additional candidate DDL and expected practice outputs; small correctness tests do not establish production performance |
| PostgreSQL18 skip scan | Existing leading-column discussion | Documentation-verified qualification, not a feature executed on the local16.9 runtime |

The twelve cheat-sheet answers and 2/3 practice streak remain unchanged. Levels1/2 are recorded complete; LAG and overselling were skipped, isolation Q5 was unanswered, and Level4 remains pending as a test. Historical corrections and draft mistakes remain covered as technical gotchas without recreating the removed personal answer history.

### Cleanup Verification

Command: `python3 verification/check_notes.py --database postgres`. Passed on PostgreSQL16.9 on2026-12-30. All119 topic SQL fences remain present; the displayed SQL, teaching rows, result values and both simulated plan blocks were preserved through the presentation changes. All eight short join-comparison queries are still tested individually.

| Check | Result |
|---|---|
| Reading files | All39 required Markdown files present; all39 fence and ASCII checks passed |
| Handbook presentation | All38 reader-facing files passed the source-label check; coverage is deliberately excluded |
| Label-check regression cases | Five checks passed: checkpoint/Extra/citation labels are detected, while ordinary C1/S01 SQL aliases are allowed |
| Links | All218 local file/heading links resolved after section renaming |
| Query results | All63 standalone queries and eight shared-fixture join examples passed;67 result tables checked |
| Regression checks | 21 pinned results,18 required-example checks,nine supplemental results and five expected alias errors passed |
| Fixture and concurrency checks | All six reviewed fixture groups,26 exercised fixture fences and four two-session schedules passed |
| Cleanup | The run's isolated schema was confirmed absent after testing; source transcripts were not required by the runner |

Thirty SQL fences remain illustrative fragments not executed independently, as before. PostgreSQL18 skip scan is documentation-verified only; no production benchmark, simulated-time validation, deadlock schedule or crash-durability experiment was added. Reader-facing source-label searches found no remaining checkpoint wrappers, Extra wrappers, transcript citations or screenshot-register identifiers. `git diff --check` passed.
