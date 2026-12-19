# Learning System Design

sc: https://www.youtube.com/watch?v=SE2KF-vxvS0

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
