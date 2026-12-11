# Day 8 - Front-End Performance and Core Web Vitals

## 1. Core Web Vitals (Assessed at 75th Percentile of Real Page Visits)

| Metric | Measures | Good | Needs Improvement | Poor |
|---|---|---|---|---|
| **LCP** (Largest Contentful Paint) | Loading — when the main visible content (hero image, heading, product card) finishes rendering | `≤ 2.5 s` | `2.5 s – 4.0 s` | `> 4.0 s` |
| **INP** (Interaction to Next Paint) | Interactivity — latency from user input (click, tap, key) to the next visual frame across the visit | `≤ 200 ms` | `200 ms – 500 ms` | `> 500 ms` |
| **CLS** (Cumulative Layout Shift) | Visual stability — how much visible content shifts unexpectedly during page load | `≤ 0.1` | `0.1 – 0.25` | `> 0.25` |

## 2. Lighthouse Lab Metrics

- **FCP (First Contentful Paint):** Time until the browser renders the first DOM text/image content.
- **LCP (Largest Contentful Paint):** Time until the largest above-the-fold element renders.
- **TBT (Total Blocking Time):** Sum of blocking portions (> 50 ms) of all long tasks on the main thread between FCP and Time to Interactive.
- **CLS (Cumulative Layout Shift):** Sum of layout shift scores for unexpected element movement.
- **Speed Index:** How quickly the contents of a page are visually populated.
- **TTFB (Time to First Byte):** Time from navigation start until the first byte of the HTML document arrives (shown in Lighthouse's LCP breakdown insight).

## 3. Lighthouse Performance Score Weights & Bands

| Metric | Weight |
|---|---|
| **TBT** | **30%** |
| **LCP** | **25%** |
| **CLS** | **25%** |
| **FCP** | **10%** |
| **Speed Index** | **10%** |

Score bands: **90–100** = Good, **50–89** = Needs improvement, **0–49** = Poor.

## 4. Lab vs Field & Lighthouse 13 Insights

- **Lab vs Field:** Lighthouse runs a single simulated page load in a controlled environment (lab). Field data comes from real Chrome users (**CrUX** / **PageSpeed Insights**) and is only available for public internet sites.
- **Lighthouse 13 (October 2025):** Consolidated many older audits into **Insights** (for example, `document-latency-insight` now groups server response time/TTFB, redirects, and text compression). The performance score formula and weights did **not** change.
- **Link to the Back End:** A slower server or database raises **TTFB**, which directly delays **FCP** and **LCP** because the browser cannot parse HTML or request subresources until the document arrives. Heavy client-side JavaScript or unoptimized bundles block the main thread and raise **TBT** (and real-user **INP**).

## 5. Self-Check

> **A page-load audit can't measure INP. What stands in for it, and why?**

**TBT (Total Blocking Time)** stands in for INP in a lab page-load audit. INP requires real user interactions (clicks, taps, keystrokes) after load, which a single navigation audit does not perform. TBT measures how long the main thread is blocked by tasks > 50 ms during load—if the main thread is blocked, any user click arriving at that moment would stall, making TBT a strong lab predictor of real-world INP.
