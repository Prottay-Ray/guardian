# Booking example

Two small Spring Boot services share one flow. Neither of them checks whether a booking exists, what it costs or whether it was paid. Guardian does.

```mermaid
flowchart LR
    A["Create booking<br/>POST /bookings<br/><i>booking-service</i>"] -->|within 30 min| B["Pay<br/>POST /payments<br/><i>payment-service</i>"]
    B -->|within 30 min| C["Confirm booking<br/>POST /bookings/{id}/confirm<br/><i>booking-service</i>"]
```

## Start

You need Git, `curl` and a current version of Docker. In the folder of this repository:

```bash
docker compose --file examples/booking/compose.yaml up --detach --wait
```

This starts Guardian and both services, creates the flow and publishes it to Development in the mode `ENFORCE`. The first start builds everything from the sources, which takes several minutes. Then it waits one more minute, because a new version takes effect after 60 seconds.

## Try to cheat

Pay without a booking:

```bash
curl --include --cookie /tmp/booking --cookie-jar /tmp/booking --json '{"bookingId": "1", "amount": 40}' http://localhost:8082/payments
```

The answer is `409` with the code `FLOW_RUN_NOT_FOUND`. The request never reached the code of the payment service. Its log says why:

```bash
docker compose --file examples/booking/compose.yaml logs payment-service
```

Now book a concert, and copy the `id` from the answer:

```bash
curl --cookie /tmp/booking --cookie-jar /tmp/booking --json '{"event": "concert"}' http://localhost:8081/bookings
```

```bash
id=paste-the-id-here
```

Try to pay 1 instead of 40. Guardian compares the amount with the price that the booking service stored in the flow, and answers `FLOW_VIOLATION`:

```bash
curl --cookie /tmp/booking --cookie-jar /tmp/booking --json "{\"bookingId\": \"$id\", \"amount\": 1}" http://localhost:8082/payments
```

## Do it right

```bash
curl --cookie /tmp/booking --cookie-jar /tmp/booking --json "{\"bookingId\": \"$id\", \"amount\": 40}" http://localhost:8082/payments
```

```bash
curl --cookie /tmp/booking --cookie-jar /tmp/booking --request POST "http://localhost:8081/bookings/$id/confirm"
```

Send the last request again, and it is blocked: this run of the flow has ended.

## Look at it in the console

This shows the password of the administrator. Sign in at <http://localhost:3000>:

```bash
docker compose --file examples/booking/compose.yaml logs setup
```

Open the flow *Booking*. Change its mode in Development to *Monitor*, wait 30 seconds, and pay without a booking again. The request now passes, and the log of the payment service says that it would have been blocked. This is how you introduce a flow in a running system: first watch, then enforce.

## How it works

| File | What to see there |
|---|---|
| [BookingController.java](booking-service/src/main/java/io/github/prottayray/guardian/example/booking/BookingController.java) | Stores the ID and the price of the booking with `flowContext.put`, and reads the ID of the payment |
| [PaymentController.java](payment-service/src/main/java/io/github/prottayray/guardian/example/payment/PaymentController.java) | Has no check at all, and still nobody can pay the wrong amount |
| [application.properties](booking-service/src/main/resources/application.properties) | Everything that a service needs to know about Guardian |
| [flow.json](flow.json) | The flow, as the console shows it |
| [setup.py](setup.py) | Creates the services, credentials and the flow through the API, instead of by hand in the console |

The booking service uses Spring Boot 4 and the payment service Spring Boot 3.5. They never call each other. The browser carries the run from one to the other in an encrypted cookie, so both must have the same key and be reachable under the same host name.

## What it does not stop yet

Both waiting times keep the run in the cookie (`CLIENT`). Somebody who keeps the cookie from before the payment can send it again and pay a second time. A real payment uses `SERVER`: the run is then in Redis, and the stage counts exactly once. The SDK does not support this yet, and the example will use it as soon as it does.

## Stop

```bash
docker compose --file examples/booking/compose.yaml down
```

Add `--volumes` to also delete the flow, the accounts and the secrets.

## Test

`./test.sh` starts the example as a separate project, walks through the flow in both modes, and removes everything again.
