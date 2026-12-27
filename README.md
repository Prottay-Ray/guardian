<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/banner-dark.svg">
    <img src="docs/images/banner-light.svg" alt="Guardian. Requests in the right order. Draw the flow once, and your services enforce it.">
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

**Guardian makes sure that requests reach your backend services in the right order, and carries values from one request to the next.**

A booking has to be created before somebody pays for it, and paid for before it is confirmed. Usually every service checks this with its own code and its own tables. With Guardian you draw the flow once and publish it, and your services enforce it:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/flow-editor-dark.png">
  <img src="docs/images/flow-editor-light.png" alt="The flow editor of Guardian. Create booking leads to Pay, and Pay leads to Confirm. The settings of one stage are open next to the flow.">
</picture>

It is for teams with several backend services who want to protect multi-step processes such as checkouts, sign-ups and approvals. Guardian is not a workflow engine: your applications keep running their own business logic, and Guardian decides whether a request may reach it.

## What it does

<table>
  <tr>
    <td width="33%" valign="top"><b>Order across services</b><br>A flow can cover several services, with branches, loops, time limits and repetition.</td>
    <td width="33%" valign="top"><b>Context between requests</b><br>A booking ID or an amount stays available to later requests, in an encrypted cookie or in Redis, without a table of your own.</td>
    <td width="33%" valign="top"><b>Safe to introduce</b><br>A flow can first only report what it would block, and enforce later. Each environment has its own setting.</td>
  </tr>
  <tr>
    <td valign="top"><b>No waiting for a central server</b><br>Services load their flows in the background. No request of your application waits for guardian-server.</td>
    <td valign="top"><b>Ready for teams</b><br>Projects with access levels, single sign-on, an audit log, metrics and alerts.</td>
    <td valign="top"><b>Works with coding agents</b><br>They explain and prepare flows for you, with fewer rights than you have, and never change production.</td>
  </tr>
</table>

Before you publish a flow, you can try it out with requests, and see what Guardian would block and why:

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

Guardian needs Java 17 and Spring Boot 3.5 or 4 in your services. You add one dependency and a few settings, and draw the flow in the console. A controller only has to know Guardian when it wants to use a value from an earlier request:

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
