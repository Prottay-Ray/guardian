# Status

Updated on 26 December 2026, round 6. [roadmap.md](roadmap.md) says what 1.0 contains and why.

## What works today

Tested together with the booking example: guardian-server `c794350`, guardian-console `e2df2a4`, guardian-java-sdk `1ffeb0a`.

| Part | State |
|---|---|
| guardian-server | Flows, versions, validation, publishing to environments, projects and access, accounts, credentials, allowed networks, email, delivery to SDKs, audit log, connected instances, metrics, coding agents over MCP, single sign-on, export of a flow for tests, Redis with TLS and Sentinel, replacing the master key, updates that can be undone, and a container image |
| guardian-console | Everything that the server offers, with single sign-on. Our own review found no open problem with WCAG 2.2 AA, but nobody has tried it with a screen reader |
| guardian-java-sdk | Blocks requests that break a flow, on Spring Boot 3.5 and 4, with runs in the cookie (`CLIENT`) or in Redis (`SERVER`). A webhook finds its run by a value such as a payment ID (lookups). A run can belong to its signed-in user. Metrics, health, and a listener for refused requests. A test module, so that applications test their flows without a server |
| guardian | Starts everything with one command, or on Kubernetes with a [Helm chart](../deploy/helm/guardian/README.md). The [booking example](../examples/booking/README.md) shows a flow across two services, with a payment provider that has no cookie. Guides lead from the [first own service](connect-a-service.md) to [production](production.md) and [operation](operations.md). [Monitoring](../deploy/monitoring/README.md) has a dashboard and alerts |

## Round 3: finished and reviewed

| Repository | Result | How it was reviewed |
|---|---|---|
| guardian-java-sdk | Runs in Redis, each version loaded once, last flows saved in Redis or a file | Read all code that locks, stores and counts. The test of the example tries to cheat: an old cookie cannot pay again, one of ten payments at the same moment passes, 50 bookings leave nothing in Redis, and booking works while Redis is down |
| guardian-server | New delivery, runs end after 30 days, audit log, connected instances, metrics, stricter validation | Read the delivery, the audit log, the instances and the metrics. The rest of the changes only from the report |
| guardian-console | Accessibility, first view of a flow, end-to-end tests prepared for CI | Used the first view with the booking flow, in light and dark and on a phone. Read the accessibility review, but did not repeat it |

## Round 4: finished and reviewed

| Repository | Result | How it was reviewed |
|---|---|---|
| guardian-server `32aa137` | Warning about a first stage in Redis, MCP server with tokens | Read the code that enforces the limits, and attacked it with the token of an administrator: all operations of the API, Production, hidden projects, a token only for reading, revoked tokens, broken messages and too many requests. Nothing got past the limits. The developer let Codex write and publish a flow. Claude Code only connected |
| guardian-console `7c60923` | Connected instances, audit log | Used the audit log and the instances, and read the code of the audit log. The warning about instances that a list of networks locks out only from the report |
| guardian-server `4f57928` | Trying out a flow | Compared the results with what the SDK does in ten cases, and overloaded it. The results are right. `cfaa8d0` corrects the overload |
| guardian-console `e84b61e` | Trying out a flow | Used it in the browser with the real server. It did not fit the server, which `4f6d57a` corrects |
| guardian-java-sdk `effec5a` | Lookups, and cases that server and SDK share | Read the decision and all code that searches, checks and stores. The booking example has a webhook now: it finds its run, and a wrong amount, an unknown payment and a repeated message are blocked |
| guardian-server `d5464d7` | Single sign-on with OpenID Connect | Read all code that decides whose account it is, and that starts, confirms and ends a session. The developer tested with a real Keycloak. Nobody has used it in the console yet, nor with another provider |
| guardian-server `f10a536` | Unknown fields are refused | Repeated the misspelled request that was accepted before: 400, with the name of the field |
| guardian-console `4f6d57a` | Trying out a flow fits the server | Used it with the real server: a wrong amount shows both values, and "Run after it" works |
| guardian-java-sdk `335cc85` | Metrics, health, a listener for refused requests, and a limit for the log | Read the code. The booking example passed with it. The dashboard and the alerts use the metrics, see below |
| guardian-java-sdk `294bbac` | A run belongs to its signed-in user, and limits for every message in the log | Read all code that decides about the owner. A stolen cookie does not work for another user, a lookup never gives a run away, and a stranger does not learn that a run is busy. Nobody has used it in an application with a real sign-in yet |
| guardian-console `983cb7a` | Tokens of coding agents, and naming the agent in the history | Used it with the real server: created a token, connected with it, published to Development, was refused for Production, saw the name of the agent in the history and the audit log, and revoked it. The commands for Claude Code, Codex and Cursor were read, not run |
| guardian-server `cfaa8d0` | Stays fast while many people check and try flows, clean answers when Redis is down, a readable audit log | Read the code that limits the work, and repeated the overload with 1 CPU and 768 MB: 144 expensive tries in 15 seconds, while other requests took at most 0.12 seconds. Without PostgreSQL, a request still waited 30 seconds. `5a68507` corrects that |
| guardian-server `5a68507` | Short waits while PostgreSQL is down | Read the code, and repeated overload and outages with 1 CPU and 768 MB: 503 after 3 seconds, no stack trace, and others wait at most 0.08 seconds under overload. After PostgreSQL was back, it took 7 seconds until requests worked again |
| guardian-console `a1643b1` | Single sign-on, a busy server, a clearer audit log, hints about lookups | Ran its tests of single sign-on with a real Keycloak and the production image: all passed. Looked at the pages in light, dark and on a phone. The notices about a busy server only from the report |
| guardian-java-sdk `f5fee8f` | A module to test applications without guardian-server, a shorter README | Read the module, and wrote the tests of the payment service in the booking example with it. They worked at the first attempt, in 2 seconds |

## Round 5: finished and reviewed

| Repository | Result | How it was reviewed |
|---|---|---|
| guardian-server `c794350` | Export of a flow file, unique names of stages, lookups when trying out, Redis with TLS, few rights and Sentinel, the end of a key rotation, updates that can be undone, several instances, sizing | Read the code for Redis, keys and migrations. Created data with the release before, updated, went back and updated again, with signed requests of a service at each step: nothing was refused. Replaced the master key, and removed it too early on purpose: the server does not start and says why. A flow that was exported runs in the tests of the payment service. Tried five lookups. Several instances, Sentinel and the measurements only from the report |
| guardian-console `e2df2a4` | Firefox and WebKit, clearer words for newcomers, download for tests, lookups when trying out | Read the code, and used the download and the audit log in light and on a dark phone. The other browsers only from the report. Nobody has tried a real Safari |
| guardian-java-sdk `1ffeb0a` | The rare race is fixed, ways around a flow are closed, the public API is settled, and the publication is prepared | Read the fix, the attacks and the workflow. The whole booking example passes. Nothing was uploaded to Maven Central |

## In progress: round 6

| Repository | Task |
|---|---|
| guardian-server | Import of a flow file, sign-in of coding agents in the browser (OAuth), the review of all emails |
| guardian-console | Speed in Safari, a view of the master keys, a page for when single sign-on is down. Then import, and the page to agree to an agent |
| guardian-java-sdk | The group `io.github.prottay-ray`, a gap in lookups, proof under load, and applications that differ from the example |

## Next

1. Review round 6. Then change the group of the SDK in the example and the guides here, and describe the master keys with the console.
2. The five reviews with fresh eyes, before the release.

## How the guides were tested

- [Protect your first service](connect-a-service.md): done in a browser with a new application from Spring Initializr, on other ports. From the empty installation to the first blocked request took about 4 minutes
- [Operations](operations.md): a backup was restored to another database, and a service signed in there with its old secret. The shared key was replaced in the three steps, with a cookie from before. The master key was replaced in the four steps while a service kept its secret. After an update with data, the release before was started again, and everybody could go on
- [Monitoring](../deploy/monitoring/README.md): the dashboard was used in Grafana 13 with about 5,000 requests of the booking example, in light and dark. With Redis stopped, `GuardianCannotUseRedis` fired in Prometheus after two minutes. The other alerts are only tested with invented numbers, and none was sent to anybody through an Alertmanager
- [Helm chart](../deploy/helm/guardian/README.md): installed on Kubernetes 1.32 in Docker, in a namespace that enforces the *restricted* level. No request failed during an update. PostgreSQL and Redis there only accept TLS, with a certificate authority of their own. HTTPS of the ingress and Sentinel were not tried

## Found and not fixed yet

- When one stage finds its run with a lookup and the matcher of another stage fails, for example because the body cannot be read, the request can pass as the first stage. With a cookie it is blocked. Given to guardian-java-sdk.
- **Tests across repositories cannot run in CI while the repositories are private.** The token of GitHub Actions only reads its own repository. The test of the booking example and the end-to-end tests of the console need the other repositories. Both are prepared and skip themselves. They start as soon as the repositories are public, or the owner adds a token that can only read them. Until then these tests run locally.
- **The quickstart and the example have not been run from GitHub.** Docker cannot build from a private repository without a token, so they were tested with local copies of the sources, and on other ports. They have to be run again exactly as written when the repositories are public.
- The first start says `denied` for the two images of Guardian before it builds them. This ends when images are published.
- An update was tested with sample data and between two states of development, because there is no release yet.

## How the work is organised

- One developer per repository, directly on `main`. Only that developer writes in the repository.
- Every new task begins with a fresh conversation and a complete brief, so what matters has to be in the documents.
- Test instances use their own ports and container names: guardian-server 18100 to 18199 and `gdev-server-*`, console 18200 to 18299 and `gdev-console-*`, SDK 18300 to 18399 and `gdev-sdk-*`, `guardian` 18400 to 18499 and `gdev-guardian-*`.
- Heavy test runs go through one lock, so that only one runs at a time: `lockf -k /tmp/guardian-heavy-tests.lock <command>`.
- Builds of guardian-server never write to its `build/` folder, because an instance of the owner runs from there. They use another build directory.
- CI minutes are limited while the repositories are private, so commits are pushed in groups.
