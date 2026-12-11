# Day 7 - Daily Summary (2026-12-09)

## What I Completed

| Task | Result | Files |
|---|---|---|
| D7.0 Warm-up 4 | `Conduit`: register → create article → favourite → check favourited → unfavourite → get feed. **5 users, 30/30 samples, 0.00% errors** | [warmup-04.jmx](../scripts/warmup-04.jmx) |
| D7.1 Runtime & Infra | Covered all .NET runtime concepts (GC Gen 0/1/2/LOH, ThreadPool starvation, Kestrel/SQL pools), VM/container/LB/IIS/network concepts, and 5 host PerfMon counters | [day07-runtime-infra.md](day07-runtime-infra.md) |
| D7.2 Live Counters | Installed `dotnet-counters` (`10.0.750501`), collected `65,658` samples during a 100-user `PublicApi` run, documented all runtime/Kestrel/PerfMon counters | [day07-counters.csv](../reports/day07-counters.csv), [day07-counters.md](day07-counters.md) |
| D7.3 DiagnosticScenarios | Cloned `DiagnosticScenarios` (`net8.0`), ran & collected `cpu.nettrace`, `mem.gcdump`, `starve.dmp` (`35/35` workers running, `0` idle), diagnosed all 3 bugs | [day07-diagnostics.md](day07-diagnostics.md), [scenarios.txt](../blind/scenarios.txt), [day07-diag.jmx](../scripts/day07-diag.jmx) |
| D7.4 SQL Pool Exhaustion | Added `Max Pool Size=5;` to `CatalogConnection`; at 100u, `Total p95` jumped **6.7×** (`1,064 → 7,173 ms`), `TX_02` **16.7×** (`36 → 601 ms`), throughput dropped **46%** (`113.35 → 61.17/s`) | [day07-pool.md](day07-pool.md), [day07-pool-counters.csv](../reports/day07-pool-counters.csv) |
| D7.5 `timeline.py` | Built 4-panel client `p95` + CPU + GC Heap + ThreadPool Queue timeline script; generated charts for both D7.4 pool and D7.3 starvation runs | [timeline.py](../tools/timeline.py), [day07-timeline.png](../reports/day07-timeline.png), [day07-timeline-starvation.png](../reports/day07-timeline-starvation.png) |
| D7.6 Blind Challenge | Built `blind_pick.py`, ran blind scenario with `dotnet-counters`, diagnosed **memory leak** (`GC Heap` `2.53 → 2,369 MB`, `Gen 2` `558.6 MB`) before opening `blind/answer.txt` (`memleak` — **exact match**) | [blind_pick.py](../tools/blind_pick.py), [day07-blind.md](day07-blind.md) |

## Self-Checks

**D7.0.** *Which assertion proves the favourite really happened?*
The **JSON Assertion** on `04_GET_check_favourited` (`GET /api/articles/${slug}`) checking `$.article.favorited` equals `true` (and on `03_POST_favourite_article`), because it verifies the persisted server state rather than just an HTTP `200 OK`.

**D7.1.** *The test environment has half the vCPUs of production. What can and can't you conclude from your results?*
You **can** conclude relative behavior and functional bottlenecks (leaks, starvation, pool exhaustion, missing indexes, N+1 queries), but you **cannot** conclude exact production max TPS by multiplying by 2× because locks, DB I/O, and GC do not scale linearly with vCPUs.

**D7.2.** *Which counter tells you requests are waiting for a thread, and what value would worry you?*
`System.Runtime` → `ThreadPool Queue Length`. Sustained values `> 0` (e.g., `10–50+` across consecutive seconds while `ThreadPool Thread Count` climbs slowly) indicate thread-pool starvation.

**D7.3.** *Show the counter signature that separates a memory leak from normal GC churn.*
Normal GC churn sawtooths `GC Heap Size` back to the same baseline after `Gen 0` GCs; a memory leak drives `Gen 2 GC Count > 0/s` while `GC Heap Size` and `Gen 2 Size` keep climbing (`5.75 MB → 1,282 MB` in `memleak`).

**D7.4.** *From the client side, how does pool exhaustion look different from a slow query?*
Pool exhaustion slows **every** endpoint sharing that DB together (even single-row `GET /api/catalog-items/{id}` jumping `36 → 601 ms`) and eventually throws connection-pool timeout `500`s, whereas a slow query only degrades the specific endpoint executing that query.

**D7.5.** *Point to the moment p95 rose and the counter that moved with it.*
- **D7.3 Starvation (`day07-timeline-starvation.png`):** Between `0–15 s`, client `p95` jumped above `5,000 ms` (`max 12,207 ms`) at the exact moment `ThreadPool Queue Length` spiked to `27` while `CPU Usage` stayed near `1–15%`.
- **D7.4 Pool (`day07-timeline.png`):** As concurrency ramped over `0–15 s`, client `p95` climbed to `7,173 ms` while `CPU` and `GC Heap` stayed moderate, pointing to connection-pool queueing rather than CPU or GC saturation.

**D7.6.** *What would you ask the developer to confirm your diagnosis?*
*"Which static/singleton collection or cache in this endpoint holds references to per-request allocations across requests without bounded size or eviction?"*
