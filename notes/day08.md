# Day 8 - Daily Summary (2026-12-11)

## What I Completed

| Task | Result | Files |
|---|---|---|
| D8.1 Web Vitals | Covered LCP/INP/CLS thresholds (p75), lab metrics, score weights (30/25/25/10/10), lab vs field, Lighthouse 13 insights, and back-end TTFB link | [day08-web-vitals.md](day08-web-vitals.md) |
| D8.2 Lighthouse 30 Runs | Audited `home`, `catalog`, and `login` (desktop & mobile × 5 runs = 30 runs); summarized medians (`91`/`63`, `97`/`66`, `99`/`78`) and top 3 insights | [lh_median.py](../tools/lh_median.py), [day08-lighthouse.md](day08-lighthouse.md) |
| D8.3 Soak Start | Started `PublicApi` (`Production`, logging to `logs/day08-soak.log`), `dotnet-counters` (`day08-soak-counters.csv`), and 60m `70u` soak (`R08-01_soak_70u.jtl`) | [run-log.md](../reports/run-log.md) |
| D8.4 Lighthouse Under Load | Ran 3× desktop Lighthouse on `/` during soak (`12:03:49–12:07:24`): TTFB `60 → 413 ms` (`+353 ms`), LCP `1,443 → 1,791 ms` (`+348 ms`) | [day08-lh-under-load.md](day08-lh-under-load.md) |
| D8.5 Soak Analysis | Plotted full-hour timeline; compared first vs last 10m steady state (`GC Heap 45.9 → 33.9 MB`, `Gen 2 = 0`, `Working Set 229 → 136.5 MB`); verdict: **no leak** | [day08-soak-timeline.png](../reports/day08-soak-timeline.png), [day08-soak.md](day08-soak.md) |
| D8.6 User Flow | Built Puppeteer + Lighthouse flow (`Home` nav → `Login + Add to Basket` timespan → `Basket` snapshot); timespan `TBT = 3,612.5 ms`, `INP = 1,006.2 ms` | [flow-login-basket.mjs](../lighthouse/flow-login-basket.mjs), [day08-flow.md](day08-flow.md), [day08-flow-report.png](screenshots/day08-flow-report.png) |
| D8.7 Slow Query Hunt | Enabled Query Store & EF SQL logging; found `Catalog.Name` scan (`1,149` reads); added `IX_Catalog_Name` (`3` reads); `04_POST` p95 `4,380 → 585 ms` (**7.5× faster**) | [day08-sql.md](../reports/day08-sql.md) |
| D8.8 App Logs Under Load | Inspected `day08-soak.log` (`647,809` lines, `0` server errors); compared `Warning` (`25` lines, `1,904 ms` p95, `79.4%` max CPU) vs `Information` (`434,105` lines, `2,058 ms` p95, `87.2%` max CPU) | [day08-logs.md](day08-logs.md) |

## Self-Checks

**D8.1.** *A page-load audit can't measure INP. What stands in for it, and why?*
**TBT (Total Blocking Time)**—because it sums main-thread tasks > 50 ms during load, which directly predicts whether user clicks would stall.

**D8.2.** *Your score ranged from 78 to 91 across runs. Which number do you report, and why?*
The **median of 5 runs**, because single-run scores fluctuate with OS/CPU jitter and the median represents the repeatable typical user experience.

**D8.4.** *Back-end load raised TTFB by X ms. How much of the LCP change does that explain?*
TTFB rose by **`+353 ms`** (`60 → 413 ms`) and LCP rose by **`+348 ms`** (`1,443 → 1,791 ms`), so back-end TTFB explains **virtually 100%** of the LCP regression.

**D8.5.** *What trend over an hour would make you suspect a leak, and what would rule it out?*
A steady upward slope in `GC Heap Size` and `Working Set` with rising `Gen 2` GCs signals a leak; a flat or declining baseline (`45.85 → 33.86 MB` heap, `0` Gen 2 GCs) rules it out.

**D8.6.** *Why can't a normal Lighthouse run audit the basket page, and what does the timespan step measure?*
A normal audit starts a fresh unauthenticated tab with no login cookies or clicks; the **timespan** step measures `TBT` (`3,612.5 ms`) and real `INP` (`1,006.2 ms`) across actual interactive form/button actions.

**D8.7.** *Scan or seek — what did your plan show, and why did the fix change it?*
A **Clustered Index Scan** (`1,149` logical reads) because `dbo.Catalog` had no index on `[Name]`; adding `IX_Catalog_Name` switched it to a **Nonclustered Index Seek** (`3` logical reads, `7.5×` lower endpoint p95).

**D8.8.** *Which log line would you attach to a bug for the pool-exhaustion run?*
The `Microsoft.EntityFrameworkCore.Database.Connection` / `SqlException` error line stating `"Timeout expired. The timeout period elapsed prior to obtaining a connection from the pool... max pool size was reached"` with its timestamp and route.
