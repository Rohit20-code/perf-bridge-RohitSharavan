# Day 7 - .NET Runtime and Infrastructure Concepts

## 1. .NET Runtime Concepts & Symptoms Under Load

- **CPU & Memory:** High CPU (near 100%) slows every request and builds request queues; memory growth without release leads to GC pauses or OutOfMemory crashes.
- **Managed Heap:** Where reference-type objects live in .NET; divided into Small Object Heap (Gen 0/1/2) and Large Object Heap (LOH).
- **GC Generations 0 / 1 / 2 & LOH:**
  - **Gen 0:** Short-lived allocations (per-request DTOs, strings); fast and frequent collections.
  - **Gen 1:** Buffer between Gen 0 and Gen 2 for objects surviving one collection.
  - **Gen 2:** Long-lived objects (caches, static/singleton state); full Gen 2 collections are expensive and pause threads.
  - **LOH (≥ 85,000 bytes):** Large arrays/buffers/strings; collected only during Gen 2 GCs and can fragment memory.
  - *Symptom under load:* Rising Gen 2 GC counts and growing heap size indicate retained objects (memory leak) or excessive LOH allocations.
- **Allocation Rate & `% Time in GC`:** Allocation rate (MB/s) measures how fast objects are created. If `% Time in GC` climbs above ~10–20%, the app spends more time collecting garbage than serving requests, spiking p95/p99 latency.
- **Workstation vs Server GC:** Workstation GC uses one GC thread and optimizes for UI responsiveness; **Server GC** (default for ASP.NET Core) creates a heap and dedicated GC thread per logical core for high throughput. Running Workstation GC on a busy server limits throughput and causes longer pauses.
- **Thread Pool & Starvation (Sync-over-Async):** Calling `.Result`, `.Wait()`, or `Thread.Sleep()` inside async handlers blocks thread-pool threads while waiting on I/O. The ThreadPool injects new threads slowly (~1–2 per second after saturation), so `ThreadPool Queue Length` climbs and healthy endpoints stall for seconds.
- **Exceptions per Second:** Throwing/catching exceptions is expensive (stack unwinding). A high `Exception Count` rate wastes CPU and often masks validation, timeout, or concurrency bugs.
- **Kestrel Connection & Request Queues:** Kestrel tracks active connections and queued requests (`Current Connections`, `Request Queue Length`). When worker threads or downstream pools stall, connections/requests queue in Kestrel until clients time out.
- **SQL Connection-Pool Exhaustion:** ADO.NET/EF Core pools database connections (default `Max Pool Size=100`). If queries are slow or `Max Pool Size` is too small, threads block waiting for a free connection and fail after `Connection Timeout` (15 s) with `SqlException`.

## 2. VMs and Infrastructure Concepts

- **Physical cores vs vCPUs vs hyper-threads; CPU steal & noisy neighbours:** A physical core executes instructions independently; hyper-threading exposes 2 logical threads (vCPUs) per core sharing execution units. On shared cloud hosts, **CPU steal** means the hypervisor gave your VM's CPU slice to a "noisy neighbour", causing sudden latency spikes even when guest CPU looks <100%.
- **Memory (working set, paging):** Working set is the RAM actively used by the process. When RAM runs out, the OS pages memory to disk; a paging server stalls on disk I/O and looks like a slow app.
- **Disk (IOPS, `Avg. Disk sec/Read`, queue length):** IOPS measures operations/sec; `Avg. Disk sec/Read` measures disk latency (healthy SSD < 1–5 ms); high disk queue length means writes/reads (logs, DB pages) are backing up.
- **Network (bandwidth vs latency):** Bandwidth is pipe width (Mbps/Gbps); latency is round-trip time (ms). Load generators should sit close to the app (same VNet/subnet) so network RTT and WAN jitter do not distort measurements.
- **Load balancers (round robin, sticky sessions, health checks):** Round robin distributes requests evenly; **sticky sessions** pin a client to one backend (needed if session/cookie state is in-memory); health checks pull failing instances out of rotation.
- **IIS hosting (in-process vs out-of-process) vs Kestrel alone; app-pool recycling:** In-process hosts ASP.NET Core inside `w3wp.exe` (faster, no localhost proxy hop); out-of-process proxies from IIS to Kestrel. IIS app-pool recycling restarts the worker process, causing cold-start JIT/cache spikes unless overlapped/disabled during tests.
- **Containers vs VMs (CPU & memory limits, throttling):** Containers share the host kernel and enforce cgroup CPU quotas and memory limits. Hitting a CPU quota causes **CPU throttling** (periodic pauses); hitting the memory limit triggers an OOMKill (`137`).
- **Autoscaling:** Scaling out new instances takes time (metric window + VM/pod startup + app warm-up), so autoscaling always lags behind a sudden spike.
- **Environment parity:** A smaller test environment (fewer vCPUs/RAM/DB tier) still reveals functional bottlenecks, SQL N+1 queries, locks, leaks, and thread starvation—but its absolute max TPS cannot be linearly extrapolated to production without testing at parity.

## 3. Host PerfMon Counters to Request from Infrastructure

1. `Processor(_Total)\% Processor Time`
2. `System\Processor Queue Length`
3. `Memory\Available MBytes`
4. `PhysicalDisk(_Total)\Avg. Disk sec/Read`
5. `Network Interface\Bytes Total/sec`

## 4. Self-Check

> **The test environment has half the vCPUs of production. What can and can't you conclude from your results?**

- **What you CAN conclude:** Relative trends and functional bottlenecks—memory leaks, thread-pool starvation, SQL N+1 queries, lock contention, missing indexes, and whether latency degrades gracefully or crashes under saturation.
- **What you CANNOT conclude:** Exact production capacity (max TPS or exact user count), because CPU-bound work, Server GC heaps, and ThreadPool sizing do not scale linearly 2× with vCPUs (database locks, network I/O, or single-threaded bottlenecks may cap production well below 2×).
