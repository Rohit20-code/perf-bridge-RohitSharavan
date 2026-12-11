# Load Test Run Log

| Run ID | Date | Script | Users / Ramp / Duration | Samples | Error % | Throughput (req/s) | Total p95 (ms) | APDEX | Notes |
|---|---|---|---|---|---|---|---|---|---|
| `R05-01_base_50u` | 2026-12-04 | `scripts/eshop-api-main.jmx` | 50u / 30s / 300s | 9,307 | 0.00% | 30.96 | 1,031 | 0.720 | Baseline; 0 errors; `TX_01` ~1,037 ms p95, `TX_02` 16 ms p95 |
| `R05-02_load_100u` | 2026-12-04 | `scripts/eshop-api-main.jmx` | 100u / 30s / 300s | 18,327 | 0.00% | 60.93 | 1,061 | 0.710 | Throughput doubled cleanly; 0 errors; `TX_00_Authenticate` p95 rose to 7,578 ms during ramp-up |
| `R05-03_stress_200u` | 2026-12-04 | `scripts/eshop-api-main.jmx` | 200u / 30s / 300s | 22,554 | 18.29% | 64.57 | 15,515 | 0.560 | Saturated: LocalDB 15s connection/execution timeouts (`500`s) + cascading `400`s on `PUT` |
| `R08-01_soak_70u` | 2026-12-11 | `scripts/eshop-api-main.jmx` | 70u / 30s / 3600s | 145,546 | 12.47% | 16.74 | 1,420 | — | 60m soak (D8.3/D8.5); D8.4 Lighthouse under load ran `12:03:49–12:07:24`; no memory leak (`GC Heap 45.8→33.9 MB`); host sleep mid-run caused socket stalls |
