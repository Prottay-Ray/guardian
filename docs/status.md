# Status

Updated on 25 December 2026, round 1. [roadmap.md](roadmap.md) says what 1.0 contains and why.

## What works today

| Part | State |
|---|---|
| guardian-server | Flows, versions, validation, publishing to environments, projects and access, accounts, credentials, email, and delivery of the configuration to SDKs |
| guardian-console | All of the above in the browser |
| guardian-java-sdk | Nothing yet. Flows can be published, but no request is checked |
| guardian | Starts server and console with one command ([quickstart](quickstart.md)). README, specification, roadmap |

## In progress: round 1

| Repository | Task | State |
|---|---|---|
| guardian-server | Shared foundation (CI, container image, documents). Review of the data model and API, and the known gaps. Validation changes from the decisions of the SDK | Started |
| guardian-console | Use every screen as a customer, editor and administrator, and improve what hurts most. Shared foundation | Started |
| guardian-java-sdk | Settle the 25 decisions, project setup and checks, and step 1: load and refresh the configuration | Started |
| guardian | Specification, roadmap, status, README, contributing, security and changelog documents, `compose.yaml` with a smoke test, CI | Done |

**Reviewed so far,** before the reports of the developers:

- guardian-server: the migrations V6 to V9 with the data model, access lists, validation rules, password links and the image. Good, with three notes sent: audiences as an array or a table, expired password links in Redis, and how many emails "Forgot password" can send.
- guardian-console: the way from an empty installation to a published flow, used in the browser. Good, with small notes sent. Everything else is still to be reviewed.
- guardian-java-sdk: only read in part.

**Decided during this round:** a run with `CLIENT` storage never touches Redis, and an installation can limit networks. Sections F, I and J of the [specification](specification.md) have the design. The developers continue with it after their first task:

- guardian-server: rename the storage policy and limit the TTL of `CLIENT` stages to 24 hours. Then deliver from when a version takes effect and which one was used before, because the SDK waits for it. Then allowed networks
- guardian-java-sdk: change decisions 3, 14, 18, 19, 20, 21 and 24, and make Redis optional
- guardian-console: explain at the choice of the storage what each one guarantees

## Next

1. Review the three results: read the changes, run the checks, use the features.
2. Send the changes of the API to the console and the SDK.
3. Server: storage policy and allowed networks, then audit log, metrics and connected instances. Then the design of the MCP server, single sign-on, trying out expressions, export and import.
4. Console: adapt to the API, then connect a service from start to end, and the pages for the new server features.
5. SDK: flow rules without Spring (step 2), then requests with Redis (step 3).
6. `guardian`: the guide to the first blocked request and the sample services, as soon as the SDK can check requests. Then production guides, Helm chart and the document about compatible versions.

## Found and not fixed yet

- **Tests across repositories cannot run in CI while the repositories are private.** The token of GitHub Actions only reads its own repository. The sample services and the end-to-end tests of the console need guardian-server. Either the repositories become public, or the owner adds a token that can only read them. Until then these tests run locally.
- **The quickstart has not been run from GitHub.** Docker cannot build from a private repository without a token, so it was tested with local copies of the sources. It has to be run again exactly as written when the repositories are public.
- The first start says `denied` for the two images of Guardian before it builds them. This ends when images are published.
- An SDK that starts just after a publication would use the new version before other services know it. The server gets fields for this (decision 5 of the SDK).
- Payment pages often send people back with a `POST` from another site. Browsers leave out a cookie with `SameSite=Lax` then, so such a stage needs a lookup or another setting. The SDK has to offer a clear way.
- The SDK has to treat `HEAD` like `GET`, because Spring serves both with the same handler. Otherwise a stage could be avoided.

## How the work is organised

- One developer per repository, directly on `main`. Only that developer writes in the repository.
- Test instances use their own ports and container names: guardian-server 18100 to 18199 and `gdev-server-*`, console 18200 to 18299 and `gdev-console-*`, SDK 18300 to 18399 and `gdev-sdk-*`, `guardian` 18400 to 18499 and `gdev-guardian-*`.
- Heavy test runs go through one lock, so that only one runs at a time: `lockf -k /tmp/guardian-heavy-tests.lock <command>`.
- Builds of guardian-server never write to its `build/` folder, because an instance of the owner runs from there. They use another build directory.
- CI minutes are limited while the repositories are private, so commits are pushed in groups.
