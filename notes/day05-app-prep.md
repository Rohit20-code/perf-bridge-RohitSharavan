# Day 5 - Preparing the App the Right Way (`PublicApi`)

## 1. Publishing & Running in Production Mode

Published `PublicApi` as a Release build to `apps/eShopOnWeb/src/PublicApi/publish/`:

```powershell
dotnet publish apps/eShopOnWeb/src/PublicApi/PublicApi.csproj -c Release -o apps/eShopOnWeb/src/PublicApi/publish
```

Started from `apps/eShopOnWeb/src/PublicApi/publish` with `ASPNETCORE_ENVIRONMENT=Production` and both connection strings passed as environment variables (because User Secrets are only loaded in `Development`):

```powershell
$env:ASPNETCORE_ENVIRONMENT = 'Production'
$env:ASPNETCORE_URLS = 'http://localhost:5098;https://localhost:5099'
$env:ConnectionStrings__CatalogConnection = 'Server=(localdb)\MSSQLLocalDB;Integrated Security=true;Initial Catalog=eShopCatalog_RohitSharavan;TrustServerCertificate=True;'
$env:ConnectionStrings__IdentityConnection = 'Server=(localdb)\MSSQLLocalDB;Integrated Security=true;Initial Catalog=eShopIdentity_RohitSharavan;TrustServerCertificate=True;'
dotnet PublicApi.dll
```

## 2. Seeding 1,000+ Catalog Items

Created [day05-seed-catalog.jmx](../scripts/day05-seed-catalog.jmx) using a **setUp Thread Group** (5 threads × 200 loops = 1,000 items):
1. `Once Only Controller`: `POST /api/authenticate` as `admin@microsoft.com` to extract the JWT token (`$.token`).
2. `Loop Controller (200)`: `POST /api/catalog-items` with `Authorization: Bearer ${token}` and unique item names.
3. Result: **1,005 samples in 17 s (59.7/s), 0 errors (0.00%)**.

Verified the row count in SQL Server (`(localdb)\MSSQLLocalDB`, database `eShopCatalog_RohitSharavan`):

```sql
SELECT COUNT(*) AS CatalogCount FROM dbo.Catalog;
-- Result: 1013
```

## 3. Why Debug Builds and Development Mode Mislead

Running `dotnet run` (Debug + `Development` environment) instead of `dotnet publish -c Release` + `Production`:
- **No JIT/compiler optimizations:** Debug builds emit unoptimized IL with extra local slots, disabled inlining, and full debug symbols, making CPU-bound serialization, LINQ, and routing noticeably slower.
- **Verbose logging & developer exception middleware:** `Development` mode turns on `Information`-level console logging (every EF Core SQL query and HTTP request logged synchronously to stdout) and `UseDeveloperExceptionPage()`, which adds heavy I/O and allocation overhead under load.
- **Tiny test data hides query/index problems:** A 13-row `Catalog` table fits in a single memory page and returns every query in <1 ms; 1,000+ rows forces real pagination, sorting, and index scans.

## 4. Self-Check

> **Name three ways a Debug build or Development mode would distort your numbers.**

1. **Unoptimized code (Debug build):** Compiler optimizations and method inlining are disabled, inflating CPU usage and response times on every request—especially JSON serialization and EF Core materialization.
2. **Verbose console logging (`Development` config):** `appsettings.Development.json` sets `Default: Information` (vs `Warning` in `appsettings.json`), so every request and SQL query writes to the console, creating an artificial I/O bottleneck and lowering max throughput.
3. **Developer diagnostics / Swagger / exception pages:** Development middleware (detailed exception pages, extra diagnostics, unbundled/unminified assets where applicable) adds per-request overhead and memory allocations that do not exist in Production.
