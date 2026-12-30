# 3. Channel report and January plan

From your two Studio screenshots (26 Dec 2026), `docs/PERFORMANCE.md` and the public pages of other channels.

## What your screenshots show

| Number | Value | Meaning |
|---|---|---|
| Views, 28 days | 32.4K | About one video a day at about 1,200 each |
| Watch time, 28 days | 66.8 hours | **About 7.4 seconds per view** |
| Subscribers | 64 (+10) | About 1 new subscriber per 3,200 views |
| New viewers | 97% | Almost nobody comes back |
| Regular viewers | 0% | No habit or series yet |
| Snow video, average viewed | 49.4% of 32.9 s | People leave about halfway |
| Likes on recent videos | 4-7 per 1,000-1,200 views | About 0.3-0.7% |
| Comments on the last five videos | 0 | The question on screen gets no answers |

**The most useful signal is flags.** Your top three videos this month are all flags (Mexico 1.8K, Indonesia 1.4K, Vietnam 1.4K). All three comments on your dashboard are on flag videos: "my flag!!!", "I guessed" and "Do Jordan next".

**The dip in the chart (about 17-21 Dec)** matches videos 79-83: sort race 90 views, Christmas pendulum 9, five teams 370, doors 1,128, triangle dominoes 580.

**One number to check.** The card says 75% YouTube search and 25% channel pages, but your notes say 97% comes from the Shorts feed. The card probably leaves out the Shorts feed. Look at Insights > Content > Shorts to confirm.

## Why views stop at 1,000-1,500

Correction (2026-12-29): the 23 Dec notes had the numbers the wrong way round. They were the share who swiped away, not the share who stayed. Studio shows dominoes (video 77) kept 32% of viewers, the sort race 13%, five teams 19% and the triangle dominoes 19%. So my first answer was right: the main problem is people swiping away in the first seconds.

What the evidence supports now:

1. **YouTube tries every video on a small group, and most of that group swipes away (about 57% on a typical video, 70-87% on dominoes, teams and sorting).** The few who stay rarely like, comment, subscribe or come back.
2. **The videos end weakly.** The answer is often visible early, and then the video keeps going.
3. **The picture is small** compared with similar channels that get more views.
4. **There is no reason to return.** The channel has 16 formats and only flags bring people who care about the subject.

Points 2 and 3 are facts about your videos. That they cause the low views is my best explanation, not proven.

## What similar channels do

| Channel | Subscribers | Typical views | What they repeat |
|---|---|---|---|
| @SimLeagueHQ | 1.19K | 36,000 | Country against country, 10-11 s |
| @BouncyPhysics | 13.5K | 132,000 | "Pick your colour or country" |
| @SatisfyingPhysicsSimulation | 14.3K | About 45,000 | Balls filling everyday objects, about 16 s |
| You | 64 | About 1,270 | 16 different formats |

The first two rows come from your own study of 30 Nov (`docs/archive/COMPETITORS.md`). **Country videos work for a channel with only 1.19K subscribers, and flags are already your best subject.** That is why I built the flag race.

## January calendar

One video every two days at 17:00 IST. This replaces section 4 of `RELAUNCH_2027-01-01.md`. Videos 88-92 stay as scheduled until 30 Dec.

| Date | YouTube | Instagram (Reel, 17:00 every day) |
|---|---|---|
| Wed 30 Dec | - | 89 Canada flag |
| Thu 31 Dec | - | 92 Happy 2027 |
| Fri 1 Jan | Short 98 Brazil or Mexico (scheduled) | 98 |
| Sat 2 Jan | LONG: 16 Countries cup (scheduled) | 90 planets |
| Sun 3 Jan | - | 91 basketball |
| Mon 4 Jan | Short 101 India or Vietnam (cup match 1) | 101 |
| Tue 5 Jan | - | 104 Philippines or Turkey |
| Wed 6 Jan | Short 116 Which flag is it? Flag #10 (Jordan) | 116 |
| Thu 7 Jan | - | 105 Brazil or Italy |
| Fri 8 Jan | Short 106 Indonesia or USA (cup match 6) | 106 |
| Sat 9 Jan | LONG: planet race (scheduled) | 103 Japan or France |
| Sun 10 Jan | - | 107 Mexico or Nigeria |
| Mon 11 Jan | - (open) | - (open) |
| Tue 12 Jan | - | 108 Canada or Jordan |
| Wed 13 Jan | - (open) | - (open) |
| Thu 14 Jan | - | 109 Vietnam or Argentina |
| Fri 15 Jan | - (open) | - (open) |
| Sat 16 Jan | LONG: week 3, a new type (to build) | 110 Japan or Turkey |
| Sun 17 Jan | - | 111 Brazil or USA |

RULE (set 2026-12-29): one long video a week (Saturday 17:00 YouTube); YouTube Shorts on Monday, Wednesday and Friday 17:00 (one, then a day off); Instagram one Reel every day at 17:00. The Shorts and Reels of a week are clips of that week's long video (a match or a heat), and say "Full video" with its link (description on YouTube; the Instagram caption says where to find it, links do not click). On Mon/Wed/Fri YouTube and Instagram show the same Short. The long video itself goes to YouTube only. Slots are in `config/status.v1.json` (`plan_slot` for YouTube, `ig_slot` for Instagram). Not placed yet: 93, 94, 95, 96, 97, 99, 100, 102, 103 (YouTube), 112-115 and planet Shorts 117-119 (made, waiting for a slot). Changed 2026-12-30: Shorts 101, 116 and 106 are the three scheduled on YouTube for Jan 4, 6 and 8.

Keep 93 and 96 in reserve. They are ready, but they still have the least on screen.

Videos 95, 97 and 94 test the new look on old formats. The flag races test a new idea. This way you learn which of the two helps.

## How to decide

Read each video 3 days after posting.

| Result | What to do |
|---|---|
| A flag race passes 2,500 views | Make 5 more, using countries people ask for in comments |
| Races stay near 1,200 but get 5 or more comments each | Keep the idea, change the first second |
| Dominoes, pendulum and teams all beat their old median by 50% | Use the clean look on everything |
| All six stay at 1,000-1,500 with few comments | The look was not the problem. Stop these formats and test a bigger idea |

2,500 is above your best video so far (2,103). These limits are my judgement, not YouTube rules.

Write down five numbers per video: views, stayed to watch, average percentage viewed, comments and new subscribers.

## Small jobs that help

1. **Reply to the three comments.** Tell @icegamer7 that Jordan is coming, then make it: this is a free idea from a real viewer. You need a Jordan flag picture in a paint spec first.
2. **Pin a question** on each new video within the first hour. Fix F in file 1 must be in place first.
3. **Instagram is behind.** At commit `ec62bba`, videos 80-87 were past their time and not posted, because the job sends one video per run and GitHub runs it late. Remove the `ig_slot` of 80 and 86, which are Christmas videos, so newer ones go out sooner.
4. **Do not spend time on** hashtags, posting hour or retitling old videos.

## What I still need from you

For one flag video and the snow video, open the video in Studio > Analytics > Engagement and send:

- "How many chose to view", or "Stayed to watch"
- The audience retention graph

The graph shows the exact second people leave. It is the most important number we do not have.

## What to expect

Going from 1,200 to 1 million views is not something anyone can promise. Even CodeCraftedPhysics, with 484K subscribers, has recent videos at 45K next to one at 30M. A good January result is one video above 2,500 and viewers who comment about their country.
