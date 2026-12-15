**Verdict: NO-GO**

- **`TX_01_ListCatalog` (`GET /api/catalog-items`, RED):** p95 degraded from **1,039.0 ms** (`R09-01..03`) to **6,389.0 ms** (`R10-01`) and **4,853.7 ms** (`R10-02`) (**+367% to +515%**, NFR ≤ 1,150 ms). Root cause: `ListAsync(filterSpec).Count` materializes all 4,161 rows instead of `CountAsync`, driving CPU from **12.02% → 43.72%**.
- **`TX_02_GetCatalogItem` (`GET /api/catalog-items/{id}`, RED):** p95 degraded from **16.0 ms** (`R09-01..03`) to **2,217.2 ms** (`R10-01`) and **1,035.0 ms** (`R10-02`) (NFR ≤ 50 ms). Root cause: 128 KB LOH `byte[]` allocation (`107–119 MB/s` alloc rate, max GC heap **141 → 345 MB**, continuous Gen 2 GCs) plus synchronous `Task.Delay(45).GetAwaiter().GetResult()` (max `ThreadPool Queue Length` **25 → 48**).
- **`TX_03_CreateUpdateCatalogItem` (RED):** Collateral p95 spike (**86.0 ms → 3,538–5,037 ms**) under shared thread-pool and GC pause contention; overall throughput halved (**108 → 48–54 req/s**, 0% errors).
- **Web Front-End (Lighthouse Desktop, 5-run median):** Score **90** (≥ 90 NFR), LCP **1,967 ms** (≤ 2,500 ms), CLS **0.00** — no Web regression.
- **Action:** Reject `release-2`; revert `ListAsync().Count` to `CountAsync` and remove the LOH buffer + sync-over-async block before re-testing.
