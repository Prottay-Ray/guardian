# Flows, stages and runs

A **flow** is the allowed order of requests, such as *create a booking, pay, confirm*. You draw it once in the console. Your services enforce it together, and none of them needs to know the others.

![The flow Booking in the console: Create booking, Pay, Payment received and Confirm booking, each with its request, its service and the time until the next one.](../images/flow-light.webp)

## Stages

Each request of a flow is a **stage**. It belongs to one service and answers four questions:

| Question | Example |
|---|---|
| **Which request is it?** | `POST /payments` |
| **Which run does it belong to?** | The one in the cookie of the client, or one that is found by a value of the request |
| **What is checked?** | `request.body.amount == context.price`, and how soon or how often it can come |
| **Where is the run kept afterwards?** | In an encrypted cookie for 30 minutes, or [in your Redis](storage.md) |

**Connectors** lead from a stage to the ones that can come next. A stage can have several, which are alternatives, and a connector to itself when it can happen again, such as three tries for a code.

A flow has exactly one first stage and at least one last stage. Whoever sends a later request without the first one is blocked.

> [!WARNING]
> Guardian leaves requests alone that fit no stage. So a path that is written wrong protects nothing. The page of a flow says which stages no handler fits, and which had no request yet.

## Runs

A **run** is the way of one user through a flow. It starts with the first stage, and remembers which steps **succeeded**, when, and with which values. A step counts when your application answers with a status below 400, or as you decide with a check of the response.

```mermaid
sequenceDiagram
    participant Browser
    participant Booking as booking-service
    participant Payment as payment-service
    Browser->>Booking: POST /bookings
    Note over Booking: A run starts.<br/>It keeps bookingId and price
    Booking-->>Browser: 200, and the run in an encrypted cookie
    Browser->>Payment: POST /payments, amount 1
    Note over Payment: The price of the run is 40
    Payment-->>Browser: 409, blocked
    Browser->>Payment: POST /payments, amount 40
    Payment-->>Browser: 200, and the run moves on
```

- **A run keeps the version it started with.** When you publish a new version, users in the middle of the flow finish with the old one.
- **A browser has one run of a flow at a time.** Starting again, for example in a second tab, replaces the one before.
- **A run ends** after its last stage, when nobody goes on within the time of a stage, and after 30 days at the latest.

## The context

Your code can store values in the run, such as the ID of a booking or its price. This is the **context**. Later stages can compare it with their request, and later code can read it, also in another service. The user cannot read or change it. [Pass values on](../java-sdk/context.md) shows the code.

## Versions

You change a flow as a **draft**. When you finalize it, it becomes a **version** that never changes again, so everybody can trust what was tested. [Publishing](../console/publish.md) then decides where a version runs.

## Next

- [Client-side and server-side storage](storage.md)
- [Monitor and Enforce](modes.md)
- [See a flow at work](../tutorials/1-start-and-cheat.md)
