# Day 8 - Lighthouse User Flow (`flow-login-basket.mjs`)

Script: [flow-login-basket.mjs](../lighthouse/flow-login-basket.mjs)  
Report screenshot: [day08-flow-report.png](screenshots/day08-flow-report.png)

![Lighthouse User Flow Report](screenshots/day08-flow-report.png)

## 1. Flow Steps & Measured Metrics

Password is read from `$env:ESHOP_PASSWORD` (never hard-coded in the script).

| Step | Gather Mode | Performance Score | TBT (ms) | INP (ms) |
|---|---|---|---|---|
| 1. `Home (Navigation)` (`https://localhost:5001/`) | `navigation` | `0.43` (43) | `2,207` | n/a |
| 2. `Login and Add to Basket (Timespan)` | `timespan` | `0.46` (46) | **`3,612.5`** | **`1,006.2`** |
| 3. `Basket (Snapshot)` | `snapshot` | n/a *(static DOM state audit)* | n/a | n/a |

## 2. Self-Check

> **Why can't a normal Lighthouse run audit the basket page, and what does the timespan step measure?**

- A normal Lighthouse navigation audit opens a **fresh, unauthenticated browser tab** and loads one URL directly—so navigating to `/Basket` or `/Identity/...` either renders an empty anonymous basket or redirects to the login page, and never executes form submissions or button clicks.
- The **timespan** step measures **real runtime interactivity and main-thread blocking (`INP` and `TBT`)** across actual user actions—here, typing credentials into `#Input_Email` / `#Input_Password`, clicking `button[type="submit"]`, and clicking `input.esh-catalog-button` to add an item to the basket (`TBT = 3,612.5 ms`, `INP = 1,006.2 ms`).
