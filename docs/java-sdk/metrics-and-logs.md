# Metrics, health and logs

With the actuator of Spring Boot, Guardian adds its metrics and health to those of your application. The log says why each request was refused.

## Metrics

There is nothing to set up, and without the actuator nothing is missing.

| Question | Metric |
|---|---|
| How many requests does a flow let through, block, or would it block, and why? | `guardian_requests_total`, with the result `allowed`, `blocked`, `would_block` in `MONITOR`, or `not_checked` in `CONTEXT_ONLY` |
| Do stages succeed, and are their runs saved? | `guardian_stages_total`, with the result `done`, `not_done` when the application failed, or `not_saved` |
| How much time does Guardian add? | `guardian_overhead_seconds`, with the step `match` for requests of no flow, `check` before your code and `save` after it. The time of your code is not in it, nor the time that a client takes to send the body |
| Does Redis answer, and how fast? | `guardian_redis_calls_seconds`, with the result `succeeded` or `failed` |
| Can Guardian use Redis? | `guardian_redis_available` is 1. `guardian_redis_paused` is 1 from the fifth failure in a row until Redis answers a request again |
| How old are the flows? | `guardian_configuration_age_seconds`. It is infinite when there are none. After a start from saved flows, it counts from when they were saved |
| Does refreshing work? | `guardian_configuration_refreshes_total`, with the result `succeeded` or `failed` and a reason such as `unreachable`, or `rejected` when guardian-server refuses the credential |
| Which versions cannot be used? | `guardian_unusable_versions` has the value 1 for each, and [its label `effect`](#when-a-version-cannot-be-used) says what this means for requests |
| Which flows have a setting that this SDK cannot read? | `guardian_unreadable_settings` has the value 1 for each. `effect` is `last_setting` when the flow goes on with the last one, or `unprotected` when there is none, so that nothing enforces the flow here |
| Which keys does this instance accept, and which one does it use? | `guardian_keys` has the value 1 for each key, with the labels `key_id`, `fingerprint` and `active`. [Compare them when you replace a key](replace-the-key.md) |
| Did a `FlowRefusalListener` miss something? | `guardian_refusals_dropped_total` |

These are the names in Prometheus. In Micrometer, they have dots, such as `guardian.requests`. Flows are in the labels `flow` and `flow_id`, stages in `stage`, and versions in `version`. No label contains a value of a request, a user or a run.

The label `reason` of `guardian_requests_total`:

| Reason | What was wrong |
|---|---|
| `no_run` | The user has not started the flow, or the run has expired |
| `outdated` | The client sent an older state of a run with server-side storage, which has moved on since then or ended. Mostly a step was sent again after it was done |
| `owner` | The run belongs to another user, or to a user while nobody is signed in |
| `before_enforce` | The flow is enforced now, but its run broke a rule in `MONITOR`, or moved on in `CONTEXT_ONLY`. The user has to start again |
| `order`, `repetition` | The stage cannot come now, or not this often |
| `too_early`, `too_late` | The time since the stage before |
| `request_check` | The request check failed |
| `matcher` | A request matcher failed, so nobody knows which stage it is |
| `body_too_large` | An expression needs a body that is larger than `guardian.body.max-request-size` |
| `busy` | Another request of the same run is being handled |
| `unavailable` | Guardian cannot check the request, for example because Redis does not answer. With `result="not_checked"` and the flow `unknown`, [it passed unchecked](#requests-that-passed-unchecked) |

Alerts that are worth having:

```text
guardian_configuration_age_seconds > 600
increase(guardian_configuration_refreshes_total{reason="rejected"}[10m]) > 0
guardian_redis_available == 0
guardian_unusable_versions{effect!="waiting"} > 0
guardian_unreadable_settings > 0
increase(guardian_stages_total{result="not_saved"}[10m]) > 0
increase(guardian_requests_total{result="not_checked",reason="unavailable"}[10m]) > 0
```

### Requests that passed unchecked

When Guardian has a defect before it knows whether a request belongs to a flow, the request passes, **also if its flow is enforced**. Otherwise a defect would stop your whole application. **This does not depend on what a client sends:** Guardian reads a request only while it asks a flow, and an enforced flow answers 503 when that fails. The last alert above tells you, and the log has an error that begins with `A request was not checked and passed`.

The usual reason is a library in a version that does not fit, and then the error names a `NoSuchMethodError` or a `NoClassDefFoundError`. Go back to the last release of your application, or to the versions of Spring Boot. [Decision 28](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/decisions.md#28-failures-and-load) has all cases.

### Traffic of each version

`guardian_requests_total` and `guardian_stages_total` have the label `version`, with the number that the console shows, such as `7`:

| The request | `version` |
|---|---|
| Has a run | The version of the run, which can be older than the published one |
| Starts a run, or has none that it can continue | The version that new runs use |
| Has a run whose version nobody knows, or comes while this application can use no version. For example, a version is not loaded yet, or Redis does not answer | `unknown` |

This shows how many requests per second each version of a flow gets, over all instances:

```text
sum by (flow, flow_id, version) (rate(guardian_requests_total[5m]))
```

After a publication, the new version rises and the old one falls to nothing, once its last runs have ended. This shows whether a new version blocks a larger part of its requests than the one before:

```text
sum by (flow, flow_id, version) (rate(guardian_requests_total{result=~"blocked|would_block"}[5m]))
  / sum by (flow, flow_id, version) (rate(guardian_requests_total[5m]))
```

**A series only exists after its first request, and goes away with its version:** when no run can have the version any more, or when the flow is renamed or no longer runs here. [What the series cost](performance.md#series-of-the-metrics) says how many there can be.

### When a version cannot be used

This mostly means that the version needs a newer SDK. `guardian_unusable_versions` has two labels that say how urgent it is. `mode` is `enforce`, `monitor`, `context_only`, or `off` for a flow that is switched off, and `effect` is one of these:

| `effect` | What happens to requests |
|---|---|
| `older_version` | New runs go on with an older version. The flow protects its requests, but with the older rules |
| `unavailable` | There is no older one. In `ENFORCE`, all requests for its stages in this application get 503 |
| `unprotected` | **Nothing protects at least one stage.** Not even its request matcher can be read, so its requests pass, also in `ENFORCE` |
| `runs_in_progress` | New runs do not need it. Only the requests of runs that already have it get 503 |
| `waiting` | Nothing changes. A new version waits until every instance can use it, and this application cannot. The console names it |

Two alerts that should wake somebody up:

```text
guardian_unusable_versions{mode="enforce",effect="unprotected"} > 0
guardian_unusable_versions{mode="enforce",effect="unavailable"} > 0
```

The way out is the same for all of them: update the SDK of this application, or publish an older version again. The log and the health have the same details.

For percentiles, set `management.metrics.distribution.percentiles-histogram.guardian.overhead=true`.

## Health

`/actuator/health` has a part `guardian`. It is `UP`, or `UNKNOWN` when something needs attention, and its details say what. It is never `DOWN`, because Guardian must not take your application out of service. `management.health.guardian.enabled=false` removes it.

When `refreshFailed` is there, the last flows stay in use, and changes in the console do not reach this application. This is also so after a start with saved flows. `upToDateAt` says how old they are.

## Log

The log has every reason for which requests are refused. When there are many, it has the first 5 of each kind in a minute, and then their number. The same holds for warnings and errors that requests cause, so nobody can fill your disk with requests.

```text
Flow "Pay for a booking" (ID 12) blocked a request for stage "Pay" of version 7: it cannot follow stage "Book"
```

In `MONITOR`, the same line says `would block` instead of `blocked`, and the request passes:

```text
Flow "Pay for a booking" (ID 12) would block a request for stage "Pay": the request has no cookie of this flow
```

**The version is the one of the run,** which can be older than the published one: a run keeps the version that it started with. So look at this version in the console when you want to know which rule was meant. There is no version when the request has no run.

When a request check fails, the log names the part that failed. The parts are what `&&` joins:

```text
its request check failed. It is not true that request.body.price == context.price
```

This is the text of the expression from the console, at most 200 characters of it. The log never has the values of the request. So never write a secret into an expression.

**A text and a number are never equal.** `"4111"` from a path or a form is not `4111` from JSON. When this is the reason, the log says so, and also when an expression fails because it joins or orders the two. `string(context.tripId)` makes a text of the number.

**"No handler of this application fits stage ..."** means that a matcher has a method or a path that the application does not answer, so nobody can do the stage. The log names the first 5 and counts the others, and the console shows them all. Compare the two: Guardian sees the path with `spring.mvc.servlet.path`, but without `server.servlet.context-path`. Guardian only says this when it is certain, and says nothing for an application whose handlers it cannot see, such as one with functional endpoints. The one exception is a filter of yours that answers some of all paths itself. Then the warning is wrong, and goes away in the console once somebody has done the stage. [Decision 39](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/decisions.md#39-what-an-instance-reports) has the details.

## React to refused requests

To react in your application, for example to alert somebody, declare a bean:

```java
import io.github.prottayray.guardian.spring.FlowRefusalListener;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

@Configuration
class GuardianAlerts {

    // Alerts is a class of your application.
    @Bean
    FlowRefusalListener alertOnRefusals(Alerts alerts) {
        return refusal -> {
            if (refusal.blocked()) {
                alerts.send(refusal.flowName() + ": " + refusal.reason());
            }
        };
    }
}
```

It runs in a thread of its own, so it can neither delay nor break a request. Never tell the client the reason: it can show somebody who guesses that a value exists. When a listener is so slow that 1,000 refusals wait for it, it does not hear about more.
