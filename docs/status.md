# Status

Updated on 2 January 2027, after all documentation for users had moved into this repository. [roadmap.md](roadmap.md) says what 1.0 contains and why.

## What works today

Tested together with the booking example, the smoke test and the Helm chart: guardian-server `b6678a8`, guardian-console `b967c41`, guardian-java-sdk `4bc7cd4`.

| Part | State |
|---|---|
| guardian-server | Flows, versions, validation, publishing to environments, projects and access, accounts, credentials, allowed networks, email, delivery to SDKs, audit log, connected instances and what does not work in them, protected environments, metrics, coding agents over MCP that sign in with the browser, single sign-on, export and import of a flow file, Redis with TLS and Sentinel, replacing the master key, updates that can be undone, and a container image |
| guardian-console | Everything that the server offers, with single sign-on. It shows when a flow protects nothing, for example because of a mistake in a path, and what to do. Our own review found no open problem with WCAG 2.2 AA, but nobody has tried it with a screen reader |
| guardian-java-sdk | Blocks requests that break a flow, on Spring Boot 3.5 and 4, with runs kept client-side in an encrypted cookie, or server-side in Redis. A webhook finds its run by a value such as a payment ID (lookups). A run can belong to its signed-in user. Metrics, health, and a listener for refused requests. A test module, so that applications test their flows without a server |
| guardian | Starts everything with one command, or on Kubernetes with a [Helm chart](../deploy/helm/guardian/README.md). The [booking example](../examples/booking/README.md) shows a flow across two services, with a payment provider that has no cookie. All documentation for users is [in its folders](../README.md#documentation), and is built as a website too. [Monitoring](../deploy/monitoring/README.md) has a dashboard and alerts |

## Reviewed so far

The work for 1.0 is finished. The coordinator read the code that decides about security and data, and used the features with the real server. What was only read in a report is named here, because it still needs somebody's eyes.

| Repository | Used and read by the coordinator | Only from the report of the developer |
|---|---|---|
| guardian-server `6afb55e` | Publishing, services and flows of other projects, protected environments, reports of instances and the health of flows, delivery, audit log, trying out, overload, outages of PostgreSQL and Redis, updates and going back, replacing the master key, export and import of a flow file, all limits of coding agents, and their sign-in with the real Claude Code | Several instances, Sentinel, the measurements for sizing, and the emails in mail programs |
| guardian-console `f4801f2` | How the health of flows is shown with the real SDK, publishing and changing the mode, the settings of stages and flows, the first view of a flow, trying out, the audit log, tokens of agents and single sign-on, mostly in light, dark and on a phone. Import of a file, the master keys and the page to agree to an agent, only in light on a computer | The other pages, moving the secrets to a new master key, and all end-to-end tests in Chrome, Firefox and WebKit, with WebKit on Linux. Nobody has tried a real Safari, a real phone or a screen reader |
| guardian-java-sdk `786a506` | All code that decides, locks, stores, searches and counts, the module for tests, and the whole booking example with attempts to cheat | The measurements under load, native images, and a run that belongs to its signed-in user in a real application |

**Since these commits, on 28 December,** a new version starts when all connected instances have it, agents can be limited to single flows, and a tag starts a release.

- **Tested together by the coordinator:** the smoke test, the booking example and the Helm chart, on GitHub and on a computer. The release was rehearsed with a registry on a computer: images for both architectures, the chart, and a start from them.
- **Only from the reports of the developers:** the code of the new start of versions. The developer of the server reviewed it again in a new conversation and corrected six faults. The SDK measured it with two instances and about 164,000 honest requests, of which none failed.
- **Two newcomers followed the first guide,** both with a script that clicks in a real browser. Both reached the blocked request. The first one found that the console said "started" before the application checked anything. With the second one, it said "in use" 0.5 to 2.8 seconds after that was true.
- **Not tried by anybody:** more than two instances with a real server, a flow across several services while a version waits, and publishing to ghcr.io, GitHub and Maven Central.

**On 1 and 2 January,** the owner tried the console, and the findings are closed. An administrator can let an agent read the audit log. The build of the server and of the SDK now checks what can be null.

- **Used and read by the coordinator:** the page of a service, connecting an agent among 120 flows, assigning several services, importing by pasting JSON, the overview of a flow, and dates with their time zone, in Chrome, mostly in light, dark and the size of a phone. Three agents with different rights read the audit log. `guardian.enabled` was switched off and on again in the booking example.
- **Only from the reports of the developers:** 200 projects with 2,000 flows, assigning a service that fails, a native image that cannot switch Guardian off, and a trial of the SDK with Java 11 and Spring Boot 2.7. The tests reach 98.7% of the lines of the server and 97.2% of the SDK. This was measured once, before the change below.

**Later on 2 January,** the SDK got one rule for its own failures: they never break a request of the application. Before, only a failure while one flow was checked was handled. The [specification](specification.md#failures-and-load) says what happens when.

- **Used and read by the coordinator:** all of the code. An application without the encryption library, and one whose metrics fail, answered every request. The first one let requests of an enforced flow pass, as decided, and logged each of them. Strange cookies got past no check with Tomcat, Undertow and Jetty.
- **Only from the reports of the developer:** that requests are not slower, and that an application in which Guardian fails in the background keeps getting new flows.

## Reviews with fresh eyes

The five reviews with fresh eyes are finished: design, security, architecture, a new contributor, and a developer who only had the documentation. The developer needed 10 minutes to the first blocked request, 7 of them waiting for other work on the computer. The images existed already.

Nobody would have used Guardian in `ENFORCE` in Production then, or only for one team. The core held: no attack on a single flow got through. Round 7 fixed nearly all findings. The [roadmap](roadmap.md) says what is left for later and why.

**Security and architecture were reviewed again with new eyes.**

- Security: attacks on a running installation found no way around a flow, an access level or a project. What remained was small. The last of it, a master key that is easy to guess, now stops the start.
- Architecture: one team could use Guardian in `ENFORCE` now. For 80 teams, the points below were missing.

Round 8 has closed these points:

- A new instance of a service starts, and blocks, while guardian-server or its Redis is down. Seen with the booking example.
- What *Enforce* cannot check is answered with 503 instead of passing unchecked, and only for the stages of this flow. Seen with the booking example and a server that asks for a rule of the future. An older version that still works is used first.
- A setting that an old SDK cannot read affects only its own flow. Only seen in the tests of the SDK.
- Everybody who sees a service sees which flows can block it, and whom to ask. The service can let the requests of single flows pass alone.
- The guide for restoring a backup says how to keep out what was revoked since. It was tried out.

The review by a developer who only has the documentation was repeated. Their first request was blocked after 4 minutes, with a warm cache, ready images, and after they had read the guides. Skipping steps, exactly once, outages and going back worked. **Round 9 has closed what they found,** and each point was tried again with the booking example:

- A path such as `/orders/:id/payment` was taken literally, so the stage protected nothing, and the console showed only green ticks. guardian-server now refuses such a path, and the console understands it. After a change of the path, a stage says "No request yet" again.
- A step that is sent again after it succeeded no longer gets the advice to start again. The answer says that it may already be done.
- Before publishing, the console says when another flow already checks the same request, and whom to ask.

**At the end, the [specification](specification.md) was compared with the code,** statement by statement, by two reviewers who had not seen it before. The code did what the specification says, except for two points that are corrected now:

- The time between two stages always tolerated 5 seconds, so a shortest time of up to 5 seconds had no effect. It is exact now for runs in Redis. For runs in the cookie, the console warns when such a time has no effect.
- A key that is readable text was accepted. It stops the start now, in guardian-server and in the SDK.

About 30 statements of the specification were outdated or too short, and nine rules had no test, such as the end of a session. Both are corrected.

## Next

1. Prepare the release: see [What only the owner can do](#what-only-the-owner-can-do).

## What only the owner can do

[Releasing](releasing.md) has every step: the rules for `main`, a release candidate, making the repositories public, and publishing the images, the chart and the SDK.

## How the guides were tested

- **All documentation for users moved into this repository on 2 January,** with new tutorials, recipes, a guide for the console and a complete reference. A script did what the tutorials say in the console, from the empty editor to going back to an earlier version, and took all pictures. The commands of all lessons but lesson 10 ran as they are written, only on other ports. The other repositories only keep what people need to change their code. Every night, GitHub compares the reference with the code, compiles the Java examples and imports every recipe into a real server. Nobody else has followed the tutorials yet, and lesson 10 with a coding agent was only read
- **The website** was checked on all 87 pages in light, dark and the size of a phone. No page had an error, was too wide or broke a rule of WCAG 2.2 AA that a tool can find. Nobody has tried it with a screen reader. It is not public yet, because the owner first has to switch on GitHub Pages
- [Protect your first service](start/first-service.md): done in a browser with a new application from Spring Initializr, on other ports. From the empty installation to the first blocked request took about 4 minutes
- [Operations](operate/backup.md): a backup was restored to another database. There, a credential that had been revoked after the backup was active again, and a flow was back in *Enforce*. Both were found in the log with the command of the guide, and corrected. In an earlier round, a service signed in there with its old secret. The shared key was replaced in the three steps, with a cookie from before. The master key was replaced in the four steps while a service kept its secret. After an update with data, the release before was started again, and everybody could go on
- [Monitoring](../deploy/monitoring/README.md): the dashboard was used in Grafana 13 with about 5,000 requests of the booking example, in light and dark. With Redis stopped, `GuardianCannotUseRedis` fired in Prometheus after two minutes. The other alerts are only tested with invented numbers, and none was sent to anybody through an Alertmanager
- [Helm chart](../deploy/helm/guardian/README.md): installed on Kubernetes 1.32 in Docker, in a namespace that enforces the *restricted* level. No request failed during an update. PostgreSQL and Redis there only accept TLS, with a certificate authority of their own. HTTPS of the ingress and Sentinel were not tried

## Found and not fixed yet

- 200 flows of a service take 1.2 s until it is ready. Only the SDK measured it.
- `guardian-core` has 7.9 MB, nearly all of it for expressions (CEL). 0.7 MB could be removed. That needs a test with a native image first.
- **The tests across repositories run on GitHub** after each push and every night, and for pull requests from forks.
- **The example was started from GitHub as the README says,** without any login, on 28 December. Only the ports were different. The build cache was warm, so nobody has measured how long the first start takes on a new computer.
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
