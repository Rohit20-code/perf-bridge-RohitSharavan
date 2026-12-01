# Day 2 - ASP.NET Core concepts that affect performance

Suggested reading (not yet checked against these notes): Microsoft's ASP.NET Core performance best
practices.

The picture to keep in mind: the server has a limited number of worker threads and database
connections. Most of the topics below are about using them well or wasting them.

## 1. Kestrel, and hosting behind IIS

Kestrel is the web server built into ASP.NET Core. It can face clients directly or sit behind a
reverse proxy. With IIS there are two hosting models: **in-process** (the default), where the app runs
inside the IIS worker process and IIS's own server replaces Kestrel, and **out-of-process**, where IIS
forwards each request to Kestrel in a separate `dotnet` process. IIS also adds settings of its own,
such as application pool recycling and idle time-out.

**Effect under load:** out-of-process adds an extra network hop to every request, so it normally gives
lower throughput than in-process. An app pool recycle or idle shutdown shows up as a burst of slow or
failed requests, so the test environment must be hosted the same way as production.

## 2. The middleware pipeline and why its order matters

Each request passes through a chain of middleware (exception handling, HTTPS redirection, static
files, routing, authentication, authorization, endpoint), and the response passes back through it in
reverse. Any middleware can short-circuit and answer immediately. Order decides both correctness
(authentication must run before authorization) and cost (what runs before a request is answered).

**Effect under load:** every middleware a request passes through costs CPU and sometimes I/O,
multiplied by the request rate. Cheap exits such as static files, cached responses and rate-limit
rejections should come early, so that refused or cached requests do not pay for authentication or
database work.

## 3. async/await, and why .Result or .Wait() starves the thread pool

`await` gives the thread back to the pool while the app waits for the database or another service, and
any free thread resumes the work later. `.Result` and `.Wait()` keep the thread blocked and doing
nothing until the task finishes (sync-over-async).

**Effect under load:** blocked threads cannot take new requests. The pool adds new threads only
gradually once its minimum is used up, so requests queue: response times climb and throughput stalls
while CPU stays low. In the counters this looks like a growing thread-pool queue length and thread
count.

## 4. EF Core: tracking vs AsNoTracking, Include, N+1 queries

By default EF Core **tracks** every entity it loads so that it can save changes later. `AsNoTracking()`
skips that for read-only queries. `Include` loads related data in the same query. An **N+1** problem is
one query for a list followed by one more query for each row, usually caused by lazy loading or a
query inside a loop.

**Effect under load:** tracking costs memory and garbage collection on large reads. N+1 turns one
request into dozens of database round trips, so connections are held longer and the database gets far
more queries than the request rate suggests. Too many `Include`s can also hurt, because the joined
result multiplies rows (`AsSplitQuery` avoids that).

## 5. Connection pooling

Opening a database connection is expensive, so ADO.NET keeps open connections in a pool and reuses
them. "Closing" a connection just returns it to the pool. The SqlClient default maximum is 100
connections per connection string.

**Effect under load:** if queries are slow or connections are not disposed, the pool runs out. New
requests wait for a free connection (15 seconds by default) and then fail with "Timeout expired ...
prior to obtaining a connection from the pool", which appears as sudden slow responses followed by
500 errors.

## 6. Authentication: cookie vs JWT bearer, and antiforgery tokens

With **cookie** authentication the server issues an encrypted cookie at login and the browser sends it
back automatically. With **JWT bearer** the client gets a signed token and sends it in the
`Authorization` header; the server checks the signature and expiry. An **antiforgery token** protects
form posts from cross-site request forgery: the server sends a cookie plus a hidden form field, and
rejects a post unless both come back and match.

**Effect under load:** login is the expensive step, because password hashing is deliberately CPU
heavy, so a test that logs in on every iteration loads the server very differently from real users.
Large cookies add bytes to every request, and any database lookup made while validating a login runs on
every authenticated request. My scripts must capture a fresh antiforgery token and login cookie or JWT
for each virtual user.

## 7. Caching and rate limiting (429)

Caching keeps a ready answer in memory, in a distributed cache or in the response/output cache, so the
database is not asked again. Rate limiting caps how many requests are accepted in a period or at the
same time. ASP.NET Core's rate limiter rejects with **503 by default**, so the app has to set
`RejectionStatusCode` to return **429 Too Many Requests**.

**Effect under load:** a cache raises throughput and lowers database load, but results depend on the
hit rate, so test data must vary like real data. A rate limit shows up as 429 responses that return
very quickly; they must be counted as errors or reported separately, otherwise they make the averages
look better than they are.

## 8. Release vs Debug; Development vs Production; logging level

**Debug** builds turn off many compiler optimisations; **Release** builds turn them on. The
**environment** (Development or Production) chooses configuration and features such as the developer
exception page and Swagger. The **logging level** decides how much is written, from Trace (everything)
to Warning or Error (problems only).

**Effect under load:** Debug builds and Development settings give slower and misleading numbers. Verbose
logging, especially to the console, costs CPU, memory and I/O on every request and can become the
bottleneck itself. I test a Release build in a Production-like configuration with logging at Warning or
Information.

## Self-check

> Why does .Result hurt under load but not with one user?

With one user there are plenty of idle pool threads, so blocking one of them while it waits costs
nothing anyone can see. Under load many requests block threads at the same moment. The pool runs out,
adds threads only gradually, and new requests (and even the continuations that would unblock the
waiting threads) have to queue. Response time then grows far beyond the time of the actual work,
usually with low CPU.
