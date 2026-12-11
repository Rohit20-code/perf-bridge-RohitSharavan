# Day 8 - Lighthouse Under Load

Measured between **`12:03:49` and `12:07:24`** (minutes ~28–32 of the 60-minute `R08-01_soak_70u` soak test), running 3 desktop Lighthouse audits on `https://localhost:5001/` (`lighthouse/runs/under-load/`).

## 1. Idle vs Under Load (Median Comparison)

| Metric | Idle (`home-desktop`, 5 runs) | Under Soak Load (`home-load-desktop`, 3 runs) | Delta |
|---|---|---|---|
| **Performance Score** | 91 | 90 | -1 |
| **TTFB** | 60 ms | **413 ms** | **+353 ms** |
| **FCP** | 381 ms | **450 ms** | **+69 ms** |
| **LCP** | 1,443 ms | **1,791 ms** | **+348 ms** |
| **TBT** | 20 ms | **122 ms** | **+102 ms** |
| **Speed Index** | 599 ms | **1,263 ms** | **+664 ms** |
| **CLS** | 0.000 | 0.000 | 0.000 |

Top new insight under load: **Reduce initial server response time (`server-response-time`: `999 ms`)** in Run 1.

## 2. Lab Limitation

In this local lab, **JMeter (70 virtual users)**, **`PublicApi`**, **`Web`**, **`(localdb)\MSSQLLocalDB`**, and **headless Chrome (Lighthouse)** all share one laptop's CPU and memory. Part of the TBT (`+102 ms`) and Speed Index (`+664 ms`) increase comes from local CPU contention during headless Chrome's rendering pass. On a real project, Lighthouse runs from a dedicated client machine separate from the load generator and application servers.

## 3. Self-Check

> **Back-end load raised TTFB by X ms. How much of the LCP change does that explain?**

Back-end load raised **TTFB by `+353 ms`** (`60 ms → 413 ms`), and **LCP increased by `+348 ms`** (`1,443 ms → 1,791 ms`). The `+353 ms` server TTFB increase explains **virtually 100% of the `+348 ms` LCP regression**—proving that the front-end slowdown under load was driven directly by back-end/database contention rather than client-side asset size.
