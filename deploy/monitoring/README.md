# Monitoring

A Grafana dashboard and alerts for Prometheus. They answer three questions: what do flows do with the requests of your users, does Guardian work in your services, and does guardian-server work?

## See it first

The [booking example](../../examples/booking/README.md#look-at-the-metrics) starts with Prometheus and this dashboard, so you can look at both before you set anything up.

## Collect the metrics

| What | Where | How to turn it on |
|---|---|---|
| Your services | `/actuator/prometheus` | Add `spring-boot-starter-actuator` and `micrometer-registry-prometheus`, and set `management.endpoints.web.exposure.include=health,prometheus`. Guardian then adds its own metrics |
| guardian-server | `/metrics` | Set `GUARDIAN_METRICS_PORT`, or `metrics.enabled` in the [Helm chart](../helm/guardian/README.md) |

There is no sign-in at either, so only your monitoring may reach these ports. For your services, `management.server.port` moves the metrics to a port of their own.

Prometheus has to collect from every instance, not through a load balancer. Give guardian-server the job name `guardian-server`, because the alerts and the dashboard look for it. [prometheus.yml](../../examples/booking/monitoring/prometheus.yml) of the example shows all of it.

The dashboard does not tell environments apart. When one Prometheus collects from several, add a label for the environment to the queries.

## Alerts

Add [alerts.yaml](alerts.yaml) to `rule_files` of Prometheus. With the Prometheus Operator, the content of the file is the `spec` of a `PrometheusRule`.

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
| `GuardianServerIsDown` | critical | Nobody can change flows, and new instances of services without [saved flows](../../docs/production.md#saved-flows) do not start. Running services go on, and your users notice nothing. Change it to `warning` when all your services have saved flows |
| `GuardianServerHasNoRedis` | warning | Nobody can sign in to the console, because guardian-server cannot use its Redis. Services still get their flows |
| `GuardianServerFails` | warning | More than 5% of the answers are errors, usually because of PostgreSQL or Redis |
| `GuardianDatabaseIsSlow` | warning | Requests wait for a connection to PostgreSQL |
| `GuardianServerIsTooSmall` | warning | guardian-server could not answer all services in time for 10 minutes. It needs more CPUs or more instances |
| `GuardianRefusesService` | warning | A service has a wrong or revoked credential, or somebody tries to get in |
| `GuardianVersionWaits` | warning | A published version waits for longer than 15 minutes, because an instance does not have it or cannot use it. The console says which one and why |
| `GuardianPasswordsAreTried` | warning | Somebody tried too many passwords. The audit log has the address |

The limits are a start. Change them to what is normal for you.

These alerts know nothing about the Redis for runs itself. Watch it like any database that your application depends on: how much memory is free, and whether the replica follows. When it is full, stages with server-side storage are blocked.

## Dashboard

In Grafana, choose **Dashboards → New → Import**, upload [dashboard.json](dashboard.json) and choose your Prometheus.

**Before you change a flow from *Monitor* to *Enforce*,** choose the flow and a time with normal traffic, and look at **Would be blocked**. These requests would fail. **Where requests are refused** shows the stage and the reason. [guardian-java-sdk](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/operation.md) explains each reason.

## Test

```bash
docker run --rm --volume "$PWD/deploy/monitoring:/rules" --workdir /rules --entrypoint promtool prom/prometheus:v3.17.0 test rules alerts.test.yaml
```

The test of the booking example starts Prometheus too, and checks that every metric of Guardian in these files exists.
