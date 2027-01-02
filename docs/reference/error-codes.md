# Error codes

Every error has a `code` that never changes, so programs can rely on it. The texts beside it are for people and can change.

## Blocked requests

What the SDK answers to the user of your application. The body is `application/problem+json`, and you can [answer in another way](../java-sdk/blocked-requests.md).

| Code | Status | Meaning |
|---|---|---|
| `FLOW_VIOLATION` | 409 | Wrong order, time or repetition, or a check failed |
| `FLOW_RUN_NOT_FOUND` | 409 | The user has not started the flow, the run has expired or ended, or it belongs to somebody else |
| `FLOW_RUN_OUTDATED` | 409 | The client sent an older state of a run. Mostly this step is already done |
| `FLOW_RUN_BUSY` | 409 | Another request of the same run is being handled |
| `FLOW_BODY_TOO_LARGE` | 413 | A check needs the body, and it is larger than `guardian.body.max-request-size` |
| `FLOW_UNAVAILABLE` | 503 | Guardian cannot check the request now, for example because Redis is down |

The answer never says which rule failed. [The log of the service](../java-sdk/metrics-and-logs.md#log) does.

## Problems of a flow

What the editor, [the API](api.md) and coding agents say about a flow. Errors prevent finalizing, and warnings do not.

| Code | What is wrong |
|---|---|
| `REQUIRED` | A setting is missing |
| `INVALID_VALUE` | A value is too long, too small or incomplete |
| `DUPLICATE_NAME` | Two stages have the same name |
| `UNKNOWN_SERVICE`, `INACTIVE_SERVICE` | The service does not exist, or is switched off |
| `SERVICE_NOT_IN_PROJECT` | The project may not use this service. An administrator can assign it |
| `START_COUNT` | There is no first stage, or more than one |
| `NO_END` | There is no last stage |
| `UNREACHABLE` | No way leads from the first stage to this one |
| `NO_PATH_TO_END` | No way leads from this stage to a last one |
| `INVALID_RESOLUTION` | The way to find the run does not fit this stage |
| `INVALID_STORAGE` | The storage or its time does not fit this stage |
| `INVALID_REPETITION` | The limits of repetition do not fit |
| `INVALID_TIMING` | The earliest or latest time cannot be met, or has no effect |
| `INVALID_EXPRESSION` | [An expression](expressions.md) is wrong, or probably does not do what is meant |
| `CONTEXT_NOT_PROPAGATED` | Something reads the context, and the flow passes none between stages |
| `UNRESOLVABLE_LOOKUP` | The lookup cannot find a run after one of the stages before |
| `COOKIE_AFTER_LOOKUP` | Client-side storage after a lookup would give the run of a user to whoever sends the request |
| `UNVERIFIED_GROUPS` | Warning: the names of the groups are only known when a request arrives |
| `INEXACT_REPETITION` | Warning: with client-side storage, a client can repeat the stage more often |
| `INEXACT_BRANCH` | Warning: with client-side storage, a client can take several of the next stages |
| `SERVER_STORAGE_AT_START` | Warning: everybody who can send the first request fills the store |
| `BROAD_MATCHER` | Warning: the stage tests neither method nor path, so it can block others |
| `AMBIGUOUS_MATCHER` | Warning: another stage of this service accepts the same requests |
| `REQUEST_IN_OTHER_FLOW` | Warning before publishing: [another flow checks this request too](flow-rules.md#requests-that-several-flows-have) |

## Answers of the server

What [the API](api.md) answers. You meet these when you write a program, or look into the network tab of the browser.

| Code | Status | Meaning |
|---|---|---|
| `INVALID_REQUEST` | 400 | Something in the request is wrong. `errors` names each place |
| `INVALID_CURSOR` | 400 | The cursor belongs to another order or filter. Start without one |
| `INVALID_PASSWORD_TOKEN`, `INVALID_PASSWORD_CODE` | 400 | The link or the code to set a password is wrong or has expired |
| `UNAUTHENTICATED` | 401 | Nobody is signed in |
| `INVALID_CREDENTIALS` | 401 | The email address or the password is wrong |
| `SDK_AUTHENTICATION_FAILED` | 401 | The credential or the signature of a service is wrong. The log of the server says why |
| `ACCESS_DENIED` | 403 | The access level is too low. `requiredLevel` says which one is needed |
| `NETWORK_NOT_ALLOWED` | 403 | The address is not in the [allowed networks](../operate/networks.md#allowed-networks) |
| `REAUTHENTICATION_REQUIRED` | 403 | The password has to be confirmed first |
| `NOT_FOUND` | 404 | It does not exist, or the caller may not see it |
| `CONFLICT` | 409 | Something else prevents it, and `detail` says what |
| `EMAIL_DISABLED`, `AGENTS_DISABLED` | 409 | This is switched off on the server |
| `LAST_ADMIN`, `LAST_EMERGENCY_ACCOUNT`, `LAST_PROJECT` | 409 | One has to stay |
| `ROLES_MANAGED`, `SSO_ENABLED` | 409 | Single sign-on decides this |
| `SERVICE_IN_USE`, `SERVICE_STILL_DELIVERED` | 409 | A flow that runs, or a version that runs can still use, needs the service |
| `SERVICE_NOT_IN_PROJECT` | 409 | The project may not use this service |
| `ENVIRONMENT_FIXED`, `ENVIRONMENT_IN_USE`, `PROJECT_IN_USE` | 409 | It cannot be changed or deleted, or not yet |
| `FLOW_ARCHIVED`, `FLOW_PUBLISHED` | 409 | Restore the flow, or switch it off, first |
| `SETTING_EXISTS` | 409 | The environment or the audience already has a setting |
| `ALREADY_STARTED` | 409 | The version does not wait any more |
| `STALE_EDIT` | 409 | Somebody else changed it. Load it again |
| `VERSION_NOT_DRAFT`, `VERSION_NOT_FINALIZED` | 409 | Only a draft can change, and only a finalized version can be published or exported |
| `NOTHING_ENABLED` | 422 | The version passes no context, so it would have no effect in the mode *No checks* |
| `FLOW_INVALID` | 422 | The flow has problems. `errors` names them |
| `TOO_MUCH_WORK` | 422 | The expressions of a trial need too much work |
| `RATE_LIMITED` | 429 | Too many tries. Wait for the time in `Retry-After` |
| `SERVER_BUSY` | 429 | Too much work at the moment. Nothing was changed, so send it again after `Retry-After` |
| `DEPENDENCY_UNAVAILABLE` | 503 | PostgreSQL, Redis or the identity provider does not answer |
