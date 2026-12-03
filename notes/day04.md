# Day 4 - Daily summary (2026-12-02)

## What I completed

| Task | Result | Files |
|---|---|---|
| D4.0 Warm-up | Rebuilt from scratch in the JMeter GUI inside 30 minutes (2026-12-03, `14:13`–`14:42`): register, log in, get current user, update bio. Verified via CLI: **5 users, 20/20 samples, 0.00% errors** | [warmup-01.jmx](../scripts/warmup-01.jmx) |
| D4.1 Assertions | All six types, each failed once on purpose, plus a **200 OK marked as failed** | [day04-assertions-lab.jmx](../scripts/day04-assertions-lab.jmx) |
| D4.2 Timers | Seven timers tried with 5 users, plus a burst test and a slow-app test; three choices made | [day04-timers-lab.jmx](../scripts/day04-timers-lab.jmx), [day04-timers.md](day04-timers.md) |
| D4.3 Controllers | All 10 run, each with a comment | [day04-controllers-lab.jmx](../scripts/day04-controllers-lab.jmx) |
| D4.4 Groovy | PreProcessor, PostProcessor, Assertion and Sampler; 5 x 5 with 0 errors | [day04-groovy-lab.jmx](../scripts/day04-groovy-lab.jmx) |
| D4.5 70/30 journey | 100 iterations: **70 browse-only, 30 buying, 0 failures out of 1,310 samples** | [day04-eshop-journey.jmx](../scripts/day04-eshop-journey.jmx) |
| D4.6 Errors | 500, timeout, slow answer and 429 all caught and explained | [day04-errors-lab.jmx](../scripts/day04-errors-lab.jmx), [day04-errors.md](day04-errors.md) |
| D4.7 Modular suite | Four fragments, Module Controllers, one property file; branch, review and merge done **locally** | [eshop-suite.jmx](../scripts/suite/eshop-suite.jmx), [env-local.properties](../scripts/env-local.properties), [day04-pull-request.md](day04-pull-request.md) |
| D4.8 Review | Below | this file |

## How I did it

- **D4.0 time:** On 2026-12-02 I took too long with breaks, so on 2026-12-03 I rebuilt
  [warmup-01.jmx](../scripts/warmup-01.jmx) from a blank Test Plan in the JMeter GUI inside the
  30-minute limit (`14:13`–`14:42`) and verified it from the CLI (`20/20` samples, `0.00%` errors).
- **Scripts:** D4.1 to D4.7 were generated as .jmx files and run from the command line with Claude's
  help, not built in the JMeter GUI.
- **TodoApi changed (D4.6):** I added ASP.NET Core rate limiting to [Program.cs](../apps/TodoApi/Program.cs). It is off
  unless the app starts with `RateLimit__Enabled=true`, so the earlier labs still work.
- **Pull request (D4.7):** the task asks for a pull request on GitHub. Because nothing is pushed yet, I
  made the branch `feature/day04-modular-suite`, reviewed the diff and merged it locally. There is
  **no PR link** until I push.
- **Manual pages:** the JMeter manual statements used in the timer, controller and Groovy notes were
  checked against the Apache JMeter documentation.

## Results worth remembering

- **Timers:** only the Synchronizing Timer makes response times worse: 20 users arriving together had
  a 256 ms average, against 44 ms when they were spread out. A throughput timer cannot reach its target
  when the app is too slow for it (1.6 requests/s against a 3/s target).
- **Rate limit:** exactly 10 requests per 10 seconds were accepted. The 835 rejected requests
  answered in 24 ms, against 745 ms for the accepted ones.
- **Groovy:** a cached Groovy script took 1.7 ms per run; BeanShell took 13 ms; Groovy with caching
  switched off took 23 ms.

## D4.8 - Review against the checklist

I checked the scripts with a small audit (counting samplers, assertions, extractors, timers,
transactions and enabled listeners). I did not have the text of SOP 7.2, so I used the seven points in
the task.

| Check | Suite and journey (the project-grade scripts) | The lab scripts |
|---|---|---|
| Correlated | Yes: tokens, brand and type, product, basket row all read from pages | Where they apply (Groovy lab reads the slug) |
| Data-driven | Yes: each user takes a row of `users.csv` | Groovy lab makes its own users |
| Asserted | **Every** sampler (11 of 11, 12 of 12) | Every sampler in every lab (14/14, 17/17, 8/8, 4/4, 9/9) |
| Think time | Yes: 2-5 s Uniform Random Timer per step (`think.ms`, `think.range` in the suite) | Not needed in labs |
| Transactions | Yes: `TX_NN_<Step>` | Only where the lab is about them |
| Clear names | Yes: `NN_METHOD_path` | Labs use descriptive labels (`C07 Tx on - request 1`) because they teach one thing |
| No GUI listener enabled | Yes: the View Results Tree is switched off | **One exception:** the assertions lab keeps the Assertion Results listener on, because the task asks to view the failures in it |

Gaps I found:

- The warm-up script (D4.0) has a View Results Tree enabled and no think time, so it is a drill, not a
  project-grade script. Two hidden tab characters in header and variable names, pasted by mistake, made
  it fail until I retyped them by hand.

- The older Day 3 scripts (`day03-*`) still have a View Results Tree enabled. They are outside today's
  set, but they break the rule.
- Only the suite is modular. The login form is submitted in five files, so a change to it would
  need five edits unless I switch to the suite.
- The suite does not create the eShop users (it relies on Day 3's setUp).

## Self-checks

**D4.0.** *What did you build first, and why?*
I set up the **HTTP Request Defaults** (`http`, `localhost`, `5050`) and the **HTTP Header Manager**
(`Content-Type` and `Accept` as `application/json`) at the Test Plan level first, before adding any
samplers. That way I didn't have to repeat the server address or JSON headers on all four requests,
and if the port changes later I only fix it in one place. After that, I got the Thread Group
working with a single user and a View Results Tree so I could catch issues early (like `register`
returning `201 Created` instead of `200`) before scaling up to 5 users.

**D4.1.** *Show a 200 OK that is a failure. Why does that matter in a load test?*
In the lab, `POST /lab/echo` answers **200 OK** with a body `{"status":"error","message":"out of
stock"}`. The text assertion "must not contain error" fails it. In a load test an unasserted run counts
this as a success, so the error rate stays at 0% and the fast error pages look like fast responses.
The test shows good numbers while the system is not doing its job.

**D4.3.** *What does "Generate parent sample" change in the report?*
**Ticked:** the transaction is one sample and the requests inside it are its sub-results. Per the JMeter
manual they stay visible in the View Results Tree but no longer appear as separate entries in other
listeners; the report shows one row per transaction, with the total time, and it fails if any
sub-request fails. **Not ticked:** the transaction is an extra, independent sample next to the
requests, so the report shows each request plus a total row. In my XML results the nested structure was
clear (the children sit inside the parent when it is checked). My CSV file still had a row for every
child in both cases, so I read transactions from the report, not from the CSV.

**D4.4.** *Why Groovy and not BeanShell, and what do `vars`, `props` and `prev` give you?*
Groovy can be compiled and cached by JMeter ("Cache compiled script"), BeanShell cannot, and the
JMeter manual advises moving from BeanShell to JSR223 with Groovy. In my test Groovy took 1.7 ms per
run and BeanShell 13 ms. `vars` gives my user's own variables (get and put a value), `props` gives the
properties shared by all users (`-J` values, counters across threads), and `prev` gives the previous
sampler's result (response body, status code, time).

**D4.5.** *Why model browsers and buyers separately instead of one long script?*
Real traffic is mostly people who look and never buy. One long script sends every user through the
basket and checkout, which overloads the database writes and under-tests the catalogue reads, and the
mix of work is what decides where a bottleneck appears. A 70/30 split is also a single number
(`buy.percent`) that I can change when the business expects a different share of buyers.

**D4.7.** *The login form changes in the next release. How many files do you change?*
One: the `Fragment - Login` in the suite. For the older scripts it would be five.

## Problems and how I got past them

- A Module Controller path needed the plan name as well as the fragment name, which I found by
  trying four formats.
- The ForEach Controller did nothing at first: it needs its start and end index settings left out,
  not empty.
- A throughput timer setting written as a function would not load, so the percentage is stored as text.
- In the first timer test the Synchronizing Timer looked like "no timer", because the server was
  fast. It only showed its effect with 20 users downloading a large body.

## Still open

- [x] **D4.0:** repeat the warm-up from scratch inside 30 minutes, and answer "What did you build first, and why?" (completed 2026-12-03)
- [ ] D3.7: the self-check answers must be rewritten in my own words
- [ ] Push Day 3 and Day 4 (Day 2 is already pushed). The local `main` is 3 commits ahead of GitHub, and the Day 3 and Day 4 files are not committed yet
- [ ] D4.7: the GitHub pull request link (after the push)
- [ ] Day 1: the three "The big picture" self-check questions
- [ ] Day 1: test the remaining TodoApi endpoints in Swagger UI

## Today's most important idea (60 seconds)

A script that only checks "did an answer arrive" reports errors as fast responses. Every step needs an
assertion on what came back, the load needs a realistic mix and realistic pauses, and the script must
be built from reusable pieces so one change in the application means one change in the script.

## Next

- Use the suite to build the first real load profile.
