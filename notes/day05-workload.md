# Day 5 - Workload Modelling and Custom Thread Groups

Plugins installed via JMeter Plugins Manager (`PluginsManagerCMD`):
- **Custom Thread Groups (`jpgc-casutg` 3.1.1):** Concurrency Thread Group, Ultimate Thread Group, Stepping Thread Group, Arrivals Thread Group, Free-Form Arrivals Thread Group.
- **Throughput Shaping Timer (`jpgc-tst` 2.6):** Throughput Shaping Timer (and Variable Throughput Timer / Schedule Feedback Function).

## 1. Key Workload Modelling Concepts

- **User mix:** Real users do not hit every endpoint equally. A workload mix splits traffic across journeys or operations (for example, 60% browsing lists, 25% viewing item details, 15% creating/updating items) so read/write ratios and database contention match production.
- **Target TPS (Transactions Per Second):** The rate of completed business operations (or HTTP requests) the system must sustain. Load targets from business requirements (e.g., peak orders/hour or peak API calls/second) are converted into TPS.
- **Little's Law:**
  $$L = \lambda \times W$$
  where $L$ is the average number of concurrent virtual users, $\lambda$ is the arrival rate (target TPS), and $W$ is the average time a user spends in one iteration ($W = R + Z$, response time $R$ plus think time $Z$).
- **Open vs Closed workload models:**
  - **Closed model** (standard Thread Group, Concurrency Thread Group, Ultimate Thread Group): fixes the **number of concurrent users**. Each user sends a request, waits for the response, pauses for think time, and repeats. If the app slows down, throughput drops automatically because fewer iterations fit in a second.
  - **Open model** (Arrivals Thread Group, or Throughput Shaping Timer with enough threads): fixes the **arrival rate (TPS)** regardless of response time. If the app slows down, new arrivals keep coming and queue up—which reveals saturation and cascading timeouts realistically, provided there are enough threads in the pool.
- **Ramp-up / Steady state / Ramp-down:**
  - **Ramp-up:** Gradually brings users in so connection pools, JIT compilation, and caches warm up without an artificial cold-start spike.
  - **Steady state:** The main measurement window where active users and arrival rate are constant; this is the period used for p95/p99, TPS, and error-rate reporting.
  - **Ramp-down:** Gradually drains active users cleanly instead of killing in-flight transactions abruptly.

## 2. Little's Law Calculation

Given:
- Target throughput ($\lambda$) = **20 TPS**
- Average response time ($R$) = **1 s**
- Average think time ($Z$) = **4 s**

$$N = \lambda \times (R + Z) = 20 \times (1 + 4) = 100\text{ users}$$

If we run 100 concurrent users with a 1 s response time and 4 s think time, each user completes 1 iteration every 5 s (0.2 TPS/user), so 100 users generate $100 \times 0.2 = 20\text{ TPS}$.

## 3. Public API Workload Table (20 TPS Total)

| Transaction | Share | Target TPS | Target / min (RPM) | Notes |
|---|---|---|---|---|
| `TX_01_ListCatalog` | 60% | **12.0 TPS** | 720 RPM | `GET /api/catalog-items` (paged) |
| `TX_02_GetCatalogItem` | 25% | **5.0 TPS** | 300 RPM | `GET /api/catalog-items/{id}` |
| `TX_03_CreateUpdateCatalogItem` | 15% | **3.0 TPS** | 180 RPM | `POST /api/catalog-items` + `PUT /api/catalog-items` |
| **Total** | **100%** | **20.0 TPS** | **1,200 RPM** | Matches 60 / 25 / 15 split |

## 4. Custom Thread Groups & Throughput Shaping Timer Notes

- **Concurrency Thread Group:** Closed model focused on holding a target concurrency for a hold time after a ramp-up in steps (`Target Concurrency`, `Ramp Up Time`, `Ramp-Up Steps Count`, `Hold Target Rate Time`). Great for step-up and soak/steady-state tests.
- **Ultimate Thread Group:** Closed model using a schedule table (`Start Threads Count`, `Initial Delay`, `Startup Time`, `Hold Load For`, `Shutdown Time`). Good for complex spike/wave profiles or multi-stage step-ups with explicit ramp-down.
- **Arrivals Thread Group:** Open model scheduling new arrivals per second/minute (`Target Rate`, `Ramp Up Time`, `Ramp-Up Steps`, `Hold Target Rate Time`, `Concurrency Limit`). Launches new threads as needed to maintain the arrival rate.
- **Throughput Shaping Timer:** Controls total RPS across a Thread Group using a piecewise schedule (`Start RPS`, `End RPS`, `Duration`). Pairs with a Concurrency Thread Group (or `TSTFeedback` function) so JMeter has enough threads to hit the shaped RPS curve without exceeding the thread cap.

## 5. Self-Check

> **Which thread group would you use for a step-up load test, and which for a fixed-TPS test? Why?**

- **Step-up load test:** **Concurrency Thread Group** (or **Ultimate Thread Group**). Both let you define explicit user steps (e.g., 50 → 100 → 200 users), ramp-up duration per step, and a steady-state hold period at each plateau so you can observe where latency, CPU, or error rates start to degrade as concurrency climbs.
- **Fixed-TPS test:** **Arrivals Thread Group** (or a **Concurrency Thread Group paired with a Throughput Shaping Timer**). A fixed-TPS test is an **open** workload: you want arrivals to keep coming at the target rate (e.g., 20 TPS) even if response times creep up. Standard closed Thread Groups slow their own request rate down when the server slows down, hiding queueing effects; an Arrivals Thread Group (or TST with sufficient thread headroom) keeps the arrival rate fixed until threads hit their safety cap.
