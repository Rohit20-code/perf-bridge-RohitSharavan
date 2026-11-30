# Day 1 - Daily summary (2026-11-30)

## What I completed

- **D1.1 Toolchain:** installed and checked Temurin 17, JMeter 5.6.3 with Plugins Manager, the
  .NET 8 SDK, Lighthouse and the Python packages. Details are in [day01-setup.md](day01-setup.md).
- **D1.2 Repository:** set up `perf-bridge-RohitSharavan` with the folders, `.gitignore` and README.
- **D1.3 Foundations:** wrote up test types, the lifecycle, NFR/SLA/SLO/KPI, the core terms, a worked
  percentile example, and USE and RED. See [day01-perf-basics.md](day01-perf-basics.md).
- **D1.4 HTTP:** covered status codes, cookies and tokens, connections, caching, compression,
  redirects, Swagger and the values my scripts will need to capture. See [day01-http.md](day01-http.md).
- **D1.5 TodoApi:** built it in `/apps/TodoApi` and ran it in Release. I tested CRUD and the four lab
  endpoints with curl, and tried the delay and create-TodoItem endpoints in Swagger. `/lab/delay/2000` took 2.14 s and `/lab/status/500` returned 500.
- **D1.6 eShopOnWeb:** ran Web and PublicApi from the `dotnet8` branch, stored the connection strings
  in user secrets and created both databases with `dotnet ef database update`. I logged in as
  demouser, added an item to the basket and found the row with
  [day01-basket.sql](day01-basket.sql): basket 2, .NET Bot Black Sweatshirt, quantity 1.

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

## What I learned

- The average on its own is misleading. One 2-second request pushed it to 317 ms, while p90 did not
  show that request at all. I need several percentiles and the maximum.
- The question decides the test: load for peak traffic, soak for leaks, stress for the breaking point.
- 429 and 503 tell me about limits on the server. 401, 403 and 404 usually mean I should check my
  script or test data first.
- Timings should come from a Release build, because Debug and Development settings distort them.

## Problems and how I got past them

- I do not have admin rights, so the first installs failed. I used the Temurin 17 zip, and .NET 8
  was installed with admin credentials.
- Typing `python` opens a different Python on my machine, so I use `py`.
- The latest eShopOnWeb needs .NET 11, so I used its `dotnet8` branch.
- L&D asked me to use the local SQL Server (LocalDB, Windows Authentication) instead of the Psiog one.

## Still open

- [ ] D1.3: the three "The big picture" self-check questions
- [ ] D1.5: test the remaining endpoints in the Swagger UI
- [x] Push to GitHub

## Today's most important idea (60 seconds)

Performance testing answers a business question with numbers: will the app be fast enough, stay up
and cope with the load we expect? To answer that, I first need a measurable requirement with a
percentile, a load level and an error limit. Then I need a realistic test: the right test type, a
Release build, dynamic values handled and real think time. Finally, I read the results as
percentiles, not just an average.

## Next

- Start writing JMeter scripts for TodoApi and eShopOnWeb.
