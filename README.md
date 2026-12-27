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
  <a href="#try-it">Try it</a> ·
  <a href="docs/connect-a-service.md">Protect your first service</a> ·
  <a href="docs/architecture.md">Architecture</a> ·
  <a href="docs/production.md">Production</a> ·
  <a href="docs/coding-agents.md">Coding agents</a> ·
  <a href="docs/specification.md">Specification</a>
</p>

**Guardian checks each request to your backend services against what really happened before it: which steps succeeded, when, and with which values.**

A login proves who sends a request. A schema proves that it is well formed. Neither knows that this booking costs 450, that it was never paid, or that this payment was already used. So every team writes these checks again, in every service, and one that is forgotten is a hole. With Guardian you draw the process once, and your services enforce it together:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/flow-editor-dark.png">
  <img src="docs/images/flow-editor-light.png" alt="The flow editor of Guardian. Create booking leads to Pay, and Pay leads to Confirm. The settings of one stage are open next to the flow.">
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
    <td width="33%" valign="top"><b>Context for your code</b><br>The booking ID or the price is there in the next service, without a table, an extra call or trust in the browser.</td>
    <td width="33%" valign="top"><b>Nothing to rewrite</b><br>Guardian does not run your process, it guards it. Storing a value for later is one line, and you can take Guardian out again.</td>
  </tr>
  <tr>
    <td valign="top"><b>Watch first, then enforce</b><br>A flow can start by only reporting what it would block. You see its effect on real traffic before anybody is stopped.</td>
    <td valign="top"><b>Fast, and independent</b><br>Checks run inside your services, in <a href="https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/operation.md#what-it-costs">about 0.1 ms, or 1 ms with Redis</a>. No request waits for guardian-server.</td>
    <td valign="top"><b>Ready for your organization</b><br>Access levels, single sign-on, an audit log, metrics and alerts. <a href="docs/coding-agents.md">Coding agents</a> can prepare flows, but never change production.</td>
  </tr>
</table>

It fits checkouts, bookings, sign-ups, approvals, refunds, and every other process that takes several requests. It works next to your API gateway and your login, and replaces neither.

**See why, before you publish.** Try a flow out with requests in the console. Here somebody pays 45, but the booking costs 450:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/try-out-dark.png">
  <img src="docs/images/try-out-light.png" alt="Trying out a flow. Pay is blocked with status 409, because the amount in the request is 45 and the price in the context is 450.">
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
3. Go through that README with curl: first try to cheat, then do it right, then try to pay
   twice. Show me each answer, and say in one sentence why Guardian allowed or blocked the
   request.
4. Tell me the address of the console, and the command that shows me the password. Do not print
   the password yourself. Say what I should look at first in the console.
5. Finish with the commands that stop everything, and that delete all it created, with the
   images. Do not run them.
```

To protect a service of your own, go into its folder and use [the prompt of the SDK](https://github.com/Prottay-Ray/guardian-java-sdk#with-your-ai-agent). There is also one [to prepare a flow](https://github.com/Prottay-Ray/guardian-console#with-your-ai-agent) and one [to run Guardian for your team](https://github.com/Prottay-Ray/guardian-server#with-your-ai-agent).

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

[The example](examples/booking/README.md) goes on from there, and shows the flow in the console.

## Use it in your application

You need Java 17 and Spring Boot 3.5 or 4.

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

[Protect your first service](docs/connect-a-service.md) goes through all of it in about ten minutes.

## Documentation

| I want to | Read |
|---|---|
| See a flow at work | [Booking example](examples/booking/README.md) |
| Start Guardian without the example | [Quickstart](docs/quickstart.md) |
| Connect my own application | [Protect your first service](docs/connect-a-service.md) |
| Decide whether Guardian fits | [Architecture](docs/architecture.md): the parts, what happens when one fails, and who has to trust whom |
| Run it in production | [Guardian in production](docs/production.md), the [Helm chart](deploy/helm/guardian/README.md), [monitoring](deploy/monitoring/README.md) and [operations](docs/operations.md) |
| Let a coding agent help with flows | [Coding agents](docs/coding-agents.md): Claude Code and others, without access to Production |
| Know the exact rules | [Specification](docs/specification.md) |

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

[CONTRIBUTING.md](CONTRIBUTING.md) says where a change belongs and how to test it. Please report vulnerabilities as [SECURITY.md](SECURITY.md) says, and not in an issue. [CHANGELOG.md](CHANGELOG.md) lists what changed.

## License

[Apache License 2.0](LICENSE)
