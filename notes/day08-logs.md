# Day 8 - Application Logs Under Load

## 1. Soak Log Inspection (`logs/day08-soak.log`)

- **Total lines:** `647,809` (EF Core `RowLimitingOperationWithoutOrderByWarning` warnings at `Warning` level; `0` server `fail:` / exception / timeout lines—confirming the `12.47%` soak errors were client-side socket stalls during host sleep rather than server crashes).
- Because `PublicApi` ran at `Warning` level during the soak, ASP.NET Core's `Information`-level `"Request finished ... in X ms"` lines were suppressed. At `Information` level (`logs/day08-info2.log`), EF Core logs every query duration (`Executed DbCommand (31ms) [Parameters=[], CommandType='Text', CommandTimeout='30']`) and hosting logs request timings.

## 2. Log Level Cost: `Warning` vs `Information` (3 min, 100 Users)

Both runs executed against Production `PublicApi` (with `IX_Catalog_Name` applied) for 3 minutes (`180 s`) at 100 users:

| Metric | `Warning` (`R08-03`) | `Information` (`R08-04`) | Delta |
|---|---|---|---|
| **Log lines written** | **25** | **434,105** | **17,364× more I/O** |
| **Total p95** | 1,903.70 ms | **2,058.00 ms** | **+154.3 ms (+8.1%)** |
| **`TX_01_ListCatalog` p95** | 2,059.00 ms | **2,376.40 ms** | **+317.4 ms (+15.4%)** |
| **`04_POST_create_catalog_item` p95** | 585.00 ms | **732.05 ms** | **+147.1 ms (+25.1%)** |
| **Peak CPU (`dotnet-counters`)** | 79.44% | **87.22%** | **+7.78 pp** |

Turning `Information` logging on in Production forced `434,105` synchronous console/file log writes in 3 minutes, adding **+7.8 percentage points peak CPU** and **+8–25% p95 latency** on catalog endpoints.

## 3. Self-Check

> **Which log line would you attach to a bug for the pool-exhaustion run?**

The **`fail: Microsoft.EntityFrameworkCore.Database.Connection[20004]` / `Microsoft.Data.SqlClient.SqlException` (or `InvalidOperationException`)** line showing `"Timeout expired. The timeout period elapsed prior to obtaining a connection from the pool. This may have occurred because all pooled connections were in use and max pool size was reached."` together with the failing endpoint path and timestamp—because it pinpoints the exact pool-acquisition timeout and the affected request.
