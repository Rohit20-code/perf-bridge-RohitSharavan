# Test Case — Year-End Gift Rush

## Scope & Gift Filter
- **App:** eShopOnWeb Web (`https://localhost:5001`) and Public API (`https://localhost:5099`) running locally in Release mode.
- **Gift Filter:** Type = `T-Shirt`, Brand = `All`.

## Test Data
- `users.csv`: 10 rows (`email,name,quantity`), with `quantity` from 1 to 3.
- Shared password is passed at runtime via `-JtestPassword=<password>` and read with `${__P(testPassword)}`.
- `Thread Group` loop count is `1` and `T01`–`T08` sit inside an `Infinite` Loop Controller, so each virtual user keeps its assigned user for the full run.

## Load & Pass Rules
- **Load:** 10 users, 30 s ramp-up, 300 s hold (330 s total), 2–5 s `Uniform Random Timer` think time.
- **Pass Criteria:** p90 <= 2,000 ms on all transactions, < 1% errors overall (0% on `T05` and `T06`), CPU < 80%, Available Memory > 1,000 MB, 1:1 user-by-user order match, and exact `price × quantity` totals.

## Journey, Extractors & Assertions

| # | Transaction | Extractor(s) | Assertions |
|---|---|---|---|
| T01 | Login (UI) | Boundary Extractor: `loginToken` (`__RequestVerificationToken`) | HTTP 200; response contains `${name}` |
| T02 | Search (API) | JSON Extractor: `apiToken` (`$.token`) and random `item` (`$.catalogItems[*]`, Match 0); JSR223 Groovy: `itemId` & `expectedTotal` | HTTP 200; `$.result == true` and `apiToken` not empty |
| T03 | Search (UI) | Boundary Extractor: `addBasketToken` (`__RequestVerificationToken`) | HTTP 200 |
| T04 | Add to cart | Boundary Extractor: `basketItemId` (`Items[0].Id`) & `basketToken` | HTTP 200; Not `Items[1].Id` (only 1 item in basket) |
| T05 | Pay (Update Qty) | Reuses `basketItemId` & `basketToken` | HTTP 200; response contains `${expectedTotal}` |
| T06 | Checkout | Boundary Extractor: `checkoutToken` (`__RequestVerificationToken`) | HTTP 200; response contains `Thanks for your Order!` |
| T07 | My Orders | Regex Extractor: `(?s).*...` captures `orderNumber` and total (`orderNumber_g2`); Boundary Extractor: `logoutToken` | HTTP 200; `orderNumber_g2` contains `${expectedTotal}`; `orderNumber != prevOrder` |
| T08 | Logout | User Parameters: `prevOrder = ${orderNumber}` | HTTP 200 |

## How to Run
1. **GUI Smoke (1 user, 1 loop):** `jmeter.bat -JtestPassword=<password>` with `View Results Tree` enabled, then disable it once green.
2. **Non-GUI Load:** `jmeter.bat -n -f -t gift-rush.jmx -JtestPassword=<password> -Jsample_variables=email,orderNumber,expectedTotal -l results.jtl -e -o report`
3. **Pipeline Script:** `run-test.cmd <password>`

## Data Check
- Run `reset-orders.sql` in SSMS before the test and note the UTC start time.
- After the run, execute `data-check.sql` in SSMS to get per-user order counts, units, and `SUM(UnitPrice * Units)`.
- Compare per-user `T06` counts in `results.jtl` (`email` column) against `dbo.Orders` and verify every total equals `price × quantity`.
