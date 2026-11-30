# Day 1 - Self-check (draft - to be rewritten without notes)

## Cookie vs bearer-token authentication

- **Cookie:** after login the server sends `Set-Cookie`; the client returns the cookie automatically
  on every request and the server looks up the session. In JMeter an HTTP Cookie Manager handles it
  per virtual user. I still have to extract and send the anti-forgery token on form posts.
- **Bearer token (JWT):** login returns a signed token; the client must add
  `Authorization: Bearer <token>` to every request itself. The server keeps no session. In JMeter I
  extract the token (JSON Extractor) and send it with a Header Manager, and I watch for expiry in
  long tests.

## Which test type answers which question

| Question | Test type | NFR it needs |
|---|---|---|
| Will it handle peak traffic? | Load test at peak (spike test if the peak is sudden) | Response-time percentile + error rate at the peak TPS, e.g. p95 Checkout ≤ 800 ms at 50 TPS, < 1 % errors |
| Does memory leak overnight? | Soak / endurance test, 8-12 h at normal load | Stability over time, e.g. p95 drifts < 10 % and memory returns to baseline after 8 h |
| Where does it break? | Stress test, load stepped up past peak | A minimum breaking point and recovery, e.g. ≥ 2× peak before p95 > 2 s or errors > 5 %, recovery within 5 min |

## D1.5 self-check: why Debug / Development gives misleading numbers

A Debug build is not optimised by the compiler and carries extra debugging overhead, so it runs slower
than a real server. The Development environment adds things like the developer exception page,
detailed logging and Swagger. My response times would be worse than production and would not match
what users get.

## D1.6 self-check: connection strings in user secrets

Connection strings hold the database password. User secrets keep it on my machine, outside the
repository, so it never gets into Git. The app reads user secrets only in Development. In Production
it gets the connection string from environment variables (`ConnectionStrings__CatalogConnection`)
or a secret store such as Azure Key Vault.
