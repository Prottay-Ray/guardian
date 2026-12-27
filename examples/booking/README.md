# Booking example

Two small Spring Boot services share one flow. Neither of them checks whether a booking exists, what it costs or whether it was paid. Guardian does.

The browser sends every request except *Payment received*. That one comes from the payment provider, which knows nothing about the cookies of the user.

```mermaid
flowchart LR
    A["Create booking<br/>POST /bookings<br/><i>booking-service</i>"] -->|within 30 min| B["Pay<br/>POST /payments<br/><i>payment-service</i>"]
    B -->|within 30 min| C["Payment received<br/>POST /payments/received<br/><i>payment-service</i>"]
    C -->|within 30 min| D["Confirm booking<br/>POST /bookings/{id}/confirm<br/><i>booking-service</i>"]
```

## Start

You need Git, `curl` and a current version of Docker. In the folder of this repository:

```bash
docker compose --file examples/booking/compose.yaml up --detach --wait
```

This starts Guardian and both services, creates the flow and publishes it to Development in the mode `ENFORCE`. The first start says `denied` for the images, because none are published yet, and then builds them from the sources, which takes several minutes. Then it waits one more minute, because a new version takes effect after 60 seconds.

### If a port is taken

The console uses port 3000, the server 8080, the booking service 8081 and the payment service 8082, all only on this computer. Choose others like this. Every later `docker compose` command needs them too, so set them once for the terminal, and use the same ones in the addresses below:

```bash
export GUARDIAN_CONSOLE_PORT=3100 GUARDIAN_SERVER_PORT=8180 BOOKING_SERVICE_PORT=8181 PAYMENT_SERVICE_PORT=8182
```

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

Keep a copy of the cookie from before the payment, for the next section. Then pay the right amount:

```bash
cp /tmp/booking /tmp/booking-before-payment
```

```bash
curl --cookie /tmp/booking --cookie-jar /tmp/booking --json "{\"bookingId\": \"$id\", \"amount\": 40}" http://localhost:8082/payments
```

Copy the `id` of the payment from the answer:

```bash
payment=paste-the-id-here
```

Now confirm the booking. It is blocked with `FLOW_VIOLATION`, because nobody has received the money yet:

```bash
curl --cookie /tmp/booking --cookie-jar /tmp/booking --request POST "http://localhost:8081/bookings/$id/confirm"
```

Play the payment provider, and say that the money is there. This request has no cookie:

```bash
curl --include --header "Provider-Secret: only-for-this-example" --json "{\"paymentId\": \"$payment\", \"amount\": 40}" http://localhost:8082/payments/received
```

The answer is `204`. Guardian found the run by the ID of the payment. Confirm the booking again, and now it works:

```bash
curl --cookie /tmp/booking --cookie-jar /tmp/booking --request POST "http://localhost:8081/bookings/$id/confirm"
```

Send the payment, the message of the provider or the confirmation again, and it is blocked: this run of the flow has ended. Only a new booking works, because it starts a new run.

## Try to pay twice

An attacker can keep an old cookie and send it again. This is the payment that just worked, with the cookie from before the payment:

```bash
curl --cookie /tmp/booking-before-payment --json "{\"bookingId\": \"$id\", \"amount\": 40}" http://localhost:8082/payments
```

It is blocked with `FLOW_RUN_OUTDATED`, because this run has already moved on from there. A customer whose response got lost sees the same, so the text asks them to check whether the step is done.

## Look at it in the console

This shows the password of the administrator. Sign in at <http://localhost:3000>:

```bash
docker compose --file examples/booking/compose.yaml logs setup
```

Open the flow *Booking*, and choose the stage *Pay* to see the check that stopped the wrong amount. Then change the mode in Development to *Monitor*, wait 30 seconds, and pay without a booking again. The request now passes, and the log of the payment service says that it would have been blocked. This is how you introduce a flow in a running system: first watch, then enforce.

## Look at the metrics

This also starts Prometheus and Grafana:

```bash
docker compose --file examples/booking/compose.yaml --profile monitoring up --detach --wait
```

The dashboard is at <http://localhost:3001>. Send some requests from above again, and it shows within half a minute what was let through, what was blocked and why. [Monitoring](../../deploy/monitoring/README.md) explains how to use the same dashboard and alerts for your own services.

## How it works

| File | What to see there |
|---|---|
| [BookingController.java](booking-service/src/main/java/io/github/prottayray/guardian/example/booking/BookingController.java) | Stores the ID and the price of the booking with `flowContext.put`, and reads the ID of the payment |
| [PaymentController.java](payment-service/src/main/java/io/github/prottayray/guardian/example/payment/PaymentController.java) | Has no check at all, and still nobody can pay the wrong amount |
| [ProviderAuthentication.java](payment-service/src/main/java/io/github/prottayray/guardian/example/payment/ProviderAuthentication.java) | Makes sure that only the payment provider reports a payment, before Guardian sees the request |
| [application.properties](booking-service/src/main/resources/application.properties) | Everything that a service needs to know about Guardian |
| [flow.json](flow.json) | The flow, as the console shows it. The tests use the same file |
| [PaymentFlowTest.java](payment-service/src/test/java/io/github/prottayray/guardian/example/payment/PaymentFlowTest.java) | Tests the payment service in the middle of the flow, without guardian-server, Redis or the booking service |
| [setup.py](setup.py) | Creates the services, credentials and the flow through the API, instead of by hand in the console |

The booking service uses Spring Boot 4 and the payment service Spring Boot 3.5. They never call each other. The browser carries the run, or a reference to it, from one to the other in an encrypted cookie. So both must have the same key, use the same Redis and be reachable under the same host name.

### How the message of the provider finds its run

A payment provider has no cookie of the user. So the flow looks for a value that both sides know:

| Stage | Setting | Value |
|---|---|---|
| Pay | Index parameters | `{"payment": [context.paymentId]}` |
| Payment received | *Found by lookup*, with lookup parameters | `{"payment": [request.body.paymentId]}` |

A lookup only says which run is meant, not who is asking. Without the check in `ProviderAuthentication`, every user could report their own payment as received. Providers often send a message twice. The second one is blocked, so the code behind it runs once.

### Why the payment uses server-side storage

Each stage chooses where the run is until the next one. The flow uses both ways:

| After | Storage | Why |
|---|---|---|
| Create booking | Client-side: only in the encrypted cookie | Everybody can call it, so it must not store anything. Thousands of bookings without a payment leave nothing in Redis |
| Pay | Server-side: in Redis | It must count exactly once. Redis notices the old cookie, and of ten payments at the same moment one passes. The provider can only find runs in Redis |
| Payment received | Server-side: in Redis | The provider cannot give the user a new cookie. The old one still leads to the run |

The Redis of the example is only for the two services. When it is down, *Pay* answers `503` and nobody can pay twice, while new bookings still work. Try it with `docker compose --file examples/booking/compose.yaml stop runs-redis`, and `start` instead of `stop` afterwards.

## Stop

```bash
docker compose --file examples/booking/compose.yaml --profile monitoring down
```

Add `--volumes` to also delete the flow, the accounts and the secrets. This deletes the images that the first start built, and the cookies:

```bash
docker image rm guardian-booking-example:main ghcr.io/prottay-ray/guardian-server:main ghcr.io/prottay-ray/guardian-console:main
rm -f /tmp/booking /tmp/booking-before-payment
```

## Test

[PaymentFlowTest](payment-service/src/test/java/io/github/prottayray/guardian/example/payment/PaymentFlowTest.java) shows how you test your own services: its users have already booked, and it takes two seconds. [Test your application](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/testing.md#test-your-application) explains it. To run it, you need Java 17 and the SDK in your local Maven repository, as in [Protect your first service](../../docs/connect-a-service.md). In this folder:

```bash
./gradlew test
```

`./test.sh` runs these tests in Docker. Then it starts the example as a separate project, walks through the flow in both modes, tries to pay twice, sends messages of the payment provider, stops Redis in between, checks the metrics in Prometheus, and removes everything again.
