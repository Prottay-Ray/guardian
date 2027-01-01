# Architecture

This page is for people who decide whether to run Guardian, and who have to operate or review it. The [specification](specification.md) has the exact rules.

## In one picture

```mermaid
flowchart LR
    people["People<br/>in the browser"] --> console["guardian-console"]
    console --> server["guardian-server"]
    server --> postgres[("PostgreSQL<br/>flows, access, history")]
    server --> redis[("Redis of the server<br/>sessions, open edits")]

    users["Users of your<br/>applications"] --> services
    subgraph services["Your services"]
        sdk["Guardian SDK<br/>inside each service"]
    end
    sdk -. "every 30 seconds,<br/>in the background" .-> server
    sdk --> runs[("Redis for runs<br/>only for server-side storage")]
```

| Part | Job | When you need it |
|---|---|---|
| **guardian-console** | People build flows, publish them and manage access in the browser. Static files behind nginx | To change something |
| **guardian-server** | Checks and stores flows, and delivers them to the services | To change something, and to start new instances |
| **SDK** | Checks every request inside your service, before your code sees it | For every request |
| **Redis for runs** | Keeps the runs of critical stages | Only for stages with server-side storage |

**No request of your users ever waits for guardian-server.** The SDK has the flows in memory and decides by itself. It asks for changes in the background.

## What happens when something fails

| What fails | Your users | People who work with Guardian |
|---|---|---|
| guardian-server or PostgreSQL | Notice nothing. Every running service goes on with the flows that it has, without a time limit | Cannot sign in, change or publish anything |
| guardian-server or PostgreSQL, while an instance of a service starts | Notice nothing. The instance starts with [saved flows](production.md#saved-flows). **Without them, it does not start** | |
| The Redis of the server | Notice nothing. New instances of services also start, because they still get their flows | Cannot sign in. If its data is lost, they sign in again, and edits that were not saved as a draft are gone |
| The Redis for runs | Stages with server-side storage are answered with 503 in the mode *Enforce*. All other requests go on as before | Notice nothing |
| The Redis for runs loses its data | Have to start flows again that were in Redis. For at most 24 hours, an old cookie can repeat a stage | Notice nothing |
| guardian-console | Notice nothing | Cannot open the console. The API still works |

An emergency exit exists at every level: a flow can be switched to *Monitor* or off in the console, which reaches all services within 30 seconds, and `guardian.enabled=false` switches the SDK of one service off without guardian-server, after a restart. [Operate Guardian](operations.md#when-you-cannot-change-the-flow) says what this means for the other services of a flow.

## Where data is

| Data | Where | Protection |
|---|---|---|
| Flows, versions, settings, access, history, audit log | PostgreSQL | Finalized versions and the history cannot be changed, also not by a bug in the server |
| Passwords | PostgreSQL | Only as a hash |
| Secrets of services | PostgreSQL | Encrypted with the master key, which is only in the configuration of guardian-server |
| Sessions, open edits, password links, connected instances | Redis of the server | Can be lost without lasting harm |
| Runs of your users with client-side storage | Only in the cookie of the user | Encrypted and signed with the shared key of your services |
| Runs of your users with server-side storage | Redis for runs | Encrypted with the same key |

**guardian-server never sees requests, runs or values of your users.** It has no access to the Redis for runs, and never gets the shared key. Services send it only their name, address, version, which settings they have, and whether these work there.

## Who has to trust whom

| Connection | How it is protected |
|---|---|
| Browser → console and server | HTTPS from your load balancer. Session cookie, protection against forged requests, rate limits, and optionally only from [allowed networks](https://github.com/Prottay-Ray/guardian-server/blob/main/docs/configuration.md#allowed-networks) |
| Service → server | Every request is signed with the secret of the service for this environment, and works once. Optionally only from allowed networks. Answers are not signed, so use HTTPS |
| Service → Redis for runs | TLS and a Redis user who can only reach the keys of Guardian |
| Coding agent → server | A token that expires, only works at `/mcp`, and can never change Production. Off by default |

What somebody can do who has taken over one part:

| Taken over | Can | Cannot |
|---|---|---|
| The browser of a user | Repeat a stage with client-side storage while the run lasts | Skip a stage, read or change values, use the run in another flow or environment |
| The secret of one service | Read the flows of this service in this environment | Change anything, or read runs |
| The Redis for runs | Delete runs, or bring back an older state of one | Read or change what is in them |
| One of your services | Everything that the shared key protects: read and forge runs of its environment | Reach another environment, or change a flow |
| guardian-server | Change flows, and so switch off their protection | Read runs or values of your users |

## Limits to know before you decide

- **Java only:** Spring Boot 3.5 and 4 with Servlets. There is no SDK for WebFlux or other languages.
- **One organisation for each installation.** Projects separate teams, not customers.
- **Redis Cluster does not work** for the runs. A single Redis with a replica and Sentinel does.
- **All services of a flow need the same host name** in the browser, or a shared parent domain.
- **Guardian counts requests, not effects.** When a service crashes after it charged a card and before the run was saved, the user can send the request again. Keep using idempotency keys for calls to other systems.
- **A run lasts 30 days at most.**
