# Day 8 - Hunting a Slow Query (`PublicApi` + SQL Query Store)

## 1. End-to-End Trace

1. **JMeter transaction:** In the 100-user baseline (`R08-02_info_100u.jtl`), `04_POST_create_catalog_item` (`TX_03_CreateUpdateCatalogItem`) had **`mean = 1,601.38 ms`** and **`p95 = 4,380.00 ms`** (`TX_03` p95 = **`5,085.05 ms`**).
2. **Query Store:** Enabled `ALTER DATABASE [eShopCatalog_RohitSharavan] SET QUERY_STORE = ON (OPERATION_MODE = READ_WRITE);` and queried `sys.query_store_runtime_stats` + `sys.query_store_query_text`.
3. **Slowest / highest-read query found (`query_id = 68`):**
   ```sql
   (@__catalogItemName_0 nvarchar(50))
   SELECT COUNT(*)
   FROM [Catalog] AS [c]
   WHERE @__catalogItemName_0 = [c].[Name]
   ```
   - `avg_logical_io_reads`: **`519 – 1,106.8`** pages per execution (called on every `POST /api/catalog-items` by `CatalogItemNameSpecification`).
4. **Execution Plan & Root Cause:**
   - `SET STATISTICS IO, TIME ON` before fix: `Table 'Catalog'. Scan count 1, logical reads 1149`, `CPU time = 78 ms`, `elapsed time = 81 ms` (**Clustered Index Scan** over all rows in `dbo.Catalog`, because `dbo.Catalog` had no index on `[Name]`).
5. **Fix Applied (on `eShopCatalog_RohitSharavan`):**
   ```sql
   CREATE NONCLUSTERED INDEX IX_Catalog_Name ON dbo.Catalog([Name]);
   ```
6. **Execution Plan After Fix:**
   - `SET STATISTICS IO, TIME ON` after fix: `Table 'Catalog'. Scan count 1, logical reads 3`, `CPU time = 0 ms`, `elapsed time = 2 ms` (**Nonclustered Index Seek**, **383× fewer logical reads**).

## 2. Before vs After Retest (100 Users, 3 Minutes)

| Metric | Before (`R08-02`, No Index on `Name`) | After (`R08-03`, `IX_Catalog_Name`) | Improvement |
|---|---|---|---|
| **SQL Logical Reads (`Catalog.Name` lookup)** | 1,149 pages (Scan) | **3 pages (Seek)** | **383× fewer reads** |
| **SQL Standalone Elapsed (`STATISTICS TIME`)** | 81 ms | **2 ms** | **40× faster** |
| **`04_POST_create_catalog_item` Mean** | 1,601.38 ms | **142.81 ms** | **11.2× faster** |
| **`04_POST_create_catalog_item` p95** | 4,380.00 ms | **585.00 ms** | **7.5× faster** |
| **`TX_03_CreateUpdateCatalogItem` p95** | 5,085.05 ms | **1,327.00 ms** | **3.8× faster** |
| **Total API Throughput** | 75.10 req/s | **95.88 req/s** | **+27.7%** |

## 3. Self-Check

> **Scan or seek — what did your plan show, and why did the fix change it?**

Before the fix, the plan performed a **Clustered Index Scan** reading **`1,149` pages** on every `POST /api/catalog-items` duplicate-name check, because `dbo.Catalog` had no index on `[Name]` and had to scan every row in the table. Adding `IX_Catalog_Name` on `dbo.Catalog([Name])` changed the plan to a **Nonclustered Index Seek** reading just **`3` pages**, cutting `04_POST_create_catalog_item` `p95` from `4,380 ms` down to `585 ms`.
