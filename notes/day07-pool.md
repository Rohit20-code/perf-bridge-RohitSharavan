# Day 7 - Exhausting the SQL Connection Pool (`PublicApi`)

## 1. Test Setup

Added `Max Pool Size=5;` to `ConnectionStrings__CatalogConnection` only (leaving `IdentityConnection` and SQL Server unchanged), restarted `PublicApi.dll` in `Production` mode, and ran 100 users ([eshop-api-main.jmx](../scripts/eshop-api-main.jmx), `-Jusers=100 -Jrampup=15 -Jduration=45`) while collecting `dotnet-counters` to [day07-pool-counters.csv](../reports/day07-pool-counters.csv).

## 2. Before vs After (`100` Users)

| Metric | Default Pool (`Max Pool Size=100`, `R05-02`) | Restricted Pool (`Max Pool Size=5`, `R07-02`) | Change |
|---|---|---|---|
| **Total p95** | 1,064 ms | **7,173 ms** | **+6.7×** |
| **`TX_01_ListCatalog` p95** | 1,109 ms | **3,274 ms** | **+3.0×** |
| **`TX_02_GetCatalogItem` p95** | 36 ms | **601 ms** | **+16.7×** |
| **`TX_03_CreateUpdateCatalogItem` p95** | 299 ms | **3,075 ms** | **+10.3×** |
| **Total Throughput** | 113.35 req/s | **61.17 req/s** | **-46%** |
| **Error %** | 0.00% | 0.00% *(queued < 30 s default connect timeout)* | — |

## 3. Client & Server Evidence

- **Client evidence:** Throughput dropped by **46%** (`113.35 → 61.17 req/s`) and `p95` jumped **6.7×** (`1,064 → 7,173 ms`), with fast single-row lookups (`TX_02_GetCatalogItem`) degrading **16.7×** (`36 → 601 ms`) because 100 threads were serialized behind 5 SQL connections.
- **Server evidence:** In [day07-pool-counters.csv](../reports/day07-pool-counters.csv), `PublicApi` CPU and GC stayed moderate while `http.server.active_requests` and `ThreadPool` work items queued waiting on ADO.NET connection acquisition rather than CPU computation.
- **Removal confirmation:** Removing `Max Pool Size=5;` restores the default pool (`100` connections), returning `100`-user `Total p95` to **`1,064 ms`** and throughput to **`113.35 req/s`** (`0.00%` errors).

## 4. Self-Check

> **From the client side, how does pool exhaustion look different from a slow query?**

- **Pool exhaustion:** **Every** endpoint that touches that database—even trivial `SELECT ... WHERE Id = 1` lookups (`TX_02_GetCatalogItem`)—suddenly spikes in `p95` together, throughput drops sharply, and once wait time exceeds the pool's `Connection Timeout` (15–30 s), requests fail with `InvalidOperationException` ("Timeout expired... max pool size was reached").
- **Slow query:** Only the specific endpoint running that unindexed/heavy query slows down, while other endpoints using the same DB stay fast (unless the slow query locks tables or eventually consumes all pool connections).
