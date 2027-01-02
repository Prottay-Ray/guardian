# 8. Let a payment count exactly once

You try to use the same booking twice, and then take the Redis of the services away.

**You need** the running example, and a booking that you have not paid yet. Create one, and keep its cookie twice:

```bash
curl --cookie-jar /tmp/booking --json '{"event": "concert"}' http://localhost:8081/bookings
```

```bash
id=paste-the-id-here
```

```bash
cp /tmp/booking /tmp/booking-before-payment
```

## Pay with an old cookie

Pay once, as a customer does:

```bash
curl --cookie /tmp/booking --cookie-jar /tmp/booking --json "{\"bookingId\": \"$id\", \"amount\": 40}" http://localhost:8082/payments
```

An attacker can copy a cookie and send it again later. Send the one from before the payment:

```bash
curl --cookie /tmp/booking-before-payment --json "{\"bookingId\": \"$id\", \"amount\": 40}" http://localhost:8082/payments
```

**You should see** status 409 with the code `FLOW_RUN_OUTDATED`.

**Why?** The run is in Redis since the payment, and Redis knows that it has moved on. The old cookie is real, but it is no longer true.

## Pay ten times at once

Two clicks on a button can arrive at the same moment, in two instances of your service. Create another booking, and send ten payments together:

```bash
curl --cookie-jar /tmp/booking --json '{"event": "concert"}' http://localhost:8081/bookings
```

```bash
id=paste-the-id-here
```

```bash
for i in 1 2 3 4 5 6 7 8 9 10; do
  curl --silent --output /dev/null --write-out '%{http_code}\n' --cookie /tmp/booking --json "{\"bookingId\": \"$id\", \"amount\": 40}" http://localhost:8082/payments &
done; wait
```

**You should see** `200` once and `409` nine times.

## Take Redis away

```bash
docker compose --file examples/booking/compose.yaml stop runs-redis
```

Book again, and try to pay:

```bash
curl --cookie-jar /tmp/booking --json '{"event": "concert"}' http://localhost:8081/bookings
```

```bash
id=paste-the-id-here
```

```bash
curl --cookie /tmp/booking --cookie-jar /tmp/booking --json "{\"bookingId\": \"$id\", \"amount\": 40}" http://localhost:8082/payments
```

**You should see** that the booking works, and the payment answers 503 with the code `FLOW_UNAVAILABLE`.

**Why?** Without Redis, nobody knows whether this payment was made before. Guardian prefers no payment to two. Everything that does not need Redis goes on.

Bring it back, and the same payment works after a few seconds:

```bash
docker compose --file examples/booking/compose.yaml start runs-redis
```

```bash
curl --cookie /tmp/booking --cookie-jar /tmp/booking --json "{\"bookingId\": \"$id\", \"amount\": 40}" http://localhost:8082/payments
```

## What this does not solve

Guardian makes sure that the **request** counts once. If your service crashes after it charged the card, and before the answer, the customer can try again. So keep sending an idempotency key to your payment provider. [Server-side storage](../java-sdk/server-side-storage.md) says what is promised, and what is not.

**Next:** [Work together](9-work-together.md)
