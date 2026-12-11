# Day 6 - Client-Side Metrics

All examples below come from the Day 5 Production `PublicApi` runs (`R05-01_base_50u`, `R05-02_load_100u`, and `R05-03_stress_200u`).

## 1. Timing Breakdown: Elapsed vs Latency vs Connect Time

- **Connect Time (`Connect`):** Milliseconds spent establishing the TCP/TLS handshake to the server. With HTTP Keep-Alive enabled (`use_keepalive=true`), only the first request per thread pays the TLS/TCP handshake cost; subsequent requests show `Connect = 0 ms`.
  - *Day 5 example (`R05-01`, 50u):* `01_POST_authenticate` paid `67–1,632 ms` for initial TLS connect, while `02_GET_catalog_items_paged` and `03_GET_catalog_item_by_id` reused the pooled connection (`Connect = 0 ms`).
- **Latency (`Latency`):** Milliseconds from sending the request until the **first byte** of the response arrives (Time to First Byte / TTFB). It includes network round-trip + server processing before streaming the body.
- **Elapsed Time (`elapsed`):** Total milliseconds from starting the request until the **last byte** of the response is received (`Connect + Server Processing + Body Transfer`).
  - *Day 5 example (`R05-01`, 50u):* For `03_GET_catalog_item_by_id` (small 371-byte JSON), `Latency` and `elapsed` are almost identical (median `6 ms`). For `02_GET_catalog_items_paged` (2.1 KB paged list), mean `elapsed` was `1,020 ms`.

## 2. Central Tendency vs Percentiles: Average vs Median vs p90 / p95 / p99

- **Average (Mean):** Sum of all response times divided by sample count. Easily skewed by extreme outliers or hidden behind a flat majority.
- **Median (p50):** The middle value—50% of requests were faster, 50% slower. Less sensitive to outliers than the mean.
- **p90 / p95 / p99:** The threshold below which 90%, 95%, or 99% of requests finished. Captures the **tail latency** experienced by the slowest 1–10% of users.
  - *Day 5 example (`R05-03`, 200u):*
    - Total **Median (p50):** `1,019 ms`
    - Total **Mean:** `1,928 ms`
    - Total **p90:** `1,481 ms`
    - Total **p95:** **`15,515 ms`**
    - Total **p99:** **`16,861 ms`**
    At 200 users, p50 (`1,019 ms`) and mean (`1,928 ms`) looked deceptively mild, while **p95 (`15,515 ms`)** immediately exposed the 15-second LocalDB timeouts hitting the slowest ~18% of requests.

## 3. Throughput, Error Rate & APDEX

- **Throughput:** Completed samples (or transactions) per second (`samples / elapsed_window_seconds`).
  - *Day 5 example:* Scaled linearly from `30.96 req/s` (50u) to `60.93 req/s` (100u), then plateaued at `64.57 req/s` (200u).
- **Error Rate (`Error %`):** Percentage of failed samplers (non-2xx/3xx or failed assertions).
  - *Day 5 example:* `0.00%` at 50u and 100u; jumped to **`18.29%`** (`4,124 / 22,554`) at 200u due to SQL timeout `500`s and cascading `400`s.
- **APDEX (Application Performance Index):** Scores user satisfaction between `0.0` and `1.0` using a toleration threshold $T$ and frustration threshold $F$ ($F = 3T$ or $4T$; JMeter default $T=500\text{ ms}, F=1500\text{ ms}$):
  $$\text{APDEX} = \frac{\text{Satisfied } (\le T) + 0.5 \times \text{Tolerating } (T < t \le F)}{\text{Total Samples}}$$
  - *Day 5 example:* `0.720` at 50u → `0.710` at 100u → **`0.560`** at 200u (`TX_00_Authenticate` dropped to `0.000` because all auth calls exceeded `1,500 ms`).

## 4. The Saturation Curve

Plotting **Throughput** and **Response Time (p95)** against **Concurrent Users**:
1. **Linear region (50u → 100u):** Throughput doubles (`30.96 → 60.93 req/s`) while p95 stays flat (`1,031 → 1,061 ms`). Resources have spare headroom.
2. **Knee / Saturation point (between 100u and 200u):** A bottleneck resource (in our case `(localdb)\MSSQLLocalDB` connections/queries) saturates.
3. **Congestion region (200u):** Adding users no longer increases throughput (`64.57 req/s`, only +6%), while queueing causes p95 to spike ~14.6× (`15,515 ms`) and errors to jump to `18.29%`.

## 5. Self-Check

> **Using your own data, why does p95 tell you more than the average?**

In `R05-03` (200 users), the **average** response time was **`1,928 ms`** (and the median was `1,019 ms`), which does not look catastrophic on its own. Meanwhile, **p95 was `15,515 ms`** (~8× higher than the mean). That single p95 number reveals that more than 5% of real user requests were stalling for 15+ seconds on LocalDB timeouts—something the average smoothed over because the other ~82% of requests still finished fast.
