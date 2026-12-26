# Status

Updated on 26 December 2026, after round 6. [roadmap.md](roadmap.md) says what 1.0 contains and why.

## What works today

Tested together with the booking example: guardian-server `3d21004`, guardian-console `1851e81`, guardian-java-sdk `3739455`.

| Part | State |
|---|---|
| guardian-server | Flows, versions, validation, publishing to environments, projects and access, accounts, credentials, allowed networks, email, delivery to SDKs, audit log, connected instances, metrics, coding agents over MCP that sign in with the browser, single sign-on, export and import of a flow file, Redis with TLS and Sentinel, replacing the master key, updates that can be undone, and a container image |
| guardian-console | Everything that the server offers, with single sign-on. Our own review found no open problem with WCAG 2.2 AA, but nobody has tried it with a screen reader |
| guardian-java-sdk | Blocks requests that break a flow, on Spring Boot 3.5 and 4, with runs in the cookie (`CLIENT`) or in Redis (`SERVER`). A webhook finds its run by a value such as a payment ID (lookups). A run can belong to its signed-in user. Metrics, health, and a listener for refused requests. A test module, so that applications test their flows without a server |
| guardian | Starts everything with one command, or on Kubernetes with a [Helm chart](../deploy/helm/guardian/README.md). The [booking example](../examples/booking/README.md) shows a flow across two services, with a payment provider that has no cookie. Guides lead from the [first own service](connect-a-service.md) to [production](production.md) and [operation](operations.md). [Monitoring](../deploy/monitoring/README.md) has a dashboard and alerts |

## Reviewed so far

Rounds 1 to 6 are finished. The coordinator read the code that decides about security and data, and used the features with the real server. What was only read in a report is named here, because it still needs somebody's eyes.

| Repository | Used and read by the coordinator | Only from the report of the developer |
|---|---|---|
| guardian-server `3d21004` | Publishing, delivery, audit log, trying out, overload, outages of PostgreSQL and Redis, updates and going back, replacing the master key, export and import of a flow file, all limits of coding agents, and their sign-in with the real Claude Code | Several instances, Sentinel, the measurements for sizing, and the emails in mail programs |
| guardian-console `1851e81` | The first view of a flow, trying out, the audit log, tokens of agents and single sign-on, mostly in light, dark and on a phone. Import of a file, the master keys and the page to agree to an agent, only in light on a computer | The other pages, moving the secrets to a new master key, Firefox and WebKit. Nobody has tried a real Safari, a real phone or a screen reader |
| guardian-java-sdk `3739455` | All code that decides, locks, stores, searches and counts, the module for tests, and the whole booking example with attempts to cheat | The measurements under load, native images, and a run that belongs to its signed-in user in a real application |

## In progress

The five reviews with fresh eyes are finished: design, security, architecture, a new contributor, and a developer who only had the documentation. The developer needed 10 minutes to the first blocked request, 7 of them waiting for other work on the computer. The images existed already.

Nobody would use Guardian in `ENFORCE` in Production yet, or only for one team. The core held: no attack on a single flow got through. Nearly all findings are taken over. The [roadmap](roadmap.md) says what is left for later and why.

| Repository | Works on |
|---|---|
| guardian-console | The findings about design. Afterwards what follows from the new contract |
| guardian-server | The new contract, then the speed of the delivery and smaller findings |
| guardian-java-sdk | What does not need the new contract: runs that broke the rules in `MONITOR`, starting with saved flows, clearer messages. The rest follows when the contract is pushed |

## Next

1. Fix what the reviews found. Then repeat the reviews of security, architecture and the developer, with new eyes.
2. Prepare the release: see [What only the owner can do](#what-only-the-owner-can-do).

## What only the owner can do

- Make the repositories public, or add a token that can read them, so that the tests across repositories run in CI.
- Publish the images, and the SDK on Maven Central. [Releasing](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/releasing.md) has the steps for the SDK.

## How the guides were tested

- [Protect your first service](connect-a-service.md): done in a browser with a new application from Spring Initializr, on other ports. From the empty installation to the first blocked request took about 4 minutes
- [Operations](operations.md): a backup was restored to another database, and a service signed in there with its old secret. The shared key was replaced in the three steps, with a cookie from before. The master key was replaced in the four steps while a service kept its secret. After an update with data, the release before was started again, and everybody could go on
- [Monitoring](../deploy/monitoring/README.md): the dashboard was used in Grafana 13 with about 5,000 requests of the booking example, in light and dark. With Redis stopped, `GuardianCannotUseRedis` fired in Prometheus after two minutes. The other alerts are only tested with invented numbers, and none was sent to anybody through an Alertmanager
- [Helm chart](../deploy/helm/guardian/README.md): installed on Kubernetes 1.32 in Docker, in a namespace that enforces the *restricted* level. No request failed during an update. PostgreSQL and Redis there only accept TLS, with a certificate authority of their own. HTTPS of the ingress and Sentinel were not tried

## Found and not fixed yet

- **The [specification](specification.md) is ahead of the code,** because the reviews led to new rules that are not built yet:
    - Only administrators will assign services to projects, and an enforced flow without a run will block, unless it shares its requests inside of its project. Until then, a manager of one project can weaken or block flows of another project that uses the same service.
    - A run that broke the rules in `MONITOR` will be blocked in `ENFORCE`.
    - Versions will have a random ID. Until then, a run from before a restore can continue in a wrong version.
    - An application will start with its saved flows when its credential is refused.
    - Other environments than Production will be able to have the same protection.
    - A version will name the rules that an SDK must know.
    - Services will report whether a flow works there. **Until then, the console shows green also when a path of a flow is wrong and protects nothing, or when a flow needs a Redis that the service does not have.**
    - The last stage of a flow will be able to count exactly once.
- A change of the delivery in guardian-server that breaks every SDK is only noticed by the booking example, not by its own tests. And a new rule for flows can prevent going back to an older version. Both are given to guardian-server.
- Delivery to a service gets slower with the number of all flows of the environment: 50 ms for each request with 1,000 flows.
- The editor of the console can lose a condition that is only half typed, and still says that there are no problems. Given to guardian-console.
- **Tests across repositories cannot run in CI while the repositories are private.** The token of GitHub Actions only reads its own repository. The test of the booking example and the end-to-end tests of the console need the other repositories. Both are prepared and skip themselves. They start as soon as the repositories are public, or the owner adds a token that can only read them. Until then these tests run locally.
- **The quickstart and the example have not been run from GitHub.** Docker cannot build from a private repository without a token, so they were tested with local copies of the sources, and on other ports. They have to be run again exactly as written when the repositories are public.
- The first start says `denied` for the two images of Guardian before it builds them. This ends when images are published.
- Coding agents that return to an address such as `cursor://` need a token from the console.
- In one of two measurements with Redis and 200 connections, the slowest 1% of the requests took 49 ms instead of 7 ms. Nobody knows why.
- An update was tested with sample data and between two states of development, because there is no release yet.

## How the work is organised

- One developer per repository, directly on `main`. Only that developer writes in the repository.
- Every new task begins with a fresh conversation and a complete brief, so what matters has to be in the documents.
- Test instances use their own ports and container names: guardian-server 18100 to 18199 and `gdev-server-*`, console 18200 to 18299 and `gdev-console-*`, SDK 18300 to 18399 and `gdev-sdk-*`, `guardian` 18400 to 18499 and `gdev-guardian-*`.
- Heavy test runs go through one lock, so that only one runs at a time: `lockf -k /tmp/guardian-heavy-tests.lock <command>`.
- Builds of guardian-server never write to its `build/` folder, because an instance of the owner runs from there. They use another build directory.
- CI minutes are limited while the repositories are private, so commits are pushed in groups.
