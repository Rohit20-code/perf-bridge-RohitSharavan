# Day 2 - Listeners and debugging

Plan: [day02-core-lab.jmx](../scripts/day02-core-lab.jmx). It has a View Results Tree, a Summary
Report, an Aggregate Report and a Simple Data Writer (writes `results/day02-core-lab.jtl`, not
committed).

## Run: 5 threads x 20 loops

```
jmeter -n -t scripts/day02-core-lab.jmx -l results/day02/load.jtl -Jthreads=5 -Jloops=20 -e -o results/day02/load-report
```

841 samples in about 54 s. The 100 errors are the expected 2 s timeouts. Times are in ms. Values come
from JMeter's HTML dashboard for this run; Std. Dev. is calculated from the .jtl file, because the
dashboard does not show it.

| Label | # | Avg | Median | 90% | 95% | 99% | Min | Max | Std. Dev. | Error % | Thr./s | Recv KB/s | Sent KB/s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 GET list | 100 | 12 | 9 | 24 | 32 | 71 | 3 | 71 | 11 | 0 | 2.41 | 2.95 | 0.50 |
| 02 POST create | 100 | 24 | 8 | 29 | 59 | 632 | 3 | 634 | 79 | 0 | 2.41 | 0.71 | 0.68 |
| 03 GET by id | 100 | 10 | 8 | 17 | 29 | 71 | 3 | 71 | 9 | 0 | 2.45 | 0.59 | 0.46 |
| 04 PUT | 100 | 9 | 6 | 19 | 26 | 49 | 2 | 49 | 8 | 0 | 2.45 | 0.19 | 0.63 |
| 05 DELETE | 100 | 12 | 8 | 26 | 49 | 66 | 3 | 66 | 12 | 0 | 2.45 | 0.19 | 0.52 |
| 06 echo | 100 | 5 | 4 | 11 | 13 | 21 | 1 | 21 | 4 | 0 | 2.45 | 0.37 | 0.56 |
| 07 delay (timeout) | 100 | 2011 | 2011 | 2018 | 2023 | 2029 | 2003 | 2029 | 5 | 100 | 2.33 | 6.18 | 0.00 |
| 08 payload 500 KB | 100 | 35 | 28 | 57 | 87 | 216 | 11 | 216 | 31 | 0 | 2.45 | 1224.31 | 0.46 |
| **Total** (incl. setUp, tearDown) | 841 | 253 | 9 | 2005 | 2013 | 2018 | 1 | 2029 | 647 | 11.89 | 15.89 | 954.12 | 3.14 |

The total row shows why the average misleads: the median is 9 ms but the average is 253 ms, because
one request in eight waits 2 s. The payload request is responsible for most of the received data.

## In the GUI listeners

I also ran 5 threads x 20 loops in the GUI. A 1000 ms Constant Timer from an earlier exercise was
still in the plan, so the run took 3 min 24 s.

| Total row (841 samples, 11.89% errors) | GUI, with the timer | Command line, no timer |
|---|---|---|
| Average (ms) | 243 | 253 |
| Median (ms) | 2 | 9 |
| 90% / 95% / 99% Line (ms) | 2002 / 2009 / 2015 | 2005 / 2013 / 2018 |
| Std. Dev. (ms) | 648 | 647 |
| Throughput | 4.1/s | 15.9/s |
| Received KB/s | 247 | 954 |

The timer's pause is not counted in response time, but it lowers throughput and KB/s. The two runs also
differ in how they were started, so I only compare the broad picture.

- **Summary Report** shows: Samples, Average, Min, Max, Std. Dev., Error %, Throughput, Received and
  Sent KB/sec, and Avg. Bytes (average response size).
- **Aggregate Report** shows Median and the 90%, 95% and 99% Lines, but no Std. Dev. or Avg. Bytes.

## Aggregate Report columns

| Column | Definition |
|---|---|
| # Samples | Number of requests with this label |
| Average | Mean response time (sum of times / number of samples) |
| Median | The middle value: half the samples were this fast or faster (50th percentile) |
| 90% Line | 90% of samples took this long or less |
| 95% Line | 95% of samples took this long or less |
| 99% Line | 99% of samples took this long or less |
| Min | Fastest sample |
| Max | Slowest sample |
| Std. Dev. | How widely the times spread around the average (shown in the Summary Report; the Aggregate Report does not list it) |
| Error % | Share of samples that failed |
| Throughput | Requests completed per second (or minute) over the time the label was running |
| Received KB/sec | Data downloaded per second, in kilobytes |
| Sent KB/sec | Data uploaded per second, in kilobytes |

Response time (elapsed) runs from just before the request is sent until the last byte of the response
arrives.

## Debug Sampler and Debug PostProcessor

Run with `-Jdebug.threads=1` (or set the group to 1 thread in the GUI and open View Results Tree).

- **Debug Sampler** is a sample of its own. Its response lists the thread's variables, for example
  `debugId=400`, `debugId_matchNr=1`, `TODO_HOST=localhost`.
- **Debug PostProcessor** attaches an extra sub-result to the sampler it sits under. It showed the
  sampler's properties (method, path, port, body) and the JMeter variables.

Both are for debugging only. They show passwords held in variables and add noise to the results, so I
remove or disable them for load runs.

## Log levels

jmeter.log is at INFO by default. In the GUI: **Options > Log Level**, and **Options > Log Viewer**
(or the warning icon at the top right) to watch the log. On the command line:
`-Lorg.apache.jmeter.protocol.http=DEBUG`.

In my run, DEBUG for the HTTP package grew the log from 125 lines to 771.

## Breaking requests on purpose

Run with `-Jbreak=true`, which adds three broken requests.

| Broken request | In the results (.jtl) | In jmeter.log at INFO |
|---|---|---|
| Wrong port 5999 | failed: `HttpHostConnectException ... Connection refused` | **nothing** |
| Host `no-such-host.invalid` | failed: `UnknownHostException: No such host is known` | **nothing** |
| Groovy script using an undefined variable | **passed, 200 OK** | `ERROR` with the stack trace |

The line found in jmeter.log:

```
2026-12-01 11:36:58,881 ERROR o.a.j.e.JSR223PostProcessor: Problem in JSR223 script, Broken Groovy script
javax.script.ScriptException: groovy.lang.MissingPropertyException: No such property: undefinedVariable ...
```

With HTTP logging at DEBUG, the two connection failures also appear in the log:

```
org.apache.http.conn.HttpHostConnectException: Connect to localhost:5999 [...] failed: Connection refused: connect
java.net.UnknownHostException: No such host is known (no-such-host.invalid)
```

What I take from this: request failures show up in the results, script failures show up in the log,
and a green sample can still hide a broken script. I check both after every run.

## Self-check

> Why must View Results Tree be disabled under load, and where do results go instead?

It keeps every request and response in memory and draws them on screen. Under load this uses up
JMeter's heap and CPU, so JMeter becomes the bottleneck, response times are distorted and it can crash
with an out-of-memory error. For a load run I use non-GUI mode and write the results to a .jtl file
(`-l`, or a Simple Data Writer), then build the HTML report from it (`-e -o`) or analyse it with
Python.
