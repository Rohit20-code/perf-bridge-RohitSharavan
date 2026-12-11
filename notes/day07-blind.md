# Day 7 - Blind Diagnosis Challenge

## 1. Setup & Data Collected

- Restarted `apps/DiagnosticScenarios` fresh on `http://localhost:5300` (PID `3092`).
- Attached `dotnet-counters collect -p 3092 --format csv -o reports/day07-blind-counters.csv`.
- Executed `py -3 tools/blind_pick.py blind/scenarios.txt`, generating `results/blind.jtl` and writing the hidden answer to `blind/answer.txt`.

## 2. Five-Line Diagnosis (Written Before Opening `blind/answer.txt`)

1. **Symptom:** Fast baseline responses (`min 20 ms`, `avg 441.4 ms`) interrupted by multi-second tail pauses (`p95 = 2,326.6 ms`, `p99 = 5,953.2 ms`, `max = 6,199 ms`).
2. **Client evidence:** [results/blind.jtl](../results/blind.jtl) (`542` samples, `0.00%` errors, `21.78 req/s`, `p95 = 2,326.6 ms`).
3. **Server evidence:** [day07-blind-counters.csv](../reports/day07-blind-counters.csv) showed `GC Heap Size` climbing from **`2.53 MB` to `2,369.01 MB`**, `Gen 2 Size` reaching **`558.6 MB`**, `Allocation Rate` hitting **`1.04 GB/s`** (`134 MB/s` mean), and `Gen 2 GC Count` firing up to `2/s` without reclaiming the heap—while `CPU Usage` stayed moderate (`24.9%` mean) and `ThreadPool Queue Length` stayed low (`0.63` mean).
4. **Root cause:** **Memory leak** — an unbounded long-lived/static collection retaining allocated objects in Gen 2, forcing repeated full Gen 2 GCs that pause request threads.
5. **Question for the developer:** *"Which static/singleton cache, list, or dictionary in this endpoint retains newly allocated objects across requests without eviction or disposal?"*

## 3. Verification

Opened `blind/answer.txt`:
- **Actual scenario:** `memleak` (`/api/diagscenario/memleak/2048`)
- **Result:** **Exact match.**

## 4. Self-Check

> **What would you ask the developer to confirm your diagnosis?**

*"Which static/singleton collection or cache in this endpoint holds references to per-request allocations across requests without bounded size or eviction, and can we inspect the top retained types in a `dotnet-gcdump`?"*
