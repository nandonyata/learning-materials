# Learning System Design

**sc:** <https://www.youtube.com/watch?v=soTfFFIQQ8U>

This is not being continued yet, so these are just notes.

## 5 steps frameworks

### 1 - Clarify The Problem First - 10m

Do not jump into designing anything yet.

**Functional Requirements:**

- What are the main use cases?
- What is explicitly out of scope?
- Who are the users and what platform?

**Non-Functional Requirements:**

- Daily/monthly users? Requests per second?
- Read-to-write ratio?
- Latency target: 200ms or sub-100ms?
- Acceptable downtime?

> **Check in:** "Does this scope and these requirements make sense before I move forward?"

### 2 - Define Core Data and APIs - 20m

Model what you're storing and how clients will interact with the system.

**Data Model:**

- Main entities and relationships
- Primary keys, foreign keys, indexes
- Which data needs strong consistency?

**API Design:**

- Main endpoints with request/response formats
- Pagination and error handling
- Rate limiting and versioning

**Database Choice:**

- Pick a database and justify it
- Mention alternatives considered
- Walk through the trade-offs explicitly

### 3 - High Level Architecture - 15m

Design the components and show how data flows through them. Draw while you talk.

- **Database:** Persistent writes and consistency
- **Load Balancer:** Receives client requests
- **Cache Layer:** Serves reads with TTL
- **API Servers:** Routes reads and writes

### 4 - Bottlenecks, Scale, and Reliability - 10m

This is the clearest signal separating mid-level from senior engineers.

**Single Points of Failure:**

Find them and propose solutions.

**Fallbacks and Failures:**

Cache failure fallbacks, stale data over errors, partition handling.

**Redundancy:**

Multi-AZ replicas, auto-scaling, distributed cache with replication.

**Monitoring:**

API latency at p50/p95/p99, error rates, queue depth, structured logs with request IDs.

> **Check in:** "Are there specific failure scenarios you'd like me to dig into?"

### 5 - Trade-offs and Extensions - 5m

**Summarize Key Decisions:**

What did you prioritize?
What did you sacrifice?
And be explicit about the why.

**What Would You Build Next?**

If you had more time, or if load scaled to 10x.
Show that you're thinking beyond the immediate problem.

> Yur design is NEVER perfect.  
> There is always something to improve.
