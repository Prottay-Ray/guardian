# What it costs

The time that Guardian adds to a request, with 50 flows of 15 stages in one service and 20 versions of each flow:

| Request | Median | 99% are faster than |
|---|---|---|
| Belongs to no flow | 0.02 ms | 0.02 ms |
| A stage with client-side storage | 0.09 ms | 0.1 ms |
| A stage with server-side storage, Redis on the same computer | 0.56 ms | 1.1 ms |
| A stage that finds its run with a lookup, Redis on the same computer | 0.86 ms | 1.6 ms |

Measured with `./gradlew measureRequests` on an Apple M1 Pro with Java 17, while other programs were running. Counting the metrics is included, and makes no difference that can be measured.

Most of the time with Redis is waiting for it: a stage with server-side storage asks it twice, and one with a lookup three times. When your Redis is further away, add this many round trips.

**The slowest 1% depends on what else the computer does.** Earlier measurements had up to 8 ms for lookups. This did not happen again on a computer that was less busy, so its cause is not proven, but this is what we know:

- Three other programs that each keep a core busy raise the slowest 1% of a plain `PING`, without Guardian, from 0.24 to 0.9 ms. Those of stages with server-side storage and of lookups both rise to about 2.4 ms, and the medians stay the same.
- It is not the script of the lookup. Its slowest 1% takes as long as that of the other scripts, 0.4 ms, and the few slow requests waited in any of them.
- It is not the garbage collector. It needs about 10 ms for 2,000 lookups together.

## Under load

The same flows in a real application with Tomcat, compared with the same application without Guardian. Many users with a connection each send 3,000 requests in a second together:

| Request, with and without Guardian | Median, 200 connections | Median, 1,000 connections | Processor time | Garbage |
|---|---|---|---|---|
| Belongs to no flow | 0.5 and 0.4 ms | 0.5 and 0.6 ms | 0.3 and 0.2 ms | 26 and 23 KB |
| A stage with client-side storage | 0.6 and 0.5 ms | 0.7 and 0.7 ms | 0.4 and 0.2 ms | 98 and 23 KB |
| A stage with server-side storage | 1.5 and 0.7 ms | 1.6 and 0.5 ms | 0.3 and 0.2 ms | 125 and 23 KB |

- **Without Redis, the time that a user waits does not change measurably.** Differences of 0.2 ms in both directions are chance: the computer had other work too.
- **The slowest 1%** took 4 to 13 ms with Guardian, and 4 to 9 ms without. In one earlier run, those of stages with server-side storage with 200 connections took 49 ms. We do not know why, and it did not happen again in four later runs.
- **Memory:** after the load, the application held 63 MB with Guardian and 36 MB without.
- The garbage is short-lived. Collecting it took about 0.001 ms for each request.

The second of two runs of `./gradlew measureLoad`, on an Apple M1 Pro with Java 17. It takes about 3 minutes and needs Docker.

## Over a long time

`./gradlew measureEndurance` does in 5 minutes what else takes months. Two applications get a new version of 10 flows every second, while Redis is slow, silent, cut off, fails over and restarts, and guardian-server goes away and comes back. Meanwhile 40 users of each application send requests of all kinds, and half of them hang up in the middle of every second request.

| After | Heap | Other memory | Threads | Open files | Connections to Redis |
|---|---|---|---|---|---|
| 29 versions of each flow | 38.6 and 41.5 MB | 107 and 109 MB | 85 and 90 | 142 and 142 | 1 for each application |
| 169 versions of each flow | 39.7 and 41.8 MB | 113 and 116 MB | 87 and 100 | 142 and 142 | 1 for each application |

Each second column is an application that finds Redis through Sentinel. After every round, all flows worked again without a restart. While Redis was away, stages with server-side storage were answered with 503, as [When something goes wrong](troubleshooting.md) says.

## Memory of the flows

The flows themselves need little memory:

| 50 flows with 20 versions of 15 stages | Memory |
|---|---|
| All versions have the same expressions | 15 MB |
| Each version changes the expressions of one stage | 25 MB |
| Each version changes all expressions | 166 MB |

Measured with `./gradlew measureMemory` and Java 17. Guardian only keeps versions that a run can still have, which is at most 31 days after they were replaced, and much shorter for flows whose runs end soon.

**Let every request matcher begin with the method and the path,** such as `request.method == 'POST' && request.path.startsWith('/bookings/')`. Guardian then rules out most of them without running the expression. It understands `==`, `startsWith` and `endsWith` with a fixed text, and `==` with a part of `request.segments` or their number, joined with `&&` and `||`. Any other matcher, for example with `matches`, costs about 0.002 ms for every request of the application.

## Series of the metrics

Each instance has its own series. A stage of a version has two when all goes well, `allowed` and `done`, and one more for each other result and reason that happens. Only versions that had requests count:

| 50 flows with 15 stages | Series |
|---|---|
| One version of each flow has requests | 1,500 |
| 20 versions of each flow had requests at every stage | 30,000 |

30,000 series need 18 MB of memory in the application, and Prometheus loads 3.6 MB in 0.06 s. They make no request slower. This many are rare: 20 versions are only there at once when somebody publishes the flow 20 times in a month.

When they are too many for your Prometheus, take the label `version` away from these two metrics with a `MeterFilter` of Micrometer. All versions then share a counter.

## Start and refresh

What loading the flows costs, with 5 versions of each flow, 5 stages in each version, and a server on the same computer that answers at once:

| What | 1 flow | 20 flows | 200 flows |
|---|---|---|---|
| Until the application can protect its flows | 0.2 s | 0.3 s | 0.6 s |
| Loaded for this, packed | 1 KB | 4 KB | 29 KB |
| Older versions, loaded afterwards in the background | 0.01 s, 1 KB | 0.07 s, 4 KB | 0.2 s, 33 KB |
| A refresh without a change | 1 ms, no content | 1 ms, no content | 1 ms, no content |
| A refresh after one flow has a new version | 11 ms, 1 KB | 13 ms, 1 KB | 24 ms, 6 KB |
| The saved copy | 5 KB | 88 KB | 0.9 MB |

Measured with `./gradlew measureLoading` on an Apple M1 Pro with Java 17, while other programs were running. The flows of this measurement are very alike, so they pack better than real ones. The first row includes about 0.1 s for the first expression. It is mostly Java loading classes, and does not depend on the flows. A refresh happens on the background thread, so no request waits for it.
