# Learning System Design

sc: https://www.youtube.com/watch?v=SE2KF-vxvS0

# High-Level Design (HLD) vs Low-Level Design (LLD)

In system design, two terms come up again and again: **HLD** (High-Level Design) and **LLD** (Low-Level Design). We'll use a photo app (like Instagram) to see the difference.

---

## High-Level Design (HLD)

**The zoomed-out view: the big pieces of the system.**

HLD covers the major components and how a request moves between them:

- App servers
- Database
- Cache
- Queue
- CDN

### Diagram overview

![High-level design: photo app, app servers, database, cache, queue, and CDN](./assets/hld-lld/hld-diagram.png)

*Slide: "High-level design, the zoomed-out view, the big pieces."*

**Reading the diagram:**

- Our photo app sends requests to the **app servers**.
- App servers talk to the **database**, the **cache**, and the **queue**.
- The **CDN** serves content straight back to the app.

### What HLD answers

- Where does a user request go?
- Where is the data stored?
- What happens when traffic grows?
- What will break first, and how do we fix that component?

When someone says **"Design Instagram"**, they usually want HLD. They don't care about function names inside a component. They want the big blueprint.

---

## Low-Level Design (LLD)

**Zoom into ONE feature, for example the Like button.**

![Low-level design: tapping the heart on the photo app and the likeService.ts code behind it](./assets/hld-lld/lld-like-button.png)

*Slide: "Low-level design, zoom into ONE feature, the Like button." Tap ♥ to like.*
**Flow:** check if already liked → save the like → update the count (distinct users only, so no double-counting).

### What LLD answers

- What happens when a user taps like?
- Which function handles it?
- How do we check if the user already liked the photo?
- How do we save the like in the database?
- How do we update the like count without counting the same user twice?

---

## Interview Questions

| Question | Type |
|---|---|
| Design Instagram | HLD |
| Design the like feature on Instagram | LLD |
| Design an in-memory cache | LLD |

For LLD, the interviewer wants to see how you organize **code, objects, and data structures**.

---

## Focus of This Course

We will **not** write code inside individual boxes. We will focus on:

- High-level design
- How components talk to each other
- What each design choice costs us

# Interview Byte 1 - Answer at the Right Altitude

## Say your altitude out loud

When an interviewer says "Design Instagram", always state which level you'll answer at. For example:

> "I'll stay at the high level. I'll mention components, data flow, and trade-offs, and we can zoom in to any one component later if you want."

That one sentence shows you know the difference between high-level and low-level design. Most candidates skip it and just start going deep.

---

## Match the question

| If the question is... | Talk about... | Skip... |
|---|---|---|
| **HLD** (e.g. "Design Instagram") | Components, data flow, trade-offs | Function names and code inside boxes |
| **LLD** (e.g. "Design an in-memory cache") | Classes, objects, and data structures | Servers and load balancers |

---

## The common mistake: wrong altitude

- Don't start with load balancers when they asked for a class design or function names.
- Interviewers say a **mismatched altitude** is one of the most common ways candidates lose the interview.
- An interviewer rarely stops you. They'll let you spend 20 minutes at the wrong height.

# Ask 2 Questions Before You Design

1. **What should it do? (Functional)**

   Functional = What it does.

   Just like the feature of the app, like this is the things you can see in the app and test such as:

   - sign up
   - upload a photo
   - follow a user
   - like + comment
   - scroll the feed

2. **How well must it do? (Non-functional)**

   Non-functional = How well, or describe the quality of the system.

   These aren't features, they are quality like speed, durability, scale, availability, cost.

   Such as:

   - The feed loads, but does it load in half a second? or does it load in 8 seconds?
   - The photo can be uploaded, but can the photo survive if the disk fails?
   - The app works for 100 users, but does it still work for a million?

# Decide Which Components This App Actually Needs And Which Can Leave Out - By Asking Questions
Faster system usually costs more money. App that never goes down needs extra machines sitting idle. You can't just add whatever you want to the system. You have to decide which components this app actually needs and which ones it can leave out, **By Asking Questions**.

- **How many users? growing how fast?**

  We will assume our app has 10.000 users today and users are doubling every few months months. So we design for a millions we are heading towards, Not the 10.000 we have right now.

- **Is the app Read-Heavy or Write-Heavy?**

  For a photo sharing app, people scroll their feed way more than they post. Basically we can say people scrolling photos (Read) more than they upload (Write). Therefore it makes sense you spend your effort on the reading path.

- **What can you never lose? and what you can afford to lose?**

  We cannot afford to lose user's uploaded photos, if we lose it equals to lost a customer for life. But the count of likes of a photo can be off by three for a few seconds, probably nobody's going to notice.

  Knowing the differences tells where to spend money on durability and where to relax.

- **How much latency can you afford?**

  Opening the feed needs to feel instant, say under 200 milliseconds. Otherwise, users will feel the lag.

  But what about uploading a photo?. People will happily wait two or three seconds to upload the photo because uploading feels like work. So you can do slow, heavy processing on the upload path, but you want super fast loading of photos on the feed.

- **What does it cost?**

  Every copy of your data, every extra server, every cache. You have to pay that bill each month.

  The right design isn't the one with the most components. The right design is the one that meets the first four answers for the least money.

# Interview Byte 2 - The First Five Minutes of a Design Interview

The first five minutes aren't about design at all.

When the question lands (for example, "design a photo sharing app"), the interviewer is watching one thing: **do you start drawing, or do you ask follow-up questions?**

---

## Ask Before You Build

Strong candidates ask about requirements first, because the interviewer's requirements might be different from what you're thinking.

Questions to ask:

- How many users are we designing for?
- Read heavy or write heavy?
- What can we never lose?
- How fast must it feel?
- *(and so on)*

Basically: **what must this app do?** Settle the requirements before you build anything.

---

## Use the Answers as Your Pillars

The answers the interviewer gives are your **pillars**. Every time you add a component later, justify it with one of those answers.

**Example:**

> "I'm adding a cache because we said reads dominate."

That's the sentence interviewers remember, and it leaves a good impression.

---

## Quick Recap

| Step | What to do |
|---|---|
| 1. Pause | Don't start drawing right away |
| 2. Ask | Clarify users, read/write balance, what can't be lost, speed |
| 3. Anchor | Treat the answers as your pillars |
| 4. Justify | Tie every new component back to a pillar |

# Monolith or Microservices
Your photo app's requirements are clearly defined. Now we have one important decision to make about the app. Should the app be monolith or microservices?

## Monolith
In monolith architecture, the whole app is one codebase and this codebase is deployed as one unit.
One thing you should remember is that when you deploy a change to any of these parts in your codebase, for example, you change the sign up page, you will have to deploy the whole thing again. If I have to summarize, monolith means one codebase, one deployment, one thing running on your servers. 

## Microservices
In microservices architecture, we split that one program into many small, separate programs. There will be one service for uploading photos, one for loading feed. There will be a notification service, one service for likes, and each service will have its own codebase, and each service gets deployed on its own and runs on its own servers.

This can be done because each service is a separate program now. And since they're separate programs, they talk to each other over the network. They have to make network calls to talk to each other. Now, everyone thinks microservices are the real deal and the monolith is something to be embarrassed about. That's completely wrong. 

For our photo app today, when we have only a few thousand users, the monolith is the correct choice. 
Think about what the monolith gives you. Everything is stored in one codebase. All functionalities can directly talk to each other with function calls. No network in between, nothing to fail. There's one thing to deploy, one thing to test, one place to look when something breaks. A small team moves fast in a monolith because it is less complex.

## Why would anyone split monolith to microservices?
There are two reasons:

- **The first is independent scaling.**

  Remember, our app is read-heavy. Users scroll more photos than they upload. Now, imagine the feed scrolling needs 10 servers to cater to all users, while uploads need only two servers. In a monolith, you can't scale just the feed. You scale everything together. So, if you scale to 10 servers for feed, the upload functionality will also be scaled to 10 servers. But if you use microservices and split the feed into its own service, then you scale only the feed service. In this case, you can also scale upload services independently to two to three servers based on load.

- **The second reason is team size.**

  When 40 engineers all deploy one codebase, they queue up behind each other and step on each other's changes. Give each team its own service, and each team can work on its own schedule without asking permission.

Microservices have downsides too. Every service has to make a network call to talk to other services, and a network call can be slow, can time out, can fail halfway.

---

In most companies you'll actually join, run a monolith plus a handful of services that got split off. Not one giant program, not 300 tiny ones. A monolith with a few satellites.
So for our photo app, we start as the monolith and split a piece out only when that piece gives you a reason.

**NOTES**: Remember that you should take decisions based on requirements, not on buzzwords.

---

# Vertical & Horizontal Scaling
The rule of thumb, scale up vertically first because it's simple. Then scale horizontally when you hit the limit, or when you can't afford a single point of failure.

Horizontal scaling means adding more servers to handle growing demand. With multiple servers running, a load balancer is needed to distribute incoming traffic and workload across them. The load balancer sits between the clients and the servers, receiving every request first and routing it to an available server.

## How Load Balancer Pick a Server?

- **Round robin**

  Sends requests to the servers one by one in a fixed rotation

- **Least connections**

  Send request to server which handling few request at the time

- **etc.**

# Interview Byte 3 - Warm-Up Question: "Your App Is Slow. Why Not Just Buy a Bigger Server?"

Interviewers love this question. They want to know one thing: **do you understand the trade-offs of each approach?**

---

## The Answer That Works

### Step 1: Start with vertical scaling

Go with a bigger server first because:

- It's **simple**.
- It **buys you time**.
- It needs **zero code changes**.

### Step 2: Explain its limits

- Vertical scaling has a **hard ceiling**.
- One server is a **single point of failure**.

### Step 3: Move to horizontal scaling

Because of those limits, you go for horizontal scaling (adding more servers).

---

## Give Specifics

Interviewers also care that your answers come with specifics. Use concrete examples:

| Situation | Best fit |
|---|---|
| 50-user internal tool | Vertical scaling |
| Consumer app heading for a million users | Horizontal scaling |

---

## In Practice

In most cases, you end up using **both** scaling strategies.

---

## Quick Comparison

| | Vertical (bigger server) | Horizontal (more servers) |
|---|---|---|
| Simplicity | Simple, no code changes | More complex |
| Ceiling | Hard ceiling | Scales further |
| Failure risk | Single point of failure | Spreads the risk |

# Stateless vs Stateful

## The Problem

- Photo app runs on 10 servers behind a load balancer, and users start getting logged out (no code changed).
- Alan logs in, the request goes to **Server 1**, and it creates a login session (a small "note" saying Alan is authenticated).
- Server 1 saves this session **in its own memory**.
- Alan's next request is routed to **Server 5**, which has no session for him, so it asks him to log in again.
- **Why it happens:** on one server, local memory works fine because every request hits the same machine. Once a load balancer spreads users across servers, user data spreads too, and each server remembers different users.
- This is the single biggest thing that breaks when going from one server to many.

## Definitions

- **Stateful**: the server keeps memory of previous requests, in its own memory or on its own local disk.
- **Stateless**: the server keeps nothing important in its own memory. It handles the request, sends the answer, and forgets everything.

## The Fix: Make Servers Stateless

- Move the state out of individual servers into **one fast shared store** that every server can access.
- Alan logs in on Server 1, which writes the session to the shared store.
- His next request hits Server 5, which checks the same store, finds the session, and keeps him logged in.

## Alternative: Sticky Sessions

- Tell the load balancer to always send a user to the same server (Alan → Server 1).
- **Downsides** (it brings back the problem you're escaping):
  - If Server 1 dies, Alan loses his session anyway.
  - The load balancer can't spread traffic evenly, because users are pinned to specific servers.

## How to Spot Stateful Data

- Ask: **"If this server vanished right now, would any user lose something?"**
- If yes, that data makes the server stateful. It doesn't belong on the server, so move it to a shared store and let the server be disposable.
- Login sessions aren't the only thing that can cause this.

## Common Misconception

- Storing photos in a database or cloud storage does **not** make your app stateful, because that data lives outside the server.
- The question is never "does my app store data?" (every real app does). The question is **where that data lives**.

## Examples: Photo App Tasks

| Task | Type | Why |
|---|---|---|
| Upload photo | Stateless | Request carries the photo, the server writes it to external storage and forgets it |
| Download photo | Stateless | Request carries everything needed |
| Apply filter | Stateless | Same |
| Search photos | Stateless | Same |
| Fetch photo details | Stateless | Same |
| **Log in** | **Stateful** | Needs memory, server must remember the user is logged in, so store it in the **shared store**, not on any one server |

## Key Takeaway

- **Keep app servers stateless** is one of the first rules of scaling.
- Servers become **disposable**: you can add, kill, or restart one and no user feels it.
- All important state lives in a separate store.

# Interview Byte 4 - Question: "Users Are Randomly Getting Logged Out After Scaling"

A favorite way for interviewers to test whether you really understand horizontal scaling.

> **The scenario:** You scaled from 2 servers to 5 servers, and now users are getting randomly logged out. What could have happened?

---

## How to Answer

### Step 1: State the cause first

Login sessions are stored in **each server's local memory**.

**Example:**

1. User A logs in and the session is stored on **Server A**.
2. User A's next request goes to **Server B**.
3. Server B doesn't recognize the session, so the user is **logged out**.

### Step 2: Give the fix

Move the sessions to a **shared store** that all servers can access.

This keeps the app servers **stateless**.

---

## Bonus Points: Mention Sticky Sessions Yourself

Bring up sticky sessions **before the interviewer does**.

> "We could assign each user to one server, but that won't spread the load evenly, since users are now tied to a specific server."

**Why it helps:** If you name the wrong answer yourself and explain why it's wrong, it makes a positive impression.

---

## Quick Recap

| Part | What to say |
|---|---|
| Cause | Sessions live in each server's local memory |
| Fix | Move sessions to a shared store, keeping servers stateless |
| Bonus | Mention sticky sessions, and explain why they spread load unevenly |

# Data Modeling

## What Is Data Modeling?

- Deciding **what information to store**, breaking it into **organized pieces**, and figuring out **how those pieces connect**.
- One of the most important steps in system design, because every database decision you make later depends on it.
- A data model is **not** a database choice. We haven't picked Postgres or MongoDB. It only says *what* we store and *how the pieces connect*.
- The same model can live in an SQL or a NoSQL database. That decision comes later.

## Wrong First Question vs Right First Question

- Most people start with: "Which database should I use, Postgres or MongoDB?" That's the wrong first question.
- The right first question: **"What are people going to ask this app to do?"**
- This means understanding the **access patterns** of your users.
- **Access pattern**: a question your users will keep asking your app thousands of times a day.

## Access Patterns of the Photo App

1. Show me a user's profile
2. Show me all photos uploaded by a user
3. Show me my home feed
4. Upload a photo
5. Like a photo
6. Comment on a photo
7. Follow another user

This list is basically the whole app written down as a set of questions. Once you have the questions, you can design the data that answers them.

## The Five Pieces of Data

### 1. Users
- Created when Alan signs up: one user record.
- Fields: `id`, `name`, `email`.

### 2. Photos
- Created when Alan uploads a photo: one photo record.
- Fields: `id` (unique per photo), `posted_by` (who posted it), `caption`, `upload_time`, `image_link`.
- **Important:** the actual image file does **not** go into this record. The record only keeps a small **link** pointing to where the file is stored.
- Why the image is stored separately is covered in a later lesson.

### 3. Likes
- When Alan likes photo 42, we **don't copy** Alan's name or the photo anywhere.
- We create a small record with just three things: `user_id` (Alan), `photo_id` (42), `time`.
- It says: "Alan liked this photo at this time."
- To count likes on photo 42, **count all like records that carry photo 42's ID**.

### 4. Comments
- Same as a like, plus one more field.
- Fields: `user_id`, `photo_id`, `text` (e.g. "great shot"), `time`.
- Same pattern: **two IDs to connect the pieces, plus the actual content**.

### 5. Follows
- A follow doesn't involve a photo. It connects **two users**.
- Fields: `follower_id` (Alan), `followed_id` (Priya).
- "Who does Alan follow?" → collect all follow records where `follower_id` = Alan's ID.

## The Pattern

- Every connection is just **a pair of IDs plus a little extra information**.
- This is why every user and every photo gets an ID in the first place. **The IDs connect the whole data model together.**

## The Data Model Diagram

![The Data Model](./assets/data-modeling/data-model.png)

> If the image doesn't load, here is the same diagram in Mermaid:

```mermaid
erDiagram
    USERS ||--o{ PHOTOS : "posts (posted_by)"
    USERS ||--o{ LIKES : "gives (user_id)"
    PHOTOS ||--o{ LIKES : "receives (photo_id)"
    USERS ||--o{ COMMENTS : "writes (user_id)"
    PHOTOS ||--o{ COMMENTS : "has (photo_id)"
    USERS ||--o{ FOLLOWS : "follower_id"
    USERS ||--o{ FOLLOWS : "followed_id"

    USERS {
        int id PK
        string name
        string email
    }
    PHOTOS {
        int id PK
        int posted_by FK
        string caption
        datetime upload_time
        string image_link
    }
    LIKES {
        int user_id FK
        int photo_id FK
        datetime time
    }
    COMMENTS {
        int user_id FK
        int photo_id FK
        string text
        datetime time
    }
    FOLLOWS {
        int follower_id FK
        int followed_id FK
    }
```

### Quick Reference

| Table | Fields | Connects |
|---|---|---|
| **users** | `id`, `name`, `email` | n/a |
| **photos** | `id`, `posted_by`, `caption`, `upload_time`, `image_link` | `posted_by` → users, `image_link` → file in storage |
| **likes** | `user_id`, `photo_id`, `time` | user ↔ photo |
| **comments** | `user_id`, `photo_id`, `text`, `time` | user ↔ photo |
| **follows** | `follower_id`, `followed_id` | user ↔ user |

## Why Start With Access Patterns?

### Example: "Show me my home feed"
Say Alan follows 200 people. To build his feed, the app has to:
1. Find all 200 people Alan follows (**follows** data)
2. Find the recent photos from each of them (**photos** data)
3. **Sort** all those photos by time, newest first

- One question touches follows, touches photos, and needs sorting.
- Scrolling the feed is the **single most common thing users do** in the app.
- You only discover this when you start from access patterns. If you had picked a database first, you'd have found out much later.

### Access patterns also tell you how to organize the data
- "Show me all photos uploaded by Alan" → photos must be easy to **look up by the user who posted them**.
- "Show me my home feed" → photos must be easy to **sort by time**.
- Each question directly points at how the data should be arranged.

## Key Takeaway

- Order to remember: **Questions first → Data shape second → Technology last.**
- Our photo app stores **5 things**: users, photos, likes, comments, follows, chosen based on the handful of questions users actually ask.
- Next question: should this data live in **SQL or NoSQL**? (next lesson)

# SQL vs NoSQL

## The Core Question

- After data modeling, the next question: should we store this data in **SQL** or **NoSQL**?
- It boils down to one question: **is our data structured or unstructured?**
  - Structured → **SQL**
  - Unstructured → **NoSQL**

## SQL Databases

Data lives in **tables with a fixed shape**, like a spreadsheet with rows and columns.

### 1. Structure
- Every photo has exactly the same fields every time: `id`, `posted_by`, `caption`, `upload_time`, `image_link`.
- So we can have one table (e.g. `photo_details`) for all photos.

### 2. Relationships
- SQL is built to **connect (join) tables** together.
- Example: "find everyone Alan follows, then find their photos":
  - The **follows** table gives everyone Alan follows.
  - The **photos** table gives photos posted by those people.
  - **Join** the two tables to answer it.
- By connecting tables, you can answer a lot of similar questions easily.

### 3. Transactions
- A **transaction** groups multiple operations into **one unit**: either **all succeed or none happen**.
- Example: Alan deletes a photo. We must delete:
  - the photo record
  - all like records for that photo
  - all comment records for that photo
- Grouped as one transaction, so data is **never left half finished**. You never want likes and comments stored for a photo that no longer exists.
- Transactions fall under the **ACID** guarantees SQL provides. You'll hear "ACID" in every database conversation, but no need to go deep for now.

### Examples
- MySQL, PostgreSQL

## NoSQL Databases

Almost the opposite of SQL.

- **No fixed tables.** The structure is loosened, so **each record can have a different shape**.
- Example: storing user behavior (where users click in the app). Every user's behavior is different, which is a great fit for NoSQL.
- Built to **spread across hundreds of machines** and answer things like "give me Alan's behavior" **very fast at enormous volume**.

### What "Different Shapes" Looks Like

*(These records are illustrative examples I made up, not from the lesson.)*

**User behavior:** each user does different things, so each record has different fields.

```json
// Alan: browsed and liked
{
  "user": "alan",
  "events": [
    { "type": "click", "target": "profile", "time": "2:14 pm" },
    { "type": "scroll", "depth": "80%" },
    { "type": "like", "photo_id": 42 }
  ]
}

// Priya: searched and shared, with different fields
{
  "user": "priya",
  "device": "iPhone",
  "events": [
    { "type": "search", "query": "sunset", "results_clicked": 3 },
    { "type": "share", "photo_id": 87, "channel": "whatsapp" }
  ]
}

// Sam: only opened the app, nothing else
{
  "user": "sam",
  "events": [
    { "type": "app_open" }
  ]
}
```

**User preferences:** each user customizes different things, and these change often.

```json
// Alan
{ "user": "alan", "theme": "dark", "language": "en",
  "notifications": { "likes": true, "comments": false } }

// Priya: has extra settings Alan doesn't have
{ "user": "priya", "theme": "light", "language": "hi",
  "notifications": { "likes": true, "follows": true },
  "font_size": "large", "autoplay": false }

// Sam: only changed one thing
{ "user": "sam", "language": "es" }
```

**Compare with SQL:** a photo record always has the same fields (`id`, `posted_by`, `caption`, `upload_time`, `image_link`). In NoSQL, one record can have fields another doesn't, and you can add a new field (like `font_size`) without changing anything else.

### Examples
- MongoDB, DynamoDB, Elasticsearch

## Comparison

| | SQL | NoSQL |
|---|---|---|
| **Data shape** | Fixed tables (rows and columns) | Flexible, each record can differ |
| **Best for** | Structured data | Unstructured data |
| **Relationships** | Strong (joins) | Not the focus |
| **Transactions (ACID)** | Yes | Not the main strength |
| **Scaling** | Not its main strength | Built to spread across hundreds of machines |
| **Examples** | MySQL, PostgreSQL | MongoDB, DynamoDB, Elasticsearch |

## Our Photo App: Which One?

- Our data is **structured**: all photos need the same fields (`id`, `posted_by`, `caption`, `upload_time`, `image_link`).
- Our data is **full of relationships**: users, photos, likes, follows all need to connect to get useful information out.
- This points straight at **SQL**.
- **Decision:** SQL for the core of the app, and within the SQL family, **PostgreSQL**.

## Real Systems Use Both

- Even though we chose SQL, real systems often use **both**.
- Example: **user preferences** (Alan's theme, notification settings, language, etc.):
  - Each user's preferences have a **different shape**.
  - They **change often**.
  - So **NoSQL** works perfectly here.

| Database | Used for |
|---|---|
| **SQL (Postgres)** | Structured data: users, photos, likes, comments, follows |
| **NoSQL (e.g. MongoDB)** | Unstructured data: user preferences, user behavior |

- App servers connect to **both**, and the application code decides which to ask based on the data it needs:
  - Building a user's photo feed → query **Postgres (SQL)**
  - Loading a user's preferences → query **MongoDB (NoSQL)**
- It's just an **if condition** in your code, nothing magical.

## Rule of Thumb

- **If you're not sure which database to choose, start with SQL.**
- SQL will take you further than most people expect.

## Common Misconception

- A database is **not special hardware**.
- Postgres, MongoDB, or any other database is **just a program running on a regular server** with a CPU, RAM, and a disk.
- You can run Postgres or MongoDB on your laptop right now.

## Key Takeaway

- Structured data with relationships → **SQL**. Unstructured, varied, huge-scale data → **NoSQL**.
- Real apps often use **both**, each for the data it fits best.
- Unsure? **Start with SQL.**

# Interview Byte 5 - Question: "SQL or NoSQL?"

This question comes up in almost every design interview. The interviewer asks you to choose between SQL and NoSQL and explain why.

**The "why" is the most important piece.** What earns points is deriving your choice from your **access patterns**.

---

## A Strong Answer

> "My data is relational in nature. Users, photos, and follows are connected with each other. To display the home feed, I need to connect these data points together, which means I will do joins. Therefore, it makes sense to use SQL."
>
> "If I later add a high-volume piece with no relationships, like analytics events, that piece can go to NoSQL."

### What these few sentences cover

- The **structure** of the data
- **Joins**
- **Guarantees**
- The fact that **real systems use both**

---

## What NOT to Say

Don't say things like:

> "I will choose NoSQL because it scales."

The interviewer will ask what exactly stops SQL from handling your workload, and a vague answer won't hold up.

---

## Remember ACID

Remember the word **ACID** before you walk into the interview.

ACID means: **either we write the full transaction, or we write nothing at all.**

---

## Quick Recap

| Do | Don't |
|---|---|
| Derive the choice from access patterns | Pick NoSQL "because it scales" |
| Point out that the data is relational (users, photos, follows) | Skip the reasoning |
| Mention joins for the home feed | Ignore guarantees like ACID |
| Say NoSQL can handle high-volume, relationship-free data (e.g. analytics events) | Treat it as SQL *or* NoSQL only |

# Database Indexing

## The Problem: Queries Get Slow as You Grow

- With 10,000 users everything was fine. Entering the **million-user zone**, some queries start getting slow.
- Example: the home feed used to load in **200 ms**, now it takes **500 ms**.
- This is a real problem you will face in **every system you design**: when the user base grows, some queries get slow.

### Why It Happens: Full Table Scan
- Query: "show all photos uploaded by Alan".
- The database goes to the `photo_details` table and checks **every row one by one**: "Was this uploaded by Alan? No. This one? No..."
- As users grow, the number of rows keeps growing, and we can't scan all rows every time. This is not efficient.

![Full table scan: WHERE posted_by = alan](./assets/database-indexing/indexing-1-full-scan.png)

*The database has to walk through 1 million+ rows just to find Alan's photos (rows 822 and 15k, and so on).*

## The Solution: Indexing

- **Indexing makes queries faster.**
- **Analogy:** the index at the back of a book. For each keyword it tells you which pages it appears on (e.g. "mitochondria" → page 1, 100, 125).
- Same idea in a database: **create an index on a column**.

### How It Works
- Create an index on the `posted_by` column of `photo_details`.
- The index now knows Alan's photos are in rows **822, 15k, and 100k**.
- Every time, the database uses the index to **jump straight to those rows**. This is how we **fast-track** the query.

![Index: the fast track](./assets/database-indexing/indexing-2-fast-track.png)

| index on `posted_by` | rows |
|---|---|
| alan | 822 · 15k · 100k |
| maya | 823 |
| priya | 37 |

### What Happens When a Query Runs
1. The query hits the **index first**.
2. The index points to the **exact rows**.
3. The query **picks up those rows directly**.
4. The database **never touches the rest of the table**.

- The index lives **inside your database** itself.

## So Why Not Index Everything?

- Creating and **maintaining** an index is also a big task.
- Whenever a new row is written (e.g. a new user or a new photo), the index has to be **updated** so it knows where to find that new data.
- **Every new write to the table means extra work to keep every index updated.**
- Lots of indexes = lots of extra work on every write.

![Why not index everything? Every index must be rewritten](./assets/database-indexing/indexing-3-why-not-index-everything.png)

*A new photo from Zoe (row 1M) is added. The `posted_by` index must be rewritten, and so must the `upload_time` and `caption` indexes. Every index must be rewritten.*

**Trade-off:** indexes make **reads faster** but make **writes slower**.

## Which Columns Should the Photo App Index?

| Column | Why |
|---|---|
| `posted_by` | Look up any user's photos quickly |
| `upload_time` | Quickly look up or sort photos by date |

## Golden Rule

- **Do NOT guess which column to index.**
- First, **identify your slow queries**: which ones are actually getting slow?
- Then index the **relevant columns** to make those queries faster.

## How Many Indexes?

- There is **no hard rule**.
- In general, most tables have about **3 to 5 indexes**.
- **Start with zero indexes**, see which queries are slow, then add indexes.

## Key Takeaway

- Without an index: the database scans **every row** (slow at scale).
- With an index: the database **jumps straight to the matching rows** (fast).
- Indexes cost **extra work on every write**, so don't index everything.
- Find slow queries first, then index only the columns they need.

# Caching

## The Problem: The Same Item, Again and Again

- The last lesson sped up queries with an **index**. Now consider a different scenario: fetching the **same item repeatedly** from the database.
- Example: a public figure like Lionel Messi or Cristiano Ronaldo, followed by **millions of people**.
- When they post a photo, millions of people suddenly want to see **that same photo**.
- The database ends up answering **millions of identical queries** for the same photo.
- It doesn't make sense to fetch the same photo from the database so many times.

![The same photo, again and again](./assets/caching/caching-1-same-photo-again-and-again.png)

*Millions of followers all send `GET /photo/4132` through the app to the database. All identical!*

## The Solution: Add a Cache

- A **cache** is a small, **blazing fast store of popular items** that can respond to queries very quickly.
- It sits **in front of the database**, so popular queries are answered **without hitting the database**.
- **Speed reference:**

| Read from | Time |
|---|---|
| Cache | **under 1 ms** |
| Database | **20 to 30 ms** |

## How a Cache Works (Example with Redis)

**Redis** is the example cache used here. A request comes in for the trending photo:

1. The app first checks Redis: "Do you already have this?"
2. Two outcomes:

### Cache Hit
- Redis **has** the item.
- The app takes the photo record from Redis and replies to the user.
- **The database never even knows about the request.**

### Cache Miss
- Redis **doesn't have** the item.
- The app goes to the **database** to fetch it.
- The app **writes the result into the cache**, then returns it to the user.
- Next time any other user asks for this photo, it comes **straight from the cache**.
- So **only the first person** who asks goes through the full database cycle.

![How the cache works: cache miss](./assets/caching/caching-2-how-the-cache-works.png)

*Cache miss: the app asks Redis, Redis doesn't have it, so it is fetched from the DB, then cached.*

## What Goes in the Cache?

For the photo app:
- **The photo record everyone is asking for right now** (e.g. Messi's new post), plus the **metadata of whatever else is trending**.
- **Popular profile cards**: username, display picture, bio, etc. Millions of people open Messi's profile every day, and the profile itself barely changes, so it can be cached.

![What goes in the cache?](./assets/caching/caching-3-what-goes-in-the-cache.png)

### Properties of a Good Cache Entry
- **Small**
- **Read constantly**
- **Changes rarely**

## Closing the Loop: Login Sessions and Redis

- In the earlier lesson (stateless vs stateful), login sessions had to live in a **shared store** that every app server can access.
- That shared store is very often **this same Redis**.
- Login sessions are **tiny, read on every single request, and need to be fast**, which is exactly what a cache is good at.
- So Redis does **two jobs**: **caching hot data** and **holding login sessions**.

## The Hard Part: Two Copies of the Same Data

- Adding a cache means the **same data now lives in two places**: Redis and the database.
- The moment you have two copies, you must ask: **what happens when one changes and the other doesn't?**
- **Example:**
  - A photo record is in the cache.
  - The user **deletes the photo from the database**.
  - Users can **still access the photo from the cache**, even though the uploader deleted it.
- The system becomes **inconsistent**, so we have to be very careful.

![The hard part: two copies](./assets/caching/caching-4-two-copies.png)

*The photo is deleted from the database but is still served from the cache.*

## The Trade-off

- **You get enormous speed**, but you now have to make sure the **cache stays in sync with the database**.

## Key Takeaway

- A cache is a small, very fast store for **popular data**, placed in front of the database.
- **Cache hit** → answered from the cache, the DB is untouched. **Cache miss** → go to the DB, then save the result in the cache.
- Cache items that are **small, read constantly, and rarely changing** (trending photos, popular profile cards, login sessions).
- Cost: **two copies of data** means you must keep them in sync, or users may see stale or deleted data.

# Cache Invalidation

## The Problem: Two Copies Can Drift Apart

- The cache gives faster replies and reduces load on the database.
- But the **database has your data and the cache has a copy of it**. Sooner or later the two copies can become **inconsistent**.
- **Example:** Messi edits his bio.
  - The write goes to the database, so the bio is updated there.
  - The cache still holds the **old bio** and keeps serving it to everyone who visits the profile.
  - The database has the right data, but users see old data.

![The cache holds a copy of your data](./assets/cache-invalidation/cache-invalidation-1-cache-holds-a-copy.png)

*Cache has the old bio, database has the new bio, so another visitor sees the old bio.*

**How do we keep the cache consistent with the database?** There are two tools.

---

## Tool 1: TTL (Time To Live)

- When you write something into the cache, you give it an **expiry time**: "this is good for 60 seconds."
- After 60 seconds, Redis **throws it out automatically**.
- The next request **misses the cache**, goes to the database, pulls a **fresh copy**, and the cache is updated with the new data.

![Tool 1: TTL, time to live](./assets/cache-invalidation/cache-invalidation-2-ttl.png)

*The lazy fix: it waits for the entry to expire. Until then, Alan still sees the old bio.*

### Why It's Called "The Lazy Fix"
- It just **waits for the data to expire**, then fetches the new data. ("Lazy" is not an insult.)
- Users might see the **old value for up to 60 seconds**.
- **Fine for:** data like a follower count, where nobody cares.
- **Not fine for:** data that must be correct the instant it changes in the database. 60 seconds is a long time there.

### TTL's Own Problem: Cache Stampede
- When a **really popular entry expires**, many users are requesting it at that moment, so **all of them get a cache miss at once**.
- Example: the trending photo's 60 seconds run out and it's deleted from the cache. Suddenly **1,000 requests** miss the cache and hit the database with the **identical query at once**.
- This pile-up of queries on the database is called a **cache stampede**.

![Cache stampede](./assets/cache-invalidation/cache-invalidation-3-cache-stampede.png)

*Everyone requests the photo, the cache has nothing (cache miss), and all the requests slam the database.*

### Defense: Stagger the TTLs
- Don't give every cache entry the **same expiry**.
- Example: Messi's photo and Ronaldo's photo are both in the cache. Make sure they **don't expire at the same time**.
- **Stagger** the TTLs slightly: one expires after 60 seconds, the other after **61 seconds**, so hot entries don't die together.

---

## Tool 2: Active Invalidation

- When the data changes in the database, you **reach into the cache and deal with the old copy**.
- Example: a user edits their bio.
  1. The app **writes the new bio to the database**.
  2. At the same time, it **deletes the old bio from the cache**.
  3. The next request **misses the cache** (because we deleted it), goes to the database, and the cache gets the **new entry**.
- **We don't wait for expiry.** The moment the data changes, the old copy is deleted.

![Tool 2: active invalidation](./assets/cache-invalidation/cache-invalidation-4-active-invalidation.png)

*When data changes, delete the old copy from the cache. Cache and database both end up with the new bio.*

### The Catch
- It sounds better, but it's **more work**: every time you write new data, you must **remember to invalidate the cache**.

---

## TTL vs Invalidation: Which One?

- **There is no correct answer.**
- Decide based on **how much old data you can tolerate**, which you already answered when thinking about the app's requirements.

| Data | Tolerance for old data | Choice |
|---|---|---|
| Trending feed | A few seconds old is fine | **Short TTL**, move on |
| User's privacy setting (public or private photos) | **None, not even a second**, since old data could show private photos to the wrong people | **Cache invalidation** |

## Industry Default Benchmarks

| Data | Approach |
|---|---|
| Home feed | **30-second TTL** |
| Profile card | **A few minutes TTL** (profiles change rarely) |
| Trending list | **60-second TTL** |
| Anything **security-related** (privacy settings, permissions) | **No TTL at all, only active invalidation** |

- You'll tune these later, but these defaults are acceptable in the industry.

## Key Takeaways

- Adding a cache creates a new problem: the cache can hold **stale data**.
- **TTL**: simple and lazy, with data expiring on a timer. Watch out for **cache stampede**, and **stagger TTLs** to avoid it.
- **Active invalidation**: delete the cache entry when the data changes. More accurate, but more work on every write.
- Pick based on **how stale the data is allowed to be**.
- **The worst bugs aren't when the cache is empty. The worst bugs are when the cache is confidently showing wrong data.**
- Old joke: there are only two hard things in computer science, and one of them is **cache invalidation**.

# Interview Byte 6 - Follow-Up Interview Questions

Caching gets you follow-up questions in almost every interview. Here are the ones to expect.

---

## Question 1: "The cache is full. What will you delete?"

**Common answer: LRU (Least Recently Used).**

Remove the items nobody has accessed for the longest time.

---

## Question 2: "A hot entry expires and 10,000 requests miss the cache at the same moment. What happens?"

This is a **cache stampede** (from the lecture). Use that term in the interview.

### Defenses

Give one defense first:

- Allow **one request to rebuild** the entry while the others **wait**, or briefly receive the **old value**.

Other options:

- **Refresh hot entries before they expire.**
- **Add randomness to TTLs**, so many different entries don't expire at the same time.

---

## Question 3: "How do you keep the cache and the database in sync?"

We already have this answer:

| Situation | Approach |
|---|---|
| Old data is tolerable | Use **TTLs** |
| You can't afford to show old data | Use **active invalidation** |

---

## Bonus Signal

Candidates who **bring up the stampede before the interviewer asks** send a strong, higher signal. It shows you thought about the **failure**, not just the **feature**.

---

## Quick Recap

| Question | Answer |
|---|---|
| Cache is full, what do you delete? | LRU, the least recently used items |
| Hot entry expires and many requests miss? | Cache stampede; let one request rebuild while others wait or get the old value; refresh early; randomize TTLs |
| Cache and database out of sync? | TTLs where stale data is fine; active invalidation where it isn't |

# Replication

## The Problem

- A cache only keeps **hot or famous data**. Most data is not in the cache, so many queries still hit the database.
- The photo app is **read heavy**: users read hundreds of photos. So the database still does a lot of work.
- We only have **one database**. If it goes down, **we lose all our data**. This is a **single point of failure**.

## The Solution: Add Replicas

- To avoid the single point of failure, add **replicas** (copies) of the database.
- Industry standard: **two replicas**. In total, **three copies**: **1 primary + 2 replicas**.
- **Cost goes up**, because we now pay for three databases instead of one.
- Since we're paying for three, **use all three**: distribute the **read queries** across all of them, so the load on the primary drops significantly.
- Which database answers a given query? Add a **load balancer** in front of the databases to balance the read load.

## Reads vs Writes

> **Reads → all three databases. Writes → primary only.**

![Reads go to all three, writes go to the primary only](./assets/replication/replication-reads-all-writes-primary.png)

### Why Writes Go to the Primary Only
We can't write to different databases, because then we don't know which value is true.

**Example:** the primary and replica 1 both have `X = 7`.
1. Update: `X = 9`, written to the **primary**.
2. Another write at the same time: `X = 13`, written to the **replica**.
3. Now the primary has `X = 9` and the replica has `X = 13`.
4. We are confused which one is correct.

- So we **only write in one place: the primary database**.

## How Replicas Stay in Sync

- Copies of the same data are very hard to keep in sync.
- All writes go to the primary. The replicas keep an **open connection** to the primary and **stream the data** from it, which keeps them up to date.

### Replication Lag
- Replicas copy from the primary, so they are **always slightly behind** it. This delay is called **replication lag**.
- It usually takes a **few milliseconds** for the latest data to reach the replica.

### Eventual Consistency
- The primary and replicas are **not consistent at this moment**, but they **will become consistent eventually**.
- This is called **eventual consistency**: the replica doesn't have the newest write yet, but it will.

## The Bug Replication Lag Creates

1. Alan uploads a new photo. The write goes to the **primary**.
2. Half a second later, Alan **refreshes his profile** (a read).
3. The read is sent to **replica 2**, which **hasn't received the new photo yet**.
4. Alan's own profile shows **no photo** for a short while.

- **The data was never lost.** The photo was safe in the primary the whole time. The replica was just slightly behind.

### The Fix
- When a user reads **their own recent data**, send that read to the **primary**, because it surely has the latest data.
- Alan's own profile reads from the primary, so he **always sees his own photo immediately**.
- When **other users** open Alan's profile, their reads can go to the **replicas**. If they see the new photo half a second late, it hurts no one.

## Strong vs Eventual Consistency

| | Strong consistency | Eventual consistency |
|---|---|---|
| **Meaning** | Every read is **guaranteed to return the latest data** | Replicas may be slightly behind, but catch up eventually |
| **How** | Read from the **primary** (it always has the latest data) | Read from **replicas** |
| **Cost** | Adds load back on the primary, the load we were trying to reduce | Cheap, spreads load |

- So we **don't make everything strongly consistent**.
- Most of a photo app is perfectly fine with **eventual consistency**.
- **Deciding which part of the app needs which consistency is a real skill in system design.**

## Failover

- What if the **primary dies**? The app does **not** go down.
- We **promote one of the replicas to become the new primary**.
- This promotion is called **failover**.

## Benefits of Replication

1. **Replicas take the read load**, reducing the burden on the primary.
2. **Replicas save the app when the primary dies** (failover).

## Dangerous Misunderstanding: Replicas Are NOT Backups

- Say someone on the team runs a **wrong delete query** on the primary and wipes **1 million photo records**.
- Replicas **blindly copy everything from the primary, including mistakes**.
- Within milliseconds, the delete reaches both replicas, and **all three copies are empty**.
- **Replication does not save your data if you make a mistake and delete it.**

### Why You Also Need Real Backups
- A **backup** is a **snapshot of the database**, kept **away from the system**.
- If someone wipes the data on Tuesday, you can **restore Monday night's backup**.

## Key Takeaways

- One database is a **single point of failure**, so add **2 replicas** (3 copies total).
- **Reads** are spread across all copies via a load balancer. **Writes** go to the **primary only**.
- Replicas lag slightly behind the primary (**replication lag**), giving **eventual consistency**.
- For a user's **own recent data**, read from the **primary** (strong consistency). Everyone else can read from replicas.
- If the primary dies, **promote a replica (failover)**.
- Replicas are **not backups**. Keep **real snapshots** stored away from the system.

# Sharding

## The Problem: Data Too Big for One Machine

- With replicas, reads are now spread across three copies of the database.
- But every replica holds **exactly the same data** as the primary. If the primary holds 1 TB, each replica also holds 1 TB.
- Say we reach **50 million users**, with billions of photos, comments, and likes. Eventually the data **won't fit on one database machine**.
- **Replicas can't save us here**, because each replica must hold the same full data as the primary.

## The Solution: Sharding

- Divide the database into **multiple parts**. This technique is called **sharding**.
- Instead of one database holding everything, we **split the data across many databases**, and each holds only a **slice** of the data.
- Each slice is called a **shard**. **One shard = one database machine.**
- Example: spread 50 million users across **4 shards** (shard 0, 1, 2, 3).
- No single database holds everything, but **together they hold everything**.
- **Benefit:** when we run out of space, we simply **add one more shard (machine)**.

## Replication vs Sharding

| | Replication | Sharding |
|---|---|---|
| **What each machine holds** | The **same full data** | Only a **slice** of the data |
| **Solves** | Read load, single point of failure | Data too big for one machine |

## How Do We Know Which Shard Has the Data?

- If Alan opens his profile, which shard holds his data?
- We **can't search all four shards one by one**, since that defeats the purpose of splitting.
- We need a **rule** that tells us which shard to look in.

### Shard Key
- Pick **one field** of the data to split on. This field is the **shard key**.
- For the photo app, the natural shard key is the **user ID**, since every user has a unique ID.

### The Simple Rule: Division (Modulo)
- **Divide the user ID by the number of shards. The remainder is the shard number.**

> **shard = user ID % number of shards**

![Shard key: shard = user ID % shards](./assets/sharding/sharding-shard-key.png)

| User | ID | Calculation | Shard |
|---|---|---|---|
| Alan | 10 | 10 % 4 = 2 | **Shard 2** |
| Priya | 13 | 13 % 4 = 1 | **Shard 1** |

- This rule is **fast**, and every server can compute it instantly.

## Two Problems With Sharding

### Problem 1: Hot Shard
- By bad luck, **Messi, Ronaldo, and all the other celebrity accounts land on shard 2**.
- Millions of users open those profiles every minute, so **shard 2 carries far more load** than the others.
- **Fix:** pick a different shard key that **spreads users evenly** across all shards. A good shard key scatters Messi on shard 1, Ronaldo on shard 3, and so on, so no single shard is overburdened.

### Problem 2: Adding a Shard Changes the Rule (Worse)
- Our rule divides by the **number of shards**. We used 4 because we had 4 shards.
- The app grows and we **add a fifth shard**. The rule changes from "divide by 4" to "divide by 5".

| User | ID | With 4 shards | With 5 shards | Result |
|---|---|---|---|---|
| Alan | 10 | 10 % 4 = **2** | 10 % 5 = **0** | Rule says shard 0, but his data is still physically on shard 2 |
| Priya | 13 | 13 % 4 = **1** | 13 % 5 = **3** | Rule says shard 3, but her data is still on shard 1 |

*(Priya's row is worked out from the same rule, not from the lesson.)*

- The remainder changes for **almost every user ID**, so **almost all the data has to physically move** to a different shard.
- Imagine moving **billions of photos** between databases just because we added one machine. That's a nightmare.

## The Fix: Consistent Hashing

- The industry fix is **consistent hashing**.
- It makes sure we **move the least amount of data** when we add more shards.
- **The trick:** the rule **doesn't depend on the total number of shards**.
- Each shard **owns a small range of user IDs**. When we add a fifth shard, the new shard takes over **only a small range from only one neighbor**.
- Only those few users move, and **all other shards remain unaffected**.

## When to Use Sharding

- Sharding is the tool you use **when your database can't fit on one machine**.
- Use it **as late as possible**: once you split the data across shards, **joining it back together is the hardest thing to undo**.
- Some databases, like **MongoDB**, have **sharding built in**, so we don't have to implement it ourselves.

## Key Takeaways

- **Sharding** splits data across multiple databases (**shards**), each holding a slice. Add a shard when you run out of space.
- A **shard key** (e.g. user ID) plus a rule (e.g. `user ID % number of shards`) tells you which shard holds the data.
- **Hot shard:** one shard gets too much load. Fix it by choosing a shard key that spreads data evenly.
- **Adding a shard breaks the simple modulo rule** and forces massive data movement. Fix it with **consistent hashing**.
- Shard **as late as possible**.
