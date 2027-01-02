# 11. See it in the metrics

You look at the dashboard that answers the question before every *Enforce*: what would be blocked?

**You need** the running example.

## Start the dashboard

```bash
docker compose --file examples/booking/compose.yaml --profile monitoring up --detach --wait
```

This adds Prometheus and Grafana. Open <http://localhost:3001>. You do not have to sign in.

## Send some requests

Two of them are fine, and three are not:

```bash
for i in 1 2; do
  curl --silent --output /dev/null --json '{"event": "concert"}' http://localhost:8081/bookings
done
for i in 1 2 3; do
  curl --silent --output /dev/null --json '{"bookingId": "1", "amount": 40}' http://localhost:8082/payments
done
```

**You should see** them on the dashboard within half a minute.

![The dashboard in Grafana: how many requests passed and were blocked, where they were refused and why, and how long the checks took.](../images/dashboard-light.webp)

| Look at | To find out |
|---|---|
| **Would be blocked** | Whether you can change a flow from *Monitor* to *Enforce*. Everything here would fail for your users |
| **Where requests are refused** | The stage and the reason |
| How long the checks take | What Guardian costs in your services |

The same dashboard, and alerts that wake somebody only when it matters, are ready for your own services. [Monitoring](../operate/monitoring.md) says how to add them.

## Clean up

This removes the example with everything in it:

```bash
docker compose --file examples/booking/compose.yaml --profile monitoring down --volumes
```

```bash
rm -f /tmp/booking /tmp/booking-before-payment
```

## What next

- [Protect your first service](../start/first-service.md), now with an application of your own
- [Recipes](../recipes/index.md) for checkouts, sign-ups, approvals and webhooks
- [Guardian in production](../operate/production.md)
