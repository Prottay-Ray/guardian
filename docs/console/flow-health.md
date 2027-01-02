# See whether a flow protects

A flow can be published and still protect nothing, for example because of a mistake in a path. So the running services report what they can do, and the page of the flow says it.

![The page of a flow, with where it runs and whether all instances use it.](../images/flow-page-light.webp)

## What the page can say

| You see | What it means, and what to do |
|---|---|
| **In use by all connected instances** | Everything works |
| **No request yet** at a stage | Maybe nobody used it yet, or its path fits nothing. Send one request to find out |
| A stage that **fits no handler** of the application | The path is wrong. Correct it in a new version. Only possible to tell for usual controllers of Spring MVC |
| **No instance is connected** | The service does not run, or has no [credential](services.md#create-a-credential) for this environment |
| A service that **has no Redis** | A stage has server-side storage, and the service has [no Redis](../java-sdk/server-side-storage.md#set-up-redis). In *Enforce*, its requests are answered with 503 |
| **Cannot use this version** | Usually the SDK is too old. The page says whether users are blocked now |
| **Cannot read the setting** of this flow | The SDK is too old for it. **No change of this flow reaches the service, not even switching it off.** Update the SDK there. Until then, [switch the flow off in the service](../java-sdk/switch-off.md) if you have to |
| A service that **only monitors this flow** | Somebody set [`guardian.monitored-flows`](../java-sdk/switch-off.md) in the service |

Red means that it does not work, amber that something needs attention, and grey that nobody knows yet.

The log of a service names a version by its number and its ID. The page of the version has the same **ID of this version**.

The first request of a stage shows within about 30 seconds. After you changed the path or the service of a stage, it starts again.

## Prove it

The report says that requests arrive, and not that wrong ones are stopped. So send one request in the wrong order to each stage, in an environment without real users, and see that it is refused. In *Monitor*, the log of the service names it.

Later, [the metrics](../operate/monitoring.md) show how many requests pass and how many are blocked.
