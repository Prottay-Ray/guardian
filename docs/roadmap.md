# Roadmap to 1.0

This is what the first release needs, in order of value to the people who use Guardian, and what it leaves out. [status.md](status.md) says how far the work is.

A company can adopt Guardian when four things are true: it protects real requests, people can start with it in minutes, operators can run it safely, and a security review finds nothing that stops it. The order follows from that.

## What 1.0 contains

| # | What | Why | Where |
|---|---|---|---|
| 1 | **The Java SDK** | Without it, a published flow has no effect. Nothing else matters more | SDK |
| 2 | **Client storage without Redis** | Nobody can fill Redis by calling public endpoints, and a team can start with Guardian without running Redis for it | SDK |
| 3 | **A data model and API without contradictions** | They are what reviewers look at first, and are hard to change after a release | Server |
| 4 | **One command to start, and a guide to the first blocked request** | People decide within minutes whether they go on | `guardian` |
| 5 | **Two sample services that share one flow** | Shows how to use Guardian, and proves that the parts work together | `guardian` |
| 6 | **From a new service straight to a working SDK configuration** | Today, setting up a service ends with a secret and no next step | Console |
| 7 | **Connected instances of a service** | "Is my service connected, and does it already know the new version?" is the first question after publishing. The server can answer it from the requests that SDKs send anyway | Server, console |
| 8 | **Try out an expression and a flow with an example request** | Otherwise people find a wrong expression only when a real request is blocked | Server, console |
| 9 | **Audit log** | Companies must be able to say who changed roles, access and credentials. The history covers only publications | Server, console |
| 10 | **Single sign-on with OpenID Connect** | Many companies do not allow another set of passwords. Their identity provider also brings multi-factor sign-in, and ends access when somebody leaves | Server, console |
| 11 | **Allowed networks** | Companies want to limit from where the console and the configuration of a service can be reached, also when a password or a secret leaks | Server, console |
| 12 | **MCP server** | Developers can build, check and explain flows from their coding agent, without access to anything critical | Server, console |
| 13 | **Metrics, health and a dashboard to start from** | Operators need to see problems before users do. Teams need to see violations in `MONITOR` before they enforce | All |
| 14 | **Export and import of a flow as a file** | Teams review changes in Git and move flows between installations. Examples to start from can use the same files | Server, console |
| 15 | **Container images and a Helm chart** | Most companies run such software on Kubernetes | All |
| 16 | **Guides for production** | Architecture, security, configuration, backup, upgrades, scaling, key rotation, monitoring and troubleshooting | `guardian` |

## Left for later

| What | Why not now |
|---|---|
| Access for automation, such as a pipeline that publishes a reviewed flow file | **The first candidate after 1.0.** Something that changes Production without a person needs limits of its own. Until then, a person imports the file and publishes it |
| Other server-side stores than Redis, and other client-side storage than a cookie | The use of version 1 will show which are worth it. The rules, the contract and the console are already independent of them |
| A Compose file for production | Most companies run such software on Kubernetes, and the Helm chart covers that. For one computer, [Guardian in production](operate/production.md#anywhere-else) names every setting |
| Groups of people, filled by the identity provider | Access is given to persons, for each project. With many teams this becomes work, and groups can be added without changing what exists |
| Removing the personal data of a former colleague | Accounts can be deactivated and stay in the history. Removing a name from the audit log needs a rule that does not let anybody hide what they did |
| Projects that own a service, and can stop every flow of it in the console | In 1.0, everybody who sees a service sees which flows use it and whom to ask. Its team can let the requests of single flows pass with a property and a restart. The use will show whether that is fast enough |
| Flows that are shipped inside a deployment, for services that start while guardian-server is down | A copy in Redis or in a file does the same without a second way to publish |
| Keys for single projects or flows | Services that share no flow can already use different keys and a different Redis |
| Multi-factor sign-in for local passwords | With single sign-on, the identity provider does this better. Local accounts then remain for emergencies |
| Violations of all services in the console | Teams already have a place for metrics and logs, and Guardian delivers both. A second one would need storage and a retention policy |
| Allowed networks for single stages, for example for a payment webhook | The application or its gateway already checks who calls a webhook, and a signature is stronger than an address |
| Examples that are kept with a flow and run as tests | Trying out a flow comes first. Its use will show what is worth keeping |
| Archiving old entries of the audit log and old versions of flows | Guardian already removes entries after a year, or after the time that an installation sets. Moving them to another place first needs a design of its own |
| Notifications | Alerts belong into the monitoring that a company already has |
| A library of flow templates | The booking example and import cover the start. Which templates help will show in use |
| Merging edits that conflict | A conflict is always reported, and rare with small teams per flow |

[Section M of the specification](specification.md#m-not-in-version-1) lists what the design of version 1 leaves out, such as other web frameworks and Redis Cluster.

## Decisions for the whole product

| Decision | Reason |
|---|---|
| One version number for server, console and SDK, starting with `1.0.0`, with SemVer | Nobody has to look up which versions fit together. Server and console are upgraded together. An SDK works with every server of the same major version that is at least as new |
| Existing migrations are never rewritten, not even before the release | Installations of the development versions keep their data |
| A run with `CLIENT` storage is only in the cookie, and Redis is optional | Anonymous calls must not be able to fill Redis, and Guardian must not bring an application down. The price: an old cookie can repeat a stage until it expires, so critical stages use `SERVER` |
| One cookie for each flow instead of one for all | With `CLIENT`, the cookie is the only copy of a run. In a shared cookie, parallel responses of two flows would overwrite each other |
| Allowed networks of the console are set in the deployment, those of a service in the console | A mistake in the console could otherwise lock out everyone who could correct it |
| Every stage has a time limit, and a run ends after 30 days at the latest | Nothing stays in Redis forever, and an application does not have to know every old version of a flow. What has to be remembered for longer belongs in the database of the application |
| An enforced flow is only excused by another one when it says so, and only inside of its project. Only administrators assign services to projects | A manager of one project could weaken the enforced flow of another, or block the whole service |
| A run that broke the rules in `MONITOR` does not go on in `ENFORCE` | Users could prepare a violation before the change and profit from it afterwards |
| What `ENFORCE` cannot check does not pass, also when an SDK is too old for a flow | It let everything through, and nobody would have noticed. The older version of the flow goes on first, and a flow can always be switched to *Monitor* |
| Whoever runs a service can let its requests pass, but not change the flow for others | At night, a team must be able to help itself when a flow of another team blocks its service. It could remove the SDK anyway |
| SDKs get their flows also while the Redis of guardian-server is down | It only makes sure that nobody repeats a signed request. For reading, that is worth less than a service that can start |
| An application starts with its saved flows whenever guardian-server gives it none, also when its credential is refused | A mistake with a credential would otherwise stay hidden until the next deployment, and then nothing would start |
| Every version has a random ID, and a run names its version with it | After a restore of the database, numbers are used again. An old run could then continue in a version that it does not belong to |
| An environment can be protected like Production | A second region needs the same rules, whatever its name is |
| Services report which stages fit nothing, and which received a request | A mistake in a path switched the protection off, and the console still showed green |
| A version names the rules that an SDK must know | Otherwise an older SDK would not check a rule that was added later, and nobody would notice |
| Agents get tokens that only work for the MCP server, with at most the rights of an Editor | A token that also worked for the REST API could do everything that the tools leave out |
| An SDK loads each version once | With 5,000 old versions, one change made every instance load 72 MB again. Settings are now separate from versions, which never change |
| The audit log records what a coding agent changes, not what it reads | An agent reads far more often than a person. Its reads would hide the changes and fill the database. The log of guardian-server has every call |
| Publishing to Production does not ask for the password again, changing roles does | Switching a faulty flow off must be fast. Changing who has power must be deliberate |
| OSV-Scanner checks dependencies in every repository, and actions are pinned to a commit | One tool for Gradle, npm and images, which needs no account |
