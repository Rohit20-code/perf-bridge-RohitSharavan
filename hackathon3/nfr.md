# NFR — Year-End Gift Rush

## Customer Requirements
- **Peak Load:** 10 concurrent shoppers online during the busiest hour.
- **Arrival & Duration:** 30 seconds ramp-up, followed by a 5-minute (300 s) steady-state hold (330 seconds total).
- **Response Time Target:** Under 2 seconds (<= 2,000 ms) at the 90th percentile for search, payment, and all other steps.
- **Error Rate:** Under 1% overall, and 0% on payment and checkout.
- **Orders & Totals:** Every successful checkout must create exactly one order, and every order total must equal `price × quantity`.

## Transaction Targets

| # | Transaction | p90 Target | Max Error % | Load |
|---|---|---|---|---|
| T01 | Login (UI) | <= 2,000 ms | < 1.0% | 10 users, 30 s ramp-up, 300 s hold |
| T02 | Search (API) | <= 2,000 ms | < 1.0% | 10 users, 30 s ramp-up, 300 s hold |
| T03 | Search (UI) | <= 2,000 ms | < 1.0% | 10 users, 30 s ramp-up, 300 s hold |
| T04 | Add to cart | <= 2,000 ms | < 1.0% | 10 users, 30 s ramp-up, 300 s hold |
| T05 | Pay (Update Qty & Total) | <= 2,000 ms | 0.0% | 10 users, 30 s ramp-up, 300 s hold |
| T06 | Checkout | <= 2,000 ms | 0.0% | 10 users, 30 s ramp-up, 300 s hold |
| T07 | My Orders | <= 2,000 ms | < 1.0% | 10 users, 30 s ramp-up, 300 s hold |
| T08 | Logout | <= 2,000 ms | < 1.0% | 10 users, 30 s ramp-up, 300 s hold |

## Server Limits (PerfMon)
- `Processor(_Total)\% Processor Time`: < 80% during steady state.
- `Memory\Available MBytes`: > 1,000 MB free.

## Data Rules
1. Every successful `T06` checkout creates exactly one row in `dbo.Orders` (verified per user).
2. Every order total (`SUM(UnitPrice * Units)`) matches `price × quantity`.
