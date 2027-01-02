# Metrics

The names are those in Prometheus. In Micrometer, they have dots, such as `guardian.requests`. No label has a value of a request, a user or an address, so the number of time series stays small.

## Your services

The SDK adds them to the metrics of your application, when it has the actuator. [Metrics, health and logs](../java-sdk/metrics-and-logs.md) explains them, with every value of `reason` and with alerts.

| Metric | Type | Labels | Meaning |
|---|---|---|---|
| `guardian_requests_total` | Counter | `flow`, `flow_id`, `stage`, `version`, `result`, `reason` | Requests that were allowed, blocked, would be blocked, or were not checked |
| `guardian_stages_total` | Counter | `flow`, `flow_id`, `stage`, `version`, `result` | Stages that were done or not, or could not be saved |
| `guardian_overhead_seconds` | Summary | `step` | Time that Guardian adds to a request |
| `guardian_redis_available` | Gauge | | 1 when Guardian can use the Redis for runs |
| `guardian_redis_paused` | Gauge | | 1 while Guardian pauses after failures |
| `guardian_redis_calls_seconds` | Summary | `result` | Time that requests wait for Redis |
| `guardian_configuration_age_seconds` | Gauge | | Time since the flows were up to date. Infinite without any |
| `guardian_configuration_refreshes_total` | Counter | `result`, `reason` | How often the service asked for changes |
| `guardian_unusable_versions` | Gauge | `flow`, `flow_id`, `version`, `mode`, `effect` | 1 for each version that the service cannot use |
| `guardian_unreadable_settings` | Gauge | `flow_id`, `effect` | 1 for each setting that the SDK is too old to read |
| `guardian_keys` | Gauge | `key_id`, `fingerprint`, `active` | 1 for each key that the service accepts |
| `guardian_refusals_dropped_total` | Counter | | Refused requests that a `FlowRefusalListener` missed |

## guardian-server

It serves them on a port of their own, when `GUARDIAN_METRICS_PORT` is set. [Monitoring](../operate/monitoring.md#metrics-of-guardian-server) has the questions they answer, and the metrics of Java, PostgreSQL and Redis beside them.

| Metric | Type | Labels | Meaning |
|---|---|---|---|
| `guardian_sign_ins_total` | Counter | `result` | Attempts to sign in to the console |
| `guardian_sdk_rejections_total` | Counter | `reason` | Requests of services that were refused |
| `guardian_sdk_overload_total` | Counter | | Requests of services that had waited too long |
| `guardian_sdk_without_redis_total` | Counter | | Requests of services that were answered while Redis was down |
| `guardian_versions_waiting` | Gauge | `late` | Published versions that wait for an instance |
| `guardian_agent_calls_total` | Counter | `result` | Tools that coding agents called |
| `guardian_emails_total` | Counter | `result` | Emails that were sent or failed |
