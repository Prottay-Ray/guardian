# 5. Publish: first watch, then enforce

You replace the running flow with your own, first without blocking anybody.

**You need** version 1 of *My booking* from [lesson 4](4-try-it-out.md).

## Switch the other flow off

*Booking* and *My booking* check the same requests. With both, a user would need a run of each. So switch the first one off:

1. Choose **Flows**, then **Booking**, and then the tab **Environments**.
2. In *Development*, use the switch in the column **On**.

## Publish in Monitor

1. Go to **Flows**, then **My booking**, and open the tab **Environments**.
2. Choose **Publish** in *Development*.
3. Leave the mode on **Monitor**, and choose **Publish to Development**.

![The dialog Publish a version, with version 1, Development and the mode Monitor.](../images/publish-light.webp)

The dialog now shows how the version starts:

![Version 1 waits until all instances have it.](../images/published-light.webp)

Guardian waits until **every** running instance of both services has the version. So a user never gets from a service that knows the flow to one that does not. This takes up to 30 seconds.

**You should see** that the version is in use by both instances. Then choose **Done**.

## See what would be blocked

Pay without a booking, as in the first lesson:

```bash
curl --json '{"bookingId": "1", "amount": 40}' http://localhost:8082/payments
```

**You should see** a payment. Nothing was blocked. But the log of the service knows it:

```bash
docker compose --file examples/booking/compose.yaml logs --tail 5 payment-service
```

```text
Flow "My booking" (ID 2) would block a request for stage "Pay": the request has no cookie of this flow
```

In a real application, you would now wait for some days and read these lines. Maybe an old app skips a step, or somebody calls the endpoint in another way. You find out before a user is blocked.

## Enforce

1. In the tab **Environments** of *My booking*, choose **Change** in the row.
2. Choose **Enforce**. The dialog says what this means for users who are in the middle of the flow.
3. Choose **Apply to Development**.

![Changing the mode to Enforce. The dialog says that users whose run has already broken the flow have to start it again.](../images/enforce-light.webp)

Wait until the dialog says that both instances use it, and pay without a booking again:

```bash
curl --json '{"bookingId": "1", "amount": 40}' http://localhost:8082/payments
```

**You should see** status 409. Your own flow protects the shop now.

**Next:** [Change a flow, and go back](6-change-and-go-back.md)
