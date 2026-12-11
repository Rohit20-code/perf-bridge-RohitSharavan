# Day 6 - Daily Summary (2026-12-08)

## What I Completed

| Task | Result | Files |
|---|---|---|
| D6.0 Warm-up 3 | `PublicApi`: authenticate → list brands → list types → filter catalog by random brand & type (`Match No. = 0`), paged. **5 users, 20/20 samples, 0.00% errors** | [warmup-03.jmx](../scripts/warmup-03.jmx) |
| D6.1 Distributed Testing | 2 local `jmeter-server` workers (`1099/4001`, `1100/4002`, `server.rmi.ssl.disable=true`) + controller `-Gusers=25` → **50 auths (`25+25`), 2,046 rows, 0.00% errors** | [day06-distributed.md](day06-distributed.md) |
| D6.2 Generator Sizing | Swept `TodoApi /lab/status/200` (100/400/800 threads at `1G` heap: `1,592 → 1,924 → 2,403 req/s`; 800 threads at `4G` heap: `1,718 req/s`); documented bottleneck proof & scale-out | [day06-gen-sizing.jmx](../scripts/day06-gen-sizing.jmx), [day06-generator-sizing.md](day06-generator-sizing.md) |
| D6.3 Client-Side Metrics | Defined elapsed/latency/connect, avg/median/p90/p95/p99, throughput, error %, APDEX, and saturation curve using Day 5 data | [day06-metrics.md](day06-metrics.md) |
| D6.4 `analyze_jtl.py` | `pandas` JTL summarizer with `--skip-seconds`; verified exact/within `±1%` match against `R05-01-report/statistics.json` | [analyze_jtl.py](../tools/analyze_jtl.py), [R05-01_base_50u-summary.csv](../reports/R05-01_base_50u-summary.csv) |
| D6.5 Excel Cross-Check | Built Excel table + `COUNTIF`/`AVERAGEIF`/`MAXIFS` + `PERCENTILE.INC(IF(...))` p90/p95/p99 sheet matching `analyze_jtl.py` | [day06-pivot.xlsx](../reports/day06-pivot.xlsx) |
| D6.6 Stress to the Knee | Added 300u (`249.7/s`, `1,739 ms` p95) and 400u (`267.1/s`, `3,416 ms` p95) to 50/100/200u; Little's Law verified at 50u & 100u; max sustainable load = **100u** | [day06-saturation.png](../reports/day06-saturation.png), [day06-knee.md](day06-knee.md) |
| D6.7 Spike Test | `UltimateThreadGroup` (`50u` 5m → `150u` 2m → `50u` 3m): **0.00% errors**, spike `p95` `16,956 ms` (auth burst) → `1,817 ms` overall, recovered in **~15 s** (`1,057 ms` p95) | [day06-spike.jmx](../scripts/day06-spike.jmx), [day06-spike.md](day06-spike.md) |

## Self-Checks

**D6.0.** *How did you pick a random brand?*
In `02_GET_catalog_brands`, I used a **JSON Extractor** with expression `$.catalogBrands[*].id`, **Match No. = `0`** (which tells JMeter to pick a random match from the array), and default `NOT_FOUND`. I did the same for `typeId` (`$.catalogTypes[*].id`, Match No. `0`), then passed both into `GET /api/catalog-items?catalogBrandId=${brandId}&catalogTypeId=${typeId}`.

**D6.1.** *Your CSV file exists only on the controller. What happens on the workers?*
The workers fail with `FileNotFoundException` when trying to open the CSV locally, because JMeter only ships the `.jmx` test plan over RMI—not external CSV files.

**D6.2.** *Prove that the bottleneck in your last run was the app and not JMeter.*
JMeter drove **800 threads at `2,403 req/s`** against `TodoApi` with `0%` errors, whereas `PublicApi` saturated at **200 threads (`64.6 req/s`, `18.29%` errors, `15,515 ms` p95)** while logging `SqlException` 15-second timeouts against LocalDB.

**D6.3.** *Using your own data, why does p95 tell you more than the average?*
In `R05-03` (200u), the mean was `1,928 ms` (median `1,019 ms`), hiding the fact that ~18% of requests were timing out at 15 s; `p95 = 15,515 ms` exposed the tail failure immediately.

**D6.4.** *Why can't you average the p95s of three runs?*
Percentiles are non-linear order statistics: the 95th percentile of a combined dataset depends on the full distribution and sample weights of each run, not the arithmetic mean of separate p95 values. You must merge the raw `.jtl` samples and recompute `quantile(0.95)`.

**D6.5.** *Your Excel p95 differs from the dashboard by 3%. What could explain it?*
1. **Included/excluded rows:** The dashboard separates Transaction Controller parent samples from HTTP child samples (or skips ramp-up/filtered windows), whereas a raw Excel formula over the `.jtl` column may include both.
2. **Interpolation method:** `PERCENTILE.INC` vs `PERCENTILE.EXC` vs JMeter dashboard's `R-7` / `DescriptiveStatistics` percentile algorithm on small/skewed sample counts.
3. **Time/filter mismatch:** Filtering errors out or trimming ramp-up in one tool and not the other.

**D6.6.** *At what load does your app saturate, and what is your evidence?*
Above **100–150 users**: `50 → 100u` scaled linearly (`57.58 → 113.35 req/s`, `1,031 → 1,064 ms` p95, `0%` err), whereas `200u` hit `17.66%` errors (`15,243 ms` p95) and `300 → 400u` gained only `+6.9%` throughput (`249.7 → 267.1/s`) while Total p95 doubled (`1,739 → 3,416 ms`) and auth p95 hit `59.6 s`.

**D6.7.** *Did the app recover, how long did it take, and how do you know?*
Yes—`0.00%` errors throughout, and within **~15 seconds** of stepping down from 150 to 50 users (`435–450 s`), `p95` returned to **`1,057 ms`** (below the pre-spike `1,395 ms` p95) and stayed flat at `1,052–1,070 ms`.
