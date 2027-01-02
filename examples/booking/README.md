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

This starts Guardian and both services, creates the flow and publishes it to Development in the mode `ENFORCE`. The first start says `denied` for the images, because none are published yet, and then builds them from the sources, which takes several minutes.

### If a port is taken

The console uses port 3000, the server 8080, the booking service 8081 and the payment service 8082, all only on this computer. Choose others like this. Every later `docker compose` command needs them too, so set them once for the terminal, and use the same ones in the addresses below:

```bash
export GUARDIAN_CONSOLE_PORT=3100 GUARDIAN_SERVER_PORT=8180 BOOKING_SERVICE_PORT=8181 PAYMENT_SERVICE_PORT=8182
```

## Use it

The [tutorials](../../docs/tutorials/index.md) go through everything with this example, step by step:

| You want to | Lesson |
|---|---|
| Pay too little, pay without a booking, and then do it right | [Start the example and try to cheat](../../docs/tutorials/1-start-and-cheat.md) |
| See the flow in the console at <http://localhost:3000> | [Read a flow in the console](../../docs/tutorials/2-read-a-flow.md). It says how to get the password |
| Pay twice, with an old cookie and ten times at once | [Let a payment count exactly once](../../docs/tutorials/8-pay-once.md) |
| See it in Prometheus and Grafana | [See it in the metrics](../../docs/tutorials/11-metrics.md) |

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

[PaymentFlowTest](payment-service/src/test/java/io/github/prottayray/guardian/example/payment/PaymentFlowTest.java) shows how you test your own services: its users have already booked, and it takes two seconds. [Test your application](../../docs/java-sdk/testing.md) explains it. To run it, you need Java 17 and the SDK in your local Maven repository, as in [Protect your first service](../../docs/start/first-service.md). In this folder:

```bash
./gradlew test
```

`./test.sh` runs these tests in Docker. Then it starts the example as a separate project, walks through the flow in both modes, tries to pay twice, sends messages of the payment provider, stops Redis in between, checks the metrics in Prometheus, and removes everything again.
