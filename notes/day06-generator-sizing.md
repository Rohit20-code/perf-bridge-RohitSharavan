# Day 6 - Load Generator Sizing and Scale-Out

## 1. Generator Stress Sweep (`TodoApi /lab/status/200`, No Think Time)

Plan: [day06-gen-sizing.jmx](../scripts/day06-gen-sizing.jmx) hitting `http://localhost:5033/lab/status/200` (15 s steady state, 2 s ramp-up, no think time).

| Heap (`HEAP`) | Threads | Samples | Throughput (req/s) | Avg (ms) | p95 (ms) | Max (ms) | Error % |
|---|---|---|---|---|---|---|---|
| `-Xms1g -Xmx1g` (default) | 100 | 23,105 | 1,591.69 | 60.19 | 158.0 | 1,149 | 0.00% |
| `-Xms1g -Xmx1g` (default) | 400 | 32,392 | 1,923.97 | 173.20 | 383.0 | 6,493 | 0.00% |
| `-Xms1g -Xmx1g` (default) | 800 | 45,652 | 2,403.12 | 193.57 | 860.0 | 10,396 | 0.00% |
| `-Xms1g -Xmx4g` | 800 | 37,161 | 1,717.63 | 287.99 | 949.0 | 5,293 | 0.00% |

**Observations:**
- Between **400 and 800 threads** on a single Windows laptop (where JMeter and `TodoApi` share the same CPU cores and memory), per-request response time climbs from `60 ms` → `173 ms` → `194 ms` (with max spikes reaching `10.4 s`), because **client-side thread context-switching and JVM GC** compete with the app for CPU.
- Raising `HEAP` to `-Xms1g -Xmx4g` on a single shared laptop did not increase throughput at 800 threads (`1,717.63/s` vs `2,403.12/s`) because the generator was already CPU/OS-thread-bound, and a larger JVM heap left less memory headroom for the co-located app.

## 2. How to Prove the App (Not the Generator) Is the Bottleneck

On a real project, check all four signals together:
1. **Generator CPU < ~80%:** Load generator CPU stays comfortably below 80% with low run-queue / context-switch wait.
2. **Stable JVM Heap & Low GC Pause:** JMeter's JVM heap sawtooths cleanly without prolonged Full GC pauses (`VERBOSE_GC` or Task Manager / VisualVM).
3. **App Shows Saturation Signs:** The target server/DB exhibits high CPU, ThreadPool starvation, DB connection-pool exhaustion, or SQL timeouts (e.g., our Day 5 `200u` logs showed `SqlException` 15 s timeouts).
4. **Throughput Tracks Threads Until the Knee:** Throughput rises linearly with threads up to the knee, then flattens/drops while the app's latency spikes—whereas if the generator were saturated, the app would stay idle while JMeter's own CPU hit 100%.

## 3. Scale-Out Options

When one load generator approaches ~70–80% CPU or ~500–1,000+ heavy threads:
- **More JMeter Workers (Distributed Mode):** Run multiple `jmeter-server` instances across separate VMs controlled by one controller (`-R worker1,worker2,... -Gusers=...`).
- **Cloud Load Generators:** Managed JMeter runners such as **Azure Load Testing** or **BlazeMeter**, which provision and aggregate multiple engine instances automatically.
- **Same-Network Placement:** Place generators in the **same VNet / subnet / region** as the application under test to eliminate public-internet latency, NAT port exhaustion, and bandwidth bottlenecks.

## 4. Self-Check

> **Prove that the bottleneck in your last run was the app and not JMeter.**

In `R05-03_stress_200u` (200 users on `PublicApi`), JMeter easily drove **800 threads and 2,403 req/s** against `TodoApi` in D6.2 with **0% errors**, whereas `PublicApi` saturated at just **200 threads and 64.57 req/s** with **18.29% errors** and **15,515 ms p95**. Furthermore, `PublicApi`'s own stdout logged `Microsoft.Data.SqlClient.SqlException: Connection Timeout Expired (15002 ms)` and `Execution Timeout Expired` against `(localdb)\MSSQLLocalDB`. That proves JMeter had plenty of spare capacity and the bottleneck was `PublicApi` / LocalDB.
