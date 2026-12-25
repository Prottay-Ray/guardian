# Guardian: specification

This document says what Guardian is and which rules it follows. It covers the whole product. Some parts are not built yet, and [status.md](status.md) says which.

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
- Context is kept in an encrypted cookie (`CLIENT`) or in Redis (`SERVER`). Each stage chooses.
- A run can be found again without a cookie, through values of the request. This is for callers such as payment webhooks.
- State is protected against tampering and replay.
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

## B. Architecture

| Part | Responsibility | Talks to |
|---|---|---|
| `guardian-server` | Flows, versions, validation, publishing, accounts, credentials, delivery of the configuration to SDKs | PostgreSQL, its own Redis, SMTP (optional) |
| `guardian-console` | Interface for all of it | `guardian-server` only |
| `guardian-core` | Configuration, expressions, flow rules, cookie and storage contracts. No Spring and no Servlet API | |
| `guardian-spring-boot-starter` | Filter, Redis storage, auto-configuration, `FlowContext`. The only dependency an application adds | `guardian-server` in the background, runtime Redis |
| `guardian` | Documentation, deployment and examples | |

- PostgreSQL is the truth for the configuration.
- The Redis of the server holds sessions, password links, open edits, rate limits and nonces.
- The runtime Redis holds runs, locks and indexes. All services of a flow share it. It should be separate from the Redis of the server.
- An installation belongs to one organisation. It must not need a domain or service that belongs to the Guardian project.

## C. Data model

The migrations in `guardian-server/src/main/resources/db/migration` define the schema.

| Entity | Purpose |
|---|---|
| `app_user` | Account with the role `ADMIN` or `MEMBER`. The email address identifies it and never changes. `authentication_version` ends sessions after changes that matter for security |
| `environment` | Development and Production exist once. Staging environments can be added |
| `service` | A backend application, with a unique name that never changes |
| `service_credential` | Secret of a service for one environment. One is active per type; older ones can retire over a grace period |
| `project`, `project_service` | A project, and the services that its flows may use |
| `project_member`, `flow_member` | The access of a person to a project or a single flow: `VIEWER`, `EDITOR` or `MANAGER` |
| `flow` | Identity of a flow across its versions, in one project. `ACTIVE` or `ARCHIVED` |
| `flow_version` | Numbered version, `DRAFT` or `FINALIZED`. Says whether context is carried |
| `stage` | Belongs to one version and one service. `stage_key` stays the same across versions. Storage policy, TTL and whitelist describe the state **after** the stage |
| `stage_identifier` | Which request is this stage, and how its run is found |
| `stage_validator` | Timing, repetition, and checks of the request and the response |
| `stage_connector` | Directed edge between two stages of the same version |
| `flow_environment` | A setting: the version, mode, audiences, and on or off in an environment |
| `flow_publication` | History of the settings, with the state before and after |

- Finalized versions and their stages can never be changed or deleted, on any path.
- Whether a stage is first, in the middle or last follows from the connectors and is not stored.
- Names of flows and stages are labels and not unique.
- Runs, sessions, password links and open edits are not in PostgreSQL.

## D. People and access

- An account is an administrator or a member. Members see only the projects and flows they were added to. The higher level counts.
- The server decides every access. What someone cannot see is answered with 404, and what they cannot change with 403 and the level they need. The README of the server has the full table.
- Only managers and administrators change what runs in Production.
- Passwords use Argon2id. Sessions are in Redis, end after 30 minutes without use and after 24 hours at the latest, and use CSRF protection and rate limits.
- Accounts are invited. The first administrator comes from the deployment configuration of an empty installation. The last active administrator cannot be removed.
- A password is set with a link that works once. An emailed link also needs a code. Email is optional: without it, administrators pass on the links.

## E. Editing and publishing

- An open edit is kept in Redis for up to 24 hours and is saved to PostgreSQL only as a draft. Nothing is lost silently: a conflict is always reported.
- Finalizing validates the complete flow. Publishing a version does so again. A version that already runs is not checked again, so that its mode can always be lowered in an emergency.
- Publishing creates or changes a setting. It never changes a version.
- Every environment has its own settings, so a version can enforce in staging and only monitor in Production.
- Outside Production, a setting can be limited to audiences. An SDK with such an audience uses that setting, all others the one for the whole environment.
- Going back means publishing an earlier version.

## F. Rules of a flow

**Structure.** Exactly one first stage and at least one last stage. Every stage lies on a path between them. Branches, merges, loops and a connector from a stage to itself are allowed. A flow with one stage is not. There are no parallel branches that wait for each other.

**First stage.** Only the first stage uses `INITIALIZE`. Every stage except the last ones has a storage policy and a TTL.

**TTL.** The time until the next stage has to succeed. Each success starts the TTL of that stage. There is no limit for the whole flow.

**Timing.** `delay_min_ms` and `delay_max_ms` are measured from the previous successful stage.

**Repetition.** Counts successful executions during one visit, and starts again after moving on. A stage can repeat only with a connector to itself. A run cannot leave before `repeat_min` or repeat beyond `repeat_max`. An empty maximum means no limit.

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
| `DISABLED` | No | No. Only carries context |

When a request belongs to several flows:

- An enforced flow that has a run for the request must allow it.
- An enforced flow without a run is skipped when another enforced flow has one. When none has, the request is blocked.
- A flow in `MONITOR` or `DISABLED` never changes whether a request is blocked.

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
- Groups that belong together agree in name, order, number and types.
- An expression that fails never counts as success.
- `body` is an empty map when a request has no body. Reading a body that is neither JSON nor a form is an error.
- The exact content of `request` and `response` is decision 6 of the SDK. The forms of the console rely on parts of it, which are marked there.

## H. Delivery to SDKs

`GET /sdk/v1/flow-versions` returns every version that was ever published for the caller and has a stage in the calling service. The credential decides the environment. Requests are signed with HMAC-SHA256. The README of the server describes the contract, and the README of the SDK explains how to use it.

- An SDK loads the configuration in the background, checks and compiles it, and replaces the old one as a whole.
- A run always uses the version it started with. New runs use the published one.
- When a refresh fails, the last valid configuration stays in use, and its age is visible.
- A version that the SDK cannot use affects only its own flow. The settings of all flows still apply, so that a flow can always be switched off.
- The last valid configuration is also kept in the runtime Redis. An application can start from it while guardian-server is down. Without any configuration, it does not start.
- Drafts are never delivered.

## I. A request in the SDK

1. **Match.** Compare the request with the stages of this service. A request that matches none passes at once, without Redis.
2. **Find the run**, through the cookie or a lookup. More than one possible run is an error and never a guess.
3. **Lock** the run and read it again. Check its state, expiry, owner, revision, the connector, timing, repetition and the request check. When several flows apply, lock in a fixed order.
4. **Run the handler once**, also when several flows apply. It reads and writes the context through `FlowContext`.
5. **Check the response.** Only a successful stage moves the run on: apply the whitelist, choose the storage, set the expiry, update the indexes and raise the revision. Save the run before the response with the new cookie is sent.
6. **At the last stage**, remove context, indexes and cookie entry, and keep a marker so that the run cannot be continued.

`ENFORCE` blocks when the state cannot be checked. A response check runs after the business logic and cannot undo it. Guardian does not promise that business logic runs exactly once, and the documentation has to say so.

## J. Runtime state

These are starting points. The decisions of the SDK may change names and details, such as the prefix for the environment and the audience.

**Run** in Redis, `FLOW:RUN:{run_id}`. The ID is random and cannot be guessed.

| Field | Meaning |
|---|---|
| `flow_version_id` | Version, never changes |
| `current_stage_id`, `current_stage_count` | Last successful stage, and how often in this visit |
| `revision` | Rises with every success |
| `status` | `ACTIVE`, `COMPLETED` or `ABORTED` |
| `subject_id` | Owner, when the application provides one |
| `started_at`, `last_transition_at`, `expires_at` | Times from the clock of Redis |
| `context_storage_policy`, `context` | Where the context is, and its content for `SERVER` |
| `index_keys` | Indexes to clean up later |

**Lock**, `FLOW:LOCK:{run_id}`: a random owner, for 30 seconds with renewal. The owner is checked when saving and releasing.

**Cookie**, `__Host-flow-state`: `Secure`, `HttpOnly`, `SameSite=Lax`, `Path=/`, without a domain. Encrypted as JWE with `dir` and `A256GCM`, with a key ID for rotation.
- One cookie holds all runs of a browser by run ID, each with its flow, version, revision, expiry and, for `CLIENT`, its context.
- Values of different flows are never mixed. Updating one run keeps the others.
- Redis decides whether a run is valid. An outdated revision is rejected.
- The limit is about 3,800 encoded bytes. Context is never cut off silently.
- Its keys are not the secret of a service, and all services of a flow share them.

**Index**, `FLOW:IDX:{flow_version_id}:{group}:{hash}`: a sorted set of run IDs by expiry.
- The hash is an HMAC over the values in a fixed form with types, with a key of its own, so that no business value is readable in Redis.
- Written after a successful stage with `SERVER` storage, from the context after the whitelist. Entries that no longer apply are removed.
- A match is not proof of who the caller is. The run is checked again.

| Storage before → after | What happens |
|---|---|
| `CLIENT` → `CLIENT` | New cookie, new state in Redis |
| `CLIENT` → `SERVER` | Context and indexes go to Redis, the cookie keeps a reference |
| `SERVER` → `SERVER` | Context, indexes and expiry are updated |
| `SERVER` → `CLIENT` | Context goes to the cookie, context and indexes leave Redis |
| Any → last stage | Only the marker stays |

**Example**

| Stage | Finds its run by | Storage after | TTL | Index and lookup |
|---|---|---|---|---|
| Create booking | `INITIALIZE` | `CLIENT` | 5 min | |
| Initiate payment | `COOKIE_ONLY` | `SERVER` | 15 min | Index `booking_user` |
| Process payment | `IDENTIFIER_ONLY` | `SERVER` | 30 min | Lookup `booking_user`, index `payment` |
| Verify payment | `IDENTIFIER_ONLY` | `CLIENT` | 5 min | Lookup `payment` |
| Complete booking | `COOKIE_ONLY` | | | |

The caller of *Verify payment* has to be the browser, because a webhook cannot give a cookie to it.

## K. Credentials of services

- An administrator creates a secret of 256 random bits per service and environment, after confirming their password. It is shown once.
- The server stores it encrypted with the master key, because an HMAC needs the original. It never returns or logs it again.
- Every request has a timestamp and a nonce that works once. When the nonce cannot be checked, the request is refused.
- After a rotation, the old secret works for the grace period of the service. Revoking takes effect at once.

## L. What tests must cover

- **Schema:** connectors within one version, one identifier and validator per stage, finalized versions that no path can change.
- **Editing:** expiry, conflicts, repeated saves, version numbers, publishing any finalized version.
- **Access:** every level on every endpoint, the last administrator, links that expired, were replaced or used, sessions after a change.
- **Credentials:** rotation, revocation, a changed body, a repeated nonce.
- **Flow rules:** unmatched requests, branches, merges, loops, timing, repetition, missing and ambiguous runs, an old version, failing expressions, a finished run.
- **Runtime:** all changes between `CLIENT` and `SERVER`, a changed or outdated cookie, its size, separate contexts, groups of lookups, cleaned-up indexes, requests at the same time, a lost lock, Redis failing at every step. The handler runs once per request.
- **Privacy:** no context, cookie, token, password or secret in a log, metric or error.

## M. Not in version 1

Web frameworks other than Spring MVC, stages that are not HTTP requests, parallel branches that wait for each other, Redis Cluster, several cookies, API keys for SDKs, several organisations in one installation, roles that customers define, code inside flows, and a permanent history of runs.
