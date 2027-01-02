# Client-side and server-side storage

After each stage, the run has to be kept somewhere until the next request. You choose the place for every stage.

| Question | Client-side | Server-side |
|---|---|---|
| Where the run is | In a cookie of the client, encrypted | In a Redis of your services |
| In the console | Dashed teal connector | Solid violet connector |
| What you have to run | Nothing | A Redis that all services of the flow share |
| Can somebody skip a step, or read or change values? | No | No |
| Can somebody repeat a step by sending an old cookie again? | **Yes,** until the run expires | **No.** The step counts exactly once |
| Can a webhook find the run without the cookie? | No | Yes, by a value such as the payment ID |
| Longest wait for the next step | 24 hours for all steps together | 30 days |

```mermaid
flowchart LR
    subgraph client["Client-side"]
        direction LR
        b1["Browser<br/>has the encrypted run"] <--> s1["Your service"]
    end
    subgraph server["Server-side"]
        direction LR
        b2["Browser<br/>has only a reference"] <--> s2["Your service"] <--> r[("Your Redis<br/>has the encrypted run")]
    end
```

**guardian-server never sees a run,** with either of them.

## Which one to choose

1. **Begin with client-side.** It needs nothing, and nobody can fill a store with it.
2. **Use server-side for everything that must count exactly once,** such as a payment or a coupon. A stage counts exactly once when it, or the stage right before it, has server-side storage. The console shows a seal on such a stage.
3. **Use server-side before a webhook,** because a caller without the cookie can only find a run in Redis.
4. **Avoid server-side on a first stage that anybody can call.** Every call would take room in your Redis. The console warns about it.

The [booking example](../tutorials/8-pay-once.md) uses both: a booking stays in the cookie, and from the payment on, the run is in Redis. Thousands of bookings that nobody pays leave nothing behind, and still no payment counts twice.

> [!IMPORTANT]
> Guardian counts requests, and not effects. When your service crashes after it charged a card and before the run was saved, the user can send the request again. Keep using idempotency keys for payment providers.

[Server-side storage](../java-sdk/server-side-storage.md) in the guide for the SDK has the setup of Redis, the rights it needs, and all promises in detail.
