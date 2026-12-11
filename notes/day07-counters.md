# Day 7 - Live Counters with `dotnet-counters` and PerfMon

## 1. Commands Used

Found the `PublicApi` PID (`31712`) via `dotnet-counters ps` (since it runs as `dotnet PublicApi.dll`, its process name is `dotnet`, so `-p <PID>` is used instead of `-n`), then collected counters during a 100-user run (`R07-01_100u.jtl`):

```powershell
dotnet-counters ps
dotnet-counters monitor -p 31712 --counters System.Runtime,Microsoft.AspNetCore.Hosting,Microsoft-AspNetCore-Server-Kestrel
dotnet-counters collect -p 31712 --format csv -o reports/day07-counters.csv --counters System.Runtime,Microsoft.AspNetCore.Hosting,Microsoft-AspNetCore-Server-Kestrel
```

## 2. Counter Summary (`reports/day07-counters.csv`, 65,658 samples)

| Provider | Counter | Min | Mean | Max | What It Measures |
|---|---|---|---|---|---|
| `System.Runtime` | `CPU Usage (%)` | 0.00 | 0.84 | 65.48 | Process CPU utilization across all logical cores |
| `System.Runtime` | `GC Heap Size (MB)` | 8.70 | 26.24 | 56.27 | Managed heap size after recent GCs |
| `System.Runtime` | `% Time in GC since last GC (%)` | 0.00 | 4.94 | 37.00 | Share of time paused/spent in garbage collection |
| `System.Runtime` | `Gen 0 / 1 / 2 GC Count (/s)` | 0 / 0 / 0 | 0.01 / 0.01 / 0.00 | 1 / 1 / 1 | Collection frequency per generation |
| `System.Runtime` | `Allocation Rate (B / s)` | 0 | 232,973 | 7,686,656 | Managed bytes allocated per second |
| `System.Runtime` | `ThreadPool Thread Count` | 1 | 3.23 | 29 | Active .NET ThreadPool worker threads |
| `System.Runtime` | `ThreadPool Queue Length` | 0 | 0.51 | 87 | Work items waiting for a free ThreadPool thread |
| `System.Runtime` | `Exception Count (/s)` | 0.00 | 0.00 | 0.00 | Thrown exceptions per second (0 throughout) |
| `Microsoft-AspNetCore-Server-Kestrel` | `Current Connections` | 0 | 2.16 | 100 | Open client connections (peaked at 100 for 100 users) |
| `Microsoft-AspNetCore-Server-Kestrel` | `Request Queue Length` | 0 | 0.00 | 0 | Requests queued in Kestrel |
| `Microsoft.AspNetCore.Hosting` | `http.server.active_requests` (GET/POST) | 0 | 0.47 / 1.23 | 52 / 80 | In-flight HTTP requests currently executing |

## 3. PerfMon Counters

In Windows **Performance Monitor (`perfmon.exe`)**, the equivalent process and host counters are:
- **Process (`dotnet#<PID>`):** `Process\% Processor Time`, `Process\Private Bytes`
- **Host:** `Processor(_Total)\% Processor Time`, `System\Processor Queue Length`, `Memory\Available MBytes`, `PhysicalDisk(_Total)\Avg. Disk sec/Read`, `Network Interface\Bytes Total/sec`

## 4. Self-Check

> **Which counter tells you requests are waiting for a thread, and what value would worry you?**

**`System.Runtime` → `ThreadPool Queue Length`** tells you work items are waiting for a ThreadPool thread. On a healthy app it stays at `0` (with brief 1–2 s spikes only during an initial burst); a **sustained non-zero queue length** (for example `> 10`–`50+` staying elevated across multiple 1-second samples while `ThreadPool Thread Count` climbs slowly) is a warning sign of thread-pool starvation.
