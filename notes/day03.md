# Day 3 - Daily summary (2026-12-01 and 2026-12-02)

## What I completed

| Task | Result | Files |
|---|---|---|
| D3.1 Functions | All 13 used; `-Jusers=5` started 5 threads (41 samples) against 1 thread without it | [day03-functions-lab.jmx](../scripts/day03-functions-lab.jmx), [day03-functions.md](day03-functions.md) |
| D3.2 Record eShop | Recorded Home, Login, Filter, Add to basket, Checkout, Logout; cleaned to 12 requests; the replay fails | [day03-eshop-recorded.jmx](../scripts/day03-eshop-recorded.jmx), [day03-why-it-fails.md](day03-why-it-fails.md) |
| D3.3 Extractors | One value extracted three ways (token: Regex, Boundary, CSS; todo id: JSON, Regex, Boundary); every default is `NOT_FOUND` | [day03-extractors-lab.jmx](../scripts/day03-extractors-lab.jmx) |
| D3.4 eShop correlation | **10 users x 3 iterations, 380 requests, 0% errors** | [day03-eshop-correlated.jmx](../scripts/day03-eshop-correlated.jmx) |
| D3.5 Conduit CRUD | 10 users x 5 loops, 0% errors in three runs, nothing hard-coded | [day03-conduit-crud.jmx](../scripts/day03-conduit-crud.jmx) |
| D3.6 Test data | 100 users generated and registered; 100 logins with 100 different users, 0% errors | [make_users.py](../tools/make_users.py), [users.csv](../data/users.csv), [day03-conduit-data.jmx](../scripts/day03-conduit-data.jmx), [day03-testdata.md](day03-testdata.md) |
| D3.6 SQL | 30 orders in the run = 10 x 3 iterations; 0 basket rows left | [day03-data-check.sql](day03-data-check.sql) |
| D3.7 Self-check | answers drafted with Claude's help, to be rewritten in my own words | [day03-selfcheck.md](day03-selfcheck.md) |

## How I did it

- **Recording (D3.2):** done through JMeter's recorder with its certificate installed. Chrome was driven
  by a script through the proxy, instead of clicking by hand. The certificate was removed
  again afterwards (see [day03-why-it-fails.md](day03-why-it-fails.md)).
- **Scripts:** D3.1, D3.3, D3.5 and D3.6 were generated as .jmx files and run from the command line.
  D3.4 was derived from the cleaned recording.
- **eShop users (D3.4):** a setUp group registers 10 accounts, so each virtual user has its own basket.
  The shared demo user would have 10 threads fighting over one basket.

## D3.4 in detail

Each form's token is read from the page that renders it and sent back as `${token}`. A Response
Assertion after each extraction fails the request if the value is `NOT_FOUND`.

| Page that issues the token | Request that returns it |
|---|---|
| 02 login page | 03 POST login |
| 05 filtered catalogue (also holds product id, name, picture and price) | 06 POST add to basket |
| 08 checkout page (also holds the basket row id and quantity) | 09 POST checkout |
| 10 order confirmation (its header holds the logout form) | 11 POST logout |

The Cookie Manager matters because the token only works with the antiforgery cookie the server sent
with the same page. It also carries the login cookie in later requests.

Also read from pages, not typed: the brand and type ids for the filter. Each thread takes its own row
of `users.csv` once and keeps that user for its 3 iterations.

## D3.5 in detail

Each user registers a unique account, logs in once, then creates, reads, updates and deletes an
article. The token and the article slug come from the responses.

Hard-coding the slug, tested with a copy of the script (`-Jusers=1`, 2 loops):

| Hard-coded slug | GET | PUT | DELETE |
|---|---|---|---|
| An article that no longer exists | 404 | 404 | 404 |
| Another user's article | 200 (only my assertion catches it) | **403** | **403** |

## What I learned

- A request can return 200 and still be wrong. After a failed login, the replay received the login page
  with 200 for four more steps. Assertions on page content matter more than the error rate.
- An assertion needs a deliberate failure to prove it works. One of my settings looked right but was
  ignored, and a test with a value that must fail found it.
- A CSV Data Set inside a Once Only Controller gives each virtual user one fixed row.
- Conduit with SQLite handles only a few logins at a time. At 5 or more users a login occasionally
  returned 500 (`database is locked`), so I log in once per user and the data test uses 2 users.
- Conduit's longest request in the final runs was about 29 seconds, close to its 30-second database
  timeout. The scripts pass, but this application is near its limit.

## Problems and how I got past them

- Chrome could not reach `localhost` through the recorder at first. Chrome skips proxies for localhost
  and its newest encryption option appeared to stall JMeter's proxy (switching it off fixed it), so I used `<-loopback>` and switched that option
  off in the temporary browser profile.
- The first recordings failed because of my automation (a blank recorder setting, clicks sent too
  early). The final recording is clean.

## Still open

- [ ] D3.7: re-read the drafted answers in [day03-selfcheck.md](day03-selfcheck.md) and put them in my own words
- [ ] Push Day 3 to GitHub
- [ ] Day 1: the three "The big picture" self-check questions
- [ ] Day 1: test the remaining TodoApi endpoints in Swagger UI

## Today's most important idea (60 seconds)

Correlation means taking a value the server has just given me and handing it back on the next request.
A recorded script replays the values of one old session, so it only works once, for one user. Each
dynamic value needs a source (which response creates it), an extractor with a default that fails
loudly, and a return request. The check after each step must look at the page, not only the status
code.

## Next

- Add think time and a realistic user mix, then work towards the first load profile.
