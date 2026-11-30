# Day 1 - HTTP essentials that matter under load

Sources: MDN HTTP overview, MDN HTTP cookies, MDN HTTP response status codes, jwt.io introduction.

## Status codes in a load test

| Code | Meaning | What it tells me in a load test |
|---|---|---|
| **401 Unauthorized** | Not authenticated (no / expired / invalid login). | My script lost its session or token - usually a correlation bug or token expiry during a long run, not a server problem. |
| **403 Forbidden** | Authenticated but not allowed. | Wrong user role in test data, or a missing anti-forgery (CSRF) token that I should have correlated. |
| **404 Not Found** | Resource does not exist. | Hard-coded ID/URL in the script, or test data deleted by another virtual user. Script/data issue. |
| **429 Too Many Requests** | Rate limit hit. | The app (or gateway) is protecting itself - I'm over the allowed rate per user/IP. Not a crash; need more users/IPs or lower rate. |
| **500 Internal Server Error** | Unhandled exception in the app. | Real defect or something failing under concurrency (deadlock, timeout, null data). Investigate logs. |
| **503 Service Unavailable** | Server can't take the request now. | Capacity is exhausted (thread pool, queue, app pool restarting) - a key sign I've found a limit. |

Important: JMeter counts only 4xx/5xx as failures by default - a 200 "error page" passes, so I need assertions.

## Cookies and sessions vs JWT bearer tokens

- **Cookie / session**: server sets `Set-Cookie` after login; the browser sends it back automatically on
  every request. Server keeps session state. In JMeter → add an **HTTP Cookie Manager** and it works
  per virtual user automatically.
- **JWT bearer token**: login returns a signed token (header.payload.signature); the client must put it
  in `Authorization: Bearer <token>` on every call. Server is stateless. In JMeter → **extract** the
  token (JSON Extractor) and add it with an **HTTP Header Manager**; watch the expiry (`exp`) in long tests.

## Connections

- **Keep-alive**: reuses the same TCP connection for many requests. Real browsers do this; if my
  script opens a new connection every request I put much more load on the server than real users do.
- **TLS handshake cost**: each *new* HTTPS connection needs extra round trips and CPU for crypto.
  With keep-alive it's paid once per connection; without it, it's paid every request - inflating
  response time and server CPU.

## Caching, compression, redirects

- **Caching**: browsers cache static files (`Cache-Control`, `ETag` → 304 Not Modified). JMeter does
  not cache by default - add **HTTP Cache Manager** or my test requests far more than real users.
- **Compression**: `Accept-Encoding: gzip, br` makes responses smaller (less network) but costs server
  CPU. Send the same header a browser sends, otherwise bandwidth numbers are wrong.
- **Redirects** (301/302/307): one click may become 2+ requests (e.g. POST login → 302 → GET home).
  Each hop adds latency; JMeter "Follow redirects" handles them, but I must know they are there.

## What OpenAPI / Swagger gives a scripter

A machine-readable list of every endpoint, method, parameters, request/response bodies and auth
scheme. I can script APIs without recording, see which fields are required, generate valid test
data, and even import it to build requests faster.

## Values that will be dynamic in my scripts

- Session cookies (`.AspNetCore.Identity.Application`, `.AspNetCore.Antiforgery.*`, basket cookie)
- Anti-forgery / CSRF token (`__RequestVerificationToken` hidden field)
- JWT access token (and refresh token) from the login / authenticate API
- IDs created during the test: basket ID, basket item ID, order ID, TodoItem ID returned by POST
- Catalog item IDs, brand/type IDs chosen from list responses
- Redirect `ReturnUrl` and `Location` headers
- Timestamps, GUIDs / correlation IDs, nonces
- User credentials and other test data (from CSV, per virtual user)
- Pagination values (page index, continuation tokens)

## Self-check

> "How does cookie authentication differ from bearer-token authentication, and what does each mean for your script?"

Cookie auth: the server sets a cookie at login and the client sends it automatically; the server
tracks the session. For my script: just a Cookie Manager, but I must also correlate the
anti-forgery token on form posts. Bearer auth: the client gets a token and must attach it as
`Authorization: Bearer ...` itself on every request; the server is stateless. For my script:
extract the token after login, add it in a Header Manager, and handle expiry/refresh.
