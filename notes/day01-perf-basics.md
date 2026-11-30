# Day 1 - Performance engineering foundations

## 1. Why performance testing matters

- **Speed** - users leave when pages are slow; every extra second costs conversions. We measure
  how fast each transaction responds, not just whether it works.
- **Stability** - an app that is fast for 5 minutes but leaks memory or drops connections after
  6 hours is not production-ready. We check that behaviour stays the same over time.
- **Scalability** - when users double, does the system keep response times by adding resources,
  or does it fall over? We check how performance changes as load grows.
- **Capacity** - how many users / transactions per second the current hardware can serve before
  breaking the NFR. This tells the business when it must scale or buy more.

Functional tests prove *it works for one user*; performance tests prove *it keeps working for
many users, for a long time, on the hardware we actually have*.

## 2. Test types and the question each answers

| Test type | Question it answers |
|---|---|
| **Smoke** | Does the script and environment work at all with 1-2 users? (sanity check before real runs) |
| **Load** | Does the system meet its NFRs at expected / peak normal load? |
| **Stress** | Where does it break, and how does it fail (gracefully or badly)? Push past peak until errors. |
| **Spike** | What happens when load jumps suddenly (flash sale, marketing email) and then drops? Does it recover? |
| **Soak (endurance)** | Does it stay stable over many hours - memory leaks, connection-pool exhaustion, growing logs? |
| **Volume** | Does it still perform when the database / files are large (millions of rows), not just when empty? |
| **Scalability** | If I add CPU / instances, does throughput grow in proportion? |
| **Capacity** | What is the maximum load the system can take while still meeting the NFR? |
| **Baseline** | What are today's numbers, so future runs have something to compare against? |
| **Benchmark** | How do we compare against a standard, competitor or previous release under the same conditions? |

## 3. Performance-testing lifecycle

1. **Requirements** - collect NFRs: which transactions, what response time, what load, what error rate.
2. **Planning** - decide test types, scope, environment, tools, schedule, entry/exit criteria.
3. **Workload model** - turn business volumes into a test: which journeys, what mix (%), how many
   users, TPS per transaction, think time, pacing.
4. **Scripting** - record/write JMeter scripts, add correlation (dynamic values), parameterisation
   (test data), assertions, transaction names.
5. **Environment and test data** - production-like environment, enough unique users/products,
   data reset between runs.
6. **Execution** - smoke first, then baseline, then the planned tests with proper ramp-up.
7. **Monitoring** - watch servers, database, app during the run (CPU, memory, DB waits, GC, errors).
8. **Analysis** - compare results to NFRs, find where time is spent, correlate client numbers
   with server metrics to locate the bottleneck.
9. **Reporting** - pass/fail per NFR, graphs, findings, risks, recommendations - in language
   stakeholders understand.
10. **Tuning** - developers / DBAs fix the bottleneck (index, cache, pool size, code).
11. **Retest** - run the same test again and compare with the baseline to prove the fix helped.

It is a loop: tuning → retest repeats until NFRs are met.

## 4. NFR, SLA, SLO, KPI

| Term | Meaning (my words) | Example |
|---|---|---|
| **NFR** (non-functional requirement) | The measurable requirement I test against. | "p95 of Checkout ≤ 800 ms at 50 TPS with < 1 % errors." |
| **SLA** (service level agreement) | A promise to a customer, usually with penalties if broken. | "The store is available 99.9 % per month; otherwise the customer gets a 10 % credit." |
| **SLO** (service level objective) | Internal target, stricter than the SLA, so we never get near breaking it. | "99.95 % of requests succeed and p95 latency < 500 ms over a 30-day window." |
| **KPI** (key performance indicator) | A number the business tracks to judge success. | "Checkout conversion rate", or "average orders per hour on Black Friday". |

## 5. Core terms

- **Virtual user (VU)** - a simulated user created by the load tool (a JMeter thread) that runs the script.
- **Concurrency** - how many users are active at the same moment (not the same as total users).
- **Transaction** - a named business step we measure, e.g. "Login" or "Add to basket"; may include several HTTP requests.
- **TPS** (transactions per second) - how many transactions complete each second; the main load measure.
- **Think time** - pause that imitates a real user reading/typing between steps.
- **Pacing** - the fixed time between the start of one iteration and the next; controls TPS per user.
- **Ramp-up** - the period over which users are added gradually instead of all at once.
- **Steady state** - the period after ramp-up when load is constant; results are measured here.
- **Response time** - time from sending a request to receiving the full response.
- **Throughput** - work done per unit of time (requests/s, TPS or KB/s).
- **Error rate** - failed requests ÷ total requests, as a percentage.
- **Percentile** - pXX = XX % of requests were this fast or faster (p95 = 800 ms → 95 % ≤ 800 ms).
- **Bottleneck** - the single resource that limits the whole system (CPU, DB lock, pool, network...).

## 6. Average vs median vs p90 by hand

Made-up response times (ms), 10 samples with one outlier:

`120, 130, 125, 140, 135, 128, 132, 138, 122, 2000`

Sorted: `120, 122, 125, 128, 130, 132, 135, 138, 140, 2000`

- **Average** = sum ÷ count = (120+122+125+128+130+132+135+138+140+2000) ÷ 10 = **3170 ÷ 10 = 317 ms**
- **Median** = middle of sorted list; with 10 values = average of 5th and 6th = (130 + 132) ÷ 2 = **131 ms**
- **p90** (nearest-rank method): rank = ceil(0.90 × 10) = 9 → 9th value = **140 ms**
  (JMeter / Excel interpolation methods may give a value between 140 and 2000; the method must be
  stated in the report.)

What each hides:

- **Average** hides the shape - one 2 s outlier makes everything look 2.5× slower than any normal user felt.
- **Median** hides the tail completely - half of users could be suffering and the median would not move.
- **p90** hides the worst 10 % - here it shows 140 ms, while 1 user in 10 waited 2 seconds.

→ Always report several percentiles (p50, p90, p95, p99) plus max, never the average alone.

## 7. USE and RED methods

- **USE** (for each *resource*: CPU, memory, disk, network, DB pool) - check **U**tilisation (how
  busy), **S**aturation (how much work is queued waiting) and **E**rrors; it finds *which resource* is the bottleneck.
- **RED** (for each *service / endpoint*) - check **R**ate (requests per second), **E**rrors (failed
  per second) and **D**uration (response-time distribution); it shows *what the user experiences*.

## 8. Self-check (from D1.3)

> "Which test type answers 'Will it handle peak traffic?', 'Does memory leak overnight?' and
> 'Where does it break?' - and what NFR would each need?"

| Question | Test type | NFR it needs |
|---|---|---|
| Will it handle peak traffic? | **Load test** at peak load (or spike test for sudden peaks) | "p95 Checkout ≤ 800 ms at 50 TPS peak with < 1 % errors." |
| Does memory leak overnight? | **Soak / endurance test** (8-12 h at normal load) | "Over 8 h at 30 TPS, p95 stays within 10 % of the first hour, memory returns to baseline after GC, errors < 0.5 %." |
| Where does it break? | **Stress test** (increase load step by step past peak) | "System must handle at least 2× peak (100 TPS) before p95 > 2 s or errors > 5 %, and recover within 5 min when load drops." |

## 9. Self-check questions from "The big picture" (1-3 · Start here page)

<!-- TODO: copy the three questions from the course page and answer them with notes closed. -->

1. _question_ -
2. _question_ -
3. _question_ -
