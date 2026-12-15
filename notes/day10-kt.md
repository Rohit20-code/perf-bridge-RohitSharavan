# Day 10.1 — Self-KT & Window Start (`release-2`)

## Release-2 Developer Release Notes
- **Item 1 (Catalog Details):** Added pre-lookup audit buffer initialization and synchronous verification check on `GET /api/catalog-items/{catalogItemId}`.
- **Item 2 (Catalog Paged Listing):** Unified `CatalogFilterSpecification` usage in `CatalogItemListPagedEndpoint` to compute total item count from `ListAsync(filterSpec)`.

---

## Diff Review (`git diff baseline..release-2`)
1. `src/PublicApi/CatalogItemEndpoints/CatalogItemGetByIdEndpoint.cs` (lines 38–40):
   - Allocates `new byte[128 * 1024]` (**128 KB > 85,000 bytes → Large Object Heap**) per request.
   - Calls `Task.Delay(45).GetAwaiter().GetResult()` (synchronous blocking / sync-over-async on thread-pool thread).
2. `src/PublicApi/CatalogItemEndpoints/CatalogItemListPagedEndpoint.cs` (line 46):
   - Replaces `await itemRepository.CountAsync(filterSpec)` with `(await itemRepository.ListAsync(filterSpec)).Count`, forcing EF Core to materialize all **4,161+** `CatalogItem` entities into memory on every paged list request instead of executing `SELECT COUNT(*)`.
3. `src/Web/Pages/Index.cshtml`:
   - **Unchanged** from `baseline` (`e75582d`).

---

## KT Checklist & Answers

| Area | Answer from Release Notes & Diff | Escalation Needed? |
| :--- | :--- | :--- |
| **Changed Areas** | `CatalogItemGetByIdEndpoint` (`TX_02_GetCatalogItem`) and `CatalogItemListPagedEndpoint` (`TX_01_ListCatalog`). Web UI unchanged. | No |
| **NFRs** | `TX_01_ListCatalog` p95 ≤ 1,150 ms; `TX_02_GetCatalogItem` p95 ≤ 50 ms; `TX_03_CreateUpdateCatalogItem` p95 ≤ 250 ms; Error rate < 1%; Web LH Performance ≥ 90. | Confirm if 45 ms sync check has a relaxable SLA? |
| **Environment** | Local Kestrel `Release` build, `ASPNETCORE_ENVIRONMENT=Production` (API) / `Docker` (Web), SQL Server `(localdb)\MSSQLLocalDB`. | No |
| **Data** | `eShopCatalog_RohitSharavan` (`dbo.Catalog` = 4,161 rows). `tearDown` deletes created `LoadItem_*` rows after each run. | No |
| **Stop Criteria** | Error rate > 5% sustained for 60 s, 5xx spike, generator CPU > 80%, or 30 s connection timeouts. | No |
| **Who to Call** | **Dev Lead** (API regressions / `.NET` runtime counters) and **Release Manager** (Go / No-Go gate at 10:00). | Yes (see escalation below) |

### Escalation Questions for Dev Lead (Cannot Be Answered by Notes/Diff)
1. **Why is `CatalogItemGetByIdEndpoint` allocating a 128 KB `byte[]` (LOH) and blocking synchronously with `.GetAwaiter().GetResult()`?** Is this a placeholder for an external audit service, and what is its expected production timeout/latency?
2. **Was replacing `CountAsync(filterSpec)` with `ListAsync(filterSpec).Count` in `CatalogItemListPagedEndpoint` intentional?** With 4,161+ catalog rows, loading every row on every paged request will increase SQL I/O, EF materialization CPU, and Gen 2/LOH memory pressure.

---

## Self-Check

**Q: Which changed area is the biggest risk, and which question could the release notes not answer?**
- **Biggest risk:** Both `TX_01_ListCatalog` (`ListAsync(filterSpec).Count` materializing all 4,161 rows) and `TX_02_GetCatalogItem` (128 KB LOH allocation + 45 ms sync-over-async blocking) are high-risk, with `ListAsync` over-fetching hitting **60%** of total API traffic (`TX_01_ListCatalog`).
- **Unanswered by release notes:** The release notes did not disclose that "unifying specification usage" replaced a SQL `COUNT(*)` with a full-table entity load, nor why a synchronous blocking wait + 128 KB buffer was added to `GetById`.
