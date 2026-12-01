# Day 2 - Daily summary (2026-12-01)

## What I completed

- **D2.1 ASP.NET Core:** a paragraph and an "Effect under load" line for all 8 topics, plus the
  self-check. See [day02-aspnetcore.md](day02-aspnetcore.md).
- **D2.2 Conduit:** ran it on port 5050 and registered a user through Swagger. See
  [day02-api-calls.md](day02-api-calls.md).
- **D2.3 Request tracing:** traced all 180 requests of the eShop flow, called the Public API with and
  without a token (and with curl), and ran the Conduit article calls. See
  [day02-eshop-requests.md](day02-eshop-requests.md) and [day02-api-calls.md](day02-api-calls.md).
- **D2.4 JMeter anatomy:** files, controls, elements, scoping and execution order. See
  [day02-jmeter-tour.md](day02-jmeter-tour.md) and
  [day02-test-plan-elements.md](day02-test-plan-elements.md).
- **D2.5 Core lab:** [day02-core-lab.jmx](../scripts/day02-core-lab.jmx) with setUp and tearDown,
  timeout, and the Cookie Manager and embedded resources experiments. See
  [day02-core-lab.md](day02-core-lab.md).
- **D2.6 Listeners and debugging:** 5 threads x 20 loops, column definitions, debug elements and
  broken requests. See [day02-listeners-debugging.md](day02-listeners-debugging.md).

## How the work was done

- The browser steps (Swagger UI and the eShop flow) were scripted in Chrome through the DevTools
  protocol, instead of clicking and reading the DevTools Network tab by hand.
- The JMeter plan was written as a .jmx file and run in non-GUI mode. I then used the GUI for
  Start, Start no pauses, Shutdown, Stop, Clear All, the listeners, the Log Viewer and Templates.

## What I learned

- Almost every value that protects a request is dynamic: the antiforgery token and its cookie, the
  login cookie, JWTs and new ids. Replaying an old antiforgery token in a new session gives 400.
- The antiforgery token changes on every page and is tied to the logged-in user, so it must be read
  from the page just before each POST.
- Conduit tokens last 5 minutes and eShop Public API tokens 7 days.
- A 200 can hide a failure: without cookies the order page ends on the login page, and a broken Groovy
  script still left its sample green. Assertions and jmeter.log both matter.
- Connection errors show in the results, but not in jmeter.log at the default log level.
- Timers add up: a timer on a sampler comes on top of the Thread Group timer.
- Shutdown lets requests in progress finish; Stop cuts them off with `Socket closed`.
- JMeter saves the plan automatically when I press Start, so I check it after temporary changes.

## Problems and how I got past them

- Conduit needed a newer .NET 10 SDK and a signing key. I installed the SDK in my user folder and
  wrote [run-conduit.ps1](../scripts/run-conduit.ps1).
- Port 5000 was taken by the eShop store, so Conduit runs on 5050.
- The cookie the task calls `.AspNetCore.Identity.Application` is named `EshopIdentifier` in the store.

## Still open

- [ ] Day 1: the three "The big picture" self-check questions
- [ ] Day 1: test the remaining TodoApi endpoints in Swagger UI
- [ ] Push to GitHub

## Today's most important idea (60 seconds)

I cannot script what I have not traced. Each request depends on values the server created earlier: a
token in a page, a cookie in a header, an id in a response. For every dynamic value I need to know
where it is created and where it goes back, then capture it for each virtual user and check the
response, because a failed step can still return 200.

## Next

- Turn the traced eShop flow into a JMeter script with correlation.
