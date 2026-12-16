# Learning System Design
sc: https://www.youtube.com/watch?v=SE2KF-vxvS0

# Ask 2 Questions Before You Design
1. What should it do? (Functional)
Functional = What it does.
Just like the feature of the app, like this is the things you can see in the app and test such as:
- sign up
- upload a photo
- follow a user
- like + comment
- scroll the feed

2. How well must it do? (Non-functional)
Non-functional = How well, or describe the quality of the system.
These aren't features, they are quality like speed, durability, scale, availability, cost.
Such as:
- The feed loads, but does it load in half a second? or does it load in 8 seconds?
- The photo can be uploaded, but can the photo survive if the disk fails?
- The app works for 100 users, but does it still work for a million?

# Decide Which Components This App Actually Needs And Which Can Leave Out - By Asking Questions
Faster system usually costs more money. App that never goes down needs extra machines sitting idle. You can't just add whatever you want to the system. You have to decide which components this app actually needs and which ones it can leave out, **By Asking Questions**.

- How many users? growing how fast?
We will assume our app has 10.000 users today and users are doubling every few months months. So we design for a millions we are heading towards, Not the 10.000 we have right now.
- Is the app Read-Heavy or Write-Heavy?
For a photo sharing app, people scroll their feed way more than they post. Basically we can say people scrolling photos (Read) more than they upload (Write). Therefore it makes sense you spend your effort on the reading path.
- What can you never lose? and what you can afford to lose?
We cannot afford user's uploaded photos, if we lose it equals to lost a customer for life. But the count of likes of a photo can be off by three for a few seconds, probably nobody's going to notice.
Knowing the differences tells where to spend money on durability and where to relax. Because

14:10
