# Status

Updated on 25 December 2026, round 4. [roadmap.md](roadmap.md) says what 1.0 contains and why.

## What works today

Tested together with the booking example: guardian-server `90860e5`, guardian-console `189ab27`, guardian-java-sdk `1db3396`.

| Part | State |
|---|---|
| guardian-server | Flows, versions, validation, publishing to environments, projects and access, accounts, credentials, allowed networks, email, delivery to SDKs, audit log, connected instances, metrics, coding agents over MCP, and a container image |
| guardian-console | Everything except the tokens of coding agents, which are only in the API so far. Our own review found no open problem with WCAG 2.2 AA, but nobody has tried it with a screen reader |
| guardian-java-sdk | Blocks requests that break a flow, on Spring Boot 3.5 and 4, with runs in the cookie (`CLIENT`) or in Redis (`SERVER`). A webhook finds its run by a value such as a payment ID (lookups). Metrics are missing |
| guardian | Starts everything with one command, or on Kubernetes with a [Helm chart](../deploy/helm/guardian/README.md). The [booking example](../examples/booking/README.md) shows a flow across two services. Guides lead from the [first own service](connect-a-service.md) to [production](production.md) and [operation](operations.md) |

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
| guardian-server `4f57928` | Trying out a flow | Compared the results with what the SDK does in ten cases, and overloaded it. The results are right, the overload is below |
| guardian-console `e84b61e` | Trying out a flow | Used it in the browser with the real server. It does not fit the server yet, see below |
| guardian-java-sdk `effec5a` | Lookups, and cases that server and SDK share | Read the decision and all code that searches, checks and stores. The tests were not repeated, and the booking example has no webhook yet |

## In progress: round 4

| Repository | Task |
|---|---|
| guardian-server | What the review found (below), lookups when trying out a flow, then single sign-on |
| guardian-console | What the review found (below), then the page for tokens of coding agents |
| guardian-java-sdk | Metrics, health and events. Then the owner of a run, and testing an application without guardian-server |

## Next

1. Review the rest of round 4.
2. `guardian`: a dashboard for the metrics, once the SDK has its own as well. How many services one guardian-server can serve has to be measured.
3. Server and console: sign-in of agents in the browser (OAuth), export and import of a flow, and the review of all emails.
4. The five reviews with fresh eyes, before the release.

## How the guides were tested

- [Protect your first service](connect-a-service.md): done in a browser with a new application from Spring Initializr, on other ports. From the empty installation to the first blocked request took about 4 minutes
- [Operations](operations.md): a backup was restored to another database, and a service signed in there with its old secret. The shared key was replaced in the three steps, with a cookie from before. guardian-server started with a second master key, but no credential was moved to it. The alerts have not been tried with a Prometheus
- [Helm chart](../deploy/helm/guardian/README.md): installed on Kubernetes 1.32 in Docker, in a namespace that enforces the *restricted* level. No request failed during an update. HTTPS and an external PostgreSQL with certificates were not tried

## Found and not fixed yet

- **The audit log of the console cannot be opened once somebody has created a token for a coding agent.** It does not know the new kind of entry. Given to guardian-console, to be fixed first.
- **The API ignores a misspelled field.** Publishing with `audienceIDs` instead of `audienceIds` was accepted, and enforced the flow for the whole environment. Given to guardian-server.
- **Many expensive tries at once slow down the server for everybody.** With 1 CPU and 768 MB, 40 at once left 9 of 80 answered, and other requests waited up to 12.5 seconds. It recovers by itself. Given to guardian-server.
- **Trying out a flow in the console does not say which condition failed, and the tab "Run after it" loses the page.** The console still expects an older form of the answer, and its tests use a fake one. Given to guardian-console.
- The MCP server answers a broken message in the earlier protocol with a stack trace. It needs a valid token. Given to guardian-server.
- The server lets people publish a version that stores the run in the cookie after a lookup. The SDK cannot use it, and keeps the version before. Given to guardian-server.
- The history of a flow names only the person, also when their agent published. Given to guardian-console.
- The console image does not pass on `/mcp` yet. Given to guardian-console.
- guardian-server connects to Redis only without TLS and without a user name. Given to guardian-server.
- Nobody can see whether an old master key is still needed. Given to guardian-server.
- Behind a load balancer, the console image needs a hand-made nginx setting to see the real address of a person. Given to guardian-console.
- **Tests across repositories cannot run in CI while the repositories are private.** The token of GitHub Actions only reads its own repository. The test of the booking example and the end-to-end tests of the console need the other repositories. Both are prepared and skip themselves. They start as soon as the repositories are public, or the owner adds a token that can only read them. Until then these tests run locally.
- **The quickstart and the example have not been run from GitHub.** Docker cannot build from a private repository without a token, so they were tested with local copies of the sources, and on other ports. They have to be run again exactly as written when the repositories are public.
- The first start says `denied` for the two images of Guardian before it builds them. This ends when images are published.
- Upgrading an installation with real data to the new migrations was tested only with sample data.

## How the work is organised

- One developer per repository, directly on `main`. Only that developer writes in the repository.
- Every new task begins with a fresh conversation and a complete brief, so what matters has to be in the documents.
- Test instances use their own ports and container names: guardian-server 18100 to 18199 and `gdev-server-*`, console 18200 to 18299 and `gdev-console-*`, SDK 18300 to 18399 and `gdev-sdk-*`, `guardian` 18400 to 18499 and `gdev-guardian-*`.
- Heavy test runs go through one lock, so that only one runs at a time: `lockf -k /tmp/guardian-heavy-tests.lock <command>`.
- Builds of guardian-server never write to its `build/` folder, because an instance of the owner runs from there. They use another build directory.
- CI minutes are limited while the repositories are private, so commits are pushed in groups.
