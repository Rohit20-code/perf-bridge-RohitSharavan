# Day 8 - Lighthouse Audits: DevTools, CLI & Median of 5 Runs

Tool: [lh_median.py](../tools/lh_median.py) summarizing 30 Lighthouse 13.6.0 runs (3 pages × 2 devices × 5 runs each) against `https://localhost:5001` (`eShopOnWeb` Web).

## 1. Median Metrics Across 30 Runs

| Page & Device | Runs | Score | FCP (ms) | LCP (ms) | TBT (ms) | CLS | Speed Index (ms) | TTFB (ms) |
|---|---|---|---|---|---|---|---|---|
| `home-desktop` | 5 | **91** | 381 | 1,443 | 20 | 0.000 | 599 | 60 |
| `home-mobile` | 5 | **63** | 3,240 | 8,103 | 366 | 0.000 | 3,240 | 62 |
| `catalog-desktop` | 5 | **97** | 366 | 1,308 | 25 | 0.000 | 515 | 56 |
| `catalog-mobile` | 5 | **66** | 3,245 | 7,510 | 207 | 0.000 | 3,245 | 58 |
| `login-desktop` | 5 | **99** | 667 | 766 | 0 | 0.000 | 667 | 6 |
| `login-mobile` | 5 | **78** | 3,309 | 4,080 | 153 | 0.005 | 3,309 | 5 |

## 2. Top Three Insights / Opportunities per Page (with Estimated Savings)

### Home (`https://localhost:5001/`)
- **Desktop:**
  1. Reduce unused JavaScript (`unused-javascript`): `200 ms` / `241.2 KiB`
  2. Minify JavaScript (`unminified-javascript`): `160 ms` / `171.8 KiB`
  3. Reduce unused CSS (`unused-css-rules`): `120 ms` / `138.0 KiB`
- **Mobile:**
  1. Reduce unused JavaScript (`unused-javascript`): `1,200 ms` / `241.2 KiB`
  2. Minify JavaScript (`unminified-javascript`): `750 ms` / `171.8 KiB`
  3. Reduce unused CSS (`unused-css-rules`): `600 ms` / `139.0 KiB`

### Filtered Catalog (`https://localhost:5001/?CatalogModel.BrandFilterApplied=1&CatalogModel.TypesFilterApplied=1`)
- **Desktop:**
  1. Reduce unused JavaScript (`unused-javascript`): `120 ms` / `241.2 KiB`
  2. Minify JavaScript (`unminified-javascript`): `120 ms` / `171.8 KiB`
  3. Reduce unused CSS (`unused-css-rules`): `100 ms` / `138.0 KiB`
- **Mobile:**
  1. Reduce unused JavaScript (`unused-javascript`): `1,200 ms` / `241.2 KiB`
  2. Minify JavaScript (`unminified-javascript`): `900 ms` / `171.8 KiB`
  3. Reduce unused CSS (`unused-css-rules`): `750 ms` / `139.0 KiB`

### Login (`https://localhost:5001/Identity/Account/Login`)
- **Desktop:**
  1. Reduce unused JavaScript (`unused-javascript`): `190 ms` / `252.7 KiB`
  2. Minify JavaScript (`unminified-javascript`): `160 ms` / `201.4 KiB`
  3. Reduce unused CSS (`unused-css-rules`): `110 ms` / `135.5 KiB`
- **Mobile:**
  1. Reduce unused JavaScript (`unused-javascript`): `1,200 ms` / `252.7 KiB`
  2. Minify JavaScript (`unminified-javascript`): `1,050 ms` / `201.4 KiB`
  3. Reduce unused CSS (`unused-css-rules`): `600 ms` / `136.4 KiB`

## 3. Self-Check

> **Your score ranged from 78 to 91 across runs. Which number do you report, and why?**

Report the **median of 5 runs** (not the best run `91`, worst run `78`, or mean). Single Lighthouse runs vary due to background OS scheduling, CPU jitter, and local cache/JIT timing; the median resists one-off outliers and represents the typical repeatable user experience.
