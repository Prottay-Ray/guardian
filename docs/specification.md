# Guardian: specification

This document says what Guardian is and which rules it follows. It covers the whole product. [status.md](status.md) says how far each part was tested.

**When sources disagree**, this order counts:

1. For what is built: the code of guardian-server, with its migrations, its OpenAPI document and its README
2. For the SDK: accepted decisions in `docs/decisions.md` of guardian-java-sdk
3. This specification

A change of the design changes this document too.

## A. The product

Guardian is a self-hosted framework that **enforces the order of requests across services** and **carries context between them**. Both are equally important.

A flow is, for example, *create booking → pay → confirm*. Applications keep running their own business logic. Guardian checks that requests follow the flow, and keeps values such as a booking ID from one request to the next, without a database table in the application. It is a state machine that guards requests, not an engine that runs workflows.

- Flows are configured in a console, without changes to frontend code.
- A flow can cover several services, and one request can belong to several flows.
- A run is kept in an encrypted cookie (`CLIENT`) or in Redis (`SERVER`). Each stage chooses. A flow that only uses `CLIENT` stores nothing in Redis and does not need it.
- A run can be found again without a cookie, through values of the request. This is for callers such as payment webhooks.
- Nobody can read, forge or change the state of a run. With `SERVER`, an older state cannot be used again either.
- Guardian must never be the reason why an application is down.
- No request of an application waits for guardian-server.

| Word | Meaning |
|---|---|
| Flow | A sequence of requests, possibly across several services |
| Version | One state of a flow. A draft can change, a finalized version never does |
| Stage | One request within a flow. It belongs to one service |
| Connector | Says which stage may follow another |
| Project | Contains flows, the services they may use, and people |
| Environment | Development, Production, or one of the staging environments |
| Audience | An optional ID that separates teams sharing an environment, such as `team-a` |
| Setting | What a flow does in an environment, or for some audiences in it: version, enforcement mode, on or off |
| Run | One user's way through a flow. It keeps the version it started with |
| Context | Values that the application stores in a run |
| Client-side storage | `CLIENT`: the client of the user keeps the run, encrypted. Today in a cookie |
| Server-side storage | `SERVER`: a store of the protected services keeps the run. Today Redis. It is never guardian-server |

## B. Architecture

| Part | Responsibility | Talks to |
|---|---|---|
| `guardian-server` | Flows, versions, validation, publishing, accounts, credentials, delivery of the configuration to SDKs | PostgreSQL, its own Redis, SMTP (optional) |
| `guardian-console` | Interface for all of it | `guardian-server` only |
| `guardian-core` | Configuration, expressions, flow rules, cookie and storage contracts. No Spring and no Servlet API | |
| `guardian-spring-boot-starter` | Filter, connection to Redis, auto-configuration, `FlowContext`. The only dependency for `CLIENT`. For `SERVER`, an application also needs the Redis client Lettuce | `guardian-server` in the background, runtime Redis (only for `SERVER`) |
| `guardian-spring-boot-starter-test` | Lets applications test their flows without a server | |
| `guardian` | Documentation, deployment and examples | |

- PostgreSQL is the truth for the configuration.
- The Redis of the server holds sessions, password links, open edits, rate limits and nonces.
- The runtime Redis holds the runs that are kept with `SERVER`, their locks and indexes. All services of such a flow share it. It should be separate from the Redis of the server and from the Redis of the application.
- An installation belongs to one organisation. It must not need a domain or service that belongs to the Guardian project.

## C. Data model

The migrations in `guardian-server/src/main/resources/db/migration` define the schema, and `docs/data-model.md` there explains it.

| Entity | Purpose |
|---|---|
| `app_user` | Account with the role `ADMIN` or `MEMBER`. The email address identifies it, and after the first single sign-on the ID from the identity provider. Only an administrator can change the address. With single sign-on, it follows the provider. `authentication_version` ends sessions after changes that matter for security |
| `environment` | Development and Production exist once. Staging environments can be added, and be **protected** like Production |
| `service` | A backend application, with a unique name that never changes |
| `service_allowed_network` | An address range from which a service may load its configuration in one environment. Without any, every address is allowed |
| `service_credential` | Secret of a service for one environment. At most one is active, and a rotated one keeps working for a grace period |
| `project`, `project_service` | A project, and the services that its flows may use |
| `project_member`, `flow_member` | The access of a person to a project or a single flow: `VIEWER`, `EDITOR` or `MANAGER` |
| `flow` | Identity of a flow across its versions, in one project. `ACTIVE` or `ARCHIVED` |
| `flow_version` | Numbered version, `DRAFT` or `FINALIZED`. Says whether context is carried |
| `stage` | Belongs to one version and one service. `stage_key` stays the same across versions. Storage policy, TTL and context keys describe the state **after** the stage |
| `stage_identifier` | Which request is this stage, and how its run is found |
| `stage_validator` | Timing, repetition, and checks of the request and the response |
| `stage_connector` | Directed edge between two stages of the same version |
| `flow_setting` | A setting: the version, the mode, and on or off in an environment |
| `flow_setting_audience` | Whom a setting is for, the whole environment or an audience, and from when each of them starts new runs with its version |
| `flow_publication` | History of the settings, with the state before and after |
| `flow_version_delivery` | Until when a version is delivered to SDKs |
| `agent_token` | What a person allows a coding agent |
| `audit_event` | Who changed what in Guardian, and who signed in. Nobody can change or remove an entry. Guardian itself removes old ones, by default after 365 days |

- Finalized versions and their stages can never be changed or deleted, on any path.
- Whether a stage is first, in the middle or last follows from the connectors and is not stored.
- Names of flows are labels and not unique. Stages of a finalized version have different names.
- A version has a random ID besides its number. SDKs and runs only use this one, so a restored database can never give an old run to another version.
- Runs, sessions, password links and open edits are not in PostgreSQL.

## D. People and access

- An account is an administrator or a member. Members see only the projects and flows they were added to. The higher level counts.
- The server decides every access. What someone cannot see is answered with 404, and what they cannot change with 403. For projects and flows, the answer names the level they need. [The concepts of the server](https://github.com/Prottay-Ray/guardian-server/blob/main/docs/concepts.md#access) have the full table.
- Only managers and administrators change what runs in Production and in other protected environments. Coding agents never do.
- **Only administrators assign a service to a project.** A flow can block requests of its services, so this decides who can do that. Members see only the services of their projects. Whoever sees a service also sees which flows use it, of all projects: their names, projects, environments and modes, and whom to ask. What is in these flows stays hidden.
- With single sign-on (OpenID Connect), the identity provider decides who signs in. Local passwords can then remain for emergencies.
- Passwords use Argon2id. Sessions are in Redis, end after 30 minutes without use and after 24 hours at the latest, and use CSRF protection and rate limits.
- Accounts are invited. With single sign-on, they can also be created at the first sign-in. The first administrator comes from the deployment configuration of an empty installation. The last active administrator cannot be removed.
- A password is set with a link that works once. An emailed link also needs a code. Email is optional: without it, administrators pass on the links.

**Allowed networks.** An installation can limit the addresses that may use the console, its API and the MCP server. This is optional and part of the deployment configuration, so that nobody can lock everyone out in the console. The networks of services are separate, and section K describes them.

- The address of a caller is the one that connected. A forwarded address counts only when it comes from a proxy that the configuration names as trusted.
- IPv4 and IPv6 work, single addresses and ranges. Health checks are not limited.

## E. Editing and publishing

- An open edit is kept in Redis for up to 24 hours and is saved to PostgreSQL only when somebody saves it as a draft or finalizes it. Nothing is lost silently: a conflict is always reported.
- Finalizing validates the complete flow. Publishing a version checks again what would harm now, such as a service that was switched off. A rule that is newer than the version does not prevent going back to it, unless the version would give runs of users away. A version that already runs is not checked again, so that it can always be set to *Monitor* or switched off in an emergency. `CONTEXT_ONLY` needs a version that carries context, because it would have no effect otherwise.
- Publishing creates or changes a setting. It never changes a version.
- Before publishing, the console says when another flow already checks the same request in this environment, and whom to ask. It only finds request matchers with the same text, because nobody can say in general whether two expressions fit the same request. Two flows for one request are allowed, but they block users who have a run of only one of them.
- Every environment has its own settings, so a version can enforce in staging and only monitor in Production.
- Outside protected environments, a setting can be limited to audiences. An SDK with such an audience uses that setting, all others the one for the whole environment.
- **A new version starts when every connected instance has it and can use it.** An instance is connected when it asked for its flows in the last 90 seconds. Until then the version waits, and new runs use the version before it. When all have both versions, they do not have to switch at the same moment, because each of them can check the runs of both. The first version of a flow checks nothing while it waits.
- When all have it already, for example when somebody goes back, or when no instance is connected, it starts at once. An instance that disappears is not waited for, and the console says so, because it may still serve users.
- After 5 minutes, the console names who is missing and why. The version goes on waiting, and somebody who may publish there can **start it anyway** or **cancel** it. After cancelling, the version from before goes on. If the services do not have that one any more, it waits like a new version. In an archived flow, no version starts. An instance without the version answers 503 for its runs in *Enforce* until it has loaded it.
- **A stricter mode begins together with the version, and a less strict one at once.** Without a new version, a mode and switching a flow on or off apply in each instance as soon as it has them, within 30 seconds. Waiting for each other would make the way out of a wrong flow slower.
- Going back means publishing an earlier version.

## F. Rules of a flow

**Structure.** Exactly one first stage and at least one last stage. Every stage lies on a path between them. Branches, merges and loops are allowed, and a connector from a stage to itself. But no connector leads to the first stage or away from a last one. A flow with one stage is not allowed. There are no parallel branches that wait for each other.

**First stage.** Only the first stage uses `INITIALIZE`. Every stage except the last ones has a storage policy and a TTL. A last stage has no TTL, and only a storage policy when it has to count exactly once.

**Storage policy.** Says where the whole run is kept after the stage, both its state and its context.

| Policy | The run is | What is certain |
|---|---|---|
| `CLIENT` | Only in an encrypted cookie. Nothing is stored in Redis, not even a lock | Nobody can skip a stage, or read, forge or change the run. But a browser can send an older cookie again until it expires, so a stage can be repeated |
| `SERVER` | In Redis. The cookie only refers to it | Also: every state is used once, repetitions are counted exactly, and two requests at the same time cannot both pass |

- **A stage counts exactly once when the run is in Redis before or after it.** So a payment is protected against repetition when its own stage, or the one before it, uses `SERVER`.
- No cryptography can stop somebody from sending an old cookie again. Only a store that remembers can. Critical steps therefore use `SERVER`.
- **An old cookie also brings back what was true then.** It has the old values of the context, such as an earlier price. It can take another branch than the one that was taken since. And it avoids `repeat_max` and `delay_min_ms` of a stage with `CLIENT`. Where one of these matters, use `SERVER` on the stage that sets the value, leads to the branches, or counts.
- **The last stage can also use `SERVER`.** Then its success leaves only a small marker in Redis, and the stage counts exactly once, although nothing was stored before. This is the way for a flow such as *create → pay*.
- Steps that anyone can call without signing in should use `CLIENT`. Then nobody can fill Redis by calling them.
- **A run stays in a cookie for 24 hours at most**, however many stages renew it, so an old or stolen cookie has a certain end. A stage with `CLIENT` can therefore have a TTL of at most 24 hours. Flows that wait longer use `SERVER`.
- **A stage that can find its run with a lookup cannot use `CLIENT`,** unless it is a last stage. The cookie would give the run of the user to whoever sends the request, such as a payment provider.
- A flow can mix both. There is no third policy.

**TTL.** The time until the next stage has to succeed. Each success starts the TTL of that stage. **A run ends at the latest 30 days after it started,** also when a stage or a loop would keep it longer. So old versions and forgotten runs are certain to disappear. What has to be remembered for longer belongs in the database of the application.

**Timing.** `delay_min_ms` and `delay_max_ms` are measured from the previous successful stage. For a run in Redis they are exact, on the clock of Redis. For a run in a cookie, 5 seconds are tolerated in favour of the user, because the clocks of instances differ. An earliest time of up to 5 seconds after a stage with `CLIENT` therefore has no effect, and guardian-server warns about it.

**Repetition.** Counts successful executions during one visit, and starts again after moving on. A stage can repeat only with a connector to itself. A run cannot leave before `repeat_min` or repeat beyond `repeat_max`. An empty maximum means no limit, and without a connector to itself it means once.

**How a run is found**

| Policy | Meaning |
|---|---|
| `INITIALIZE` | Starts a new run with the published version |
| `COOKIE_ONLY` | Needs a valid cookie |
| `IDENTIFIER_ONLY` | Looks the run up with values of the request |
| `COOKIE_OR_IDENTIFIER` | Uses the cookie, and looks up only when there is none. A cookie that is invalid or outdated is not replaced by a lookup |

The matcher answers *which stage is this request?* The lookup answers *which run does it belong to?*

**Enforcement mode**, set per environment:

| Mode | Checks | Blocks |
|---|---|---|
| `ENFORCE` | Yes | Yes |
| `MONITOR` | Yes | No, but reports |
| `CONTEXT_ONLY` | No | No. Only carries context |

**A run that broke the rules in `MONITOR` is blocked after the change to `ENFORCE`,** and so is every run that moved on in `CONTEXT_ONLY`, where nothing was checked. Otherwise somebody could pay too little before the change and confirm after it. These users have to start the flow again. Runs that followed the rules in `MONITOR` go on without noticing.

When a request belongs to several flows:

- An enforced flow that has a run for the request must allow it.
- An enforced flow without a run blocks the request, unless it **shares its requests** and another flow allows this one instead.
- Sharing is a choice of the version, and off by default. The other flow has to be enforced, belong to the same project, and have a run from before this request. A run that only starts with the request never counts, because everybody can start one.
- A flow in `MONITOR` or `CONTEXT_ONLY` never changes whether a request is blocked.

So nobody can weaken a flow from another project, and a flow without this choice is as strong as if it were alone. Two flows with the same path usually need no sharing: a request matcher that also looks at the body or a parameter tells their requests apart. A shared request is only as well protected as the weaker of the two flows, because a user can leave out the cookie of the other one.

**Other kinds of storage.** Version 1 has one of each kind. The rules of a flow, the values `CLIENT` and `SERVER`, the console and the contract with SDKs do not depend on cookies or Redis, so that others can be added. The console says *client-side* and *server-side*, and names the technology only where somebody has to set it up. It never shows the values of the API as they are.

## G. Expressions

Expressions are in [CEL](https://cel.dev), with the standard functions and macros. Server and SDK must use the same version and setup, now `dev.cel:cel` 0.16.0. An expression has at most 4,096 characters.

| Expression | Reads | Returns |
|---|---|---|
| `request_matcher` | `request` | Boolean. Required |
| `lookup_params` | `request` | Groups of values |
| `index_params` | `context` | Groups of values, after the stage |
| `request_validator` | `request`, `context` | Boolean |
| `response_validator` | `request`, `response`, `context` | Boolean |

```cel
// request_matcher
request.method == "POST" && request.path == "/payments"

// lookup_params
{"booking_user": [request.body.bookingId, request.body.userId],
 "payment": [request.body.paymentId]}

// index_params
{"booking_user": [context.bookingId, context.userId],
 "payment": [context.paymentId]}

// request_validator
request.body.bookingId == context.bookingId && request.body.amount == context.amount

// response_validator
response.statusCode >= 200 && response.statusCode < 300
```

- All values of a group must match. One matching group is enough.
- Groups that belong together agree in name, order, number and types. guardian-server checks the name and the number when a version is finalized. A difference in order or type only means that no run is found.
- An expression that fails never counts as success.
- **A request matcher has to fit every request that reaches the same code.** Guardian leaves a request alone that fits no stage. For a part of the path that changes, use `[^/]+`, which the console writes for `{}`. `[0-9]+` leaves a way around the flow, because [an application also reads other texts as a number](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/applications.md#a-part-of-a-path-that-changes), such as `0x7`.
- `request.path` is already decoded, without path parameters, repeated slashes and a slash at the end. Upper and lower case stay different.
- The pattern of `matches()` is a text in the expression itself, and never comes from the request. A pattern can take far more time than its length suggests.
- One evaluation has a limited amount of work, see section I.
- `body` is an empty map when a request has no body. Reading a body that is neither JSON nor a form is an error.
- The exact content of `request` and `response` is decision 6 of the SDK. The forms of the console rely on parts of it, which are marked there.

## H. Delivery to SDKs

Settings are small and change. Versions are large and never change. So an SDK asks for them separately:

- `GET /sdk/v1/flows` returns the setting of every flow that was published for the caller, and the IDs of the versions that its runs can still use. An SDK asks for it every 30 seconds, and usually hears that nothing changed. While a version waits that it can use, it asks every 3 to 5 seconds, for at most 5 minutes, and after each change it asks once more at once, so the server knows what it uses.
- `GET /sdk/v1/flow-versions?ids=…` returns these versions. An SDK loads each of them once.

A version is delivered when it has a stage in the calling service, and after new runs stopped using it for as long as its longest run can take, and one more day. The server calculates this from the times of the stages, with at most 30 days, which also counts for loops and stages without a limit of repetitions. The credential decides the environment. Requests are signed with HMAC-SHA256. [The API of the server](https://github.com/Prottay-Ray/guardian-server/blob/main/docs/api.md#sdk) describes the contract, and [the SDK](https://github.com/Prottay-Ray/guardian-java-sdk) explains how to use it.

- An SDK loads the configuration in the background, checks and compiles it, and replaces the old one as a whole.
- A run always uses the version it started with. The server names the version for new runs, and the one that waits. An SDK loads that one too, and says at once whether it can use it, but starts no run with it.
- The versions for new runs come first. Older ones are loaded in the background, and never while a request waits.
- When a refresh fails, the last valid configuration stays in use, and its age is visible.
- A version that the SDK cannot use affects only its own flow, and new runs go on with an older one that it can use. The settings of all flows still apply, so that a flow can always be switched off.
- Without any version that it can use, an enforced flow answers 503 for the requests of its stages in this service, because what `ENFORCE` cannot check does not pass. While an older version is used instead, only the stages of that one are known, so a stage that is new in the unusable version is not checked yet. To know its stages, an SDK reads the key, name, service and request matcher also from a version that it does not understand. They keep their meaning in all versions 1.x.
- A setting that the SDK cannot read also affects only its own flow. The last readable one stays in use. Without one, the flow is not enforced.
- The last valid configuration is also saved, in the runtime Redis when the application has one, in a file when its properties name one, or in both. An application can start from it while guardian-server is down or refuses its credential, and reports that loudly. Without any configuration, it does not start, unless its properties allow that. It never mixes up environments unnoticed: a new credential only finds a copy when all readable ones are from one environment, and different shared keys in each environment make sure of that.
- A version names the rules that an SDK must know to check it. An SDK that does not know one cannot use this version, instead of leaving out a check.
- Whoever runs a service can let its requests pass: a property of the application sets single flows to `MONITOR` for this service only, and the console shows it. Another one switches Guardian off in the application. It then reports nothing any more, so the console only shows that its instances are gone. Neither changes the flow for other services.
- Drafts are never delivered.

**What an SDK reports.** After a change and every few minutes, an SDK tells the server whether it has a Redis for runs, which versions it cannot use and why, which flows it only monitors by its own configuration, which stages fit no handler of the application, and which stages have received a request. A request only counts for a stage as long as its service and its request matcher stay the same, so a path that was just changed never looks as if it had been tried. It never sends values of requests, and no request waits for it. So the console can say when a flow protects nothing, for example because of a mistake in a path.

## I. A request in the SDK

1. **Match.** Compare the request with the stages of this service. A request that matches none passes at once. A request that is a stage in the version for new runs never passes unchecked, also when the user still has a run of an older version that does not know this stage. The only exception is a version that the SDK cannot use, see section H.
2. **Find the run**, through the cookie or a lookup. More than one possible run is an error and never a guess.
3. **Check and lock.** Check the state of the run, its expiry, owner, the connector, timing, repetition and the request check. A run in Redis is locked and read again before that. A run that moves to Redis is locked after it, so a request that is refused anyway writes nothing. When several flows apply, lock in a fixed order.
4. **Run the handler once**, also when several flows apply. It reads and writes the context through `FlowContext`.
5. **Check the response.** Only a successful stage moves the run on: keep only the context keys, choose the storage, set the expiry, update the indexes and raise the revision. A run in Redis is saved before the response with the new cookie is sent.
6. **At the last stage**, remove the cookie, and context and indexes from Redis. When a lookup found the run, the caller is not the browser, so its cookie stays until it expires and refers to nothing.

**Redis is used only when the run is in Redis before or after the stage, or when a lookup needs it.** Every other request works without it.

`ENFORCE` blocks when the state cannot be checked. A response check runs after the business logic and cannot undo it. Guardian does not promise that business logic runs exactly once, and the documentation has to say so.

### Failures and load

| What happens | Effect on the application |
|---|---|
| guardian-server is down or slow | None. No request waits for it, and the last configuration stays in use |
| Redis is down | Only stages that use it are affected. `ENFORCE` answers 503 for them. Everything else continues, also flows with only `CLIENT` |
| Redis is slow | Short time limits. After repeated failures, Guardian stops asking for a moment, so that requests do not pile up |
| Guardian itself has a defect, or a library does not fit | Before the flows are asked, the request passes in every mode, and is logged and counted. Nothing that the client sends can cause this. While a flow is asked, or once the request is known to belong to one, `ENFORCE` answers 503 and the other modes let it pass. After the handler, the response of the application is always sent |
| Somebody sends a request that is expensive to check | An expression can read only a limited amount of text, and then counts as failed. The limit is a count and not a time, so the same request always gets the same answer |
| The cookies of a user get too large | Guardian does not set a cookie that would bring the headers near the limit of the web server. The flow has to be started again, and the application stays reachable |
| Somebody starts very many runs | With `CLIENT`, nothing is stored. With `SERVER`, a run is stored only after the handler of the application succeeded, its size is limited, and it always expires |
| A flow blocks real users | Switching it off or to `MONITOR` in the console takes effect with the next refresh, also for runs in progress |

## J. Runtime state

[Runs in Redis](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/redis.md) of the SDK has the names of the keys.

**A run** has these values. With `CLIENT` they are in the cookie. With `SERVER` they are in Redis under the ID of the run, and the cookie only refers to them, with the ID of the run and its version. Both kinds of cookie also name the flow, the environment and the audience.

| Field | Meaning |
|---|---|
| `run_id` | Random with at least 128 bits, so it cannot be guessed |
| `flow_version_id` | Random ID of the version, never changes |
| `current_stage_id`, `current_stage_count` | Last successful stage, and how often in this visit |
| `revision` | Only in Redis. Rises with every success, and is checked when a run is saved. The cookie does not have it, because a webhook can move the run on without the browser |
| `visit` | How often the run moved from the cookie to Redis |
| `deviated` | Whether the run broke a rule in `MONITOR` or moved on in `CONTEXT_ONLY`. Such a run does not go on in `ENFORCE` |
| `subject_id` | Owner, when the application provides one |
| `started_at`, `last_transition_at`, `expires_at`, and with `CLIENT` the time since when the run is in the cookie | From the clock of Redis with `SERVER`, and of the instance with `CLIENT`. Clocks have to be synchronised, and small differences are tolerated |
| `context` | Values of the application |

**Every key of a run in Redis expires.** Only the saved configuration stays, one for each service and audience, so that an application can start from it after a long outage. A context in Redis has a size limit, 16 KB by default.

**Lock** of a run: a random owner, for 30 seconds with renewal. The owner is checked when saving and releasing.

**Against old cookies.** An old cookie must not bring a run back into Redis, because a stage could then count twice. Comparing revisions is not enough: an old cookie that repeats a `CLIENT` stage raises its own revision. So Guardian counts the visits to Redis, and every stay in the cookie has a fixed end.

- The **visit number** starts at 0, or at 1 for a run that starts in Redis, and rises each time the run moves from the cookie to Redis. A cookie has the number from when it was written.
- A **stay in the cookie** begins when the run starts with `CLIENT` or moves from Redis to the cookie. Its end is fixed at that moment, and no stage moves it: the longest way through the `CLIENT` stages that follow, added up from their TTLs, and 24 hours at most. A loop counts as 24 hours.
- The **marker** is a small entry in Redis with only the run ID and the visit number. It is written when the run enters Redis, and stays until the stay in the cookie before it, the run, and the stay after it have ended.
- A run may enter Redis only when its stay in the cookie has not ended on the clock of Redis, and when the marker has the same visit number as the cookie. No marker counts as 0.

All copies of a cookie from one stay have the same number and the same end. The first one that enters Redis raises the number, so no other one can follow. Only a flow that uses both `CLIENT` and `SERVER` has markers. A flow with only `CLIENT` never writes anything.

This holds as long as Redis does not lose data. After a loss, old cookies work again until their stay ends. The runtime Redis therefore needs persistence, a replica and the policy `noeviction`.

### Cookie

One cookie for each flow, such as `__Host-guardian-{flow_id}`: `Secure`, `HttpOnly`, `SameSite=Lax`, `Path=/`, without a domain, and with an expiry. A run in the cookie gives its own. A reference to Redis stays as long as the run can take through the `SERVER` stages that follow, because a webhook can move the run on without the browser. A browser sends it only to one host, so all services of a flow have to be reachable under the same host name. An application can choose a domain instead, for services on several subdomains. Every subdomain can then set such a cookie. Starting a flow again replaces its run. Parallel responses of different flows cannot overwrite each other.

Because the cookie can be the only place of a run, its protection has to be as strong as today's standards allow:

- **Authenticated encryption** as JWE from a maintained library, never cryptography of our own. The SDK fixes the algorithm and never takes it from the cookie. Nothing in a cookie is interpreted before it is verified.
- **Keys** have 256 random bits and come from the deployment configuration. A key that is missing, has the wrong length or is not random stops the start of the application, for example one that repeats bytes, counts, or is readable text. They are not the secret of a service, and all services of a flow share them.
- **One key for one purpose.** The keys for cookies and for indexes are derived with HKDF from the configured one, separately for each purpose, environment and audience. A cookie from another environment, audience or flow is worthless.
- **No limit that wears a key out.** AES-GCM with random nonces must not be used for more than 2³² messages with one key. The SDK uses `A256CBC-HS512`, which has no such limit in practice.
- **Rotation without interruption.** A key has an ID. A new key is first accepted everywhere and then used. Old keys are accepted until their cookies have expired.
- **No hints.** A cookie that is changed, expired or from elsewhere gets the same answer. The reason is only in the log, without the content. There is one exception, so that nobody pays twice: whoever sends an older state of their own run, which has certainly moved on in Redis, learns that the step may already be done.
- **The owner of a run**, when the application provides one, is part of the encrypted content. A stolen cookie does not work for another user.

A cookie has at most 3,800 encoded bytes, and all cookies of Guardian together 4,096 by default. Web servers often refuse a request whose headers have more than 8 KB, and then the user cannot reach the application at all. Guardian therefore looks at the headers of the current request, and never sets a cookie that would bring the next one near that limit. It first removes the cookies of other flows, the largest first. A value that does not fit fails in `ENFORCE` when the application stores it, with a clear error. In `MONITOR` and `CONTEXT_ONLY` it is left out, with an error in the log, because these modes never break an application. It is never cut off, and never moves to Redis on its own.

### Index

For a lookup, Redis has the IDs of the runs that belong to a value, for each version and lookup.

- The hash is an HMAC over the values in a fixed form with types, so that no business value is readable in Redis.
- Written after a successful stage with `SERVER` storage, from the context that is kept. Entries that no longer apply are removed.
- A match is not proof of who the caller is. The run is checked again.

### Changing the storage

| Storage before → after | What happens |
|---|---|
| `CLIENT` → `CLIENT` | A new cookie. Redis is not used |
| `CLIENT` → `SERVER` | The run moves to Redis, if the rules against old cookies allow it. The cookie keeps a reference |
| `SERVER` → `SERVER` | Run and indexes are updated |
| `SERVER` → `CLIENT` | The run moves to the cookie. Only the marker stays. When this one response is lost, the run is lost too, so a run should stay in Redis after a critical stage |
| `CLIENT` → last stage | The cookie is removed. Redis is not used, except for the marker of a last stage with `SERVER` |
| `SERVER` → last stage | Run, indexes and cookie are removed. Only the marker stays, when the flow needs one |

**Example**

| Stage | Finds its run by | Storage after | TTL | Index and lookup |
|---|---|---|---|---|
| Create booking | `INITIALIZE` | `CLIENT` | 5 min | |
| Initiate payment | `COOKIE_ONLY` | `SERVER` | 15 min | Index `booking_user` |
| Process payment | `IDENTIFIER_ONLY` | `SERVER` | 30 min | Lookup `booking_user`, index `payment` |
| Verify payment | `IDENTIFIER_ONLY` | `SERVER` | 5 min | Lookup `payment` |
| Complete booking | `COOKIE_ONLY` | | | |

*Process payment* can be a webhook, which has no cookie. The run stays in Redis afterwards, so the browser continues with the reference that it already has.

A payment page often sends the browser back with a `POST` from its own site. Browsers leave out a cookie with `SameSite=Lax` then. Such a stage finds the run by lookup, or the application answers with a redirect to a `GET`, which is the stage.

## K. Credentials of services

- An administrator creates a secret of 256 random bits per service and environment, after confirming their password. It is shown once.
- The server stores it encrypted with the master key, because an HMAC needs the original. It never returns or logs it again.
- Every request has a timestamp and a nonce that works once. While the Redis of guardian-server is down, the nonce cannot be checked. Then only requests that read are answered, so that applications can start. Whoever repeats one gets what they could already read, and only until the timestamp is too old. All others are refused.
- A service can have allowed networks in each environment. A request from another address is refused, also with a valid signature. They belong to the service and the environment and not to a credential, so a rotation keeps them.
- The address of a caller is the one that connected. Behind a proxy it is the one in `X-Forwarded-For`, but only when the deployment names this proxy as trusted.
- After a rotation, the old secret works for the grace period of the service. Revoking takes effect at once.

## L. What tests must cover

- **Schema:** connectors within one version, one identifier and validator per stage, finalized versions that no path can change.
- **Editing:** expiry, conflicts, repeated saves, version numbers, publishing any finalized version.
- **Allowed networks:** IPv4 and IPv6, a forged forwarded address, a trusted proxy, a rotation, and an empty list.
- **Access:** every level on every endpoint, the last administrator, links that expired, were replaced or used, sessions after a change.
- **Credentials:** rotation, revocation, a changed body, a repeated nonce.
- **Flow rules:** unmatched requests, branches, merges, loops, timing, repetition, missing and ambiguous runs, an old version, failing expressions, a finished run.
- **Client storage:** a flow with only `CLIENT` works without Redis, and never sends it a command. A cookie that is changed in any byte, from another flow, environment or audience, with an old, unknown or wrong key, or with another algorithm.
- **Load:** many started runs, a context that is too large, Redis that is slow or gone, and applications that keep answering during all of it.
- **Old cookies:** a search through many random flows and orders of requests, with repeated cookies, expired runs, slow handlers and clocks that differ, in which no stage next to Redis counts twice.
- **Runtime:** all changes between `CLIENT` and `SERVER`, separate contexts, groups of lookups, cleaned-up indexes, requests at the same time, a lost lock, Redis failing at every step. The handler runs once per request.
- **Privacy:** no context, cookie, token, password or secret in a log, metric or error.

## M. Not in version 1

Access for automation, groups of people, web frameworks other than Spring MVC, stages that are not HTTP requests, parallel branches that wait for each other, Redis Cluster, API keys for SDKs, several organisations in one installation, roles that customers define, code inside flows, and a permanent history of runs.
