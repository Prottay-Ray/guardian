# How large it has to be

This page says which part grows with what, and how much one server can do.

## What grows with what

- **guardian-server** keeps no state of its own. Add instances behind the load balancer as you like. Two servers with 2 CPUs and 768 MB each are enough for more than 20,000 instances of your services that ask for changes. What costs most is when very many of them start at the same moment: 3,000 are ready after 13 seconds with one server. The measurements are [below](#what-one-server-can-do).
- **The SDK** grows with your services, because every instance decides alone.
- **The Redis for runs** is the only part that grows with your users, and only with those who are between stages with server-side storage.
- **PostgreSQL** stays small. It has flows and their history, and no requests of users. The audit log is the largest part, and `GUARDIAN_AUDIT_RETENTION` limits it.

## What one server can do

Give a server at least 2 CPUs and 768 MB, and run two of them so that one can fail. Measured with one server next to its PostgreSQL and Redis on one computer. 20 services had 5 small flows each. So the numbers show the order of magnitude, and larger flows take longer.

While nothing changes, every instance of an application asks for the settings every 30 seconds, and reports every 5 minutes what works in it:

| Instances of applications | Requests a second | 1 CPU | 2 CPUs |
|---|---|---|---|
| 12,000 | 400 and 40 reports | 95% within 0.05 seconds | |
| 18,000 | 600 and 60 reports | 95% within 0.2 seconds, with little left | |
| 24,000 | 800 and 80 reports | Too much: 0.6 seconds, and up to 1.1 | 95% within 0.03 seconds |

The reports are less than a fifth of the work. PostgreSQL needs about as much as the server: one CPU at 600 requests a second.

The hardest moment is when all applications start at once, for example after an outage. Each loads the settings and 5 versions, and reports. An SDK waits 5 seconds for an answer and then tries again, for 10 seconds when it has saved flows, and otherwise for 30. After that, it starts with the saved flows, or not at all when it has none. So this is how long it takes until all have the current flows:

| Start at the same moment | 1 CPU | 2 CPUs | 4 CPUs |
|---|---|---|---|
| 1,000 instances | 18 to 26 seconds | 5 seconds | 3 seconds |
| 3,000 instances | Too much: a third to a half gets none in 30 seconds | 13 seconds | 7 seconds |
| 1,000 instances, and Guardian itself has just started | Too much: three quarters get none in 30 seconds | 19 seconds | 8 seconds |

A server that has just started is up to ten times slower, until Java has compiled what is used often. With one CPU, that takes minutes.

When more requests arrive than a server can answer, those of SDKs that already waited 2 seconds get 429 `SERVER_BUSY` at once, and the SDK tries again. Otherwise the server would work for applications that gave up waiting, and hardly any would get an answer. Requests of the console are never refused for this reason. `guardian_sdk_overload_total` counts the refusals: when it grows for longer than a restart takes, add CPUs or servers.

A published version is no such moment, because instances notice it at different times within 30 seconds. One server with 2 CPUs loads it for about 200 instances a second.

While the version [waits](../reference/api.md#a-version-that-waits), each instance that can use it asks every 3 to 5 seconds, for 5 minutes at most. So all of them use it within about 5 seconds after its start. When it waited for longer, that takes up to 30 seconds, and so does a change of the mode, switching a flow on or off, and going back to an earlier version.

| 200 instances of one service | Requests a second |
|---|---|
| Nothing changes | 7 |
| A version waits | 57 |
| The first seconds after its start | 80 |

One CPU answers 400 a second easily, as the first table shows. The number grows with the instances of all services in the flow, so plan for it when these are more than a thousand.

What one instance loads, for a service with flows of five stages, one of them in another service:

| What | 20 flows | 200 flows |
|---|---|---|
| First start: the settings and all versions | 7 KB in 2 requests, 23 ms | 67 KB in 3 requests, 49 ms |
| The same without compression | 62 KB | 615 KB |
| Nothing changed | No body, 8 ms | No body, 13 ms |
| After one publication: the settings and one version | 2 KB, 16 ms | 12 KB, 22 ms |

The sizes are those of the bodies. The times are medians of 25 loads, one after the other, with server, database and SDK on one computer, so the network comes on top. Compression takes about a quarter of the computing time of a start, which only matters when very many start at once. Without it, 3,000 instances with 200 flows would load 1.8 GB instead of 0.2.

The flows of other services hardly count. For a service with 20 flows, the query behind the settings takes about 2 ms, whether the environment has 100 or 1,000 flows with 10 versions each that runs still use.
