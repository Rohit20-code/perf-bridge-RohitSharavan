# Day 3 - Recording the eShop flow and why it fails on replay

Files: [day03-eshop-recorded.jmx](../scripts/day03-eshop-recorded.jmx) (cleaned recording) and
[day03-eshop-correlated.jmx](../scripts/day03-eshop-correlated.jmx) (the fix, D3.4).

## How it was recorded

1. A plan was created from the JMeter **Recording** template (host `localhost`, port `5001`, `https`).
   The recorder's proxy ran on port 8888. A URL filter `.*localhost:5001.*` kept out Chrome's background
   traffic.
2. Pressing **Start** on the HTTP(S) Test Script Recorder created
   `ApacheJMeterTemporaryRootCA.crt` in JMeter's `bin` folder. It was installed in the Windows
   "Trusted Root Certification Authorities" store for my user.
3. Chrome was started in a separate temporary profile with the proxy set by command-line options
   (`--proxy-server=127.0.0.1:8888` and `<-loopback>`, because Chrome never uses a proxy for `localhost`
   otherwise). My Windows proxy settings were not changed. One of Chrome's newest encryption options had to be
   switched off for this profile; with it on, the connection through JMeter 5.6.3's proxy timed out.
4. The flow was clicked through by a script: Home, Login, Filter by brand and type, Add to basket,
   Checkout, Logout.

The first attempts failed for reasons of my own: a recorder setting was left blank, and two clicks were
sent before the page had settled. The recording used is the last, clean one.

**Cleanup:** after recording, the certificate was removed from the Windows store again
(2026-12-02). JMeter's `bin` folder still holds `ApacheJMeterTemporaryRootCA.crt` and the key file
`proxyserver.jks`; they expire on 2026-12-08.

## Cleaning

| Step | Result |
|---|---|
| Remove static resources | The template's filter already skips CSS, scripts and images. The recorder still saved four `GET /images/arrow-right.svg` requests (`.svg` is not in its list), and I removed them. |
| HTTP Request Defaults | `https`, `localhost`, `5001`; the samplers no longer repeat the server |
| HTTP Cookie Manager | one for the plan |
| Rename to the SOP pattern | `01_GET_/`, `02_GET_/Identity/Account/Login`, `03_POST_/Identity/Account/Login` ... `12_GET_/` |
| Recorder | kept in the file, but disabled |

The 12 requests are grouped in Transaction Controllers named after the page. The follow-up requests
after a POST (for example `04_GET_/` after the login) are the browser's redirect; I left them in.

## Replay: what fails and why

Run with 1 user and 1 loop: 12 requests, **2 errors (16.67%)**.

| Request | Status | What really happened |
|---|---|---|
| 01_GET_/ | 200 | Fine. The server sets a **new antiforgery cookie**. |
| 02_GET_/Identity/Account/Login | 200 | Fine. The page holds a **new token**, which the script ignores. |
| **03_POST_/Identity/Account/Login** | **400** | The form is sent with the **token copied from the recording**. It does not belong to the cookie of this session, so the server rejects it. **The login never happens.** |
| 04_GET_/ | 200 | Home page, but anonymous |
| 05_GET_/ | 200 | Catalogue, anonymous |
| **06_POST_/Basket** | **400** | The same old token, rejected again |
| 07_GET_/Basket | 200 | An empty basket for a new anonymous visitor |
| 08_GET_/Basket/Checkout | 200 | **Looks fine, but** JMeter was redirected (302) to `/Identity/Account/Login?ReturnUrl=/Basket/Checkout` and received the login page |
| 09_POST_/Basket/Checkout | 200 | Also redirected to the login page |
| 10_GET_/Basket/Success | 200 | Also redirected to the login page |
| 11_POST_/Identity/Account/Logout | 200 | Also redirected to the login page |
| 12_GET_/ | 200 | Anonymous home page |

## Cause

Every form carries a hidden `__RequestVerificationToken`. The server accepts a form only when that token
matches the antiforgery **cookie** issued to the same session, and both are created fresh for each
visit. The recording replays the old token inside a brand-new session, so the pair does not match and
the server answers 400.

I confirmed this outside JMeter: sending a captured token in a new session gave 400, and a token read
from the current login page gave a successful login (302).

Two effects make it worse:

- After the failed login the user is still anonymous, so every later step that needs a login quietly
  lands on the login page with a **200**. JMeter reports only the two 400s as errors, so a plain error
  rate hides most of the failure. The pages themselves must be checked (assertions).
- The basket, checkout and logout values are also dynamic (the basket row id and quantity, and the
  token on each page), so even a working login would not be enough.

The fix is in D3.4: read the token from the page that renders each form and send it back.
