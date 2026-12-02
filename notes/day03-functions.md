# Day 3 - Variables, properties and functions

Plan: [day03-functions-lab.jmx](../scripts/day03-functions-lab.jmx), run on 2026-12-01 against TodoApi.
Reference: Apache JMeter manual, "Functions and Variables".

## Variable or property

| | Variable | Property |
|---|---|---|
| Who sees it | one thread (one virtual user) | every thread in every Thread Group |
| Written as | `${name}` | `${__P(name,default)}` or `${__property(name)}` |
| Set by | extractors, CSV Data Set, functions | `-Jname=value`, properties files, `__setProperty` |
| Used for | my token, my item id, my random name | number of users, host, a value setUp passes to other groups |

## The 13 functions

Values are from one thread of the run.

| Function | How the lab uses it | Value seen |
|---|---|---|
| `${__P(users,1)}` | thread count, with default 1 | `5` |
| `${__property(users,,1)}` | the same property; the empty second field means "do not save to a variable" | `5` |
| `${__V(colour_${__threadNum},none)}` | builds a variable name, then reads it | `green` for thread 2 |
| `${__time(yyyy-MM-dd HH:mm:ss,)}` | formatted time; `${__time()}` gives milliseconds | `2026-12-01 14:51:29` |
| `${__Random(1,100,randomNumber)}` | random number, saved for reuse | `39` |
| `${__RandomString(10,abc...z,randomName)}` | **random name of each TodoItem** | `triqirhfas` |
| `${__UUID()}` | unique id | `a6b0af91-cb9d-...` |
| `${__threadNum}` | this user's number in its group | `4` |
| `${__counter(TRUE,)}` / `(FALSE,)` | counter per user / shared by all users | `1`, `2` per user; `1` to `10` shared |
| `${__CSVRead(../data/day03-cities.csv,0)}` | reads column 0; `next` moves to the next line | `Chennai`, `India` |
| `${__groovy(...)}` | doubles the random number in Groovy | `78` for 39 |
| `${__setProperty(runId,...,)}` | setUp creates a run id that all main threads read | `run-145128` |
| `${__log(...,INFO)}` | writes a line to jmeter.log and returns the text | `thread 4 created triqirhfas` |

An assertion checks the echoed values, so a function that was left unresolved would fail the sample.

## Command-line override

```
jmeter -n -t scripts/day03-functions-lab.jmx -l results/day03/functions.jtl -Jusers=5
```

| Run | Threads started | Samples | Errors |
|---|---|---|---|
| with `-Jusers=5` | 5 | 41 | 0 |
| without it | 1 (the default) | 9 | 0 |

jmeter.log also showed `Setting JMeter property: users=5`. The property took effect.

## Things I found out

- `__CSVRead` has no idea of a header line: my first run returned the text `city`. The file it reads now
  has no header.
- The relative path `../data/...` worked from the script's folder, although I started JMeter in another
  folder.
- A comma inside a function value must be written `\,`, because commas separate the parameters.

## Self-check

> Variable or property for the user count - which, and why?

A property. The thread count belongs to the whole test, is needed before any virtual user exists, and I
want to change it from the command line with `-Jusers=5` without editing the script. A variable belongs
to a single thread, so it cannot decide how many threads there are.
