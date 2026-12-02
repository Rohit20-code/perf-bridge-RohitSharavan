# Day 3 - Test data: users.csv and CSV Data Set Config

## Files

- [make_users.py](../tools/make_users.py) writes 100 users to [users.csv](../data/users.csv)
  (`username,email,password`). It uses a fixed seed, so the file is the same on every run and still
  matches users that are already registered. The passwords are only for local test apps.
- [day03-conduit-data.jmx](../scripts/day03-conduit-data.jmx): setUp registers every row, then the main
  group logs in with a different row on each iteration.

```
py tools/make_users.py
jmeter -n -t scripts/day03-conduit-data.jmx -l results/day03/data.jtl -Jsample_variables=username
```

`-Jsample_variables=username` adds the username of each sample to the results file, which is how I
checked which user each login used.

## CSV Data Set Config options

| Option | Meaning | In my plan (setUp / main) |
|---|---|---|
| Filename | the file; a relative path starts at the test plan's folder | `../data/users.csv` |
| File encoding | character set | UTF-8 |
| Variable Names | column names; empty means "use the first line as the names" | `username,email,password` |
| Ignore first line | skip the header when names are typed in | yes |
| Delimiter | column separator; `\t` for tab | `,` |
| Allow quoted data | lets a value in quotes contain the delimiter | no |
| Recycle on EOF | start again from the top after the last line (default true) | no / yes |
| Stop thread on EOF | end the thread at the last line, when not recycling (default false) | yes / no |
| Sharing mode | who shares the reading position (default All threads) | current thread group / all threads |

Sharing mode can also be "current thread" (every thread reads its own copy) or an identifier that I
choose (threads with the same identifier share a position).

## What each choice did

A 3-line file (U1, U2, U3), two Thread Groups with 2 threads x 3 loops each (12 reads):

| Setting | Result |
|---|---|
| All threads, recycle | one position for everybody: each row was read 4 times |
| All threads, no recycle, stop thread | each row used once, then the threads stopped (3 samples) |
| All threads, no recycle, no stop | each row once, then the variable held the text `<EOF>` |
| Current thread, recycle | every thread read U1, U2, U3 |
| Current thread group, recycle | each group read every row twice, independently of the other |
| Delimiter `;`, names left empty | the header line became the variable names |

## Results of the data test

| Run (users x loops) | setUp | Logins | Different users | Errors |
|---|---|---|---|---|
| 10 x 10, first run | 100 x 201 | 100 | 100 | 2 logins got 500 |
| 5 x 20 | 100 x 409 (already registered) | 100 | 100 | 1 login got 500 |
| **2 x 50 (plan default)** | 100 x 409 | 100 | 100 | **0** |

setUp accepts 201 (created) or 409 (already registered), so the plan can be run again.

### Why logins returned 500

The Conduit log shows `SQLite Error 5: 'database is locked'`. Conduit runs a login inside a database
write transaction, and checking the password hash is slow, so SQLite lets only one such request through
at a time. Waiting requests queue and a few give up after about 30 seconds. This is a limit of the
application with SQLite, not a script error. I set the plan to 2 users so the script itself runs
cleanly; with more users it shows the limit.

## Self-check

> What do Recycle on EOF and Sharing mode do, and what goes wrong with the wrong choice for login
> users?

Recycle on EOF decides whether reading starts again from the top after the last row. Sharing mode
decides whether all threads move through one list together or each keeps its own position.

- **Current thread** for logins: every virtual user reads the same first row, so they all log in as the
  same person at the same time. That gives shared sessions and baskets, and results that look better
  because of caching.
- **No recycle, no stop:** after the last row the script logs in as `<EOF>` and the errors come from my
  data, not the app.
- **No recycle, stop thread:** threads disappear during the test and the load drops without any error.
- **Recycle** with fewer users than virtual users: two users can be logged in with the same account.
