# 7. Pass values between services

You look at the few lines of Java behind the values that the flow compares.

**You need** the folder of the example. Nothing has to run.

## Store a value

Open [BookingController.java](../../examples/booking/booking-service/src/main/java/io/github/prottayray/guardian/example/booking/BookingController.java). After it created the booking, it stores two values:

```java
flowContext.put("bookingId", booking.id());
flowContext.put("price", booking.price());
```

`flowContext` is a bean that the starter of Guardian provides. What you store belongs to the run of this user, and the next service has it too. The user cannot read or change it.

These are the values that your flow reads as `context.bookingId` and `context.price`.

## Use a value

Later, the same service confirms the booking and wants to know with which payment:

```java
String paymentId = flowContext.get("paymentId", String.class).orElse("none");
```

The **payment** service stored `paymentId`. The two services have no address of each other, no shared table and no queue. The run brought the value along.

**See it in the log** of the booking you confirmed in lesson 1:

```bash
docker compose --file examples/booking/compose.yaml logs booking-service
```

```text
Confirmed booking 56f5a9af-… with payment 8f77aea8-…
```

## What the code does not do

Open [PaymentController.java](../../examples/booking/payment-service/src/main/java/io/github/prottayray/guardian/example/payment/PaymentController.java). It believes what the request says about the booking and the amount, because the flow checks both before this code runs.

**Should you write code like this?** Keep the checks that protect your data, such as whether the booking belongs to the user. Leave the order of requests, and the values that come from earlier requests, to the flow. Otherwise every service needs them, and one forgets it.

## Good to know

- Values are texts, numbers, lists or maps. Store IDs and prices, and not whole objects. A cookie has room for about 2,500 bytes of values.
- A value is only kept when the step succeeds.
- Storing nothing is fine too. Then the flow only checks the order.

[Pass values on](../java-sdk/context.md) has all details.

**Next:** [Let a payment count exactly once](8-pay-once.md)
