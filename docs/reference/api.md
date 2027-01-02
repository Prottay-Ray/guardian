# The API of the server

With `GUARDIAN_API_DOCS_ENABLED=true`, the OpenAPI document at `/v3/api-docs` describes every endpoint with the errors it can answer with, and `/swagger-ui.html` shows it as a page. Both need a session. They are for developers, so they are off otherwise.

## Console

Endpoints are under `/api/v1`.

1. `GET /api/v1/auth/csrf` sets the `XSRF-TOKEN` cookie. Send its value as `X-XSRF-TOKEN` on every write.
2. `POST /api/v1/auth/login` takes form fields `email` and `password` and returns 204. The CSRF token changes at login, so call `/auth/csrf` again.
3. `POST /api/v1/auth/logout` returns 204.

Errors are `application/problem+json` with a stable `code`, and some codes have additional fields. A field that Guardian does not know is an error too, so that a misspelled one is never ignored: the answer is 400 with `INVALID_REQUEST` and its name in `errors`. Only the reports of SDKs can have more fields, because an SDK can be newer than the server. Lists take `limit` and `cursor` and return `nextCursor`.

Checking, trying and finalizing a flow can take a lot of computing time. So that the server stays fast for everybody else, only a few of these calls run at once, on half of the processors at most. The others wait for up to two seconds, and then the answer is 429 `SERVER_BUSY` with `Retry-After`. The same happens at once when a person, together with their coding agents, already has four such calls. Nothing was changed then, so send the request again. Publishing a finalized version, changing its mode and switching a flow off never wait.

`GET /api/v1/flows` can also be searched, filtered and sorted. Filters combine with AND.

| Parameter | Values |
|---|---|
| `name` | Part of the name, ignoring case |
| `status` | `ACTIVE`, `ARCHIVED` |
| `projectId` | Flows of this project |
| `sharedWithMe` | `true` for flows the caller can see without access to their project |
| `published` | `true` for flows that are on in at least one environment, `false` for the others |
| `environmentId` | Limits `published` to this environment, and sets it to `true` if it is not given |
| `newestVersionStatus` | `DRAFT`, `FINALIZED` |
| `serviceId` | Flows with a stage of this service in the newest or a published version |
| `sort` | `CREATED_AT` (default), `NAME`, `MODIFIED_AT`, `PUBLISHED_AT`, `NEWEST_VERSION_MODIFIED_AT` |
| `direction` | `ASC` (default), `DESC` |

- `PUBLISHED_AT` is the most recent publication in any environment. Unpublished flows come last, in both directions.
- `MODIFIED_AT` changes when the flow is renamed, described, moved, archived or restored. Saving a version changes `NEWEST_VERSION_MODIFIED_AT` instead.
- A cursor belongs to the `sort` and `direction` it came from. Using it with others returns 400 `INVALID_CURSOR`. Start without a cursor when a filter changes.

Some lists are short and returned at once, without `limit` and `cursor`: environments, projects, their services, members, and the caller's open editing sessions.

### Single sign-on

`GET /api/v1/auth/options` has the name of the provider in `ssoName`, or null. The console links to `/api/v1/auth/sso?returnTo=/flows/7`; this is an address for the browser, not for a request of a program. Afterwards the browser is at `returnTo`, or at `/sign-in?error=<reason>&to=/flows/7`. The reasons are listed at `startSso` in the OpenAPI document.

After `REAUTHENTICATION_REQUIRED`, somebody whose account is `linked` goes to `/api/v1/auth/sso?confirm=true&returnTo=…`. Everybody else confirms the password as before.

### Passwords

A password is set with a link. It works once. The link of an administrator is valid for 24 hours for a new account and for 30 minutes for a reset, and ends all earlier ones. A link that someone asks for with `forgot-password` is always valid for 30 minutes and leaves the others alone, because anyone who knows the address can ask for it. Setting a password, or a change of the email address, role or status, ends all links of the account.

An emailed link also needs the one-time code of 6 digits from the same email. The code expires with the link, and five wrong codes revoke both. A link that an administrator passes on has no code.

| Request | Effect |
|---|---|
| `POST /api/v1/users` | Adds a user, and emails the link if email is on |
| `POST /api/v1/users/{id}/password-link` | Emails a new link, or returns it |
| `POST /api/v1/auth/forgot-password` | Emails a link to the given address. Works without signing in |
| `POST /api/v1/auth/set-password/check` | Says whether a link is usable and needs a code |
| `POST /api/v1/auth/set-password` | Sets the password |
| `GET /api/v1/auth/options` | Says whether email is on. Works without signing in |

- These changes need a password confirmation in the last few minutes, and otherwise return 403 `REAUTHENTICATION_REQUIRED`: a link for somebody else, another email address, role or status of an account, a new administrator, creating, rotating or revoking a credential, a new token for a coding agent, letting one connect, the allowed networks of a service, and encrypting all secrets again. `POST /api/v1/auth/reauthenticate` confirms the password.
- `delivery` of a link is `EMAILED`, `EMAIL_DISABLED` or `EMAIL_FAILED`. In the last two cases the answer contains the `url` to pass on.
- After adding a user, `passwordLink` is null when email is off.
- Wrong passwords are limited in three ways, each for 15 minutes: 10 for one account from one address, 100 from one address for all accounts, and 500 for one account from everywhere. A whole /64 network of IPv6 counts as one address. So nobody can lock somebody else out from one address, also not the emergency account. Somebody with 50 addresses or more still can. `GUARDIAN_CONSOLE_NETWORKS` prevents that, because the sign-in then only answers your own networks. Without `GUARDIAN_TRUSTED_PROXIES`, everybody behind a proxy has the same address, and the limits work for all of them together.
- `forgot-password` answers 202 for every address, so it does not reveal who has an account. An address gets three emails in 15 minutes at most. After that the answer is 429, also for an address without an account. When email is off, it answers 409 `EMAIL_DISABLED`.
- An administrator can change the email address of an account with `PATCH /api/v1/users/{id}`, and people cannot change their own. The sessions, agent tokens and password links of the account end, and the password stays. Somebody who was invited needs a new link. The address of a `linked` account follows the identity provider, so this is refused with 409 `CONFLICT`.
- When an invitation went to a wrong address and a stranger already accepted it, do not change the address, because the stranger knows the password. Deactivate that account, and invite the person again.

### People and their access

| Request | What it does |
|---|---|
| `GET /api/v1/projects/{projectId}/members` | Lists the people who were added to the project |
| `PUT …/members/{userId}` | Adds somebody, or changes their level, with `accessLevel`: `VIEWER`, `EDITOR` or `MANAGER` |
| `DELETE …/members/{userId}` | Removes somebody |
| `GET /api/v1/projects/{projectId}/access` | Lists everybody who can see the project, and why |

The same requests exist under `/api/v1/flows/{flowId}`, for a single flow. All of them need the level Manager there.

`members` only has the people who were added in this place. `access` has everybody, each with the level that counts and with all reasons for it in `grants`: `ADMINISTRATOR`, `PROJECT` for access to the project, and `FLOW` for access to the flow itself. To take the access away from somebody, remove each of these reasons.

### Checking a flow

`POST /api/v1/editor-sessions/{id}/validate` says what would stop the working copy from being finalized, and changes nothing. The answer has `valid`, `errors` and `warnings`. Each of them has a [code](error-codes.md), a message, and the stage and field it is about.

### Trying out a flow

| Request | Tries |
|---|---|
| `POST /api/v1/editor-sessions/{id}/try` | The working copy of an editing session, also when it is not finished |
| `POST /api/v1/flows/{flowId}/versions/{versionId}/try` | A saved version. Needs the level Viewer |

The body contains up to 20 `steps`. Each has a raw request, and optionally what the application answers, what it stores in the context, and the time since the step before. The answer says for every step what Guardian does when the flow is enforced, which rule failed, and which values an expression read. `startAfter` begins with a run that already did a stage.

- Nothing is stored, and no value gets into a log, a metric or the audit log. No application gets a request. Still use invented values rather than real personal data.
- Only this flow is looked at. When its version has `sharesRequests`, a request without a run is still shown as blocked, although another flow of the project can allow it.
- `NO_STAGE` means that the request goes through without a check. `matchers` then contains the matchers that came closest.
- `sendsCookie: false` is a caller without the cookie of the browser, such as a webhook. A stage with a lookup then searches the runs that the earlier steps started. `lookup` in the answer has the values it looked for, the values by which each run could be found, and why there was no result: nothing matched, several runs matched, or an expression gave no values. The number 5 is not the text "5".
- When a lookup finds a run that cannot go on, the caller gets the same `FLOW_RUN_NOT_FOUND` as for no run, so that nobody can try out values. `rule` says what really failed.
- An SDK answers 409 `FLOW_RUN_OUTDATED` when a client sends an older state of a run that has moved on, for example a last step again whose answer got lost. Trying out never has this code, because its browser always sends its newest cookie.
- A body has up to 65,536 characters, and all steps together 262,144. When the expressions need too much work, the answer is 422 `TOO_MUCH_WORK`. A person can try 900 times in 15 minutes.

The server has its own implementation of the rules. [`flow-examples.json`](https://github.com/Prottay-Ray/guardian-server/blob/main/src/test/resources/flow-examples.json) contains requests, flows and their outcomes. The SDK sends them to a real application, and the server has to come to the same results.

### Exporting a flow for tests

`GET /api/v1/flows/{flowId}/versions/{versionId}/file` returns a finalized version as the file that `guardian-spring-boot-starter-test` reads. The documentation of guardian-java-sdk describes its format. Everybody who may see the flow can export it.

- The file belongs in the repository of the application, so that a pull request shows how the flow changes. The same version therefore always gives the same bytes, until somebody renames the flow. Every value has a line of its own, and the stages are in the order of the flow. The positions in the editor and the IDs of the server are not in it.
- A setting without a value is left out, and so is `validator` when a stage has no checks of its own.
- A draft is refused with 409 `VERSION_NOT_FINALIZED`.
- An old version in which two stages have the same name is refused with 422 `FLOW_INVALID`, and `errors` names them. Guardian does not invent other names, because no log and no metric would have them. Rename one of them in a new version, and export that.

### Importing a flow file

`POST /api/v1/editor-sessions/import` reads such a file, exported or written by hand, and answers with an editing session. Nothing is saved yet, so a person sees the flow in the editor, and the same checks, access levels and entries in the audit log apply as for every other change.

- `projectId` makes it a new flow of this project, with the name of the file or with `name`. `flowId` makes it the next draft of an existing flow, which keeps its name, description and project. Both need the level Editor.
- A stage names its service. When the project has no service with that name, the answer is 409 `SERVICE_NOT_IN_PROJECT`, and `services` lists all of these names. Send the import again with `services`, for example `{"payment-service": 7}`, to say which services of the project to use. The answer is the same for a service of another project and for one that does not exist.
- Whoever exports a version and imports it again gets the same flow. The positions in the editor are not in the file: stages that the flow already has stay where they are, and new ones are arranged from top to bottom.
- A mistake in the file is 400 `INVALID_REQUEST`, and `errors` names each place, such as `file.stages[2].ttlMs`. Fields that Guardian does not know and other values of `formatVersion` are mistakes too. A file has up to a million characters.

### Publishing

| Request | Effect |
|---|---|
| `POST /api/v1/flows/{id}/environments/{environmentId}/settings` | Publishes a version, to the whole environment or to `audienceIds` |
| `PUT …/settings/{settingId}` | Replaces the setting: another version, mode or audiences, or on and off |
| `POST …/settings/{settingId}/remove` | Removes the setting |
| `POST …/settings/{settingId}/start` | Starts a version that waits, although instances are missing |
| `POST …/settings/{settingId}/cancel` | Cancels a version that waits |

- Every change takes an optional `comment` for the history.
- `PUT`, `remove`, `start` and `cancel` need the `revision` that the caller has seen. If someone else changed the setting, the answer is 409 `STALE_EDIT`.
- An audience can be in one setting per flow and environment. A second one is rejected with 409 `SETTING_EXISTS`.
- A new version [waits](#a-version-that-waits) until all connected instances have it. A change of the mode or the switch without another version works at once.
- `GET /api/v1/flows/{id}` contains all settings of the flow, and `/publications` their history. Each entry has the `settingId` it belongs to, also after the setting was removed.

#### A version that waits

New runs only use a version when every connected instance of every service in it has it and can use it. So a flow across services never mixes versions. Guardian starts it by itself, usually within a minute.

- Until then, new runs use the version from before, with the less strict one of both modes. A flow without one does not run yet.
- `start` of a setting says `WAITING` or `STARTED`, since when, and in `newRuns` what new runs use now. `late` means that it waits for longer than 5 minutes. It still starts by itself.
- `GET …/environments/{environmentId}/rollout` has in `settings` which instances are missing in each service, and [why](#connected-instances).
- A version starts at once when no instance is connected, or when all of them still have it, as after going back to an earlier one.
- The version does not wait for an instance that has not asked for 90 seconds. `lostInstances` counts those that went away in the meantime, because they may still serve users.
- When somebody publishes another version while one waits, only the newest one starts. The one that waited never runs.
- A setting with several audiences starts for all of them together.
- When a setting for audiences is extended to the whole environment, those audiences go on with their version until the start.
- In an archived flow, no version starts. It goes on waiting when the flow is restored.
- `POST …/start` needs the same access level as publishing. Instances that cannot use the version go on with the one from before, or refuse requests in `ENFORCE` when there is none. It changes nothing when the version has started.
- `POST …/cancel` goes back to the setting from before, or removes it when there was none, with an entry in the history. A mode or switch that somebody made less strict in the meantime stays. When the version from before is no longer delivered, because the flow was off or ran for other audiences for a long time, it waits first too. When one of its services is inactive now, the answer is 422 `FLOW_INVALID`. After the start, the answer is 409 `ALREADY_STARTED`.
- After Redis or all servers were down, Guardian first listens for 90 seconds, so that it does not miss an instance. `instancesKnown` is false until then. `start` works during this time too.

## Who uses a service

`GET /api/v1/services/{id}/usage` names all projects and flows that use a service, also those that the caller cannot open, because each of them can block its requests. Everybody who sees the service can ask.

- `assigned` of a project is false when only earlier versions still use the service.
- `visible` says whether the caller can open the project or flow. For a flow that they cannot open, `managers` names up to three people to ask. When it is empty, an administrator can help.
- `settings` of a flow says where it is on with this service. `monitoredByService` is true when the mode is `ENFORCE`, but at least one connected instance only monitors, because of [its own configuration](../java-sdk/switch-off.md). It is also false when nothing is known about the instances.

**A service that is still needed** cannot be deactivated or taken away from a project:

| Answer | Why | What to do |
|---|---|---|
| 409 `SERVICE_IN_USE` | A flow that is on needs it. `flows` names them | Switch these flows off, or publish versions without the service |
| 409 `SERVICE_STILL_DELIVERED` | Runs of earlier versions can still use it. `versions` names them | Wait, which can take up to 31 days, or send `evenIfDelivered` |

With `evenIfDelivered` set to `true`, the service goes at once. Runs of these versions can then no longer use it, and nobody can go back to these versions without it. It is a field of `PATCH /api/v1/services/{id}`, and a parameter of `DELETE /api/v1/projects/{projectId}/services/{serviceId}`. It does not help against `SERVICE_IN_USE`.

## Connected instances

Guardian knows from the requests of the SDKs which instances of a service are running. There is nothing to set up.

| Request | Answers | For |
|---|---|---|
| `GET /api/v1/services/{serviceId}/connections` | Is the service connected, and in which environments? | Everyone |
| `GET /api/v1/services/{serviceId}/environments/{environmentId}/instances` | Which instances, from which address, with which credential and version of the SDK? | Administrators |
| `GET /api/v1/flows/{flowId}/environments/{environmentId}/rollout` | Has the version started, and which instances are missing? How many already have the current settings of the flow? What does not work there, and when did each stage last get a request? | Everyone who can see the flow |
| `GET /api/v1/flows` | The same in short for each flow in the list, in `health`: which problems there are, which services are not connected, and whether anything is known | Everyone, for the flows they can see |
| `GET /api/v1/flows/{flowId}/environments/{environmentId}/publication-check?versionId=` | What could connected instances not do with this version, and which other flow already checks one of its requests? | Everyone who can see the flow |

- An instance is connected when it asked for the settings in the last 90 seconds. An SDK asks at least every 30 seconds.
- An instance has a change when it confirms it with its next request, which it sends within a second. It notices the start of a version within about 5 seconds, and other changes within 30. When the version waited for longer than 5 minutes, its start takes up to 30 seconds too.
- A new version [waits](#a-version-that-waits) until all connected instances have it. For each service, the rollout says in `settings` how many are ready, how many are missing and why:

  | Reason | Meaning |
  |---|---|
  | `NOT_CONFIRMED` | The instance does not have the version yet. That is normal for about 30 seconds |
  | `NOT_REPORTED` | It has the version and did not say yet whether it can use it |
  | `SERVER_STORAGE_MISSING` | Its stages in the version need server-side storage, and it has none |
  | Any other | The problem that the instance reported, such as `RULE_UNKNOWN` for an SDK that is too old |

  Administrators also see the IDs of these instances.
- While a version waits, `problems` in the rollout and in the list of flows are about this version. No run uses it yet, so it refuses nothing.
- **A flow can look right and still protect nothing**, for example when the path in a matcher has a typing error. So an SDK reports what it sees after every change and every 5 minutes: whether it has server-side storage and of which type, which versions it cannot use and why, which stages fit no handler of the application, and which got a request. The rollout has these `problems` by service and stage. `reportingInstances` says how many instances it is about. Nothing is known about the others.
- The list of flows and the rollout decide with the same code, so they never disagree. While Redis does not answer, `health` is null in the list, and nothing is known.
- A service can decide in its own configuration that it only monitors. Then a flow in `ENFORCE` blocks none of its requests. The rollout, the list of flows and the check before publishing say so with `MONITORED_BY_SERVICE`. Nothing is known about it for a flow that is not on yet in the environment.
- When an instance cannot use a version, `usesOlderVersion` in the rollout says whether it goes on with an older one. Without one, it answers requests to these stages with 503 in `ENFORCE`. The list of flows says the same for the worst of all enforced settings.
- The last request to a stage counts for its service and its matcher. When a version changes one of them, the stage has had no request until one arrives that fits the new one. Runs of earlier versions, which go on during the change, do not count for it.
- A report has no value of a request and nothing about a user. The server keeps it for 15 minutes, and the time of the last request to a stage for 90 days, to the minute. An instance can only report about its own stages, in versions that it receives.
- A stage needs server-side storage when it or a stage before it uses `SERVER`, or when it has a lookup. The check before publishing warns when connected instances have none. It does not stop anybody, because somebody may set it up next.
- Before limiting the allowed networks of a service, compare them with the addresses of its instances. Before revoking a credential, see whether an instance still uses it.
- Instances are in Redis for an hour after their last request, and the latest one of each service and environment for 30 days. Up to 5000 are kept for each service in an environment.
