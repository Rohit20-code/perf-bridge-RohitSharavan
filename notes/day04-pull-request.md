# Pull request: modular eShop suite driven by one property file

Branch: `feature/day04-modular-suite` into `main`. This pull request was handled locally (branch,
review and merge) without pushing, so there is **no GitHub pull request link yet**.

## Why

The journey script holds the login, browse and buy steps in one long list, and the host and port are
typed into the script. When the login form changes in a release, every script that logs in must be
edited, and pointing a script at another environment means editing the script.

## What changed

| File | What |
|---|---|
| `scripts/suite/eshop-suite.jmx` | The suite: four **Test Fragments** (Login, Browse, Buy, Logout) and one Thread Group that only contains **Module Controllers** calling them. 30% of iterations also run the Buy module. |
| `scripts/env-local.properties` | `eshop.protocol`, `eshop.host` and `eshop.port`. These are the only place the server is named. |

Nothing else changed. The earlier scripts are untouched.

## How to run it

```
jmeter -n -t scripts/suite/eshop-suite.jmx -q scripts/env-local.properties -l results/suite.jtl -Jusers=10 -Jloops=3
```

Other properties, all optional: `users`, `rampup`, `loops`, `buy.percent` (default 30),
`think.ms` and `think.range` (default 2000 and 3000, which gives 2-5 s).

## Results

| Run | Result |
|---|---|
| With `-q scripts/env-local.properties`, 3 users x 4 loops | 12 iterations, 4 of them buying, **0 failures** out of 136 samples |
| Without `-q` | Fails at once on every request (`MalformedURLException`): the property file really is the only source of the host |

## Review of my own diff

The diff is two new files (966 lines, nearly all of it the generated suite). I reviewed it by
listing every element in order and checking these points:

- [x] **No server literals:** no `localhost`, port or protocol anywhere in the suite; the HTTP Request
  Defaults read `${__P(eshop.protocol)}`, `${__P(eshop.host)}` and `${__P(eshop.port)}`.
- [x] **Nothing hard-coded:** no user names, passwords or tokens in the file. The user comes from
  `data/users.csv`, the tokens and ids from the pages.
- [x] **Every sampler has assertions:** all 11 have at least a status code check, and the page
  checks are present where a page is returned.
- [x] **Every extractor has a `NOT_FOUND` default and a matching assertion.**
- [x] **Names:** samplers `NN_METHOD_path`, transactions `TX_NN_<Step>`, fragments `Fragment - <Step>`.
- [x] **No GUI listener enabled:** the View Results Tree is switched off.
- [x] **Module paths:** the four Module Controllers point at the four fragments.
- [x] **Whitespace:** `git diff --check` is clean.

Things to know (not blockers):

- A Module Controller finds its fragment by the **plan name and the fragment name**. Renaming either
  one in the GUI breaks the link ("has no selected Controller"), so rename with care.
- The suite does not create the eShop users. `data/users.csv` rows 1-10 must already be registered
  (the Day 3 script does that in its setUp group).
- The suite starts with the login page, not with an anonymous Home page, so it has one request fewer
  per iteration than the older journey script.

## Self-check

> The login form changes in the next release. How many files do you change?

**One file, one place:** the `Fragment - Login` in `eshop-suite.jmx`. Every journey that calls
`Module - Login` picks the change up.

Today the older scripts are not modular: the login form is submitted in five files
(`day02-core-lab`, `day03-eshop-recorded`, `day03-eshop-correlated`, `day04-eshop-journey` and the
suite), so if I kept using all of them the answer would be five.
