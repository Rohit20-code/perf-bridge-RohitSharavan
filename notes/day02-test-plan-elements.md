# Day 2 - Test plan elements, scoping and execution order

## Elements

| Element | Definition | Example |
|---|---|---|
| Test Plan | The root of the script, holding everything the test runs | "Day 2 core lab" |
| Thread Group | A team of virtual users, with how many, how fast they start and how often they repeat | main group, 5 threads x 20 loops |
| Sampler | One request that produces one result | HTTP Request: POST `/api/TodoItems` |
| Logic Controller | Decides whether, when or how often the samplers inside it run | If Controller around the broken requests |
| Config Element | Settings or data shared by the samplers in its scope | HTTP Request Defaults, Cookie Manager |
| Pre-Processor | Runs just before a sampler, usually to prepare data | JSR223 PreProcessor that builds a timestamp |
| Post-Processor | Runs just after a sampler, usually to extract values | JSON Extractor that saves `todoId` |
| Timer | A pause before a sampler | Constant Timer of 500 ms as think time |
| Assertion | A check that marks the sample failed if it is not met (like a Postman test) | Response Assertion: status is 201 |
| Listener | Collects, shows or saves results | Aggregate Report, Simple Data Writer |

## Scoping rules

1. The tree decides scope. An element applies to its parent and everything below that parent.
2. At Test Plan level it applies to every Thread Group. Inside a Thread Group it applies to all
   samplers in that group, including those inside controllers.
3. As the child of a sampler it applies to that sampler only.
4. Samplers and Logic Controllers are not "applied" to others: they run in tree order.
5. Config elements, timers, processors and assertions do not need to be above a sampler to apply to
   it; their level matters, not their position among siblings.
6. For settings that clash, the one closest to the sampler wins (for example, a value typed in the
   sampler beats HTTP Request Defaults, and a child Header Manager overrides the same header from a
   higher level).
7. Several timers, processors or assertions in scope **all** run; timer delays add up.

## Execution order

For each sampler:

**Config Elements → Pre-Processors → Timers → Sampler → Post-Processors → Assertions → Listeners**

- The order is fixed by element type, whatever order they appear in the tree.
- Several elements of the same type run according to their scope and tree order.
- Post-Processors, Assertions and Listeners run only when the sampler produced a result.
- A timer runs before each sampler in its scope, not "between" the two samplers it is drawn between.

## Checked in JMeter

I ran a small plan with a Listener, Assertion, Post-Processor, Timer and Pre-Processor listed in
reverse order, each writing to the log. Every sample logged:
Pre-Processor, Timer, Post-Processor, Assertion, Listener.

The same plan had a 500 ms Constant Timer at Thread Group level and a 1000 ms Constant Timer under
Sampler A. Measured delay before each sample (loops 2 and 3, after the first-run script start-up):

| Sampler | Delay |
|---|---|
| A | 1512 ms and 1507 ms |
| B | 517 ms and 519 ms |

## Self-check

> One Constant Timer sits inside sampler A and another at Thread Group level. Which samplers are
> delayed, and by how much?

Every sampler in the Thread Group is delayed by the group-level timer. Sampler A is also delayed by its
own timer, and the two add up: with 500 ms at group level and 1000 ms under A, A waits 1500 ms and
every other sampler waits 500 ms.
