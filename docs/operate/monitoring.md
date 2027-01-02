# Monitoring

A Grafana dashboard and alerts for Prometheus. They answer three questions: what do flows do with the requests of your users, does Guardian work in your services, and does guardian-server work?

## See it first

The [example of the tutorials](../tutorials/11-metrics.md) starts with Prometheus and this dashboard, so you can look at both before you set anything up.

## Collect the metrics

| What | Where | How to turn it on |
|---|---|---|
| Your services | `/actuator/prometheus` | Add `spring-boot-starter-actuator` and `micrometer-registry-prometheus`, and set `management.endpoints.web.exposure.include=health,prometheus`. Guardian then adds its own metrics |
| guardian-server | `/metrics` | Set `GUARDIAN_METRICS_PORT`, or `metrics.enabled` in the [Helm chart](kubernetes.md) |

There is no sign-in at either, so only your monitoring may reach these ports. For your services, `management.server.port` moves the metrics to a port of their own.

Prometheus has to collect from every instance, not through a load balancer. Give guardian-server the job name `guardian-server`, because the alerts and the dashboard look for it. [prometheus.yml](../../examples/booking/monitoring/prometheus.yml) of the example shows all of it.

The dashboard does not tell environments apart. When one Prometheus collects from several, add a label for the environment to the queries.

## Alerts

Add [alerts.yaml](../../deploy/monitoring/alerts.yaml) to `rule_files` of Prometheus. With the Prometheus Operator, the content of the file is the `spec` of a `PrometheusRule`.

| Alert | Severity | What it means |
|---|---|---|
| `GuardianCannotUseRedis` | critical | A service cannot use the Redis for runs. It answers 503 for enforced stages with server-side storage |
| `GuardianDoesNotSaveRuns` | critical | Users get stuck, because Guardian could not save that a stage is done |
| `GuardianBlocksManyRequests` | warning | A flow blocks more than 5% of its requests in a service. The label `job` says in which one, so that the alert can reach its team. Somebody tries to cheat, or the flow no longer fits the application |
| `GuardianFlowsAreOld` | warning | A service has not heard from guardian-server for 10 minutes, or has no flows at all |
| `GuardianEnforcedFlowCannotBeChecked` | critical | A service can use no version of a flow in *Enforce*, usually because its SDK is too old. It answers the stages with 503, or, when it cannot even tell which requests they are, lets them pass |
| `GuardianSettingCannotBeRead` | critical | A service cannot read the setting of a flow, because its SDK is too old. It goes on with the last one, so the console cannot switch the flow off there |
| `GuardianLetsRequestsPassUnchecked` | critical | Guardian fails in a service before it knows to which flow a request belongs, usually because of a library that does not fit. The requests pass, also those of enforced flows |
| `GuardianVersionCannotBeUsed` | warning | A service goes on with an older version, often because its SDK is too old |
| `GuardianServerIsDown` | critical | Nobody can change flows, and new instances of services without [saved flows](production.md#saved-flows) do not start. Running services go on, and your users notice nothing. Change it to `warning` when all your services have saved flows |
| `GuardianServerHasNoRedis` | warning | Nobody can sign in to the console, because guardian-server cannot use its Redis. Services still get their flows |
| `GuardianServerFails` | warning | More than 5% of the answers are errors, usually because of PostgreSQL or Redis |
| `GuardianDatabaseIsSlow` | warning | Requests wait for a connection to PostgreSQL |
| `GuardianServerIsTooSmall` | warning | guardian-server could not answer all services in time for 10 minutes. It needs more CPUs or more instances |
| `GuardianRefusesService` | warning | A service has a wrong or revoked credential, or somebody tries to get in |
| `GuardianVersionWaits` | warning | A published version waits for longer than 15 minutes, because an instance does not have it or cannot use it. The console says which one and why |
| `GuardianPasswordsAreTried` | warning | Somebody tried too many passwords. The audit log has the address |

The limits are a start. Change them to what is normal for you.

These alerts know nothing about the Redis for runs itself. Watch it like any database that your application depends on: how much memory is free, and whether the replica follows. When it is full, stages with server-side storage are blocked.

### What to do

**These alerts cannot wait.** The first three mean that your users have a problem now:

| Alert | What to do |
|---|---|
| `GuardianCannotUseRedis` | Check the Redis for runs, and the network between it and the service. Until it is back, enforced stages with server-side storage answer 503. Everything else works |
| `GuardianDoesNotSaveRuns` | Look into the log of the service. Usually Redis answered too late, or a cookie would have been too large |
| `GuardianEnforcedFlowCannotBeChecked` | Set the flow to *Monitor*, or publish the version before. Then update the SDK of the service. Its log says what it does not understand |
| `GuardianLetsRequestsPassUnchecked` | Go back to the release of the service before. Its log has the error, usually a library in a version that does not fit. Until then, its flows protect nothing |
| `GuardianSettingCannotBeRead` | Update the SDK of the service. The console cannot change this flow there until then, but [the service itself](incidents.md#when-you-cannot-change-the-flow) can |
| `GuardianServerIsDown` | Running services go on, but new instances only start with [saved flows](production.md#saved-flows). Until guardian-server is back, do not deploy or scale down services that have none |

`GuardianBlocksManyRequests` needs a decision. Look at **Where requests are refused** in the dashboard. If the flow no longer fits the application, set it to *Monitor* in the console, which takes effect within 30 seconds, and correct it in a new version.

All others can wait until the morning.

## Dashboard

In Grafana, choose **Dashboards → New → Import**, upload [dashboard.json](../../deploy/monitoring/dashboard.json) and choose your Prometheus.

**Before you change a flow from *Monitor* to *Enforce*,** choose the flow and a time with normal traffic, and look at **Would be blocked**. These requests would fail. **Where requests are refused** shows the stage and the reason. [Metrics, health and logs](../java-sdk/metrics-and-logs.md) explains each reason.

## Metrics of guardian-server

With `GUARDIAN_METRICS_PORT=9090`, Guardian serves metrics in the Prometheus format at `http://<instance>:9090/metrics`.

There is no sign-in, so only your monitoring may reach this port. Do not make it public, and in Kubernetes keep it out of the ingress. The metrics are never served on port 8080, and nothing else is served on this port. When your monitoring runs on another machine, publish the port only at an internal address, and let a firewall admit only your monitoring. Docker passes published ports around the usual rules of a firewall, so check from a third machine that nobody else gets an answer. Each instance counts for itself, so collect from all of them, not through a load balancer.

| Question | Metric |
|---|---|
| How many requests are there, how fast are they, and which fail? | `http_server_requests_seconds`, by path pattern, method and status |
| How often do services get their settings, or versions? | The same with `uri="/sdk/v1/flows"`, where the status 304 means that nothing changed, or `uri="/sdk/v1/flow-versions"` |
| Is somebody trying passwords? | `guardian_sign_ins_total`, with the result `succeeded`, `failed`, or `rejected` after too many attempts |
| Why are services refused? | `guardian_sdk_rejections_total`, with the reason `malformed`, `timestamp`, `service`, `credential`, `network`, `signature` or `nonce` |
| Did services get their flows without Redis? | `guardian_sdk_without_redis_total`: requests of SDKs that were answered while [Redis was down](databases.md#when-postgresql-or-redis-is-down). Set an alert for it |
| Is one server enough? | `guardian_sdk_overload_total`: requests of SDKs that were refused because they had waited too long |
| Does a published version not start? | `guardian_versions_waiting` with `late="true"`: versions that wait for longer than 5 minutes for an instance. Every server counts all of them, so take the highest number and not the sum |
| Do coding agents work? | `guardian_agent_calls_total`, with the result `succeeded` or `refused` |
| Do emails go out? | `guardian_emails_total`, with the result `sent` or `failed` |
| Are the database and Redis fast enough? | `hikaricp_connections_pending`, `hikaricp_connections_acquire_seconds`, `spring_data_repository_invocations_seconds`, `lettuce_seconds` |
| Is there enough memory? | `jvm_memory_used_bytes`, `jvm_gc_pause_seconds` |

No label contains an ID, a name or an address of a client, so the number of time series stays limited. The log says who was refused.

For refused requests of SDKs, the log has the address, the reason, and the ID of the credential when it exists. The first one is a line of its own. More of the same are counted, and written as one line per minute. After 100 different ones in a minute, the others are only counted together. So nobody can fill the log with wrong signatures.
