# Day 2 - Core lab: Thread Groups, HTTP Request and config elements

Plan: [day02-core-lab.jmx](../scripts/day02-core-lab.jmx), JMeter 5.6.3 on Temurin 17, run in
non-GUI mode on 2026-12-01. TodoApi ran in Release on `http://localhost:5033`, eShopOnWeb on
`https://localhost:5001`.

## What is in the plan

| Element | Contents |
|---|---|
| User Defined Variables | TodoApi protocol, host and port; eShop host, port and demo login |
| HTTP Request Defaults | protocol, host and port for TodoApi (the eShop samplers override them) |
| HTTP Header Manager | `Content-Type` and `Accept: application/json`, placed inside the TodoApi Thread Groups only |
| setUp Thread Group | 20 loops of POST todo; each new id is saved as a JMeter property |
| Main Thread Group | GET with query parameters, POST, GET by id, PUT, DELETE, POST `/lab/echo`, `/lab/delay/5000` with a 2 s response timeout, `/lab/payload/500` |
| tearDown Thread Group | deletes the 20 ids, then checks that no `setup-todo-` item is left |
| Debug, error-action and eShop groups | run 0 threads unless switched on with a property |

The ids move from setUp to tearDown as **properties** (`props.put`), because variables belong to one
thread and cannot be read by another Thread Group.

## How to run it

```
jmeter -n -t scripts/day02-core-lab.jmx -l results/day02/run.jtl -Jthreads=10 -Jloops=5 -Jrampup=10
```

| Property | Default | Meaning |
|---|---|---|
| `threads`, `rampup`, `loops` | 1, 1, 1 | main Thread Group |
| `scheduler`, `duration` | false, empty | Specify Thread lifetime (seconds) |
| `debug.threads` | 0 | Debug Sampler group |
| `err.threads`, `err.loops`, `onerror` | 0, 3, continue | error-action experiment |
| `eshop.threads` | 0 | login with and without a Cookie Manager |
| `embed.threads`, `embed.loops` | 0, 1 | embedded resources experiment |
| `break` | false | adds three deliberately broken requests |

In the GUI the experiment groups show these `${__P(...)}` values. I can type a number instead to try
them.

## setUp and tearDown

All 20 setUp POSTs returned 201, all 20 tearDown DELETEs returned 204, and the final check passed, so
the test cleans up its own data.

## Thread Group settings

**Threads, ramp-up and loops** (10 threads, 5 loops, 10 s ramp-up):

- 441 samples: 400 from the main group (10 x 5 x 8 requests), 20 from setUp and 21 from tearDown.
- Threads started about 1 s apart: 0.0, 1.1, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0 and 9.0 s.
- 50 errors (11.34%), all of them the expected timeout (one per loop).

**Specify Thread lifetime** (2 threads, infinite loops, duration 10 s): the main group stopped by
itself after about 10 s with 62 samples. The duration, not the Loop Count, ended it.

**Action to be taken after a Sampler error** (2 threads, 3 loops, samplers E1 ok, E2 returns 500,
E3 ok):

| Setting | E1 | E2 | E3 | What happened |
|---|---|---|---|---|
| Continue | 6 | 6 | 6 | the error was recorded and the loop carried on |
| Start Next Thread Loop | 6 | 6 | 0 | the rest of that loop was skipped |
| Stop Thread | 2 | 2 | 0 | each thread ended at its first error |
| Stop Test | 1 | 1 | 0 | the first error ended the whole test |
| Stop Test Now | 1 | 1 | 0 | same here; "Now" also interrupts samples still in progress |

In all five runs the tearDown group still ran ("Run tearDown Thread Groups after shutdown of main
threads" is ticked in the Test Plan).

## HTTP Request results

| Request | Result |
|---|---|
| GET with query parameters | 200. TodoApi ignores the parameters; JMeter adds them to the URL |
| POST / PUT with JSON bodies | 201 / 204 |
| DELETE | 204 |
| POST `/lab/echo` | 200, and the assertion found my text in the response |
| GET `/lab/delay/5000`, timeout 2000 ms | **failed after about 2008 ms** with `java.net.SocketTimeoutException: Read timed out` |
| GET `/lab/payload/500` | 200, body exactly 512000 bytes |

## eShopOnWeb: with and without a Cookie Manager

| Step | With Cookie Manager | Without |
|---|---|---|
| GET login page | 200, three `Set-Cookie` headers | 200, same headers (then forgotten) |
| POST login | 302 to `/`, sets `EshopIdentifier` | **400**: the antiforgery cookie was not sent |
| GET `/order/my-orders` | 200, order history page | 302 back to the login page, assertion failed |

**Login fails without the Cookie Manager.** The form token alone is not enough: the server needs the
matching antiforgery cookie as well. Step 3 returns 200 even when it fails, because the redirect ends
on the login page. Only the assertion shows the failure.

## eShopOnWeb: Retrieve All Embedded Resources

Home page, 6 iterations each:

| Setting | Median time | Bytes | Requests |
|---|---|---|---|
| Off | 142 ms | 18,622 | 1 |
| On, one at a time | 579 ms | 2,131,617 | 28 (page + 27 files) |
| On, 6 in parallel | 425 ms | 2,131,617 | 28 (page + 27 files) |

Turning it on adds the CSS, scripts and images, about 114 times more data. Parallel download sends the
same requests but finishes sooner, closer to what a browser does. The first iteration was far slower
(3.6 s and 6.6 s for the first two samplers) while the app warmed up, so I compare medians. JMeter
still does not run JavaScript and, without a Cache Manager, downloads the files every time.

## Self-check

> How many requests do 10 threads x 5 loops send, and what does a 10-second ramp-up do?

They run the steps 50 times, so the number of requests is 50 x the requests per loop: here 50 x 8 =
400, plus 41 from setUp and tearDown. Redirects and embedded resources would add more. A 10-second
ramp-up starts the 10 threads spread over 10 seconds, about one new thread each second, instead of all
at once. It does not change the total number of requests.
