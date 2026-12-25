# Status

Updated on 25 December 2026, round 3. [roadmap.md](roadmap.md) says what 1.0 contains and why.

## What works today

| Part | State |
|---|---|
| guardian-server | Flows, versions, validation, publishing to environments, projects and access, accounts, credentials, allowed networks, email, container image, and delivery of the configuration to SDKs |
| guardian-console | All of the above in the browser, a guide from the empty installation to the first published flow, and everything to paste into a service |
| guardian-java-sdk | **Blocks requests that break a flow**, on Spring Boot 3.5 and 4, for flows whose runs are in the cookie. Runs in Redis (`SERVER`) and lookups are not built yet |
| guardian | Starts everything with one command. The [booking example](../examples/booking/README.md) shows a flow across two services |

**With `CLIENT` storage, an old cookie can repeat a stage.** This is by design, and critical steps need `SERVER`. Until the SDK supports it, Guardian cannot protect a payment completely.

## Round 2: finished and reviewed

| Repository | Result | How it was reviewed |
|---|---|---|
| guardian-java-sdk | Rules of a flow, encrypted cookie, `FlowContext`, monitoring, start from a saved file | Read the code. Used in the booking example with a real guardian-server: order, price check, context between services, `MONITOR`, a changed cookie and unusual paths |
| guardian-console | New API of the server, allowed networks, SDK configuration to paste, legend below the canvas | Read the code of the new pages. Used in the browser: locked a running service out through its allowed networks, and saw that it kept its last flows |
| guardian-server | Two warnings about old cookies, no setting without an audience, and a measurement of the delivery | Read the changes and the proposal |

**Found in the review, and given back:**

- A user with a run of an older version could pass a stage that only the new version has. The SDK closes this first.
- A run could live forever, so no old version could ever go away. A run now ends after 30 days at the latest.
- The delivery to SDKs did not scale: 72.6 MB for each instance after every change, with 5,000 versions. Settings and versions are now separate.

## In progress: round 3

| Repository | Task |
|---|---|
| guardian-server | New delivery contract and the limit of 30 days are pushed: a start loads 1.4 MB instead of 72.6 MB. Then audit log, connected instances and metrics. Proposals for the MCP server and single sign-on |
| guardian-console | Accessibility review against WCAG 2.2 AA, end-to-end tests in CI, a better first view of a flow, and a design for trying out a flow |
| guardian-java-sdk | The gap above is closed and pushed, but not reviewed yet. Then the new delivery contract, and requests with Redis (step 4) with proofs for "exactly once" and for load |

## Next

1. Review round 3. When the SDK supports `SERVER`, use it for the stage *Pay* of the example, and test there that an old cookie cannot pay twice.
2. Decide about the MCP server and single sign-on from the proposals of the server, and about trying out a flow from the one of the console.
3. `guardian`: a guide to connect the first service of one's own, production guides, Helm chart and the document about compatible versions.
4. SDK: lookups (step 5), operation (step 6).
5. Server: MCP server, single sign-on, trying out expressions, export and import. Console: the pages for them.

## Found and not fixed yet

- **The newest server and the newest SDK do not fit together right now.** guardian-server has the new delivery since `1bb8e69`, and the SDK still asks for the old one. So the booking example does not start from the newest sources. It was last seen working with guardian-server `615f94e` and guardian-java-sdk `ec1ad9e`. The SDK switches next.
- **Tests across repositories cannot run in CI while the repositories are private.** The token of GitHub Actions only reads its own repository. The test of the booking example and the end-to-end tests of the console need the other repositories. Either the repositories become public, or the owner adds a token that can only read them. Until then these tests run locally.
- **The quickstart and the example have not been run from GitHub.** Docker cannot build from a private repository without a token, so they were tested with local copies of the sources, and on other ports. They have to be run again exactly as written when the repositories are public.
- The first start says `denied` for the two images of Guardian before it builds them. This ends when images are published.
- Upgrading an installation with real data to the new migrations was tested only with sample data.

## How the work is organised

- One developer per repository, directly on `main`. Only that developer writes in the repository.
- Test instances use their own ports and container names: guardian-server 18100 to 18199 and `gdev-server-*`, console 18200 to 18299 and `gdev-console-*`, SDK 18300 to 18399 and `gdev-sdk-*`, `guardian` 18400 to 18499 and `gdev-guardian-*`.
- Heavy test runs go through one lock, so that only one runs at a time: `lockf -k /tmp/guardian-heavy-tests.lock <command>`.
- Builds of guardian-server never write to its `build/` folder, because an instance of the owner runs from there. They use another build directory.
- CI minutes are limited while the repositories are private, so commits are pushed in groups.
