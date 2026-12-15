# Day 10.2 — One-Page Release-2 Test Plan

**Author:** Rohit Sharavan · **Target Build:** `apps/eShopOnWeb` (`release-2`) · **Written:** Before `R10-00` smoke run

## 1. Scope & Transactions at Risk (from `git diff baseline..release-2`)
- **In Scope:** eShopOnWeb `PublicApi` (`https://localhost:5099`) and `Web` home page (`https://localhost:5001/`).
- **Transactions at Risk:**
  1. **`TX_01_ListCatalog` (`GET /api/catalog-items`, 60% mix):** High risk — `ListAsync(filterSpec).Count` loads all 4,161 rows instead of `CountAsync`. Expect higher p95, CPU, and GC heap growth.
  2. **`TX_02_GetCatalogItem` (`GET /api/catalog-items/{id}`, 25% mix):** High risk — 128 KB LOH `byte[]` allocation + `Task.Delay(45).GetAwaiter().GetResult()`. Expect p95 jump (≥ 45 ms), LOH/GC Heap growth, and `ThreadPool Queue Length` queueing.
  3. **`TX_03_CreateUpdateCatalogItem` (`POST`/`PUT`, 15% mix):** Indirect risk from shared thread-pool / GC contention.
  4. **Web Home Page (`/`):** Unchanged in diff; run 5× Desktop Lighthouse to verify no regression.

## 2. Baseline Validity Decision
- **Decision:** **Reuse Day 9 baseline runs (`R09-01`, `R09-02`, `R09-03`) and Day 9 Web Lighthouse medians.**
- **Justification:** Identical laptop hardware, identical `dbo.Catalog` row count (**4,161 rows**, verified after `R09-06` `tearDown`), identical `Release`/`Production` build settings (`Logging__LogLevel__Default=Warning`), identical `scripts/eshop-api-main.jmx` script, and identical load profile (**100 users, 20 s ramp-up, 120 s duration**).

## 3. Workload & Execution Schedule
1. **Smoke (`R10-00_smoke_5u`):** 5 users, 5 s ramp-up, 30 s — must pass with **0.00% errors**.
2. **Release-2 Load Runs (`R10-01_rel2_100u`, `R10-02_rel2_100u`):** 100 users, 20 s ramp-up, 120 s each; restart `PublicApi.dll` cleanly before each run; collect `dotnet-counters` CSV (`System.Runtime`, `Microsoft.AspNetCore.Hosting`, `Microsoft-AspNetCore-Server-Kestrel`); `tearDown` deletes created `LoadItem_*` rows.
3. **Front-End (`d10-rel2-desktop-1..5`):** 5× headless Desktop Lighthouse runs on `https://localhost:5001/`, summarized by median.
4. **Analysis:** `compare_runs.py` against `R09-01..03` (using Day 9 noise threshold) + `timeline.py` on `R10-01` (`reports/day10-timeline.png`).

## 4. NFRs & Stop Criteria
- **NFRs (Go/No-Go):** `TX_01` p95 ≤ 1,150 ms; `TX_02` p95 ≤ 50 ms; `TX_03` p95 ≤ 250 ms; Error rate < 1.0%; Web Lighthouse Score ≥ 90, LCP ≤ 2,500 ms.
- **Stop Criteria:** Sustained error rate > 5% for > 60 s, HTTP 5xx spike, generator CPU > 80%, or > 30 s socket timeouts.

---

## Self-Check

**Q: Why was your baseline still valid, or why did you rerun it?**
- Day 9's baseline (`R09-01`–`R09-03`) remained valid because the environment, SQL Server data volume (`dbo.Catalog` = 4,161 rows), `Release`/`Production` configuration, JMeter script (`eshop-api-main.jmx`), and 100-user load profile were all unchanged.
