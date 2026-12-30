#!/usr/bin/env python3
"""Verify the study notes using only Python 3 and psql.

Run against a disposable practice database, never production:
    python3 verification/check_notes.py --database postgres

Every topic SQL fence is inventoried. Read-only, self-contained queries run in
fresh connections. Only reviewed TEMP fixtures and own-schema concurrency data
may be written; other DDL/DML, fragments and dependent queries are reported.
Results are checked against nearby Markdown tables and independent regression
oracles. No planner choice, simulated timing, or PostgreSQL 18 feature is tested.
The original sources are not needed; removing psql-screenshots is supported.
This is a checker for trusted repository notes, not an arbitrary-SQL sandbox.
"""

import argparse
import csv
from collections import Counter
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import io
import os
from pathlib import Path
import queue
import re
import shutil
import subprocess
import sys
import threading
import time
from urllib.parse import unquote, urlsplit
import uuid


ROOT = Path(__file__).resolve().parents[1]
NULL = "__SQL_NULL__"
HANDBOOK_SOURCE_MARKERS = re.compile(
    r"^#{1,6}[^\n]*(?:Checkpoint C\d+|Extra \(not from my sessions\))"
    r"|^(?:Sources?:|Session coverage:)"
    r"|PostgreSQL_Interview_Conversation\.md|psql-screenshots/", re.M)
TOPICS = {
    "basic": "booleans calculated-columns case coalesce column-aliases date-ranges "
             "distinct filtering least-greatest like-ilike limit-offset null-logic "
             "operator-precedence order-by query-execution-order select "
             "string-concatenation string-functions",
    "intermediate": "aggregation anti-join cte join-fan-out joins lag-lead on-vs-where "
                    "ranking-functions running-totals subqueries window-frames window-functions",
    "advanced": "composite-indexes indexes locking-deadlocks mvcc-isolation "
                "query-optimization transactions-acid",
}


@dataclass
class Block:
    path: Path
    line: int
    end: int
    language: str
    text: str
    heading: str

    @property
    def label(self):
        return "{}:{}".format(self.path.relative_to(ROOT), self.line)


def fences(path, text):
    blocks = []
    opening = None
    heading = ""
    lines = text.splitlines(keepends=True)
    for index, line in enumerate(lines):
        if opening is None:
            match = re.match(r"^ {0,3}(`{3,}|~{3,})([^\n]*)\n?$", line)
            if match:
                opening = (index, match[1], match[2].strip().lower(), heading)
            elif re.match(r"^#{1,6} ", line):
                heading = line.strip()
        elif re.match(r"^ {0,3}" + re.escape(opening[1][0]) +
                      "{" + str(len(opening[1])) + r",}\s*$", line):
            start, _, language, context = opening
            blocks.append(Block(path, start + 1, index + 1, language,
                                "".join(lines[start + 1:index]), context))
            opening = None
    if opening is not None:
        raise ValueError("{}:{}: unclosed fence".format(path, opening[0] + 1))
    return blocks


def sql_shape(sql):
    # Strip comments/literals for classification only. Execute the ORIGINAL block.
    return re.sub(r"--[^\n]*|/\*.*?\*/|'(?:''|[^'])*'", " ", sql,
                  flags=re.S).strip()


def rows(output):
    return list(csv.reader(io.StringIO(output)))


def cell(value):
    if value is None or value in (NULL, "NULL", "UNKNOWN (SQL NULL)", "UNKNOWN"):
        return None
    value = str(value)
    if value.upper() in ("TRUE", "FALSE") or value in ("t", "f"):
        return value.upper() == "TRUE" or value == "t"
    try:
        return Decimal(value)
    except InvalidOperation:
        if re.fullmatch(r"\d{4}-\d\d-\d\d \d\d:\d\d", value):
            return value + ":00"
        return value


def equal_rows(actual, expected, unordered=False, rounded_columns=()):
    normalized = []
    for source in (actual, expected):
        result = []
        for row in source:
            converted = [cell(value) for value in row]
            for column in rounded_columns:
                if column < len(converted) and isinstance(converted[column], Decimal):
                    converted[column] = converted[column].quantize(Decimal("0.01"))
            result.append(tuple(converted))
        normalized.append(Counter(result) if unordered else result)
    if normalized[0] != normalized[1]:
        raise ValueError("expected {!r}, got {!r}".format(expected, actual))


class Checks:
    def __init__(self):
        self.counts = Counter()
        self.failures = []

    def check(self, category, label, action):
        try:
            action()
        except (ValueError, OSError, subprocess.SubprocessError) as error:
            self.counts[category + " failed"] += 1
            self.failures.append("{}: {}".format(label, error))
            print("FAIL {}: {}".format(label, error))
            return False
        self.counts[category + " passed"] += 1
        print("PASS " + label)
        return True


class Database:
    def __init__(self, args):
        self.schema = "notes_check_" + uuid.uuid4().hex
        self.args = args
        self.base = [args.psql, "-X", "-w", "-q", "--csv", "-t", "-P", "null=" + NULL,
                     "-v", "ON_ERROR_STOP=1", "--dbname", args.database, "--username", args.user]
        if args.host:
            self.base += ["--host", args.host]
        if args.port:
            self.base += ["--port", args.port]

    def env(self, readonly=False):
        env = os.environ.copy()
        # pg_temp is implicitly searched first for relations, not functions.
        # Without TEMP tables, unqualified DDL targets our schema, never public.
        env["PGOPTIONS"] = (
            "-c search_path={},pg_catalog -c statement_timeout=10000 "
            "-c lock_timeout=5000 -c idle_in_transaction_session_timeout=15000 "
            "-c default_transaction_isolation=read\\ committed "
            "-c default_transaction_read_only={} -c timezone=UTC -c datestyle=ISO,YMD"
        ).format(self.schema, "on" if readonly else "off")
        env["PGCONNECT_TIMEOUT"] = "5"
        env["PGAPPNAME"] = self.schema
        return env

    def run(self, sql, readonly=False):
        commands = [sql] if isinstance(sql, str) else sql
        result = subprocess.run(self.base + [arg for command in commands for arg in ("-c", command)],
                                env=self.env(readonly),
                                text=True, capture_output=True, timeout=25)
        if result.returncode:
            raise ValueError(result.stderr.strip() or "psql exited " + str(result.returncode))
        return rows(result.stdout)


class Session:
    """Persistent psql with acknowledgements, bounded waits, and no sleep races."""

    def __init__(self, db):
        self.process = subprocess.Popen(db.base, env=db.env(), stdin=subprocess.PIPE,
                                        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                        text=True, bufsize=1)
        self.output = queue.Queue()
        self.errors = []

        def read_output():
            for line in self.process.stdout:
                self.output.put(line)
            self.output.put(None)

        def read_errors():
            self.errors.extend(self.process.stderr)

        self.threads = [threading.Thread(target=read_output, daemon=True),
                        threading.Thread(target=read_errors, daemon=True)]
        for thread in self.threads:
            thread.start()

    def send(self, sql):
        marker = "check_" + uuid.uuid4().hex
        self.process.stdin.write(sql + "\n\\echo " + marker + "\n")
        self.process.stdin.flush()
        return marker

    def receive(self, marker):
        output = []
        deadline = time.monotonic() + 20
        while True:
            try:
                line = self.output.get(timeout=max(0.01, deadline - time.monotonic()))
            except queue.Empty:
                raise ValueError("timed out waiting for psql acknowledgement") from None
            if line is None:
                self.threads[1].join(timeout=1)
                raise ValueError("psql session ended: " + "".join(self.errors).strip())
            if line.rstrip("\r\n") == marker:
                return rows("".join(output))
            output.append(line)

    def command(self, sql):
        return self.receive(self.send(sql))

    def close(self):
        try:
            if self.process.poll() is None:
                try:
                    self.process.stdin.write("ROLLBACK;\n\\q\n")
                    self.process.stdin.flush()
                except (BrokenPipeError, OSError):
                    pass
            self.process.stdin.close()
            try:
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.process.terminate()
                try:
                    self.process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    self.process.kill()
                    self.process.wait(timeout=5)
        finally:
            for thread in self.threads:
                thread.join(timeout=2)
            self.process.stdout.close()
            self.process.stderr.close()


def slug(text):
    text = re.sub(r"<[^>]+>", "", text).lower().strip()
    return re.sub(r"[^\w\- ]", "", text).replace(" ", "-")


def static_checks(checks):
    for text, expected in (
        ("## Checkpoint C1: Alias Scope", True),
        ("## Extra (not from my sessions)", True),
        ("Source: T 10-20", True),
        ("A table alias such as `C1` qualifies an input column.", False),
        ("A table alias such as `S01` qualifies an input column.", False),
    ):
        def check_style_rule(text=text, expected=expected):
            if bool(HANDBOOK_SOURCE_MARKERS.search(text)) != expected:
                raise ValueError("source-label check misclassified ordinary SQL prose or a citation")

        checks.check("handbook style rules", text, check_style_rule)

    required = ["README.md", "coverage.md", "interview/cheat-sheet.md"]
    required += [folder + "/" + name + ".md"
                 for folder, names in TOPICS.items() for name in names.split()]
    for name in required:
        def check_required():
            if not (ROOT / name).is_file():
                raise ValueError("missing note")

        checks.check("required notes", name + " exists", check_required)

    paths = sorted(path for path in ROOT.rglob("*.md")
                   if path.name != "prompt.md" and "psql-screenshots" not in path.relative_to(ROOT).parts)
    documents = {}
    all_blocks = []
    for path in paths:
        text = path.read_bytes().decode("utf-8")
        parsed = []

        def check_fences():
            parsed.extend(fences(path, text))

        checks.check("fences", str(path.relative_to(ROOT)) + " balanced fences", check_fences)
        all_blocks.extend(parsed)
        visible = text.splitlines(keepends=True)
        ascii_lines = visible[:]
        for block in parsed:
            visible[block.line - 1:block.end] = ["\n"] * (block.end - block.line + 1)

        def check_ascii():
            bad = [str(i + 1) for i, line in enumerate(ascii_lines) if not line.isascii()]
            if bad:
                raise ValueError("non-ASCII text, lines " + ", ".join(bad))

        checks.check("ASCII", str(path.relative_to(ROOT)) + " ASCII", check_ascii)
        documents[path] = "".join(visible)

        if path.name != "coverage.md":
            def check_handbook_style():
                marker = HANDBOOK_SOURCE_MARKERS.search(documents[path])
                if marker:
                    raise ValueError("move source bookkeeping to coverage.md: " + marker[0])

            checks.check("handbook style", str(path.relative_to(ROOT)) + " topic-based presentation",
                         check_handbook_style)

    anchors = {}
    for path, text in documents.items():
        seen = Counter()
        anchors[path] = set()
        for heading in re.findall(r"^#{1,6}\s+(.+?)\s*#*\s*$", text, flags=re.M):
            base = slug(heading)
            anchors[path].add(base + ("-" + str(seen[base]) if seen[base] else ""))
            seen[base] += 1

    for path, text in documents.items():
        # Links in prose, including inline-code link labels, but not code fences.
        links = re.findall(r"!?\[[^\]\n]*\]\(([^)\n]+)\)", text)
        links += re.findall(r"^\s{0,3}\[[^\]]+\]:\s*(\S+)", text, flags=re.M)
        for destination in links:
            destination = destination.strip().split(' "', 1)[0].strip("<>")
            url = urlsplit(destination)
            if url.scheme or url.netloc:
                checks.counts["external links not fetched"] += 1
                continue

            def check_link():
                target = (path.parent / unquote(url.path)).resolve() if url.path else path
                if not target.exists():
                    raise ValueError("missing link target " + destination)
                if url.fragment and target in anchors and unquote(url.fragment) not in anchors[target]:
                    raise ValueError("missing heading " + destination)

            checks.check("local links", "{} -> {}".format(path.relative_to(ROOT), destination), check_link)

    return all_blocks, documents


def table_after(block, blocks):
    lines = block.path.read_text(encoding="utf-8").splitlines()
    stop = next((other.line - 1 for other in blocks
                 if other.path == block.path and other.line > block.line), len(lines))
    following = []
    for line in lines[block.end:stop]:
        if line.startswith("#"):
            break
        following.append(line)
    match = re.search(r"(^\|[^\n]+\|\n\|[ :|\-]+\|\n)((?:\|[^\n]+\|\n?)+)",
                      "\n".join(following), flags=re.M)
    if not match:
        return None
    expected = [[re.sub(r"[*`]", "", value.strip()) for value in line.strip("|").split("|")]
                for line in match[2].splitlines()]
    if match[1].splitlines()[0].strip() == "| Expression | Result |":
        return [[row[1] for row in expected]]
    return expected


def find_block(blocks, filename, contains):
    found = [block for block in blocks if str(block.path.relative_to(ROOT)) == filename
             and block.language == "sql" and contains in block.text]
    if len(found) != 1:
        raise ValueError("expected one {} block containing {!r}, found {}".format(filename, contains, len(found)))
    return found[0]


def standalone_checks(db, checks, blocks):
    results = {}
    for block in blocks:
        if block.language != "sql" or block.path.parent.name not in TOPICS:
            continue
        checks.counts["topic SQL fences"] += 1
        shape = sql_shape(block.text)
        if re.match(r"CREATE\s+TEMP\s+TABLE\b", shape, re.I):
            reason = "TEMP fixture (executed only by reviewed fixture checks)"
        elif not re.match(r"(?:SELECT|WITH|VALUES)\b", shape, re.I):
            reason = "DDL/DML/control statement or SQL/expression fragment"
        elif re.search(r"\b(?:INSERT|UPDATE|DELETE|MERGE|INTO|CREATE|DROP|ALTER|COPY|CALL)\b", shape, re.I):
            reason = "write/locking query, not a standalone read-only example"
        elif re.match(r"WITH\b", shape, re.I) and re.search(r"\bVALUES\b", shape, re.I):
            reason = None
        elif re.match(r"(?:SELECT|VALUES)\b", shape, re.I) and not re.search(r"\bFROM\b", shape, re.I):
            reason = None
        else:
            reason = "schema-dependent query (not self-contained)"
        if reason:
            checks.counts["non-standalone topic SQL fences"] += 1
            print("NOT STANDALONE {}: {}".format(block.label, reason))
            continue

        def execute():
            result = db.run(block.text, readonly=True)
            results[block.label] = result
            checks.counts["standalone result rows"] += len(result)
            expected = table_after(block, blocks)
            if expected is not None:
                width = len(result[0]) if result else len(expected[0])
                expected = [row[:width] for row in expected]
                equal_rows(result, expected, unordered="ORDER BY" not in sql_shape(block.text).upper(),
                           rounded_columns=(3,) if "AS moving_average" in block.text else ())
                checks.counts["Markdown result tables checked"] += 1

        checks.check("standalone SQL", block.label + " standalone query", execute)
    return results


def regression_checks(db, checks, blocks, results):
    # Pinned expectations supplement the note tables, so editing a claim cannot
    # silently change its own oracle. Column projections avoid display-only scale.
    cases = [
        ("basic/coalesce.md", "AS first_example", None, [[0, 10, 5, None]]),
        ("basic/calculated-columns.md", "AS round_discount_first", None, [["89.95", "89.96"]]),
        ("basic/least-greatest.md", "AS example_1", None, [[50, 100, 100, 0, 100, 0]]),
        ("basic/column-aliases.md", "AS final_price", (0, 2), [["Product B", 600], ["Product A", 1000]]),
        ("basic/date-ranges.md", "WITH orders", (0,), [[101], [105]]),
        ("basic/limit-offset.md", "OFFSET 2", (0, 1), [[104, "David"], [103, "Charlie"]]),
        ("basic/filtering.md", "WITH payments", (0,), [[104], [102]]),
        ("basic/filtering.md", "WITH tickets", (0,), [[5], [2]]),
        ("intermediate/anti-join.md", "AS no_null", None, [[True, None, False]]),
        ("intermediate/anti-join.md", "(106, NULL::integer", (0, 1),
         [[2, "Bob"], [4, "David"], [5, "Emma"]]),
        ("intermediate/anti-join.md", "(103, 3, 'cancelled')", (0, 1), [[3, "Charlie"]]),
        ("intermediate/join-fan-out.md", "AS balance", (0, 2, 3, 4),
         [[101, 1200, 900, 300], [102, 2000, 0, 2000], [103, 0, 0, 0], [104, 600, 600, 0]]),
        ("intermediate/window-functions.md", "AS company_total", (3, 4),
         [[100000, 340000]] * 2 + [[240000, 340000]] * 3),
        ("intermediate/running-totals.md", "AS running_total\nFROM sales", (2,), [[100], [300], [450], [750]]),
        ("intermediate/window-frames.md", "AS last_3_total", (2,), [[100], [300], [450], [650]]),
        ("intermediate/subqueries.md", "AS company_average", None, [["67857.14"]]),
        ("basic/column-aliases.md", "VALUES (500, 2), (600, 2), (250, 5)", None, [[1200], [1250]]),
        ("intermediate/joins.md", "FROM customers c CROSS JOIN orders o", None, [["Alice", "completed"]]),
    ]
    for filename, contains, columns, expected in cases:
        # Both anti-join formulations must independently satisfy the same oracle.
        matches = [block for block in blocks if str(block.path.relative_to(ROOT)) == filename
                   and block.language == "sql" and contains in block.text]

        def require_matches():
            if not matches:
                raise ValueError("regression example missing: " + contains)

        checks.check("regression inventory", filename + " contains " + contains.splitlines()[0], require_matches)
        for block in matches:
            def compare(block=block):
                if block.label not in results:
                    raise ValueError("required standalone query did not execute successfully")
                actual = results[block.label]
                if columns is not None:
                    actual = [[row[column] for column in columns] for row in actual]
                equal_rows(actual, expected)

            checks.check("pinned regression", block.label + " pinned result", compare)

    extras = [
        ("six SQL truth values", "SELECT 5=5, 5=10, 5=NULL, NULL=NULL, NULL IS NULL, 5 IS NOT NULL;",
         [[True, False, None, None, True, True]]),
        ("COUNT and AVG ignore NULL; COUNT empty is zero", """
            WITH x(v) AS (VALUES (10::numeric), (NULL), (20))
            SELECT COUNT(*), COUNT(v), AVG(v), SUM(v) FROM x;
            SELECT COUNT(*), SUM(v), AVG(v) FROM (VALUES (NULL::numeric)) x(v) WHERE false;
            SELECT COUNT(*), COUNT(o.id), SUM(o.amount), COALESCE(SUM(o.amount),0)
            FROM (VALUES (4)) c(id) LEFT JOIN (VALUES (1, 100)) o(id,amount) ON false;
            """, [[3, 2, 15, 30], [0, None, None], [1, 0, None, 0]]),
        ("unrounded AVG comparison", """
            WITH x(v) AS (VALUES (100.40), (100.60))
            SELECT v FROM x WHERE v > (SELECT AVG(v) FROM x);
            WITH x(v) AS (VALUES (100.40), (100.60))
            SELECT COUNT(*) FROM x WHERE v > (SELECT ROUND(AVG(v)) FROM x);
            """, [["100.60"], [0]]),
        ("GROUP BY and ORDER BY output aliases", """
            WITH x(v) AS (VALUES (1),(1),(2))
            SELECT v+10 AS label, COUNT(*) FROM x GROUP BY label ORDER BY label DESC;
            SELECT LOWER('HELLO') AS email;
            """, [[12, 1], [11, 2], ["hello"]]),
        ("LEAST/GREATEST all NULL", "SELECT LEAST(NULL,NULL), GREATEST(NULL,NULL);", [[None, None]]),
        ("checkpoint input-column collision and valid table alias", """
            WITH order_items(price, quantity, total) AS (VALUES (600, 2, 0))
            SELECT COUNT(*) FROM order_items WHERE total > 1000;
            WITH order_items(price, quantity, total) AS (VALUES (600, 2, 0))
            SELECT i.price * i.quantity AS total FROM order_items i
            WHERE i.price * i.quantity > 1000;
            """, [[0], [1200]]),
        ("checkpoint unfiltered CROSS JOIN has six pairs", """
            WITH customers(id, name) AS (VALUES (1,'Alice'),(2,'Bob'),(3,'Charlie')),
                 orders(customer_id, status) AS (VALUES (1,'completed'),(2,'pending'))
            SELECT COUNT(*) FROM customers CROSS JOIN orders;
            """, [[6]]),
    ]
    for label, sql, expected in extras:
        checks.check("supplemental regression", label,
                     lambda sql=sql, expected=expected: equal_rows(db.run(sql, readonly=True), expected))
    alias_errors = [
        (clause, "WITH x(v) AS (VALUES (1)) SELECT v+1 AS label FROM x " + clause + ";", "label")
        for clause in ("WHERE label > 0", "GROUP BY v HAVING label > 0")
    ]
    alias_errors += [
        ("checkpoint WHERE", """
            WITH order_items(price, quantity) AS (VALUES (600, 2))
            SELECT price * quantity AS total FROM order_items WHERE total > 1000;
            """, "total"),
        ("checkpoint JOIN ON", """
            WITH order_items(price, quantity) AS (VALUES (600, 2))
            SELECT i.price * i.quantity AS total FROM order_items i
            JOIN (VALUES (1000)) threshold(minimum_total) ON total > threshold.minimum_total;
            """, "total"),
        ("checkpoint sibling SELECT expression", """
            WITH order_items(price, quantity) AS (VALUES (600, 2))
            SELECT price * quantity AS total, total + 1 FROM order_items;
            """, "total"),
    ]
    for label, sql, column in alias_errors:
        def alias_error(sql=sql, column=column):
            result = subprocess.run(db.base + ["-v", "VERBOSITY=verbose", "-c",
                                    sql],
                                    env=db.env(True), text=True, capture_output=True, timeout=25)
            if not result.returncode or "42703" not in result.stderr or '"' + column + '"' not in result.stderr:
                raise ValueError("expected undefined-column SQLSTATE 42703: " + result.stderr)

        checks.check("expected SQL errors", "same-query alias unavailable in " + label, alias_error)

    fanout = find_block(blocks, "intermediate/join-fan-out.md", "AS item_total")

    def fanout_totals():
        actual = results[fanout.label]
        equal_rows([[len(actual), sum(Decimal(row[3]) for row in actual),
                     sum(Decimal(row[4]) for row in actual)]], [[4, 2400, 1800]])

    checks.check("supplemental regression", "fan-out has four rows and wrong sums 2400/1800", fanout_totals)


def fixture_checks(db, checks, blocks):
    used = set()

    def sql(filename, contains):
        block = find_block(blocks, filename, contains)
        used.add(block.label)
        return block.text

    index_file = "advanced/indexes.md"
    index_setup = sql(index_file, "CREATE TEMP TABLE users")
    index_queries = "\n".join(sql(index_file, contains) for contains in (
        "SELECT username FROM users", "SELECT name, salary FROM employees WHERE salary =",
        "SELECT order_id, customer_id, status", "SELECT product_id, name", "SELECT booking_id"))
    catalog = """
        SELECT c.relname, am.amname, i.indnkeyatts, i.indnatts, i.indpred IS NOT NULL
        FROM pg_catalog.pg_index i
        JOIN pg_catalog.pg_class c ON c.oid=i.indexrelid
        JOIN pg_catalog.pg_class t ON t.oid=i.indrelid
        JOIN pg_catalog.pg_am am ON am.oid=c.relam
        WHERE t.relnamespace=pg_catalog.pg_my_temp_schema() AND c.relname LIKE 'idx_%'
        ORDER BY c.relname;
    """
    index_expected = [["alice"], ["Alice", 50000], ["Bob", 70000], ["Charlie", 40000],
                      ["Alice", 50000], ["Bob", 70000], [1, 101, "pending"],
                      [1, "Red shirt"], [3, "Red mug"], [1], [3],
                      ["idx_booking_period", "gist", 1, 1, False],
                      ["idx_pending_orders", "btree", 1, 1, True],
                      ["idx_products_attributes", "gin", 1, 1, False],
                      ["idx_salary", "btree", 1, 1, False],
                      ["idx_users_email", "btree", 1, 2, False]]
    fixtures = [("index DDL, covering/partial metadata, JSONB and GiST results",
                 index_setup + index_queries + catalog, index_expected)]
    composite = "advanced/composite-indexes.md"
    date_sql = "\n".join(sql(composite, contains) for contains in (
        "CREATE TEMP TABLE date_windows", "SELECT window_id, start_date, end_date",
        "SELECT window_id FROM date_windows", "CREATE INDEX idx_date_windows_end_start"))
    date_rows = [[2, "2026-01-02", "2026-01-05"], [4, "2026-01-04", "2026-01-06"]]
    fixtures.append(("composite date predicates, three filter cases and alternative DDL",
                     date_sql, date_rows * 2 + [[2], [3], [4], [2], [4], [1], [2], [4]]))
    fixtures.append(("composite latest orders TEMP fixture", sql(composite, "CREATE TEMP TABLE orders"),
                     [[2, 101, "2026-01-03 09:00:00"], [4, 101, "2026-01-02 09:00:00"],
                      [1, 101, "2026-01-01 09:00:00"]]))
    optimize = "advanced/query-optimization.md"
    fixtures.append(("optimization result fixture, year equivalence and candidate index DDL",
                     sql(optimize, "CREATE TEMP TABLE orders") +
                     sql(optimize, "SELECT order_id\nFROM orders\nWHERE EXTRACT") +
                     sql(optimize, "CREATE INDEX idx_orders_status"),
                     [[6, 600, "2027-01-01 00:00:00"], [3, 300, "2026-01-03 09:00:00"],
                      [1, 100, "2026-01-01 09:00:00"], [5, 500, "2025-12-31 09:00:00"]] +
                     [[1], [2], [3], [4]] * 2))
    rollback_setup, rollback_body = sql(
        "advanced/transactions-acid.md", "CREATE TEMP TABLE products").split("BEGIN;", 1)
    # One -c string is one implicit transaction. Commit setup in its own -c,
    # otherwise the example's ROLLBACK would also remove the TEMP tables.
    fixtures.append(("savepoint and full transaction rollback",
                     [rollback_setup, "BEGIN;" + rollback_body], [[101, 1], [0]]))
    locking = "advanced/locking-deadlocks.md"
    purchase_block = sql(locking, "WITH deducted AS")
    setup = sql(locking, "CREATE TEMP TABLE products")
    fixtures.append(("conditional purchase repeated: second attempt inserts zero orders",
                     setup + purchase_block + purchase_block,
                     [[1, 101, 1], [101, 0], [101, 1], [101, 0], [101, 1]]))
    for label, fixture, expected in fixtures:
        checks.check("reviewed fixtures", label,
                      lambda fixture=fixture, expected=expected: equal_rows(db.run(fixture), expected))

    join_file = "intermediate/on-vs-where.md"
    join_setup = sql(join_file, "CREATE TEMP TABLE customers")
    completed = [["Alice", "completed"]]
    unmatched_customers = [["Bob", None], ["Charlie", None]]
    unmatched_order = [[None, "pending"]]
    on_results = {
        "INNER": completed,
        "LEFT": completed + unmatched_customers,
        "RIGHT": completed + unmatched_order,
        "FULL": completed + unmatched_customers + unmatched_order,
    }
    counts = {}
    for join, on_result in on_results.items():
        for placement, expected in (("ON", on_result), ("WHERE", completed)):
            heading = "#### " + join + " JOIN: Filter in " + placement
            examples = [block for block in blocks if str(block.path.relative_to(ROOT)) == join_file
                        and block.language == "sql" and block.heading == heading]

            def check_join(examples=examples, expected=expected, join=join, placement=placement):
                if len(examples) != 1:
                    raise ValueError("expected exactly one short query for this join/placement")
                block = examples[0]
                used.add(block.label)
                result = db.run(join_setup + block.text)
                equal_rows(result, expected, unordered=True)
                table = table_after(block, blocks)
                if table is None:
                    raise ValueError("missing result table immediately after the example")
                equal_rows(result, table, unordered=True)
                counts[join, placement] = len(result)
                checks.counts["checkpoint join result rows"] += len(result)
                checks.counts["Markdown result tables checked"] += 1

            checks.check("checkpoint join examples", join + " JOIN filter in " + placement, check_join)

    def check_join_counts():
        actual = [[join, counts.get((join, "ON")), counts.get((join, "WHERE"))] for join in on_results]
        equal_rows(actual, [["INNER", 1, 1], ["LEFT", 3, 1], ["RIGHT", 2, 1], ["FULL", 4, 1]])

    checks.check("supplemental regression", "checkpoint eight join/placement counts", check_join_counts)
    checks.counts["reviewed fixture SQL fences"] = len(used)
    checks.counts["topic SQL fences excluded from execution"] = (
        checks.counts["non-standalone topic SQL fences"] - len(used))
    return purchase_block.split("BEGIN;", 1)[1].split("COMMIT;", 1)[0]


def concurrency_checks(db, checks, purchase):
    # The only persistent tables belong to this run's newly created schema.
    db.run("""
        CREATE TABLE products (product_id integer PRIMARY KEY, stock integer NOT NULL CHECK(stock>=0));
        CREATE TABLE orders (order_id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                             product_id integer REFERENCES products, quantity integer NOT NULL CHECK(quantity>0));
        INSERT INTO products VALUES (101,10);
    """)
    for isolation, expected in (("READ COMMITTED", [[10], [8]]), ("REPEATABLE READ", [[10], [10]])):
        def isolation_trial(isolation=isolation, expected=expected):
            db.run("UPDATE products SET stock=10;")
            a = Session(db)
            b = None
            try:
                b = Session(db)
                first = a.command("BEGIN ISOLATION LEVEL " + isolation +
                                  "; SELECT stock FROM products WHERE product_id=101;")
                b.command("BEGIN; UPDATE products SET stock=8 WHERE product_id=101; COMMIT;")
                second = a.command("SELECT stock FROM products WHERE product_id=101; COMMIT;")
                equal_rows(first + second, expected)
            finally:
                a.close()
                if b:
                    b.close()

        checks.check("two-session concurrency", isolation + " reads " + str(expected), isolation_trial)

    for outcome in ("COMMIT", "ROLLBACK"):
        def purchase_trial(outcome=outcome):
            db.run("DELETE FROM orders; UPDATE products SET stock=1;")
            a = Session(db)
            b = None
            try:
                b = Session(db)
                a_pid = int(a.command("SELECT pg_backend_pid();")[0][0])
                b_pid = int(b.command("SELECT pg_backend_pid();")[0][0])
                winner = a.command("BEGIN ISOLATION LEVEL READ COMMITTED;" + purchase)
                if len(winner) != 1:
                    raise ValueError("first buyer must insert exactly one order")
                b.command("BEGIN ISOLATION LEVEL READ COMMITTED;")
                marker = b.send(purchase)
                deadline = time.monotonic() + 3
                while True:
                    state = a.command("SELECT pg_stat_clear_snapshot(); SELECT wait_event_type='Lock' "
                                      "AND {}=ANY(pg_blocking_pids({})) FROM pg_stat_activity WHERE pid={};".format(
                                          a_pid, b_pid, b_pid))
                    if state[-1:] == [["t"]]:
                        break
                    if time.monotonic() > deadline:
                        raise ValueError("did not observe buyer B waiting on buyer A's real lock")
                    time.sleep(0.025)
                a.command(outcome + ";")
                loser = b.receive(marker)
                if len(loser) != (0 if outcome == "COMMIT" else 1):
                    raise ValueError("waiting buyer did not recheck stock after " + outcome)
                b.command("COMMIT;")
                equal_rows(a.command("SELECT stock FROM products WHERE product_id=101; "
                                     "SELECT COUNT(*), SUM(quantity) FROM orders;"), [[0], [1, 1]])
            finally:
                # Release the blocking connection before closing its waiter.
                a.close()
                if b:
                    b.close()

        checks.check("two-session concurrency", "last-unit wait/recheck after winner " + outcome +
                     ": stock 0, exactly one order", purchase_trial)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--database", default="postgres", help="disposable practice database or libpq conninfo")
    parser.add_argument("--user", default="postgres")
    parser.add_argument("--host")
    parser.add_argument("--port")
    parser.add_argument("--psql", default="psql", help="psql executable or full path")
    args = parser.parse_args()
    checks = Checks()
    db = Database(args)
    created = False
    try:
        blocks, _ = static_checks(checks)
        if not shutil.which(args.psql):
            raise ValueError("psql not found; install PostgreSQL client tools or use --psql /path/to/psql")
        print("DATABASE server version:", db.run("SHOW server_version;", readonly=True)[0][0])
        db.run('CREATE SCHEMA "' + db.schema + '";')
        created = True
        print("DATABASE isolated schema: " + db.schema)
        equal_rows(db.run("SELECT current_schema(), current_setting('search_path');"),
                   [[db.schema, db.schema + ",pg_catalog"]])
        results = standalone_checks(db, checks, blocks)
        regression_checks(db, checks, blocks, results)
        purchase = fixture_checks(db, checks, blocks)
        concurrency_checks(db, checks, purchase)
    except KeyboardInterrupt:
        checks.failures.append("verification interrupted")
        print("BLOCKER verification interrupted; cleaning up")
    except (ValueError, OSError, subprocess.SubprocessError, KeyError, IndexError) as error:
        checks.failures.append("verification blocker: " + str(error))
        print("BLOCKER " + str(error))
    finally:
        if created:
            def cleanup():
                db.run('DROP SCHEMA "' + db.schema + '" CASCADE;')
                equal_rows(db.run("SELECT COUNT(*) FROM pg_catalog.pg_namespace WHERE nspname='" +
                                  db.schema + "';", readonly=True), [[0]])

            checks.check("cleanup", "DROP own schema CASCADE; catalog confirms absent", cleanup)
        print("\nCOUNTS")
        for category, count in sorted(checks.counts.items()):
            print("{}: {}".format(category, count))
        print("Scope: no production benchmarks, deadlock schedule, crash durability, or PostgreSQL 18 skip scan.")
        if checks.failures:
            print("\nFAILURES/BLOCKERS ({})".format(len(checks.failures)))
            for failure in checks.failures:
                print("- " + failure)
        else:
            print("\nRESULT: PASS")
    return 1 if checks.failures else 0


if __name__ == "__main__":
    sys.exit(main())
