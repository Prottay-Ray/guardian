# Glossary

The words of Guardian, which mean the same everywhere: in the console, the documents, the logs and the API.

| Word | Meaning |
|---|---|
| **Access level** | What a member can do in a project or a flow: Viewer, Editor or Manager. [More](../concepts/access.md) |
| **Audience** | A name such as `team-a` that separates teams in one environment. [More](../concepts/environments.md#audiences) |
| **Client-side storage** | The client of the user keeps the run, encrypted in a cookie. `CLIENT` in files. [More](../concepts/storage.md) |
| **Connector** | Says which stage may follow another |
| **Context** | Values that your code stores in a run. [More](../java-sdk/context.md) |
| **Count exactly once** | A stage that cannot be repeated with an old cookie or by two requests at once. [More](../tutorials/8-pay-once.md) |
| **Credential** | The ID and the secret with which a service signs in to guardian-server, for one environment |
| **Draft** | A version that can still change |
| **Enforce** | The mode that blocks requests. `ENFORCE` in files. [More](../concepts/modes.md) |
| **Environment** | Development, Production, or a staging environment between them |
| **Finalize** | Turns a draft into a version that never changes again |
| **Flow** | The allowed order of requests, possibly across several services. [More](../concepts/flows.md) |
| **Instance** | One running process of a service |
| **Key** | 32 random bytes that encrypt the runs. All services of a flow share it, and guardian-server does not know it |
| **Lookup** | Finds a run by a value of the request, for callers without the cookie. [More](../java-sdk/server-side-storage.md#let-a-webhook-find-its-run) |
| **Master key** | Encrypts the secrets of the credentials in the database of guardian-server |
| **Matcher** | The rule that says which requests are a stage |
| **Mode** | What a flow does with a request that breaks it: Monitor, Enforce or No checks |
| **Monitor** | The mode that lets requests pass and reports them. `MONITOR` in files |
| **No checks** | The mode that only passes values on. `CONTEXT_ONLY` in files |
| **Project** | Flows, services and people that belong together |
| **Protected environment** | Only managers and administrators change what runs there. Production always is one |
| **Publish** | Says which version runs in an environment, and in which mode |
| **Run** | The way of one user through a flow. It keeps the version it started with |
| **Server-side storage** | A Redis of your services keeps the run. It is never guardian-server. `SERVER` in files |
| **Service** | One of your applications, as Guardian knows it |
| **Setting** | The version, the mode and the switch of a flow in an environment, or for some audiences there |
| **Stage** | One request in a flow. It belongs to one service |
| **Version** | One state of a flow: a draft, or finalized |
