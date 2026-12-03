# Day 4 - Timers: think time vs pacing

Plan: [day04-timers-lab.jmx](../scripts/day04-timers-lab.jmx). Every run used TodoApi's
`/lab/delay/200` (the server takes 200 ms), 5 users and 20 seconds, one timer at a time, started with
`-Jtimer=<name>`. Reference: the Timers section of the Apache JMeter component reference.

## Two ideas that are easy to mix up

| | Think time | Pacing |
|---|---|---|
| What it is | A pause **between steps**, like a person reading a page | A **fixed total time for one iteration** (a new iteration starts every N seconds) |
| Fixes | How long a user waits before the next click | How often each user starts a new journey |
| If the app gets slower | The iteration gets longer, because the pause is added to the response time | The iteration stays the same length, until the response time is longer than the pacing |
| Example | 2-5 s between login and browse | One purchase every 60 s per user |

## What each timer did

5 users, 20 s, server time 200 ms:

| Timer | Setting | Requests/s | Avg response | What it does |
|---|---|---|---|---|
| none | - | 23.1 | 214 ms | Requests go back to back: the baseline |
| Constant | 1000 ms | 4.2 | 215 ms | The same pause every time. 5 users / (0.2 + 1.0 s) = 4.2/s |
| Uniform Random | 500 ms + 0 to 1000 ms | 4.2 | 217 ms | A pause between 0.5 and 1.5 s, every value equally likely |
| Gaussian Random | 1000 ms, deviation 300 ms | 4.1 | 223 ms | A pause around 1 s, mostly near the middle |
| Poisson Random | 500 ms + mean 500 ms | 4.3 | 227 ms | The 500 ms offset plus a Poisson-distributed pause, so most pauses are short and a few long |
| Synchronizing | group of 5, no other pause | 23.3 | 212 ms | Holds the threads until all 5 have arrived, then releases them together |
| Constant Throughput | 120 per minute (2/s) | 2.2 | 220 ms | Adds pauses to keep the total near 2 requests/s |
| Precise Throughput | 2 per second | 2.2 | 216 ms | Also targets 2/s, with randomly spread arrivals |
| Pacing (Constant Throughput, this thread only) | 12 per minute | 1.3 | 228 ms | Each user starts one iteration every 5 s |

**Effect on response time:** none of the pauses change a response time, because the pause comes
before the request and is not counted in it. The effect is on **throughput**: more pause, fewer
requests per second.

The exception is a burst. Twenty users each downloading a 3 MB body for 25 seconds:

| Timer | Requests/s | Avg response | 95th percentile | Max | Most requests started within 150 ms |
|---|---|---|---|---|---|
| Uniform Random (spread out) | 19.1 | 44 ms | 81 ms | 572 ms | 8 |
| **Synchronizing** (all together) | 54.7 | **256 ms** | **452 ms** | **2568 ms** | **20** |

When all 20 arrive at the same moment, response times are about six times worse. This is the only
timer that makes response times worse.

## A fixed target rate when the app is slower than the target

The target is 180 per minute (3/s), with 5 users:

| Case | Requests/s | Average response |
|---|---|---|
| App takes 200 ms, Constant Throughput Timer | **3.1** (target reached) | 216 ms |
| App takes 3000 ms, no timer | 1.65 | 3032 ms |
| App takes 3000 ms, Constant Throughput Timer | **1.64** (target missed) | 3016 ms |
| App takes 3000 ms, Precise Throughput Timer | **1.61** (target missed) | 3014 ms |

5 users can do at most 5 / 3.0 s = 1.67 requests/s, however low the pauses are. The throughput timers
only add pauses; they cannot speed users up or create users. The Precise Throughput Timer's page says
the same: it "does not generate threads".

## My three choices

| Need | Timer | Why |
|---|---|---|
| A **realistic user pause** | **Uniform Random Timer** (for example 2000 ms + 3000 ms, giving 2-5 s) | Real people do not wait exactly the same time. A random pause also stops all users from moving in step. A Gaussian timer is a good alternative when most pauses should be near an average. |
| A **simultaneous burst** (for example a flash sale at 12:00) | **Synchronizing Timer** | It is the only timer that holds users back until all have arrived, then releases them together. The burst test above shows its effect: 256 ms against 44 ms on average. |
| A **fixed target TPS** | **Constant Throughput Timer**, or **Precise Throughput Timer** for steadier arrivals | They add just enough pause to keep the total near the target. Use enough threads for the target, and watch that the target is really reached. |

## Self-check

> Which timer gives a fixed TPS, and does it still work when the app is slower than the pacing?

The **Constant Throughput Timer** (or the Precise Throughput Timer) aims at a fixed number of requests
per minute. It does **not** work when the app is slower than that rate allows: it can only make threads
wait longer, never faster. In my test, with a 3-second app and 5 users, the target of 3/s was missed and
the result was 1.6/s, the same as with no timer. To reach the target I would need more threads. The
report must also show the real throughput next to the target, so a missed target is visible.
