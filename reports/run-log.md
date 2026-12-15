# Load Test Run Log

| Run ID | Date | Script | Users / Ramp / Duration | Samples | Error % | Throughput (req/s) | Total p95 (ms) | APDEX | Notes |
|---|---|---|---|---|---|---|---|---|---|
| `R05-01_base_50u` | 2026-12-04 | `scripts/eshop-api-main.jmx` | 50u / 30s / 300s | 9,307 | 0.00% | 30.96 | 1,031 | 0.720 | Baseline; 0 errors; `TX_01` ~1,037 ms p95, `TX_02` 16 ms p95 |
| `R05-02_load_100u` | 2026-12-04 | `scripts/eshop-api-main.jmx` | 100u / 30s / 300s | 18,327 | 0.00% | 60.93 | 1,061 | 0.710 | Throughput doubled cleanly; 0 errors; `TX_00_Authenticate` p95 rose to 7,578 ms during ramp-up |
| `R05-03_stress_200u` | 2026-12-04 | `scripts/eshop-api-main.jmx` | 200u / 30s / 300s | 22,554 | 18.29% | 64.57 | 15,515 | 0.560 | Saturated: LocalDB 15s connection/execution timeouts (`500`s) + cascading `400`s on `PUT` |
| `R08-01_soak_70u` | 2026-12-11 | `scripts/eshop-api-main.jmx` | 70u / 30s / 3600s | 145,546 | 12.47% | 16.74 | 1,420 | — | 60m soak (D8.3/D8.5); D8.4 Lighthouse under load ran `12:03:49–12:07:24`; no memory leak (`GC Heap 45.8→33.9 MB`); host sleep mid-run caused socket stalls |
| `R09-01_base_100u` | 2026-12-14 | `scripts/eshop-api-main.jmx` | 100u / 20s / 120s | 12,491 | 0.00% | 102.60 | 1,136 | — | Baseline Release/Prod + `dotnet-counters` + `tearDown` (`CatalogCount=4161`) |
| `R09-02_base_100u` | 2026-12-14 | `scripts/eshop-api-main.jmx` | 100u / 20s / 120s | 13,161 | 0.00% | 108.12 | 1,052 | — | Baseline Run 2; restarted app (`TX_02` p95 = 16 ms); Web LH Desktop median Score 96 |
| `R09-03_base_100u` | 2026-12-14 | `scripts/eshop-api-main.jmx` | 100u / 20s / 120s | 13,190 | 0.00% | 108.42 | 1,044 | — | Baseline Run 3; restarted app (`TX_02` p95 = 13 ms); 0% errors |
| `R09-04_cand_100u` | 2026-12-14 | `scripts/eshop-api-main.jmx` | 100u / 20s / 120s | 12,173 | 0.00% | 99.98 | 1,314 | — | Candidate Run 1; `TX_02_GetCatalogItem` p95 jumped to 153.5 ms |
| `R09-05_cand_100u` | 2026-12-14 | `scripts/eshop-api-main.jmx` | 100u / 20s / 120s | 12,778 | 0.00% | 105.11 | 1,147 | — | Candidate Run 2; `TX_02_GetCatalogItem` p95 = 105.0 ms; Web LH Desktop median Score 75 |
| `R09-06_cand_100u` | 2026-12-14 | `scripts/eshop-api-main.jmx` | 100u / 20s / 120s | 12,955 | 0.00% | 106.47 | 1,058 | — | Candidate Run 3; `TX_02_GetCatalogItem` p95 = 90.0 ms; `CatalogCount=4161` verified |
| `R10-00_smoke_5u` | 2026-12-15 | `scripts/eshop-api-main.jmx` | 5u / 5s / 30s | 136 | 0.00% | 4.70 | 1,611 | — | `release-2` smoke gate passed; `TX_01` p95 1,741 ms, `TX_02` p95 138 ms |
| `R10-01_rel2_100u` | 2026-12-15 | `scripts/eshop-api-main.jmx` | 100u / 20s / 120s | 5,332 | 0.00% | 48.44 | 5,792 | — | `release-2` Run 1 + `dotnet-counters`; `TX_01` p95 6,389 ms, `TX_02` p95 2,217 ms; CPU 41.5%, Heap max 274.8 MB |
| `R10-02_rel2_100u` | 2026-12-15 | `scripts/eshop-api-main.jmx` | 100u / 20s / 120s | 6,089 | 0.00% | 54.00 | 4,445 | — | `release-2` Run 2 + `dotnet-counters` + 5× Web LH (Score 90); `TX_01` p95 4,854 ms, `TX_02` p95 1,035 ms; `CatalogCount=4161` |
