# Day 2 - JMeter tour: files and controls

JMeter 5.6.3 in `C:\tools\apache-jmeter-5.6.3`.

## Files and folders

| Path | What it is for |
|---|---|
| `bin/jmeter.properties` | The shipped default settings for JMeter; a reference that I do not edit |
| `bin/user.properties` | My own settings and overrides, loaded at start-up |
| `bin/system.properties` | Java system properties (JVM-level settings) set when JMeter starts |
| `bin/jmeter.log` | JMeter's own log: start-up details, warnings and errors. It is written to the folder JMeter is started from, or to the file given with `-j` |
| `lib/` | The Java libraries JMeter depends on |
| `lib/ext/` | JMeter's components and plugins, including the Plugins Manager |
| `bin/templates/` | Ready-made test plans offered under File > Templates |
| `bin/examples/` | Sample test plans and data files, such as `CSVSample.jmx` |

**Why my settings go in `user.properties`:** `jmeter.properties` is replaced when JMeter is upgraded
and has hundreds of lines, so changes there get lost and are hard to find. `user.properties` keeps my
few changes in one place, overrides the defaults and can be copied to another machine. A single run
can override both with `-Jname=value`.

## Controls

| Control | What it does |
|---|---|
| Start | Runs the test plan |
| Start no pauses | Runs the plan while ignoring the timers |
| Stop | Ends the test at once; samples in progress are interrupted and may be recorded as errors |
| Shutdown | Ends the test politely; each thread finishes its current sample first |
| Clear All | Empties the results in all listeners and the log viewer (Clear empties only the selected one) |
| Log Viewer | Shows jmeter.log messages inside the GUI; the level is changed under Options > Log Level |
| Templates | File > Templates creates a plan from a template such as Recording, JDBC Load Test or Simple HTTP request |

**Stop vs Shutdown:** Shutdown lets running requests finish, so the results stay clean. Stop cuts them
off. I use Shutdown normally and Stop only when a test is stuck or is harming the system. In non-GUI
mode the same two actions are `bin/shutdown.cmd` and `bin/stoptest.cmd`.

## Tried in the GUI

[day02-core-lab.jmx](../scripts/day02-core-lab.jmx) with 5 threads and 20 loops, 2026-12-01. I
interrupted one run with Shutdown and another with Stop, part-way through.

| | Shutdown | Stop |
|---|---|---|
| Main threads ended after | about 1.3 s | less than 0.1 s |
| Requests in progress | finished normally (about 2 s) | cut off after 0.9 to 1.7 s |
| Their error | the usual `Read timed out` | `SocketException: Socket closed` |
| In jmeter.log | `Shutting test down` | `Stopping test` and a `WARN ... Interrupting` line per thread |
| tearDown group | ran | ran |

- [x] Start, then Shutdown part-way
- [x] Start, then Stop part-way
- [x] Start no pauses: I added a temporary 1000 ms Constant Timer to the main group (5 threads, 3
  loops). **Start** took about 31.7 s and **Start no pauses** 7.1 s, because it skipped the timers.
- [x] Clear All: used between runs to empty the listeners
- [x] Log Viewer and log level: with **Options > Log Level > DEBUG**, clicking elements in the tree
  wrote `DEBUG` lines to the Log Viewer, such as `JMeterTreeListener: value changed, updating
  currentPath` and `GuiPackage: Updating current node Aggregate Report`. INFO is the normal level
- [x] File > Templates: **Simple HTTP request** created a Test Plan with User Defined Variables, a
  View Results Tree and a Thread Group holding an HTTP Request with its own HTTP Header Manager

**Watch out:** by default JMeter saves the test plan automatically when I press Start
(`save_automatically_before_run=true`), so temporary changes end up in the .jmx file. Earlier versions
are kept in JMeter's `backups` folder.
