# Guardian

Guardian makes sure that requests reach your backend services in the right order, and carries values from one request to the next.

A checkout is a good example. A booking has to be created before it can be paid for, and paid for before it is confirmed. Usually every service checks this with its own code and its own tables. With Guardian you draw the flow once, publish it, and the services enforce it:

```mermaid
flowchart LR
    A["Create booking<br/>POST /bookings"] -->|within 5 min| B["Pay<br/>POST /payments"]
    B -->|within 15 min| C["Confirm<br/>POST /bookings/confirm"]
    X["Confirm without paying"] -. blocked .-> C
```

- **Order across services.** A flow can cover several services, with branches, loops, time limits and repetition.
- **Context between requests.** A booking ID or an amount stays available to later requests, in an encrypted cookie or in Redis, without a table of your own.
- **Safe to introduce.** A flow can first only report what it would block, and enforce later. Each environment has its own setting.
- **No waiting for a central server.** Services load their flows in the background. No request of your application waits for guardian-server.
- **Self-hosted.** Everything runs in your own infrastructure, under the Apache 2.0 license.

It is for teams with several backend services who want to protect multi-step processes such as checkouts, sign-ups and approvals. Guardian is not a workflow engine: your applications keep running their own business logic, and Guardian decides whether a request may reach it.

> **Not released yet.** You can build, publish and enforce flows across services, with runs in the cookie or in Redis. A webhook without a cookie finds its run by a value such as a payment ID. [docs/status.md](docs/status.md) says what works today.

## The parts

| Repository | What it does |
|---|---|
| [guardian-server](https://github.com/Prottay-Ray/guardian-server) | Stores flows, people and credentials, and delivers the configuration to your services |
| [guardian-console](https://github.com/Prottay-Ray/guardian-console) | The web console where people build and publish flows |
| [guardian-java-sdk](https://github.com/Prottay-Ray/guardian-java-sdk) | Runs in your Spring Boot services and enforces the flows |
| guardian | This repository: documentation, deployment and examples |

## Try it

```bash
git clone https://github.com/Prottay-Ray/guardian.git
cd guardian
docker compose --file examples/booking/compose.yaml up --detach --wait
```

This starts Guardian with two small services that share a flow. The first start builds everything and takes several minutes. Then try to pay for a booking that does not exist:

```bash
curl --json '{"bookingId": "1", "amount": 40}' http://localhost:8082/payments
```

Guardian blocks the request before it reaches the payment service. [The example](examples/booking/README.md) goes on from there, and [this guide](docs/quickstart.md) starts Guardian without the example.

## Documentation

- [Booking example](examples/booking/README.md): two services, one flow, and requests that are blocked
- [Start Guardian on your computer](docs/quickstart.md), without the example
- [Protect your first service](docs/connect-a-service.md): connect your own Spring Boot application in ten minutes
- [Architecture](docs/architecture.md): the parts, what happens when one fails, and who has to trust whom
- [Guardian in production](docs/production.md), with a [Helm chart](deploy/helm/guardian/README.md)
- [Coding agents](docs/coding-agents.md): let Claude Code and others explain and prepare flows, without access to Production
- [Monitoring](deploy/monitoring/README.md): a Grafana dashboard and alerts for Prometheus
- [Operations](docs/operations.md): backup, updates, new keys, and what to do when something is wrong
- [Specification](docs/specification.md): the concepts and rules of Guardian
- [Roadmap](docs/roadmap.md): what the first release contains, and what it leaves out
- [Status](docs/status.md): what works today
- [Contributing](CONTRIBUTING.md), [security](SECURITY.md) and [changes](CHANGELOG.md)

## License

[Apache License 2.0](LICENSE)
