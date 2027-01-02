# The API for SDKs

How an SDK loads its flows from guardian-server. You only need this page to write an SDK for another language, or to look into the traffic between a service and guardian-server.

## SDK

| Request | Returns |
|---|---|
| `GET /sdk/v1/flows` | The settings of all flows for the caller. They are small, so an SDK asks for them again and again |
| `GET /sdk/v1/flow-versions?ids=<id>,<id>` | Up to 100 versions with their stages. A version never changes, so an SDK asks for each one once. Stages of other services come without the expressions that only their own service evaluates |
| `POST /sdk/v1/instance-state` | Nothing. The SDK reports [what works in the instance](api.md#connected-instances) |

- The credential decides the environment. Versions that were only published elsewhere are never returned.
- 429 `SERVER_BUSY` means that too many requests are waiting. Send the request again after the time in `Retry-After`.
- `X-Audience-ID` is optional. With it, the setting of this audience applies when it has its own.
- Each flow has `enabled`, `enforcementMode` and `publishedVersionId`. A flow without a setting for the caller is not returned, and neither is one that the calling service has no stage in.
- New runs use `publishedVersionId`. When it is null, the first version of the flow still waits: the flow does not run, and nothing is checked, whatever `enabled` and `enforcementMode` say.
- `nextVersionId` [waits](api.md#a-version-that-waits) for all instances. Load it like the others, but never start a run with it. It becomes the `publishedVersionId` of a later answer.
- An instance that cannot use `publishedVersionId` uses `previousVersionId` for new runs, and has no version when that is null.
- `enforcementMode` is the mode that applies now. While a version waits, it is the less strict one of both.
- So a version starts soon, ask for `/flows` again with the `ETag` as soon as all versions are loaded, and send the report. Name every version there that you have or tried to load, first those in `nextVersionId`. Then going back to one of the others does not have to wait.
- IDs of versions are random UUIDs, because the numbers of a database start again when it is restored, and an old run must never belong to another version. Stages are named by `stageKey`, which is unique in a version.
- `requires` of a version names the rules that an SDK has to know to check it. It is empty for everything in 1.0. An SDK that does not know one cannot use the version, and says which rule it is.
- `stageKey`, `name`, `serviceName` and `requestMatcher` of a stage keep their meaning in all versions 1.x, whatever `requires` says. So an SDK can read them also in a version that it cannot use. It then knows which requests the version is about, and answers exactly these with 503 in `ENFORCE` when it has no older version. Otherwise it would have to let them through unchecked, or stop the whole application.
- A new mode or a new kind of setting only comes in 1.x when an older SDK can ignore it safely, because an SDK learns about it without having been updated.
- Requests with `GET` are answered [while Redis is down](../operate/databases.md#when-postgresql-or-redis-is-down). The report then gets 503, and the next one is sent as usual.
- `versionIds` are the versions with a stage in the calling service that a run can still use. A version that was replaced stays for as long as its longest run can last, and a day more.
- Send the `ETag` of `/flows` back as `If-None-Match` to get 304 when nothing changed. It is a weak one, `W/"<snapshotId>"`.
- Send `Accept-Encoding: gzip`. Answers above 2 KB are then compressed and have `Content-Encoding: gzip`. Limit the size of what you unpack.
- `If-None-Match` also tells people which instances have a change. So only send the `ETag` of settings that the instance uses, with all of their versions loaded.
- Send `User-Agent: guardian-<language>-sdk/<version>`, such as `guardian-java-sdk/1.4.0`. It is not signed, and only shown to administrators.
- `/flow-versions` leaves out an ID that the caller may not load. Ask for `/flows` again in that case.

Every request is signed:

| Header | Value |
|---|---|
| `X-Service-Name` | Service name |
| `X-Credential-ID` | Credential ID |
| `X-Instance-Identifier` | Name of the instance, different for each running copy of the service |
| `X-Audience-ID` | Optional; 1–128 characters of `A-Z a-z 0-9 . _ : -` |
| `X-Timestamp` | Epoch milliseconds, within 5 minutes of server time |
| `X-Nonce` | 16–128 characters of `A-Z a-z 0-9 _ -`, new for each request |
| `X-Signature` | Unpadded Base64URL of the HMAC-SHA256 |

The HMAC key is the Base64URL-decoded secret. The signed text is these values joined by `\n`:

```text
GUARDIAN-HMAC-SHA256-V1
<method>
<raw path>
<raw query parameters, sorted and joined by &>
<lowercase hex SHA-256 of the body>
<service name>
<credential ID>
<timestamp>
<nonce>
<instance identifier>
<audience ID, or empty>
```

[`hmac-vectors.json`](https://github.com/Prottay-Ray/guardian-server/blob/main/src/test/resources/hmac-vectors.json) contains test vectors for SDK implementations.

## What the SDK relies on

guardian-server is the reference for this contract. [Its document about the API](#sdk) describes the signature, and `src/test/resources/hmac-vectors.json` in its repository has test vectors.

### Loading the configuration

Settings and versions are separate, because a version never changes. [Decision 4](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/decisions.md#4-outdated-or-broken-configuration) says when the SDK loads what.

An application sets its audience with `guardian.audience-id`. It is optional, and Production ignores it. A flow that spans several services needs an instance of each with the same audience.

**`GET /sdk/v1/flows`** returns what every flow does for the caller now, which is its whole environment or its audience.

```text
contractVersion   "1"
snapshotId        also in the ETag, W/"<snapshotId>"
deliveredAt       time of the server. Not part of the snapshotId
environment       id, name, type DEVELOPMENT | STAGING | PRODUCTION
audienceId        null when the request had none
flows[]
  id, projectId, name, enabled   a flow can move to another project
  enforcementMode     CONTEXT_ONLY | MONITOR | ENFORCE. A stricter one waits with its version
  publishedVersionId  for new runs. Null when the first version waits: the flow does not run
  nextVersionId       waits until every instance has it. Null when none waits
  previousVersionId   for new runs when the published one cannot be used. Null when there is none
  versionIds[]        all versions that a run can still have, newest first
```

- Send the ETag as `If-None-Match`, but only when all versions in `versionIds` are loaded. 304 means that nothing changed.
- `versionIds` only has versions with a stage in the calling service. The other three IDs can be missing there for that reason.
- Never start a run with `nextVersionId`. Load it, report it, and ask again with the new ETag. [Decision 5](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/decisions.md#5-new-versions-across-services) says why.
- A new mode applies at once, also to runs in progress.
- A flow that is switched off is still delivered, with `enabled` set to `false`. A flow without a setting for the caller is not delivered.

**`GET /sdk/v1/flow-versions?ids=<id>,<id>`** returns up to 100 versions, in any order. It leaves out a version that is not in the settings any more. Load the settings again when this happens.

```text
items[]
  flowVersionId, version         the ID is a UUID, the number is for people
  requires[]                     rules that an SDK has to know. Empty in 1.0
  contextPropagationEnabled
  sharesRequests
  stages[]        all stages, also those of other services
    stageKey, serviceName, name  the key is the same in every version of the flow
    storagePolicy        CLIENT | SERVER, for the whole run. SERVER or null on the last stages
    ttlMs                null on the last stages
    contextKeys          null keeps everything, [] keeps nothing
    identifier    requestMatcher, resolutionPolicy, lookupParams, indexParams
    validator     delayMinMs, delayMaxMs, repeatMin, repeatMax,
                  requestValidator, responseValidator
  connectors[]    fromStageKey, toStageKey
```

- `delayMaxMs` and `repeatMax` are null when there is no maximum.
- A stage of another service has null as `requestMatcher`, `lookupParams`, `requestValidator` and `responseValidator`. Only its own service evaluates them.
- A name in `requires` that the SDK does not know makes the version unusable, whatever else it contains.

Answers are packed with gzip when the request has `Accept-Encoding: gzip`. `delivery-examples.json` has every answer with all of its fields. It belongs to guardian-server, and the tests here read a copy.

**`POST /sdk/v1/instance-state`** tells the console how an instance is, with status 204. `Content-Type` is `application/json`, and the body is part of the signature. [Decision 39](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/decisions.md#39-what-an-instance-reports) says when it is sent.

```text
serverSideStorage      REDIS | null, as it is configured
versions[]             at most 200. First those that wait, then the published ones, then all others
  flowVersionId
  problem              null | NOT_LOADED | RULE_UNKNOWN | EXPRESSION_INVALID | VERSION_INVALID
                       | SETTING_UNREADABLE
  usesOlderVersion     only with a problem. true: an older version goes on, false: there is none
  monitoredByService   only when it is true: this application never enforces the flow
  unhandledStageKeys   own stages that certainly fit no handler      only for the published and
  matchedStageKeys     own stages with requests since the last report  the waiting versions
```

Rejected requests are answered with `application/problem+json` and a stable `code`.

### Signing in

An administrator creates a credential for a service and an environment in the console, and receives a credential ID and a secret. The secret is shown once. It is Base64URL without padding, and 32 bytes long after decoding.

- 401 `SDK_AUTHENTICATION_FAILED` covers every reason, from a wrong signature to an inactive service or an address outside its allowed networks. The reason is only in the server's log.
- `X-Audience-ID` is optional and part of the signature. Without it, the last line of the signed text is empty.
- The clock may differ by up to 5 minutes. Every request needs a new nonce.
- During a rotation, the old and the new secret both work for a grace period.

### Expressions

Expressions are in [CEL](https://cel.dev). The server checks them with `dev.cel:cel` 0.16.0, the standard functions and the standard macros. The SDK has to use the same setup, otherwise a published flow might not work.

| Expression | Can read | Returns |
|---|---|---|
| `requestMatcher` | `request` | Boolean |
| `lookupParams` | `request` | Groups of values |
| `indexParams` | `context` | Groups of values |
| `requestValidator` | `request`, `context` | Boolean |
| `responseValidator` | `request`, `response`, `context` | Boolean |

`request` has `method`, `path`, `segments`, `headers`, `query` and `body`, and `response` has `statusCode`, `headers` and `body`. `request.segments` is the path as a list, so `request.segments[1] == string(context.tripId)` compares the ID in `/trips/7/payment`. A part of a path is always a text. [Decision 6](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/decisions.md#6-values-in-expressions) has the details.

All three variables are maps from text to any value. An expression has at most 4,096 characters.

### What the server has already checked

A published version has exactly one first stage and at least one last stage, and every stage lies on a path between them. Only the first stage uses `INITIALIZE`. A stage may repeat exactly when it has a connector to itself. Expressions compile and have the right type.

Expressions that can never work are rejected too: unknown fields such as `request.route`, a comparison with `HEAD` or with a path that ends in a slash, and any use of the context in a version that does not propagate it.

The server only *warns* about two stages with the same matcher, about groups it cannot compare, and about a matcher that tests neither the method nor the path. The SDK must handle all of them.
