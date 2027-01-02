# 1. Start the example and try to cheat

You start the shop, and then try to get a ticket without paying for it.

**You need** Git, `curl` and Docker. [All requirements](index.md#what-you-need)

## Start

```bash
git clone https://github.com/Prottay-Ray/guardian.git
cd guardian
```

```bash
docker compose --file examples/booking/compose.yaml up --detach --wait
```

This starts Guardian and both services, and publishes the flow *Booking*. The first start says `denied` for the images, because none are published yet, and then builds them from the sources, which takes several minutes.

**You should see** `Healthy` or `Started` for every container, and then your prompt again.

> [!TIP]
> Is a port taken? The example uses 3000, 8080, 8081 and 8082, all only on this computer. [Choose others](../../examples/booking/README.md#if-a-port-is-taken), and use them in the addresses below.

## Pay without a booking

```bash
curl --json '{"bookingId": "1", "amount": 40}' http://localhost:8082/payments
```

**You should see** that it is blocked:

```json
{"type":"about:blank","title":"Conflict","status":409,"detail":"This step has no beginning, took too long, or is already done. Check that before you start again.","code":"FLOW_RUN_NOT_FOUND"}
```

**Why?** A payment can only follow a booking, and nobody has booked. The request never reached the code of the payment service.

## Pay less than the price

Book a concert, which costs 40. `--cookie-jar` keeps the cookie, as a browser does:

```bash
curl --cookie-jar /tmp/booking --json '{"event": "concert"}' http://localhost:8081/bookings
```

Copy the `id` from the answer, and keep it for the next commands:

```bash
id=paste-the-id-here
```

Now pay 1 instead of 40:

```bash
curl --cookie /tmp/booking --cookie-jar /tmp/booking --json "{\"bookingId\": \"$id\", \"amount\": 1}" http://localhost:8082/payments
```

**You should see** status 409 with the code `FLOW_VIOLATION`.

**Why?** The booking service stored the price in the run of the user. The flow compares it with the amount of the payment. The two services never talked to each other.

## Do it right

Keep a copy of the cookie for [lesson 8](8-pay-once.md), and pay the right amount:

```bash
cp /tmp/booking /tmp/booking-before-payment
```

```bash
curl --cookie /tmp/booking --cookie-jar /tmp/booking --json "{\"bookingId\": \"$id\", \"amount\": 40}" http://localhost:8082/payments
```

**You should see** the payment with an `id`. Keep that one too:

```bash
payment=paste-the-id-here
```

Be impatient, and confirm the booking before the money is there:

```bash
curl --cookie /tmp/booking --cookie-jar /tmp/booking --request POST "http://localhost:8081/bookings/$id/confirm"
```

It is blocked with `FLOW_VIOLATION`, because *Payment received* is missing. So play the payment provider. It has no cookie of the customer:

```bash
curl --include --header "Provider-Secret: only-for-this-example" --json "{\"paymentId\": \"$payment\", \"amount\": 40}" http://localhost:8082/payments/received
```

**You should see** status 204. Guardian found the right customer by the ID of the payment. Now confirm again:

```bash
curl --cookie /tmp/booking --cookie-jar /tmp/booking --request POST "http://localhost:8081/bookings/$id/confirm"
```

**You should see** the booking with the status `CONFIRMED`. Send the same command once more, and it is blocked: this run has ended.

## What happened

| Request | Result | Because |
|---|---|---|
| Pay without a booking | Blocked | No run |
| Pay 1 | Blocked | The price in the run is 40 |
| Pay 40 | Passed | |
| Confirm before the money is there | Blocked | A step is missing |
| The provider reports the payment | Passed | The ID of the payment leads to the run |
| Confirm | Passed | |
| Confirm again | Blocked | The run has ended |

All these rules are in one flow. In the next lesson, you look at it.

## Stop

Leave the example running for the next lessons. Whenever you are done, this removes it with everything in it:

```bash
docker compose --file examples/booking/compose.yaml --profile monitoring down --volumes
```

**Next:** [Read a flow in the console](2-read-a-flow.md)
