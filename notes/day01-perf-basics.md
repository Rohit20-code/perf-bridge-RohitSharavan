# Day 1 - Performance engineering foundations

## 1. Why performance testing matters

A functional test tells me the app works for one person. A performance test tells me whether it
still works when many people use it at once, for a long time, on the hardware we actually have.
It covers four things:

- **Speed:** people leave slow pages, so I need to know how long each step takes.
- **Stability:** an app can look fine for five minutes and still fail after six hours because of a
  memory leak or lost connections.
- **Scalability:** when users double, does the app keep up if we add resources, or does it fall over?
- **Capacity:** how much load the current setup can take before it misses its targets. This tells
  the business when to scale.

## 2. Test types and the question each one answers

| Test type | The question it answers |
|---|---|
| Smoke | Do my script and environment work at all with one or two users? |
| Load | Does the system meet its targets at the expected load, including the usual peak? |
| Stress | Where does it break, and does it fail gracefully or badly? |
| Spike | What happens when load jumps suddenly, like during a flash sale, and does it recover? |
| Soak | Does it stay healthy over many hours, or do leaks and used-up connections show up? |
| Volume | Is it still fast when the database holds a lot of data? |
| Scalability | If I add CPU or servers, does throughput grow to match? |
| Capacity | What is the most load it can handle while still meeting the targets? |
| Baseline | What are the numbers today, so I have something to compare later runs against? |
| Benchmark | How do we compare with a standard, a competitor or the previous release? |

## 3. The performance testing lifecycle

1. **Requirements:** agree which transactions matter, how fast they must be, at what load, and how
   many errors are acceptable.
2. **Planning:** choose the test types, scope, environment, tools, dates, and when testing can start
   and stop.
3. **Workload model:** turn business numbers into a test: which user journeys, in what mix, how many
   users, what TPS, with what think time and pacing.
4. **Scripting:** build the JMeter scripts, handle dynamic values (correlation), feed in test data
   and add assertions.
5. **Environment and test data:** get an environment close to production, with enough users and
   products, and a way to reset the data.
6. **Execution:** run a smoke test first, then a baseline, then the planned tests.
7. **Monitoring:** watch the app, servers and database while the test runs.
8. **Analysis:** compare results with the targets and match slow periods to server metrics to find
   the bottleneck.
9. **Reporting:** say what passed and failed, show the evidence, and recommend next steps in words
   stakeholders understand.
10. **Tuning:** developers or DBAs fix the problem, for example with an index, a cache or a bigger pool.
11. **Retest:** run the same test again to prove the fix worked.

Tuning and retesting repeat until the targets are met.

## 4. NFR, SLA, SLO, KPI

| Term | What it means | Example |
|---|---|---|
| NFR (non-functional requirement) | The measurable requirement I test against | p95 of Checkout ≤ 800 ms at 50 TPS with < 1% errors |
| SLA (service level agreement) | A promise to a customer, often with a penalty if we break it | The store is up 99.9% of each month, or the customer gets a 10% credit |
| SLO (service level objective) | Our own stricter target, so we stay safely inside the SLA | 99.95% of requests succeed and p95 stays under 500 ms over 30 days |
| KPI (key performance indicator) | A number the business tracks to see how it is doing | Checkout conversion rate |

## 5. Core terms

- **Virtual user:** a fake user created by the load tool. In JMeter it is a thread.
- **Concurrency:** how many users are active at the same moment, which is not the total number of users.
- **Transaction:** a named business step that I measure, such as "Add to basket". It can contain
  several requests.
- **TPS:** transactions completed per second.
- **Think time:** the pause that copies a real user reading or typing.
- **Pacing:** the gap from the start of one iteration to the start of the next. It controls how much
  load each user creates.
- **Ramp-up:** the time taken to bring users in gradually.
- **Steady state:** the stretch after ramp-up where load stays constant. This is what I measure.
- **Response time:** the time from sending a request to getting the full response back.
- **Throughput:** how much work gets done per unit of time, such as requests or kilobytes per second.
- **Error rate:** the percentage of requests that fail.
- **Percentile:** p95 = 800 ms means 95% of requests took 800 ms or less.
- **Bottleneck:** the one resource that is holding everything else back.

## 6. Average, median and p90 by hand

My ten made-up response times in ms, with one outlier:

`120, 130, 125, 140, 135, 128, 132, 138, 122, 2000`

In order: `120, 122, 125, 128, 130, 132, 135, 138, 140, 2000`

- **Average:** the total is 3170, and 3170 ÷ 10 = **317 ms**.
- **Median:** the middle two values are 130 and 132, so (130 + 132) ÷ 2 = **131 ms**.
- **p90:** using the nearest-rank method, 90% of 10 is the 9th value, which is **140 ms**. Tools that
  interpolate give a higher number, so a report should say which method was used.

What each one hides:

- **Average:** it hides what a typical user felt. One slow request pushed it to more than double the
  normal time.
- **Median:** it hides the slow end completely. Nearly half the requests could get much worse and it
  would barely change.
- **p90:** it hides the worst 10%. It says 140 ms, but one request in ten took 2 seconds.

So I should report several percentiles and the maximum, not just one number.

## 7. USE and RED

- **USE** is for each resource (CPU, memory, disk, network): check **utilisation** (how busy it is),
  **saturation** (how much work is waiting) and **errors**.
- **RED** is for each service: check **rate** (requests per second), **errors** (how many fail) and
  **duration** (how long they take).

USE helps me find which resource is struggling. RED shows what users are experiencing.

## 8. Self-check: which test answers which question?

| Question | Test | NFR it needs |
|---|---|---|
| Will it handle peak traffic? | Load test at peak load (spike test if the peak is sudden) | p95 of Checkout ≤ 800 ms at 50 TPS with < 1% errors |
| Does memory leak overnight? | Soak test, 8 to 12 hours at normal load | Over 8 hours at 30 TPS, p95 stays within 10% of the first hour, memory does not keep growing and errors stay under 0.5% |
| Where does it break? | Stress test, raising load in steps past the peak | Handles at least 100 TPS (twice the peak) before p95 passes 2 s or errors pass 5%, and recovers within 5 minutes |

## 9. Self-check questions from "The big picture" (1-3 · Start here page)

<!-- TODO: copy the three questions from the course page and answer them with notes closed. -->

1. _question_ -
2. _question_ -
3. _question_ -
