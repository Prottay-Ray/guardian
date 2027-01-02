# Rules of a flow

What a flow can look like. The editor tells you about all of these, so you only need this page to look something up, or to write [flow files](flow-file.md) yourself.

## Stages and connectors

- A flow has exactly one first stage, and at least one last stage.
- Every stage is on a way from the first one to a last one. Branches, and branches that meet again, are allowed.
- A stage can have a connector to itself, and then it can [repeat](#repetition). The first and a last stage cannot.
- There are no parallel branches that wait for each other.
- Only the first stage starts a run. Every other one finds it, [with the cookie or with a lookup](#how-a-stage-finds-its-run).

## How a stage finds its run

| In the console | In a flow file | Meaning |
|---|---|---|
| Starts a new run | `INITIALIZE` | Only the first stage |
| Sent by the client | `COOKIE_ONLY` | The cookie of the user is needed |
| Found by lookup | `IDENTIFIER_ONLY` | Values of the request lead to the run. For callers such as a webhook |
| Sent by the client, otherwise found by lookup | `COOKIE_OR_IDENTIFIER` | A lookup only when there is no cookie. One that is invalid or outdated is not replaced |

A lookup needs server-side storage at the stages before, and [groups of values](expressions.md#groups-of-a-lookup) on both sides.

## Time

- **Each success starts the time of that stage.** The next one has to succeed within it.
- **Earliest** and **Latest** count from the previous successful stage.
- A run ends after 30 days at the latest.

## Names of stages

Two stages of a version cannot have the same name, because logs, metrics and tests use it to say which stage they mean. Upper and lower case and spaces at the ends make no difference. The error is `DUPLICATE_NAME`. A draft can still be saved.

## Repetition

A stage repeats when it has a connector to itself. `repeatMax` limits how often, and `null` means any number of times. For every other stage, `null` or leaving `repeatMax` out means once, and the answer then contains 1.

## Storage

`storagePolicy` says where the whole run is kept after a stage. The console and all messages for people have words for the values:

| Value | In words | Keeps the run |
|---|---|---|
| `CLIENT` | Client-side storage | At the client of the user, encrypted. Today that is a cookie |
| `SERVER` | Server-side storage | In a store of the protected services, never in Guardian. Today that is their Redis |

- With `CLIENT`, a client can send an older state again, so a stage can be repeated. A stage counts exactly once with `SERVER` at it or at the stage before it.
- The last stage keeps no run, so it needs no storage policy. With `SERVER`, its success leaves a small marker in the store, and the stage counts exactly once although nothing was stored before. That is the way for *create → pay*. A TTL, values to keep or `CLIENT` there is an error.
- With `CLIENT`, the TTL is at most 24 hours. Longer waits need `SERVER`, and so do index parameters.
- **A run ends at the latest 30 days after it started**, whatever its stages say. A TTL or a maximum delay above 30 days is an error. Guardian guards sequences of requests, so what has to be remembered for longer belongs in the database of the application.
- **The earliest and the latest time are exact after a `SERVER` stage**, because a run in the store only knows one clock. After a `CLIENT` stage, a request can come up to 5 seconds too early or too late, because the clocks of the instances can differ. So an earliest time of up to 5 seconds has no effect there, and gets the warning `INVALID_TIMING`. The end of a run has the 5 seconds with both.
- A `CLIENT` stage with a maximum of more than one repetition gets the warning `INEXACT_REPETITION`, because only `SERVER` counts exactly.
- A `CLIENT` stage that leads to several others, of which some use `SERVER` and some do not, gets the warning `INEXACT_BRANCH`. With an older state, somebody can take more than one of them. When all of them use `SERVER`, only one can be taken.
- A `CLIENT` stage that can find its run with a lookup is the error `COOKIE_AFTER_LOOKUP`. Client-side storage would give the run of a user to whoever sends the request, so no SDK uses such a version.
- A first stage that uses `SERVER` gets the warning `SERVER_STORAGE_AT_START`. Everyone who can send that request writes to the store, and many requests can fill it. Use `CLIENT` for the stages before a user is known, and `SERVER` from the first critical one on.

## Requests that several flows have

A request can be a stage of several flows, and then each of them checks it. An enforced flow without a run for the request blocks it, also when another flow has one. That is safe, but wrong for flows that share a page, such as one payment page for hotels and tours.

A version with `sharesRequests` gives way: without a run for a request, it does not block when another enforced flow of the **same project** allows the request with a run from before it. A flow that has a run always checks it, and when no flow has one, the request is blocked. Set it in every flow that shares the request. It is off when it is missing.

The check before publishing warns with `REQUEST_IN_OTHER_FLOW` when another flow already checks a request in this environment, for at least one of the same audiences. Nothing stops anybody, because it can be meant.

- `stageKey` names the stage, and `otherFlow` the other flow with its project, its mode and up to three Managers to ask. Everybody who sees the service sees this, also when they cannot open the flow. For somebody who does not see the service, `otherFlow` is null, and there is one warning however many flows there are.
- **Only equal matchers of the same service are found.** Two expressions that are written differently can fit the same request, and nobody is warned then.
- There is no warning when both versions have `sharesRequests` and their flows are in the same project, or when one of the two settings has the mode `CONTEXT_ONLY`.
