# Status

Updated on 25 December 2026, round 4. [roadmap.md](roadmap.md) says what 1.0 contains and why.

## What works today

The newest sources of all four repositories work together: guardian-server `90860e5`, guardian-console `189ab27`, guardian-java-sdk `1db3396`.

| Part | State |
|---|---|
| guardian-server | Flows, versions, validation, publishing to environments, projects and access, accounts, credentials, allowed networks, email, delivery to SDKs, audit log, connected instances, metrics, and a container image |
| guardian-console | Everything except the audit log and the connected instances, which are only in the API so far. Our own review found no open problem with WCAG 2.2 AA, but nobody has tried it with a screen reader |
| guardian-java-sdk | Blocks requests that break a flow, on Spring Boot 3.5 and 4, with runs in the cookie (`CLIENT`) or in Redis (`SERVER`). Finding a run without a cookie (lookups) and metrics are missing |
| guardian | Starts everything with one command, or on Kubernetes with a [Helm chart](../deploy/helm/guardian/README.md). The [booking example](../examples/booking/README.md) shows a flow across two services. Guides lead from the [first own service](connect-a-service.md) to [production](production.md) and [operation](operations.md) |

## Round 3: finished and reviewed

| Repository | Result | How it was reviewed |
|---|---|---|
| guardian-java-sdk | Runs in Redis, each version loaded once, last flows saved in Redis or a file | Read all code that locks, stores and counts. The test of the example tries to cheat: an old cookie cannot pay again, one of ten payments at the same moment passes, 50 bookings leave nothing in Redis, and booking works while Redis is down |
| guardian-server | New delivery, runs end after 30 days, audit log, connected instances, metrics, stricter validation | Read the delivery, the audit log, the instances and the metrics. The rest of the changes only from the report |
| guardian-console | Accessibility, first view of a flow, end-to-end tests prepared for CI | Used the first view with the booking flow, in light and dark and on a phone. Read the accessibility review, but did not repeat it |

## In progress: round 4

| Repository | Task |
|---|---|
| guardian-server | Warning about a first stage in Redis, MCP server with tokens, trying out a flow, single sign-on |
| guardian-console | Connected instances, audit log, trying out a flow |
| guardian-java-sdk | Cases that server and SDK share, lookups, metrics and health |

## Next

1. Review round 4. Use the MCP server with a real coding agent, and try to get out of its limits.
2. `guardian`: a dashboard for the metrics, once the SDK has its own as well. How many services one guardian-server can serve has to be measured.
3. Server and console: sign-in of agents in the browser (OAuth), export and import of a flow, and the review of all emails.
4. The five reviews with fresh eyes, before the release.

## How the guides were tested

- [Protect your first service](connect-a-service.md): done in a browser with a new application from Spring Initializr, on other ports. From the empty installation to the first blocked request took about 4 minutes
- [Operations](operations.md): a backup was restored to another database, and a service signed in there with its old secret. The shared key was replaced in the three steps, with a cookie from before. guardian-server started with a second master key, but no credential was moved to it. The alerts have not been tried with a Prometheus
- [Helm chart](../deploy/helm/guardian/README.md): installed on Kubernetes 1.32 in Docker, in a namespace that enforces the *restricted* level. No request failed during an update. HTTPS and an external PostgreSQL with certificates were not tried

## Found and not fixed yet

- guardian-server connects to Redis only without TLS and without a user name. Given to guardian-server.
- Nobody can see whether an old master key is still needed. Given to guardian-server.
- Behind a load balancer, the console image needs a hand-made nginx setting to see the real address of a person. Given to guardian-console.
- **Tests across repositories cannot run in CI while the repositories are private.** The token of GitHub Actions only reads its own repository. The test of the booking example and the end-to-end tests of the console need the other repositories. Both are prepared and skip themselves. They start as soon as the repositories are public, or the owner adds a token that can only read them. Until then these tests run locally.
- **The quickstart and the example have not been run from GitHub.** Docker cannot build from a private repository without a token, so they were tested with local copies of the sources, and on other ports. They have to be run again exactly as written when the repositories are public.
- The first start says `denied` for the two images of Guardian before it builds them. This ends when images are published.
- Upgrading an installation with real data to the new migrations was tested only with sample data.

## How the work is organised

- One developer per repository, directly on `main`. Only that developer writes in the repository.
- Test instances use their own ports and container names: guardian-server 18100 to 18199 and `gdev-server-*`, console 18200 to 18299 and `gdev-console-*`, SDK 18300 to 18399 and `gdev-sdk-*`, `guardian` 18400 to 18499 and `gdev-guardian-*`.
- Heavy test runs go through one lock, so that only one runs at a time: `lockf -k /tmp/guardian-heavy-tests.lock <command>`.
- Builds of guardian-server never write to its `build/` folder, because an instance of the owner runs from there. They use another build directory.
- CI minutes are limited while the repositories are private, so commits are pushed in groups.
