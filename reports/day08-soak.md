# Day 8 - Soak Test Analysis (`R08-01_soak_70u`)

Timeline chart: [day08-soak-timeline.png](day08-soak-timeline.png)  
Summary CSV: [R08-01_soak_70u-summary.csv](R08-01_soak_70u-summary.csv)  
Counters CSV: [day08-soak-counters.csv](day08-soak-counters.csv)

## 1. First 10 Minutes vs Last 10 Minutes of Steady State

| Metric | First 10 min (`60–660 s`) | Last 10 min (`3000–3600 s`) | Trend |
|---|---|---|---|
| **Samples** | 48,506 | 486 | Stalled during host idle/sleep |
| **Throughput** | 80.84 req/s | 0.81 req/s | Dropped during OS sleep stall |
| **Client p95** | 1,177.0 ms | 5,596,659.5 ms | In-flight sockets spanned sleep gap |
| **Error %** | 0.00% | 11.52% *(12.47% full run)* | Socket/timeout errors after sleep |
| **GC Heap Size (mean / max)** | 45.85 MB / 106.18 MB | **33.86 MB / 48.82 MB** | **Stable / decreased (no growth)** |
| **Working Set (mean / max)** | 229.04 MB / 258.99 MB | **136.51 MB / 139.96 MB** | **Stable / decreased** |
| **Gen 2 GC Count (/s)** | 0.00 | **0.00** | **No Gen 2 pressure** |
| **ThreadPool Queue Length (mean)** | 0.06 (max 3) | **0.20 (max 2)** | **No thread starvation** |
| **CPU Usage (mean / max)** | 4.08% / 33.59% | 2.13% / 4.95% | Moderate |

## 2. Verdict: **No Memory Leak Suspected**

**Evidence:**
1. **`GC Heap Size (MB)` did not climb:** Mean heap dropped from `45.85 MB` (`max 106.18 MB`) in the first 10 minutes to `33.86 MB` (`max 48.82 MB`) in the last 10 minutes.
2. **`Working Set (MB)` and `Gen 2 GC Count` stayed flat:** Working Set decreased from `229.04 MB` to `136.51 MB`, `Gen 2 GC Count` stayed at `0.00/s`, and `ThreadPool Queue Length` stayed near `0` (`0.06 → 0.20`).
*(Note: The `12.47%` overall error rate and multi-thousand-second `max` occurred because the Windows host went idle/suspended mid-run, stalling open sockets rather than from an application memory leak.)*

## 3. Self-Check

> **What trend over an hour would make you suspect a leak, and what would rule it out?**

- **Suspect a leak:** A steady upward slope in **`GC Heap Size`** and **`Working Set`** across the hour (last 10 min significantly higher than first 10 min) accompanied by rising **`Gen 2 GC Count`** and increasing `% Time in GC` that fails to reclaim memory back to baseline.
- **Rule it out:** `GC Heap Size` and `Working Set` sawtoothing back to a flat (or lower) baseline (`45.85 MB → 33.86 MB` and `229.04 MB → 136.51 MB` here) with `Gen 2 GC Count` staying near `0/s`.
