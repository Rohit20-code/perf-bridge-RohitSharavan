# Day 1 - Daily summary (2026-11-30)

## Completed

- **D1.1 Toolchain:** Temurin 17, JMeter 5.6.3 + Plugins Manager, .NET 8 SDK, Lighthouse,
  Python packages installed and verified. Details in [day01-setup.md](day01-setup.md).
- **D1.2 Repository:** `perf-bridge-RohitSharavan` created with the standard folders, `.gitignore`
  and README.
- **D1.3 Foundations:** notes on why performance testing matters, test types, lifecycle, NFR/SLA/SLO/KPI,
  core terms, average vs median vs p90, USE and RED. See [day01-perf-basics.md](day01-perf-basics.md).
- **D1.4 HTTP:** status codes under load, cookie vs bearer auth, keep-alive/TLS, caching,
  compression, redirects, OpenAPI, and my list of dynamic values. See [day01-http.md](day01-http.md).
- **D1.5 TodoApi:** built in `/apps/TodoApi` (.NET 8). CRUD and lab endpoints tested with curl; lab endpoints
  `/lab/delay/{ms}`, `/lab/status/{code}`, `/lab/payload/{kb}`, `/lab/echo` work in Release
  (`/lab/delay/2000` took 2.14 s, `/lab/status/500` returned 500).
- **D1.6 eShopOnWeb:** cloned (`dotnet8` branch) into `/apps/eShopOnWeb`; connection strings in
  user secrets for Web and PublicApi; both databases created with `dotnet ef database update` on
  LocalDB; logged in as demouser, added an item to the basket, and proved the row with
  [day01-basket.sql](day01-basket.sql) (basket 2, .NET Bot Black Sweatshirt, quantity 1).

## D1.6 screenshots

Store:

![Store, logged in as demouser](screenshots/store-logged-in.png)
![Basket with one item](screenshots/store-basket.png)

Public API Swagger:

![Public API Swagger - top](screenshots/publicapi-swagger.png)
![Public API Swagger - catalog items](screenshots/publicapi-swagger-2.png)
![Public API Swagger - catalog types and schemas](screenshots/publicapi-swagger-3.png)

Tables and basket query:

![Catalog database tables](screenshots/ssms-tables.png)
![Basket query result](screenshots/basket-query.png)

## Key learnings

- One number is never enough: the average hid a 2-second outlier that p90 also hid, so I'll report
  p50/p90/p95/p99 and the max.
- Pick the test type by the question: load → "handles peak?", soak → "leaks over time?",
  stress → "where does it break?".
- 429 means the app is protecting itself and 503 means it has run out of capacity. Both are signals,
  not script bugs. 401/403/404 under load usually *are* script or test-data problems.
- Measure only Release builds; Debug and the Development environment distort numbers.

## Problems and fixes

- No admin rights, so winget installs failed (1602). Temurin 17 was installed from the zip into
  `C:\tools`; .NET 8 was installed with admin credentials.
- `python` resolves to MSYS2's Python first on PATH, so I use `py` instead.
- The latest eShopOnWeb `main` needs the .NET 11 SDK, so I used the repository's `dotnet8` branch.
- L&D asked me to use LocalDB (Windows Authentication) instead of the Psiog SQL Server.

## Open items

- [ ] Screenshot: SSMS showing both eShop databases
- [ ] D1.3: answer the three "The big picture" self-check questions
- [ ] D1.5: test every endpoint in the Swagger UI
- [ ] D1.3, D1.4, D1.7: rewrite notes and self-check answers in my own words
- [ ] Push to GitHub

## Today's most important idea (60 seconds)

Performance testing answers business questions with numbers: will it be fast enough, stay stable,
and scale for the load we expect? That only works if the question is written down as a measurable
NFR (percentile, load and error rate) and the test is realistic: right test type, Release build,
dynamic values correlated, real think time. Then results are read as percentiles, never as an
average alone.

## Tomorrow

- Start JMeter scripting against TodoApi and eShopOnWeb.
