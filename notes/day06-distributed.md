# Day 6 - Distributed Testing: One Controller, Two Workers

## 1. Key Concepts

- **Controller & Workers:** In distributed JMeter testing, the **controller** sends the `.jmx` test plan to one or more **workers** (`jmeter-server`), triggers the run, and collects the sample results back into a single `.jtl`.
- **`remote_hosts` / `-R` / `-r`:** `-R host1:port1,host2:port2` overrides `remote_hosts` from the CLI to run on specific workers; `-r` runs on all hosts listed in `remote_hosts` in `jmeter.properties`.
- **RMI & `server.rmi.ssl.disable`:** Controller–worker communication uses Java RMI. By default JMeter requires `rmi_keystore.jks`; setting `server.rmi.ssl.disable=true` disables RMI SSL for local/private-network lab runs.
- **`-G` vs `-J`:** `-J` sets a local property on the controller only. **`-G`** sends global properties to **all workers** (for example `-Gusers=25`).
- **Full thread count per worker:** Each worker executes the full thread count specified in the script, so `-Gusers=25` across **2 workers** generates `25 × 2 = 50` concurrent virtual users.
- **Data files rule:** JMeter sends the `.jmx` to workers, **not** external CSV/data files. Any CSV used by `CSV Data Set Config` must already exist at the same relative path on every worker machine.

## 2. Exact Commands Run

### Worker 1 (Terminal 1 — RMI registry `1099`, local port `4001`)
```powershell
C:\tools\apache-jmeter-5.6.3\bin\jmeter.bat -s `
  "-Jserver.rmi.ssl.disable=true" `
  "-Jserver_port=1099" `
  "-Jserver.rmi.localport=4001" `
  "-Djava.rmi.server.hostname=127.0.0.1"
```

### Worker 2 (Terminal 2 — RMI registry `1100`, local port `4002`)
```powershell
C:\tools\apache-jmeter-5.6.3\bin\jmeter.bat -s `
  "-Jserver.rmi.ssl.disable=true" `
  "-Jserver_port=1100" `
  "-Jserver.rmi.localport=4002" `
  "-Djava.rmi.server.hostname=127.0.0.1"
```

### Controller (Terminal 3)
```powershell
C:\tools\apache-jmeter-5.6.3\bin\jmeter.bat -n `
  -t scripts/eshop-api-main.jmx `
  -R 127.0.0.1:1099,127.0.0.1:1100 `
  "-Jserver.rmi.ssl.disable=true" `
  -Gusers=25 -Grampup=10 -Gduration=45 `
  -l results/R06-01_dist_50u.jtl
```

*(Note: On Windows PowerShell, quoting `"-J..."` prevents `cmd.exe` from splitting on `=` when forwarding flags to `jmeter.bat`.)*

## 3. Verification Results

From [R06-01_dist_50u.jtl](../results/R06-01_dist_50u.jtl):
- **Remote engines started:** `[127.0.0.1:1100, 127.0.0.1:1099]`
- **`TX_00_Authenticate` count:** **50** (`25` from Worker 1 + `25` from Worker 2), **0 errors**
- **Total rows logged:** **2,046**, **0 errors (0.00%)** across all transactions (`TX_01_ListCatalog`: 562, `TX_02_GetCatalogItem`: 225, `TX_03_CreateUpdateCatalogItem`: 135)

## 4. Self-Check

> **Your CSV file exists only on the controller. What happens on the workers?**

The test **fails on the workers**. JMeter transfers only the `.jmx` test plan over RMI—not referenced CSV files. When a worker tries to open the `CSV Data Set Config` path locally and cannot find it, it throws a `FileNotFoundException` (and either stops the thread or sends literal `${variable}` placeholders depending on `stopThread`), while the controller's own copy of the CSV is never read by the workers. Every worker must have its own copy (or shard) of the CSV at the expected path.
