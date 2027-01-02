# What is Guardian?

Guardian checks each request to your backend services against **what really happened before it**: which steps succeeded, when, and with which values.

Many processes take several requests: book, pay, confirm. A user can send each of them directly, in any order, with any values. A login proves who sends a request, and a schema proves that it is well formed. Neither knows that this booking costs 450, that it was never paid, or that this payment was used before.

So every team writes these checks again, in every service, and one that is forgotten is a hole. With Guardian, you draw the process once as a [flow](../concepts/flows.md), and your services enforce it together.

![The flow Booking in the console: Create booking, Pay, Payment received and Confirm booking, each with its request, its service and the time until the next one.](../images/flow-light.webp)

## What it stops

| Somebody tries to | Guardian knows |
|---|---|
| Pay 45 for a booking of 450 | The price that the booking service stored |
| Confirm without paying, or after a payment that failed | Which steps **succeeded**, not only which were sent |
| Pay for one booking and confirm another | The booking that this run is about |
| Use the same payment twice, or a price that has expired | That the step counts exactly once, and how long it may take |
| Skip to a step in another service | The whole flow, in every service |

## How it works

```mermaid
flowchart LR
    user(["User"]) -->|requests| service
    subgraph service["Your service"]
        sdk["Guardian SDK"] -->|"only allowed requests"| code["Your code"]
    end
    console["Console<br/>you draw flows"] --> server["guardian-server<br/>stores and publishes them"]
    server -.->|"flows, every 30 seconds"| sdk
```

1. **You draw a flow** in the console and publish it.
2. **The SDK in your services** gets it in the background, and checks each request before your code runs. That takes [about 0.1 ms](../java-sdk/performance.md).
3. **The state of each user** travels in an encrypted cookie, or is in your own Redis.

guardian-server never sees a request of your users, and no request waits for it. When it is down, your services go on.

## What it is not

- **Not a workflow engine.** It does not run your process. It guards the requests, and you can take it out again.
- **Not a login, an API gateway or a rate limiter.** It works next to them.

[Does Guardian fit?](does-it-fit.md) has both lists in detail.

## Next

| You want to | Go to |
|---|---|
| See it at work in ten minutes | [Start the example and try to cheat](../tutorials/1-start-and-cheat.md) |
| Protect an application of yours | [Protect your first service](first-service.md) |
| Understand the ideas | [Flows, stages and runs](../concepts/flows.md) |
| Decide for your company | [Architecture](../concepts/architecture.md), [security](../concepts/security.md) and [what it costs](../java-sdk/performance.md) |
| Let your coding agent do it | [Set up your agent](../agents/set-up.md) |
