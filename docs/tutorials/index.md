# Tutorials

These lessons show every important feature with the same small example: a shop that sells tickets for a concert. Two services work together, and **neither of them checks anything**. Guardian does.

```mermaid
flowchart LR
    A["Create booking<br/>POST /bookings<br/><i>booking-service</i>"] -->|within 30 min| B["Pay<br/>POST /payments<br/><i>payment-service</i>"]
    B -->|within 30 min| C["Payment received<br/>POST /payments/received<br/><i>payment-service</i>"]
    C -->|within 30 min| D["Confirm booking<br/>POST /bookings/{id}/confirm<br/><i>booking-service</i>"]
```

The browser of the customer sends every request except *Payment received*. That one comes from the payment provider.

## The lessons

Each lesson takes 5 to 10 minutes, and says what you should see after every step. They build on each other, so take them in order. If you only want to see the idea, the first one is enough.

| Lesson | You learn |
|---|---|
| 1. [Start the example and try to cheat](1-start-and-cheat.md) | What Guardian does for a user, and for somebody who cheats |
| 2. [Read a flow in the console](2-read-a-flow.md) | What a flow consists of, and why a request was blocked |
| 3. [Build the flow yourself](3-build-a-flow.md) | Stages, checks, storage and lookups |
| 4. [Try it out before anybody else does](4-try-it-out.md) | How to test a flow without any application |
| 5. [Publish: first watch, then enforce](5-publish.md) | How to introduce a flow without blocking anybody by mistake |
| 6. [Change a flow, and go back](6-change-and-go-back.md) | Versions, comparing, and undoing a change in seconds |
| 7. [Pass values between services](7-pass-values.md) | How code uses what an earlier request stored |
| 8. [Let a payment count exactly once](8-pay-once.md) | Old cookies, ten payments at once, and a Redis that is down |
| 9. [Work together](9-work-together.md) | Accounts, access levels, and who changed what |
| 10. [Let a coding agent prepare a flow](10-coding-agent.md) | What an agent can do for you, and what it never can |
| 11. [See it in the metrics](11-metrics.md) | The dashboard, and what to look at |

To connect an application of your own right away, go to [Protect your first service](../start/first-service.md).

## What you need

- Git, and a current version of Docker
- `curl` 7.82 or later, because the lessons use `--json`. `curl --version` says which one you have
- About 4 GB of free memory for Docker

Everything runs only on your computer, and [one command](1-start-and-cheat.md#stop) removes it.
