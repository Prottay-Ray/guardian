<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/banner-dark.svg">
    <img src="docs/images/banner-light.svg" alt="Guardian. The right order. The right values. Every request is checked against what really happened before. Paying 45 instead of 450 is blocked, and so is confirming without paying.">
  </picture>
</h1>

<p align="center">
  <a href="https://github.com/Prottay-Ray/guardian/actions/workflows/ci.yml"><img src="https://github.com/Prottay-Ray/guardian/actions/workflows/ci.yml/badge.svg?branch=main" alt="State of CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-Apache_2.0-2457d6" alt="License: Apache 2.0"></a>
  <img src="https://img.shields.io/badge/Spring_Boot-3.5_%7C_4-0b7a66" alt="Works with Spring Boot 3.5 and 4">
  <img src="https://img.shields.io/badge/self--hosted-6a45c9" alt="Self-hosted">
</p>

<p align="center">
  <a href="https://prottay-ray.github.io/guardian/"><b>Website</b></a> ·
  <a href="#try-it">Try it</a> ·
  <a href="docs/start/first-service.md">Protect your first service</a> ·
  <a href="docs/tutorials/index.md">Tutorials</a> ·
  <a href="docs/operate/production.md">Production</a> ·
  <a href="docs/agents/set-up.md">Coding agents</a> ·
  <a href="docs/reference">Reference</a>
</p>

**Guardian checks each request to your backend services against what really happened before it: which steps succeeded, when, and with which values.**

A login proves who sends a request. A schema proves that it is well formed. Neither knows that this booking costs 450, that it was never paid, or that this payment was already used. So every team writes these checks again, in every service, and one that is forgotten is a hole. With Guardian you draw the process once, and your services enforce it together:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/editor-dark.webp">
  <img src="docs/images/editor-light.webp" alt="The flow editor of Guardian with four stages: Create booking, Pay, Payment received and Confirm booking. The settings of Pay are open next to the flow.">
</picture>

## What it stops

| Somebody tries to | Guardian knows |
|---|---|
| Pay 45 for a booking of 450 | The price that the booking service stored |
| Confirm without paying, or after a payment that failed | Which steps **succeeded**, not only which were sent |
| Pay for one booking and confirm another | The booking that this run is about |
| Use the same payment twice, or a price that has expired | That the step counts exactly once, and how long it may take |
| Skip to a step in another service | The whole flow, in every service |

All of these requests can be well formed and come from a user who is signed in. They never reach your code.

## What makes it different

<table>
  <tr>
    <td width="33%" valign="top"><b>Values, not only order</b><br>A check compares any field of a request with what an earlier step stored, even when another service did it: <code>request.body.amount == context.price</code></td>
    <td width="33%" valign="top"><b>Values that only matter now</b><br>A locked price, a seat on hold or the ID of a payment session reaches the next service, without a table for it, an extra call or trust in the browser.</td>
    <td width="33%" valign="top"><b>Nothing to rewrite</b><br>Guardian does not run your process, it guards it. Storing a value for later is one line, and you can take Guardian out again.</td>
  </tr>
  <tr>
    <td valign="top"><b>Watch first, then enforce</b><br>A flow can start by only reporting what it would block. You see its effect on real traffic before anybody is stopped.</td>
    <td valign="top"><b>Fast, and independent</b><br>Checks run inside your services, in <a href="docs/java-sdk/performance.md">about 0.1 ms, or 1 ms with Redis</a>. No request waits for guardian-server.</td>
    <td valign="top"><b>Ready for your organization</b><br>Access levels, single sign-on, an audit log, metrics and alerts. <a href="docs/agents/set-up.md">Coding agents</a> can prepare flows, but never change production.</td>
  </tr>
</table>

> [!NOTE]
> The booking example is simple on purpose, to show how Guardian works. A check against a table that the service has anyway can stay in your code. Guardian helps most with [values that only matter for some minutes](docs/start/does-it-fit.md#values-that-only-matter-for-some-minutes), and with steps in other services.

It fits checkouts, bookings, sign-ups, approvals, refunds, and every other process that takes several requests. It works next to your API gateway and your login, and replaces neither.

**See why, before you publish.** Try a flow out with requests in the console. Here somebody pays 45, but the booking costs 450:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/try-out-blocked-dark.webp">
  <img src="docs/images/try-out-blocked-light.webp" alt="Trying out a flow. Pay is blocked with status 409, because the amount in the request is 45 and the price in the context is 450.">
</picture>

## Try it

You need Git, `curl` and a current version of Docker.

### With your AI agent

Give this to Claude Code, Codex, Cursor or another agent that can run commands on your computer:

```text
Start Guardian on this computer and show me what it does:
https://github.com/Prottay-Ray/guardian

1. Check that Git, curl and Docker Compose work, and that the ports 3000, 8080, 8081 and 8082
   are free. If one is taken, use another one, as examples/booking/README.md describes. Never
   stop or change anything that already runs here.
2. Clone the repository into a new folder, and start the example as examples/booking/README.md
   says. The first start builds everything and takes several minutes.
3. Go through docs/tutorials/1-start-and-cheat.md and docs/tutorials/8-pay-once.md with curl:
   first try to cheat, then do it right, then try to pay twice. Show me each answer, and say in one sentence why Guardian allowed or blocked the
   request.
4. Tell me the address of the console, and the command that shows me the password. Do not print
   the password yourself. Say what I should look at first in the console.
5. Finish with the commands that stop everything, and that delete all it created, with the
   images. Do not run them.
```

[Set up your agent](docs/agents/set-up.md#ask-for-a-whole-task) has prompts to connect a service of your own, to prepare a flow, and to run Guardian for your team.

### By hand

```bash
git clone https://github.com/Prottay-Ray/guardian.git
cd guardian
docker compose --file examples/booking/compose.yaml up --detach --wait
```

This starts Guardian with two small services that share a flow. The first start builds everything and takes several minutes. Then try to pay for a booking that does not exist:

```bash
curl --json '{"bookingId": "1", "amount": 40}' http://localhost:8082/payments
```

Guardian blocks the request before it reaches the payment service:

```json
{
  "type": "about:blank",
  "title": "Conflict",
  "status": 409,
  "detail": "This step has no beginning, took too long, or is already done. Check that before you start again.",
  "code": "FLOW_RUN_NOT_FOUND"
}
```

[The tutorials](docs/tutorials/index.md) go on from there: you read the flow, build it yourself, publish it, and try to pay twice.

## Use it in your application

You need Java 17 and Spring Boot 3.5 or 4. SDKs for more languages and frameworks are planned.

1. **Add one dependency** and a few settings to your services.
2. **Draw the flow** in the console, or let your coding agent prepare it.
3. **Publish it in *Monitor*,** see what it would block, and then switch to *Enforce*.

A simple flow needs no Redis, no new table and no change to your code. A controller only has to know Guardian when it stores a value for later requests, or uses one:

```java
@PostMapping("/payments")
Payment pay(@RequestBody Card card) {
    long bookingId = flowContext.get("bookingId", Long.class).orElseThrow();
    return payments.pay(bookingId, card);
}
```

[Protect your first service](docs/start/first-service.md) goes through all of it in about ten minutes.

## Documentation

| I want to | Read |
|---|---|
| Know what Guardian is, and whether it fits | [What is Guardian?](docs/start/what-is-guardian.md) and [Does it fit?](docs/start/does-it-fit.md) |
| Try every feature step by step | [Tutorials](docs/tutorials/index.md) with the booking example |
| Connect my own application | [Protect your first service](docs/start/first-service.md) |
| Copy a flow | [Recipes](docs/recipes/index.md) for a checkout, a webhook, a sign-up, an approval, a refund and a quote |
| Use the console | [The console](docs/console/index.md), page by page |
| Write code with the SDK | [Pass values](docs/java-sdk/context.md), [test](docs/java-sdk/testing.md), [find mistakes](docs/java-sdk/troubleshooting.md) and [the rest](docs/java-sdk) |
| Understand how it works | [Flows](docs/concepts/flows.md), [architecture](docs/concepts/architecture.md) and [security](docs/concepts/security.md) |
| Run it for my company | [Guardian in production](docs/operate/production.md), [Kubernetes](docs/operate/kubernetes.md), [monitoring](docs/operate/monitoring.md) and [incidents](docs/operate/incidents.md) |
| Let a coding agent help | [Set up your agent](docs/agents/set-up.md), and [what it can never do](docs/agents/tools-and-limits.md) |
| Look something up | [Reference](docs/reference): settings, expressions, codes, metrics and limits |

## Status

**Not released yet.** Everything described here works and is tested together, but no version is published. [Status](docs/status.md) says how each part was tested, and what was not. The [roadmap](docs/roadmap.md) says what the first release contains, and what comes later. All parts are released together under one version number.

## The four repositories

| Repository | What it does |
|---|---|
| guardian | Start here: documentation, deployment and examples |
| [guardian-server](https://github.com/Prottay-Ray/guardian-server) | Stores flows, people and credentials, and delivers flows to your services |
| [guardian-console](https://github.com/Prottay-Ray/guardian-console) | The web console where people build and publish flows |
| [guardian-java-sdk](https://github.com/Prottay-Ray/guardian-java-sdk) | Runs in your Spring Boot services and enforces the flows |

## Contributing

[CONTRIBUTING.md](CONTRIBUTING.md) says where a change belongs and how to test it. Please report vulnerabilities as [SECURITY.md](SECURITY.md) says, and not in an issue.

## License

[Apache License 2.0](LICENSE)
