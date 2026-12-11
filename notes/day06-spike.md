# Day 6 - Spike Test (`PublicApi` with Ultimate Thread Group)

Plan: [day06-spike.jmx](../scripts/day06-spike.jmx)  
Schedule (`UltimateThreadGroup`):
- **Baseline:** `50` threads, `0 s` delay, `10 s` startup, `600 s` hold, `10 s` shutdown (`0–620 s`)
- **Spike:** `+100` threads (`150` total), `300 s` delay (at 5 min), `10 s` startup, `120 s` hold (2 min), `10 s` shutdown (`300–440 s`)
- **Post-spike:** back to `50` threads for 3 minutes (`440–620 s`)

## 1. Phase Summary

| Phase | Window | Users | Samples | Errors | Avg (ms) | p95 (ms) | Throughput (req/s) |
|---|---|---|---|---|---|---|---|
| **Pre-spike** | 15–300 s | 50 | 15,559 | 0 (0.00%) | 771.6 | 1,395.0 | 54.59 |
| **Spike** | 300–430 s | 150 | 18,409 | 0 (0.00%) | 990.5 | 1,817.0 | 141.61 |
| **Post-spike** | 430–610 s | 50 | 11,384 | 0 (0.00%) | 627.1 | 1,145.0 | 59.92 |

## 2. 15-Second Bucketed Recovery Timeline

| Window (s) | ~Active Threads | Samples | Avg (ms) | p95 (ms) | Notes |
|---|---|---|---|---|---|
| `285–300` | 54 | 875 | 1,075.4 | 4,257.0 | Pre-spike end / spike start |
| `300–315` | 145 | 446 | **9,259.6** | **16,956.0** | Initial 100-user auth burst spike |
| `315–330` | 150 | 1,664 | 981.6 | 2,789.8 | Auth completes; catalog traffic stabilizes |
| `330–375` | 150 | 6,970 | 752–946 | 1,698–1,828 | Steady spike plateau |
| `375–420` | 150 | 7,613 | 672–769 | 1,238–1,569 | App warms pools and handles 150u cleanly |
| `420–435` | 137 | 2,392 | 656.4 | 1,189.0 | Spike ramping down |
| `435–450` | 55 | 1,025 | **584.6** | **1,057.0** | Back to pre-spike baseline |
| `450–525` | 50 | 4,501 | 589–601 | 1,052–1,056 | Fully recovered and stable |

## 3. Self-Check

> **Did the app recover, how long did it take, and how do you know?**

**Yes, the app recovered completely with `0` errors (`0.00%`).**
- During the initial 10-second jump from 50 to 150 users (`300–315 s`), `p95` spiked to **`16,956 ms`** (driven by 100 concurrent login requests), then settled to `~1,238–1,828 ms` during the 2-minute 150-user plateau.
- As soon as the spike stepped down (`420–435 s`), `p95` dropped to **`1,189 ms`**, and by **`435–450 s`** (~15 seconds after the ramp-down started) `p95` was **`1,057 ms`** (`avg 584.6 ms`)—matching and even improving on the pre-spike `p95` (`1,395 ms`) for the entire 3-minute post-spike window (`1,052–1,070 ms`).
