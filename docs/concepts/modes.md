# Monitor and Enforce

The mode says what a flow does with a request that breaks it. It belongs to the setting of an environment, so a flow can have another mode in each.

| Mode | A request that breaks the flow | Values for your code | Use it |
|---|---|---|---|
| **Monitor** | Passes, and is reported as *would block* | Yes | To introduce a flow, and in an incident |
| **Enforce** | Is blocked with 409 before your code runs | Yes | When the reports are clean |
| **No checks** | Passes, and nothing is reported | Yes | When you only want to pass values on |

In files, logs and the API, they are `MONITOR`, `ENFORCE` and `CONTEXT_ONLY`.

## First watch, then enforce

Your flow is a description of how clients behave. In a real application, some do not behave as anybody thought. So introduce every flow like this:

1. Publish it in **Monitor**. Nobody is blocked.
2. Look at what it reports, in the log of your services or [on the dashboard](../operate/monitoring.md). Wait at least as long as a user can be in the middle of the flow.
3. Correct the flow or the client until only those requests are left that should fail.
4. Change to **Enforce**. Only users whose run broke a rule before have to start again.

## When it goes wrong

Change the flow back to **Monitor**. All services let requests pass again within 30 seconds, without a deployment. [When something goes wrong](../operate/incidents.md) has the steps, also for when you cannot reach the console.

## When Guardian itself has a problem

Guardian must never be the reason why your application is down. So what happens depends on the mode, and on how much Guardian knows:

- **guardian-server is down:** nothing changes. Your services go on with the flows they have.
- **Your Redis is down:** in *Enforce*, stages with server-side storage answer 503, because a payment could otherwise count twice. Everything else goes on. In *Monitor*, all requests pass.
- **Guardian fails inside your service** before it knows whether a request belongs to a flow: the request passes, and a metric and an error in the log say so.

[When something fails](../java-sdk/troubleshooting.md) has every case. [Change the mode of a flow](../java-sdk/change-the-mode.md) says who has to start again after which change.
