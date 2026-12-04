# Day 5 - Daily Summary (2026-12-04)

## What I Completed

| Task | Result | Files |
|---|---|---|
| D5.0 Warm-up 2 | Conduit: register → create article → add 3 comments → list comments → delete 1 random comment. **5 users, 35/35 samples, 0.00% errors** | [warmup-02.jmx](../scripts/warmup-02.jmx) |
| D5.1 App Prep | Published `PublicApi` (`Release`), ran in `Production` with env-var connection strings, seeded 1,000 items via setUp Thread Group (`1,013` rows in `dbo.Catalog`, `0.00%` errors) | [day05-seed-catalog.jmx](../scripts/day05-seed-catalog.jmx), [day05-app-prep.md](day05-app-prep.md) |
| D5.2 Workload Modelling | Installed `jpgc-casutg` (3.1.1) & `jpgc-tst` (2.6); documented Little's Law (`100 users`), 20 TPS mix table (`12 / 5 / 3 TPS`), open vs closed models | [day05-workload.md](day05-workload.md) |
| D5.3 PublicApi Script | Property-driven script (`users`, `rampup`, `duration`, `host`), 60/25/15 mix, transactions, assertions, think time. **5-user smoke run: 47 tx, 0% errors (59.6% / 25.5% / 14.9%)** | [eshop-api-main.jmx](../scripts/eshop-api-main.jmx) |
| D5.4 CLI & Dashboard | Ran 50u (`30.96/s`, `0%` err), 100u (`60.93/s`, `0%` err), 200u (`64.57/s`, `18.29%` err, LocalDB 15s timeouts); regenerated `R05-01` report with `-g` | [day05-dashboard.md](day05-dashboard.md), [run-log.md](../reports/run-log.md) |
| Week 1 Challenge | 20 CSV users registered in `setUp`; 20u × 5 min non-GUI run on Conduit (`2,499` samples, `7.80/s`, `1.80%` err from concurrent delete/favourite `404` race) | [week1-challenge.jmx](../scripts/week1-challenge.jmx), [week1-challenge-users.csv](../data/week1-challenge-users.csv), [week1-challenge.md](week1-challenge.md) |

## Self-Checks

**D5.0.** *How did you pick which comment to delete?*
In `04_GET_list_comments`, I used a **JSON Extractor** with `$.comments[*].id` and **Match No. = `0`** (with default `NOT_FOUND`). Setting Match No. to `0` tells JMeter to pick a **random** comment ID from the returned array rather than always deleting the first one, then `05_DELETE_comment` deletes `/api/articles/${slug}/comments/${commentId}`.

**D5.1.** *Name three ways a Debug build or Development mode would distort your numbers.*
1. Unoptimized IL (Debug build) disables compiler optimizations and inlining, inflating CPU and response times.
2. `Development` logging (`Information` level) writes every HTTP request and EF Core SQL query to stdout synchronously, bottlenecking I/O.
3. Developer middleware (detailed exception pages, Swagger/diagnostics) adds per-request memory and CPU overhead not present in `Production`.

**D5.2.** *Which thread group would you use for a step-up load test, and which for a fixed-TPS test? Why?*
- **Step-up load test:** **Concurrency Thread Group** (or **Ultimate Thread Group**) to step up active users and hold steady plateaus.
- **Fixed-TPS test:** **Arrivals Thread Group** (or **Concurrency Thread Group + Throughput Shaping Timer**), because an open model keeps arrivals fixed at the target TPS even when response times rise.

**D5.3.** *How will you check that the mix you got was really 60/25/15?*
Check the `Samples` column in the HTML dashboard's **Statistics** table (or `statistics.json`) for the three main transactions (`TX_01_ListCatalog`, `TX_02_GetCatalogItem`, `TX_03_CreateUpdateCatalogItem`), excluding `TX_00_Authenticate`:
- In `R05-01` (50u): `4,829 / 8,036 = 60.1%`, `2,004 / 8,036 = 24.9%`, `1,203 / 8,036 = 15.0%`.

**D5.4.** *From 100 to 200 users, what happened to throughput and p95, and what does that suggest?*
Throughput plateaued (`60.93/s` → `64.57/s`, +6%) while total p95 jumped ~14.6× (`1,061 ms` → `15,515 ms`) and errors rose from `0%` to `18.29%` (`SqlException` 15s timeouts). The system hit saturation between 100 and 200 users, bottlenecked on `(localdb)\MSSQLLocalDB` connections/queries.

## Week 1 Challenge Revision Plan (Day 6–7 Warm-ups)

- **Concurrent delete vs favourite race (`03b_POST_favourite_article` 404s):** Filter `favSlug` to pre-seeded/non-deleted articles (or favourite before deleting in a separate user group) so the 20-user challenge achieves **0.00% errors**.

## Competency Self-Rating (Week 1)

*(Note: The course syllabus "section 3" rubric text is not in this repository, so ratings below reflect the core Week 1 skills practiced through Day 5 on a 1–5 scale.)*

| Competency | Rating (1–5) | Evidence / Next Step |
|---|---|---|
| JMeter scripting & correlation | 4 / 5 | Built `warmup-02`, `eshop-api-main`, and `week1-challenge` with JSON extractors, Groovy PreProcessor, and no hard-coded IDs/tokens |
| Assertions, think time & SOP structure | 4 / 5 | Every sampler asserted; `TX_NN_` naming and Uniform Random Timers applied; GUI listeners disabled |
| Workload modelling & plugins | 4 / 5 | Applied Little's Law, 60/25/15 mix, and installed Custom Thread Groups + Throughput Shaping Timer |
| App prep & CLI/dashboard analysis | 4 / 5 | Published `Release` / `Production`, seeded 1,013 rows, ran 50/100/200u tests, diagnosed LocalDB 15s saturation |
