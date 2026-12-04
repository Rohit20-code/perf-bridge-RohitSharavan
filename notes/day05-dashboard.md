# Day 5 - Command-Line Runs and the HTML Dashboard

## 1. JMeter CLI Options Used

| Flag | Meaning | Example |
|---|---|---|
| `-n` | Non-GUI mode | `jmeter -n ...` |
| `-t` | Test plan (`.jmx`) file | `-t scripts/eshop-api-main.jmx` |
| `-l` | Results `.jtl` file | `-l results/R05-01_base_50u.jtl` |
| `-e` | Generate HTML dashboard after test | `-e` |
| `-o` | Output folder for HTML dashboard (must not exist yet) | `-o results/R05-01-report` |
| `-j` | JMeter log file | `-j results/R05-01.log` |
| `-J` | Set a JMeter property (`${__P(name,default)}`) | `-Jusers=100 -Jduration=300` |
| `-q` | Load an additional `.properties` file | `-q scripts/env-local.properties` |
| `-g` | Generate HTML dashboard from an existing `.jtl` | `jmeter -g results/R05-01_base_50u.jtl -o results/R05-01-report-regen` |

Regenerated `results/R05-01-report-regen/` from `results/R05-01_base_50u.jtl` using `-g`.

## 2. Run Comparison (50 → 100 → 200 Users, 5 min each, Production `PublicApi`)

`PublicApi.dll` (Release build, `ASPNETCORE_ENVIRONMENT=Production`) was restarted cleanly between every run. All runs are logged in [run-log.md](../reports/run-log.md).

### Overall Summary

| Metric | `R05-01` (50u) | `R05-02` (100u) | `R05-03` (200u) |
|---|---|---|---|
| **Total Samples** | 9,307 | 18,327 | 22,554 |
| **Error %** | 0.00% (0) | 0.00% (0) | **18.29%** (4,124) |
| **Throughput (Total)** | 30.96 req/s | 60.93 req/s | 64.57 req/s |
| **Total Mean** | 544.5 ms | 572.5 ms | 1,928.4 ms |
| **Total p95** | 1,031 ms | 1,061 ms | **15,515 ms** |
| **Total p99** | 1,059 ms | 1,658 ms | **16,861 ms** |
| **APDEX (T=500ms, F=1500ms)** | **0.720** | **0.710** | **0.560** |

### Per-Transaction Breakdown

| Transaction | 50u p95 / TPS / Err% | 100u p95 / TPS / Err% | 200u p95 / TPS / Err% |
|---|---|---|---|
| `TX_00_Authenticate` | 2,158 ms / 1.68/s / 0% | 7,578 ms / 3.29/s / 0% | 12,657 ms / 6.05/s / 0% |
| `TX_01_ListCatalog` (60%) | 1,037 ms / 16.21/s / 0% | 1,109 ms / 32.40/s / 0% | 15,680 ms / 33.78/s / 17.86% |
| `TX_02_GetCatalogItem` (25%) | 16 ms / 6.75/s / 0% | 36 ms / 13.48/s / 0% | 14,745 ms / 13.98/s / 17.37% |
| `TX_03_CreateUpdateCatalogItem` (15%) | 108 ms / 4.05/s / 0% | 301 ms / 8.13/s / 0% | 15,058 ms / 8.40/s / 18.71% |

### Transaction Mix Check (D5.3 Self-Check)

In `R05-01` (excluding the one-time `TX_00_Authenticate`):
- `TX_01_ListCatalog`: 4,829 / 8,036 = **60.1%**
- `TX_02_GetCatalogItem`: 2,004 / 8,036 = **24.9%**
- `TX_03_CreateUpdateCatalogItem`: 1,203 / 8,036 = **15.0%**

## 3. Dashboard Observations Across Charts

- **APDEX:** `TX_02_GetCatalogItem` (`1.000` at 50u, `0.997` at 100u) and `TX_03_CreateUpdateCatalogItem` (`0.997` at 50u, `0.981` at 100u) stay healthy up to 100u, while `TX_01_ListCatalog` sits near `0.50` because its baseline latency is ~1,020 ms (between T=500 ms and F=1,500 ms). At 200u, overall APDEX drops to `0.560` and `TX_00_Authenticate` drops to `0.000`.
- **Errors & Top 5 Errors by Sampler:**
  - `R05-01` and `R05-02`: **0 errors**.
  - `R05-03` (200u): 4,124 errors (`18.29%`). Top errors were HTTP `500` on `02_GET_catalog_items_paged` (2,075), `03_GET_catalog_item_by_id` (835), `04_POST_create_catalog_item` (515), and `05_PUT_update_catalog_item` (25), plus 495 cascading HTTP `400`s on `05_PUT_update_catalog_item` (when `POST` failed and `createdId` stayed `NOT_FOUND`). `PublicApi` logs confirmed `SqlException` 15-second connection/execution timeouts against `(localdb)\MSSQLLocalDB`.
- **Active Threads Over Time:** Ramps linearly over 30 s to 50 / 100 / 200 active threads and holds steady for 5 minutes; at 200u, threads hang past the 300 s mark waiting on 15 s DB timeouts (total wall time stretched to 5m 50s).
- **Response Times Over Time & Response Time Percentiles:** Flat and tight up to 100u (except the initial `TX_00_Authenticate` spike during the 30 s ramp-up). At 200u, percentiles show a sharp step at ~p85–p95 jumping to ~15,000–16,800 ms, matching the 15 s SQL timeout.
- **Transactions per Second:** Scales linearly from 50u (`30.96/s`) to 100u (`60.93/s`), then hits a ceiling at 200u (`64.57/s`).

## 4. Self-Check

> **From 100 to 200 users, what happened to throughput and p95, and what does that suggest?**

From 100 to 200 users, **throughput plateaued** (`60.93/s` → `64.57/s`, only +6% for double the users) while **total p95 exploded ~14.6×** (`1,061 ms` → `15,515 ms`) and **errors jumped from 0% to 18.29%**. This shows the system passed its **saturation point (knee)** between 100 and 200 users: `(localdb)\MSSQLLocalDB` and its connection pool cannot serve 200 concurrent users, so extra requests queue until they hit the 15-second SQL timeout and fail with HTTP `500`.
