# Day 7 - Diagnosing `DiagnosticScenarios` Bugs

Target: `apps/DiagnosticScenarios` (`net8.0`, Release mode on `http://localhost:5300`), loaded with [day07-diag.jmx](../scripts/day07-diag.jmx).

## 1. High CPU (`/api/diagscenario/highcpu/2000`)

- **Symptom:** Requests take ~10–13.5 s (`avg 9,858 ms`, `p95 13,465 ms`, `1.68 req/s`) at just 20 users.
- **Client Evidence:** `results/day07/diag_cpu.jtl` (`47` samples, `0%` errors, `p95 = 13,464.7 ms`, `1.68 req/s`).
- **Server Evidence:**
  - `reports/day07-diag-cpu.csv`: `CPU Usage (%)` averaged **`55.58%`** and peaked at **`84.69%`**, while `GC Heap Size` stayed flat at **`4.47 MB`** (`Gen 2 = 0`) and `ThreadPool Thread Count` stayed at `5–9`.
  - Collected 8 s CPU trace to `results/day07/cpu.nettrace` via `dotnet-trace collect`.
- **Root Cause:** Tight `while (true)` `Stopwatch` spin-loop in `DiagnosticScenarios.highcpu(int milliseconds)` burning CPU cores continuously.

## 2. Memory Leak (`/api/diagscenario/memleak/2048`)

- **Symptom:** Process memory grows monotonically with every request; `p95` spikes to `1,631 ms` (`max 5,427 ms`) during Gen 2 GCs.
- **Client Evidence:** `results/day07/diag_mem.jtl` (`501` samples, `0%` errors, `avg 282 ms`, `p95 1,631 ms`, `33.38 req/s`).
- **Server Evidence:**
  - `reports/day07-diag-mem.csv`: `GC Heap Size (MB)` climbed from **`5.75 MB` → `1,282.32 MB`**, `Gen 2 Size` reached **`877.5 MB`**, `Allocation Rate` peaked at **`623 MB/s`**, and `Gen 2 GC Count` ran up to `2/s` without freeing the heap.
  - Collected heap dump to `results/day07/mem.gcdump` (`160.6 MB`) via `dotnet-gcdump collect`.
- **Root Cause:** `memleak(int kb)` calls `p.ProcessTransaction(new Customer(...))`, retaining newly allocated `Customer` objects in an unbounded static/long-lived collection so Gen 2 cannot reclaim them.

## 3. Thread-Pool Starvation (`/api/diagscenario/taskwait`)

- **Symptom:** Slow ramp-up and erratic tail latency (`p95 = 5,057 ms`, `max = 12,207 ms`) despite almost zero CPU work.
- **Client Evidence:** `results/day07/diag_starve.jtl` (`882` samples, `0%` errors, `avg 1,110 ms`, `p95 5,057.1 ms`, `34.84 req/s`). Timeline plotted in [day07-timeline-starvation.png](../reports/day07-timeline-starvation.png).
- **Server Evidence:**
  - `reports/day07-diag-starve.csv`: `CPU Usage (%)` averaged only **`1.27%`** (`15.0%` max), while `ThreadPool Queue Length` spiked to **`27`** and `ThreadPool Thread Count` climbed from `8` to **`49`**.
  - Collected dump `results/day07/starve.dmp`; `dotnet-dump analyze` (`threadpool`) confirmed **`Workers Total: 35, Workers Running: 35, Workers Idle: 0`** (Worker Min Limit `8`).
- **Root Cause:** `TaskWait()` calls `.Result` synchronously on `PretendQueryCustomerFromDbAsync("Dana")`, blocking ThreadPool threads instead of using `async`/`await`.

## 4. Self-Check

> **Show the counter signature that separates a memory leak from normal GC churn.**

- **Normal GC churn:** High `Allocation Rate` and frequent `Gen 0` GCs, **but `GC Heap Size` and `Gen 2 Size` sawtooth back down to the same flat baseline** after each collection (nothing is retained).
- **Memory leak:** `Gen 2 GC Count` fires repeatedly (`> 0/s`), **yet `GC Heap Size` and `Gen 2 Size` keep ratcheting upward** (in our run, `5.75 MB → 1,282 MB` with `Gen 2 = 877.5 MB`) because live references prevent Gen 2 from reclaiming objects.
