# Day 4 - Error handling: 500, timeouts and 429

Plan: [day04-errors-lab.jmx](../scripts/day04-errors-lab.jmx). Choose one case with `-Jcase=errors`,
`-Jcase=ratelimit` or `-Jcase=restart`.

## 1. A 500, a timeout and a slow answer

| Request | What the server does | What JMeter shows | Caught by |
|---|---|---|---|
| `GET /lab/status/500` | answers 500 | FAIL, response code 500 | Response Assertion: code must be 200 |
| `GET /lab/delay/3000` with a 2 s response timeout | takes 3 s | FAIL after 2013 ms, `Non HTTP response code: java.net.SocketTimeoutException`, no status code at all | the timeout on the request, plus the same code assertion |
| `GET /lab/delay/3000`, no timeout | answers **200 OK** after 3 s | FAIL, "It took 3,047 milliseconds" | **Duration Assertion** (2000 ms) |
| `GET /lab/status/200` (control) | answers 200 | pass | - |

The last failure is the one that is easy to miss: the status is 200 and the body is correct, but it
is too slow. Without a Duration Assertion JMeter reports a success.

## 2. Rate limiting added to TodoApi

I added ASP.NET Core's built-in rate limiter to [Program.cs](../apps/TodoApi/Program.cs): a **fixed
window of 10 requests per 10 seconds**, no queue, answered with **429 Too Many Requests** and a
`Retry-After: 10` header. It applies to every request. It is switched on only when the app is started
with `RateLimit__Enabled=true`, so the earlier labs, which send hundreds of requests, keep working.

Test: 20 users for 25 seconds against `GET /api/TodoItems`.

| Window | 200 | 429 |
|---|---|---|
| 0-10 s | 10 | 310 |
| 10-20 s | 10 | 370 |
| 20-30 s | 10 | 155 |
| **Total** | **30** | **835** |

Exactly 10 requests got through in every 10-second window. All other requests were turned away.

| | Average response time |
|---|---|
| The 200 answers | 745 ms |
| The 429 answers | **24 ms** |

JMeter marks a 429 as failed (a 4xx status), so the error rate was 96.5%. But look at the times: the
rejections are very fast. If they are mixed into one average, the average looks better than it is.

## 3. Restarting the iteration after a failure

A **Result Status Action Handler** under the failing sampler, set to "Start next thread loop". In the
lab, sampler S2 returns 500. S3 comes after it:

| Loop | S1 | S2 | S3 |
|---|---|---|---|
| 1 | 200 | 500 | **not run** |
| 2 | 200 | 500 | **not run** |
| 3 | 200 | 500 | **not run** |

After the failure the handler skips the rest of the iteration and starts the next one. The options are
Continue, Start next thread loop, Stop Thread, Stop Test and Stop Test Now.

## Self-check

> How should a 429 and a 500 each appear in your report, and what does each tell the team?

- **500** is counted as an **error** and listed by its code. It says the **application failed** while
  serving a valid request: a bug, a crash or an overloaded component. The team should look at the
  server log for that moment. When 500s start to appear as load rises, that is a finding about the
  system's limit.
- **429** is also a failed response in JMeter, but I report it **separately**, as "rejected by the
  rate limit", not mixed into the failures. It says the application **protected itself** and the
  test sent more than the configured limit allows. It is not a bug. The question for the team is
  whether the limit is set right for the expected traffic, and whether real clients will back off
  using `Retry-After`.

In both cases I report the latency of the **successful** answers on their own, since fast
rejections would otherwise pull the average down. In the JMeter dashboard, the errors table groups the
failures by response code, which is where the two kinds show up.
