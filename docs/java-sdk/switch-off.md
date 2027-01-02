# Switch Guardian off

There are three ways to stop Guardian from blocking requests, from gentle to complete. Choose the first one that helps:

| Way | Applies to | How fast | What stays |
|---|---|---|---|
| Change the flow to *Monitor* in the console | One flow, in all services | Within 30 seconds, no restart | Everything, but nothing is blocked |
| `guardian.monitored-flows=12` | The flows with these IDs, in this application | After a restart | Everything, but these flows block nothing here |
| `guardian.enabled=false` | All flows, in this application | After a restart | Nothing |

## A flow blocks requests that it should not

The best way is to change the mode of the flow to `MONITOR` in the console. It applies in all services within 30 seconds. When you cannot do this, for example because the flow belongs to another team that sleeps:

1. **Find the ID of the flow.** It is in the log, after its name: `Flow "Pay for a booking" (ID 12) blocked a request ...`. It is also the label `flow_id` of the metrics.
2. **Set `guardian.monitored-flows=12`** and restart the application. Several IDs are separated by commas. As an environment variable, it is `GUARDIAN_MONITOREDFLOWS`, without an underscore between the words.
3. **Look at the log.** A warning names the flows that this application only monitors, and another one the IDs that it does not know.

This application then blocks nothing because of this flow. Everything else goes on: it reports `would_block`, and the values of the flow are there. No other flow changes, and nothing ever gets stricter.

**Other services still enforce the flow.** They also block users whose run broke a rule in this application. To stop this, set the property in all services of the flow.

When the reason is gone, remove the property and restart. Users whose run broke a rule in the meantime have to start the flow again, [as after `MONITOR`](change-the-mode.md). The health shows `monitoredFlows`, and the console shows it too, so nobody forgets it.

## Switch Guardian off

When Guardian itself has to go, and not only one flow, set `guardian.enabled=false`, or the environment variable `GUARDIAN_ENABLED=false`, and restart the application. To keep the values and the reports, [only monitor the flows](#a-flow-blocks-requests-that-it-should-not) instead.

| Part | With `guardian.enabled=false` |
|---|---|
| Requests | All pass, also those that `ENFORCE` would block. **Nobody checks their order and their values any more** |
| Cookies of Guardian | Not read, not set and not removed |
| `FlowContext` | Still there, so your code starts. `get` returns nothing, `runs()` is empty, and `put` has no effect |
| guardian-server and Redis | No connection, and no thread of Guardian |
| Metrics and health | Nothing of Guardian, so alerts on its metrics stay silent |
| All other properties of Guardian | Not read, so they can also be missing or wrong |

A warning at every start says it:

```text
Guardian is switched off by the property guardian.enabled. No request is checked, and FlowContext has no values. ...
```

**Other services of a flow still enforce it.** A stage in this application no longer moves the run on, with client-side and with server-side storage. So the other services block these users at their next stage: with `FLOW_RUN_NOT_FOUND` when the flow begins in this application, otherwise with `FLOW_VIOLATION`. A stage here that should count exactly once can be done again and again. To stop a whole flow:

1. **Change it to `MONITOR` in the console, or switch it off there.** This applies in all services within 30 seconds.
2. **When you cannot, set `guardian.enabled=false` in all services of the flow.** Until all their instances have restarted, those with Guardian still block users who were at one without it. The same is true while the instances of a single service restart one after the other.

To switch Guardian on again, remove the property and restart. Users who did a stage in the meantime have to start the flow again.

**In a native image, the property is fixed when you build it.** Setting it to `false` later does not switch Guardian off, and a warning at every start says that it is still on. Build a new image with `guardian.enabled=false`, or use one of the other ways. The same is true on the JVM with `spring.aot.enabled=true`.
