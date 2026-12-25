# Status

Updated on 25 December 2026, round 2. [roadmap.md](roadmap.md) says what 1.0 contains and why.

## What works today

| Part | State |
|---|---|
| guardian-server | Flows, versions, validation, publishing to environments, projects and access, accounts, credentials, allowed networks, email, container image, and delivery of the configuration to SDKs |
| guardian-console | All of the above in the browser except allowed networks, and a guide from the empty installation to the first published flow |
| guardian-java-sdk | Loads the configuration and keeps it up to date, on Spring Boot 3.5 and 4. **No request is checked yet** |
| guardian | Starts server and console with one command ([quickstart](quickstart.md)). README, specification, roadmap |

**The newest console does not fit the newest server yet.** The server renamed `contextStoragePolicy` to `storagePolicy`, and the console still sends the old name, which the server does not know. Until the console follows, flows cannot be built with the `main` branches of both.

## Round 1: finished and reviewed

| Repository | Result | How it was reviewed |
|---|---|---|
| guardian-server | Data model and API without the known gaps, storage policy for the whole run, times from when a version takes effect, allowed networks, trusted proxies, image, CI, OpenAPI document | Read the migrations and the main changes, ran the image |
| guardian-console | First steps, storage with what it makes certain, phones, clearer messages, image without root | Used in the browser from the empty installation to a published flow, in light and dark. The access lists, services and users pages were not reviewed again |
| guardian-java-sdk | All decisions, signed loading and refreshing of the configuration | Read the decisions and the main classes. Not used in an application yet |

**The most important result:** the SDK's search through random flows showed that the first design let an old cookie pay twice. The specification has the corrected one, section J.

## In progress: round 2

| Repository | Task |
|---|---|
| guardian-server | Two warnings about old cookies, measuring how the delivery grows with old versions, audit log, connected instances, metrics. Then proposals for the MCP server and single sign-on |
| guardian-console | Adapt to the new API, allowed networks, and from a new service straight to a working SDK configuration |
| guardian-java-sdk | Rules of a flow (step 2) and requests with the cookie, without Redis (step 3). This ends with the first blocked request |

## Next

1. Review round 2: read the changes, run the checks, use the features.
2. Decide about the MCP server and single sign-on from the proposals of the server.
3. `guardian`: the guide to the first blocked request and the sample services, as soon as step 3 of the SDK is reviewed. Then production guides, Helm chart and the document about compatible versions.
4. SDK: requests with Redis (step 4), lookups (step 5), operation (step 6).
5. Server: MCP server, single sign-on, trying out expressions, export and import. Console: the pages for them.

## Found and not fixed yet

- **Tests across repositories cannot run in CI while the repositories are private.** The token of GitHub Actions only reads its own repository. The sample services and the end-to-end tests of the console need guardian-server. Either the repositories become public, or the owner adds a token that can only read them. Until then these tests run locally.
- **The quickstart has not been run from GitHub.** Docker cannot build from a private repository without a token, so it was tested with local copies of the sources. It has to be run again exactly as written when the repositories are public.
- The first start says `denied` for the two images of Guardian before it builds them. This ends when images are published.
- An SDK loads every version that was ever published, so the delivery only grows. The server measures what that costs, before the contract is fixed.
- A test of the console that builds a flow with the mouse failed once, for an unknown reason.
- Upgrading an installation with real data to the new migrations was tested only with sample data.

## How the work is organised

- One developer per repository, directly on `main`. Only that developer writes in the repository.
- Test instances use their own ports and container names: guardian-server 18100 to 18199 and `gdev-server-*`, console 18200 to 18299 and `gdev-console-*`, SDK 18300 to 18399 and `gdev-sdk-*`, `guardian` 18400 to 18499 and `gdev-guardian-*`.
- Heavy test runs go through one lock, so that only one runs at a time: `lockf -k /tmp/guardian-heavy-tests.lock <command>`.
- Builds of guardian-server never write to its `build/` folder, because an instance of the owner runs from there. They use another build directory.
- CI minutes are limited while the repositories are private, so commits are pushed in groups.
