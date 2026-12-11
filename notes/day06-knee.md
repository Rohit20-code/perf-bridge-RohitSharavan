# Day 6 - Stress to the Knee (`PublicApi` 50 → 400 Users)

Plot: [day06-saturation.png](../reports/day06-saturation.png)

## 1. Step-Up Results (50, 100, 200, 300, 400 Users)

Reused the 50, 100, and 200-user Production `PublicApi` runs from Day 5 and added 300-user (`R06-02_stress_300u.jtl`) and 400-user (`R06-03_stress_400u.jtl`, 3 minutes each) runs, all summarized with [analyze_jtl.py](../tools/analyze_jtl.py):

| Users | Run ID | Total Samples | Total Throughput (req/s) | Total p95 (ms) | Auth (`01_POST_authenticate`) p95 (ms) | Error % |
|---|---|---|---|---|---|---|
| **50** | `R05-01` | 17,343 | 57.58 | 1,031 | 1,629 | 0.00% |
| **100** | `R05-02` | 34,165 | 113.35 | 1,064 | 7,533 | 0.00% |
| **200** | `R05-03` | 41,863 | 119.78 | **15,243** | 12,650 | **17.66%** |
| **300** | `R06-02` | 45,710 | 249.71 | 1,739 | **39,386** | 0.00% |
| **400** | `R06-03` | 48,913 | 267.07 | **3,416** | **59,567** | 0.00% |

*(Note: Between 300 and 400 users, throughput only grew by `+6.9%` despite `+33%` more users, while Total p95 nearly doubled from `1,739 ms` to `3,416 ms` and initial authentication p95 climbed to `59.6 s`.)*

## 2. Little's Law Verification at Two Steps

Using main-transaction throughput ($\lambda = \text{TX\_01} + \text{TX\_02} + \text{TX\_03}$), weighted mean transaction response time ($R$), and average `Uniform Random Timer` think time ($Z = 1.0\text{ s}$):

- **At 50 users (`R05-01`):**
  - $\lambda = 16.21 + 6.75 + 4.05 = 27.01\text{ tx/s}$
  - $R = 0.624\text{ s}$, $Z = 1.0\text{ s} \implies W = 1.624\text{ s}$
  - $N = \lambda \times W = 27.01 \times 1.624 = \mathbf{43.9\text{ users}}$ (matches ~44 time-averaged active users after accounting for the 30 s ramp-up).
- **At 100 users (`R05-02`):**
  - $\lambda = 32.40 + 13.48 + 8.13 = 54.01\text{ tx/s}$
  - $R = 0.644\text{ s}$, $Z = 1.0\text{ s} \implies W = 1.644\text{ s}$
  - $N = \lambda \times W = 54.01 \times 1.644 = \mathbf{88.8\text{ users}}$ (matches ~89 time-averaged active users with 30 s ramp-up).

## 3. Maximum Sustainable Load & Bottleneck Hypothesis

- **p95 Target & SLA:** Total `p95 ≤ 1,500 ms`, `Error % < 1%`.
- **Maximum Sustainable Load:** **100 concurrent users** (`113.35 req/s` total, `1,064 ms` Total p95, `0.00%` errors). At 200u, LocalDB hit 15 s timeouts (`17.66%` errors); at 300u–400u, Total p95 breached `1,500 ms` (`1,739 ms` → `3,416 ms`) and `01_POST_authenticate` queued for `39–60 s`.
- **Resource Bottleneck Hypothesis:** **Database connection / query concurrency & Identity password hashing CPU** — specifically `(localdb)\MSSQLLocalDB` connection pool / lock contention during simultaneous read+write catalog traffic, plus CPU-bound ASP.NET Identity PBKDF2 password verification during simultaneous login bursts (`auth p95` climbing from `1.6 s` → `7.5 s` → `39.4 s` → `59.6 s`). Day 7 server-side profiling (`dotnet-counters` / SQL DMVs) will confirm which resource saturates first.

## 4. Self-Check

> **At what load does your app saturate, and what is your evidence?**

`PublicApi` saturates above **100–150 concurrent users** (with the hard SLA knee passed by **200–300 users**):
1. From **50 → 100 users**, throughput scales linearly (`57.58 → 113.35 req/s`, ~2×) with flat Total p95 (`1,031 → 1,064 ms`) and `0%` errors.
2. Beyond 100 users, `200u` triggered `17.66%` errors (`SqlException` 15 s timeouts, `15,243 ms` p95), and from **300 → 400 users**, throughput flattened (`249.71 → 267.07 req/s`, only +6.9%) while Total p95 jumped from `1,739 ms` to `3,416 ms` and `01_POST_authenticate` p95 reached `59.6 s`.
