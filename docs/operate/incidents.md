# When something goes wrong

## When a flow blocks the wrong requests

Do this first, and look for the reason afterwards:

1. Open the flow in the console, and choose **Environments**.
2. Find the environment, choose **Change**, and select **Monitor**. Requests pass again within 30 seconds, and the log still says what is wrong with them.

This helps everybody at once, also users who are in the middle of the flow.

If the last version is the reason, publish the one before it afterwards. A version that was in use within the last 30 days is back at once, **but only for new runs.** Users who started with the wrong version go on with it until they start again or their run ends. So stay in *Monitor* until then: 24 hours at most, or longer when a flow has server-side storage with longer time limits.

### When you cannot change the flow

The flow may belong to another team, or guardian-server may be down. In the console, the tab **Flows** of your service shows every flow that can block it, with its ID and whom to ask. Whoever runs a service can also let its requests pass alone:

| Set in the service, and restart it | What happens |
|---|---|
| `guardian.monitored-flows=12`, with the ID of the flow. Several are separated by commas | This service only monitors the flow, and the console shows a warning at it. Other services still enforce it, also for users who broke a rule here. As an environment variable, it is `GUARDIAN_MONITOREDFLOWS`. **Remove it when the flow is corrected** |
| `guardian.enabled=false`, or the environment variable `GUARDIAN_ENABLED=false` | Guardian [does nothing at all in this service](../java-sdk/switch-off.md#switch-guardian-off), and a warning at every start says so. The service also gets no values from earlier requests, so an application that needs them does not work. **Other services still enforce their flows, and block users who did a stage here.** To stop a whole flow without the console, set it in all of its services. In a native image, it is fixed when you build it |

## When something else is wrong

Look at the log of your service first. Guardian writes one clear line for each problem.

| You see | Reason and remedy |
|---|---|
| Users get 409 with `FLOW_RUN_NOT_FOUND` | They took longer than the time limit of a stage, or their client does not send the cookie. Or they sent a last step again that had already worked. The log of the service has the exact reason |
| Users get 409 with `FLOW_RUN_OUTDATED` | They sent a step again that is already done, for example because the response got lost, or used an old tab. When this happens often, let the application [show them the result](../java-sdk/blocked-requests.md#when-the-last-step-comes-twice) |
| Users get 409 with `FLOW_VIOLATION` | The request came in the wrong order, too early or too often, or its content failed a check. The log says which |
| Users get 503 with `FLOW_UNAVAILABLE` | Guardian could not check the request. Usually the Redis for runs cannot be reached, or the service has none configured. The log names the flows and the missing properties |
| Only some services accept a run | Their keys differ. Compare the *Fingerprints of the Guardian keys* that each service logs at its start |
| `The Guardian configuration cannot be loaded` | guardian-server cannot be reached, or refuses the service. The service goes on with the flows that it has |
| guardian-server answers a service with 401 | The answer never says why. The log of guardian-server does, and so does the metric `guardian_sdk_rejections_total`. Often it is a revoked credential, or a clock that is more than 5 minutes wrong |
| `The clock of this computer is … seconds behind the clock of guardian-server` | Synchronise the clocks. Time limits of flows depend on them |
| A change does not arrive | The page of the flow says how many instances have received it, and names the services that are missing |
| Everybody is signed out | The Redis of the server lost its data. They sign in again |
| Everybody has to wait after wrong passwords of one person | guardian-server does not know your load balancer. Set [`GUARDIAN_TRUSTED_PROXIES`](networks.md#behind-a-proxy) |
