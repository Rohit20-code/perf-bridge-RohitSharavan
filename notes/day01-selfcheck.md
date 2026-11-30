# Day 1 - Self-check

## Cookie vs bearer-token authentication

A cookie is set by the server at login and sent back automatically on every request. A bearer token
is returned at login, and the client has to put it in the `Authorization` header itself each time.

In JMeter, cookies are handled by an HTTP Cookie Manager, though I still need to capture the
anti-forgery token for form posts. For a token, I extract it after login, send it with an HTTP
Header Manager and watch for it expiring.

## Which test type answers which question

| Question | Test type | What the NFR must state |
|---|---|---|
| Will it handle peak traffic? | Load test at peak (spike test if the rise is sudden) | Response time and error limits at the peak TPS, for example p95 of Checkout ≤ 800 ms at 50 TPS with < 1% errors |
| Does memory leak overnight? | Soak test for 8 to 12 hours | Performance and memory stay steady, for example p95 changes by less than 10% and memory does not keep growing |
| Where does it break? | Stress test | The minimum load it must survive and how fast it recovers, for example at least twice the peak, recovering within 5 minutes |

## Why a Debug build or Development environment misleads

A Debug build is not optimised, so it runs slower than what a real server runs. The Development
environment can also add detailed logging and developer tools. My numbers would not match what users
would get.

## Why connection strings go in user secrets

A connection string can contain a password. User secrets keeps it on my machine and out of Git. The
app only reads user secrets in Development, so in Production it must get the connection string from
somewhere else, such as an environment variable (`ConnectionStrings__CatalogConnection`) or a
secret store like Azure Key Vault.
