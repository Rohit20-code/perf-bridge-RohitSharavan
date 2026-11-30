# Day 1 - HTTP essentials that matter under load

Reading: MDN HTTP overview, MDN cookies, MDN status codes, and the JWT introduction.

## Status codes in a load test

| Code | Meaning | What it tells me during a test |
|---|---|---|
| 401 Unauthorized | I am not logged in, or my login has expired | My script probably lost its session or token. Check correlation and expiry first. |
| 403 Forbidden | I am logged in but not allowed to do this | Wrong kind of test user, or a missing anti-forgery token. |
| 404 Not Found | The thing I asked for does not exist | Often a hard-coded ID or URL, or data another virtual user deleted. |
| 429 Too Many Requests | I hit a rate limit | The app is protecting itself. It has not crashed, but I am sending more than it allows. |
| 500 Internal Server Error | The app threw an error it did not handle | A real defect, or something that only breaks under load. Check the logs. |
| 503 Service Unavailable | The server cannot take the request right now | It has run out of capacity or is restarting. I have likely found a limit. |

By default JMeter only marks 4xx and 5xx as failures. An error page returned with 200 would pass,
so I need assertions.

## Cookies and sessions vs JWT bearer tokens

- **Cookies and sessions:** after login the server sends a cookie, and the client sends it back
  automatically with every request. The server uses it to know who I am. In JMeter an HTTP Cookie
  Manager handles this for each virtual user.
- **JWT bearer token:** login returns a signed token made of a header, payload and signature. I have
  to send it myself in the `Authorization: Bearer <token>` header. In JMeter I extract it with a JSON
  Extractor and add it with an HTTP Header Manager. In long tests I also need to watch for expiry.

## Connections

- **Keep-alive:** one connection is reused for many requests, which is what browsers do. If my script
  opens a new connection every time, it loads the server more than real users would.
- **TLS handshake:** every new HTTPS connection needs extra round trips and CPU to set up encryption.
  With keep-alive I pay this once per connection. Without it I pay it on every request.

## Caching, compression and redirects

- **Caching:** browsers keep static files and reuse them, or get a short "304 Not Modified" reply.
  JMeter does not do this unless I add an HTTP Cache Manager, so it can request far more than real
  users do.
- **Compression:** gzip or br makes responses smaller but uses some server CPU. My script should send
  the same `Accept-Encoding` header as a browser.
- **Redirects:** one click can turn into two or more requests, such as a login that redirects to the
  home page. Each hop adds time, so I need to know where they happen.

## What OpenAPI / Swagger gives a scripter

It lists every endpoint with its method, parameters, request and response formats and how to log in.
I can script an API without recording it and see exactly what data each call needs.

## Values that will be dynamic in my scripts

- Session cookies, including the login, anti-forgery and basket cookies
- The anti-forgery token hidden in forms (`__RequestVerificationToken`)
- The JWT access token returned by the authenticate API
- IDs created during the test, such as basket, order and TodoItem IDs
- Catalog item, brand and type IDs picked from list responses
- Redirect addresses (`ReturnUrl` and `Location`)
- Timestamps and unique request IDs
- Usernames, passwords and other test data, different for each virtual user
- Page numbers in paged lists

## Self-check

> How does cookie authentication differ from bearer-token authentication, and what does each mean
> for your script?

With cookies, the client sends the login cookie back automatically, so my script mainly needs a
Cookie Manager, plus correlation of the anti-forgery token on form posts. With a bearer token,
nothing is automatic: my script has to extract the token after login, add it to each request and
deal with it expiring.
