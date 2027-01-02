# 2. Read a flow in the console

You find the rules from the first lesson in the console, and the reason for a blocked request in the log.

**You need** the running example from [lesson 1](1-start-and-cheat.md).

## Sign in

This shows the email address and the password that the first start created:

```bash
docker compose --file examples/booking/compose.yaml logs --tail 9 setup
```

Open <http://localhost:3000> and sign in.

## Look at the flow

Choose **Flows** on the left, and then **Booking**.

![The page of a flow. Left the four stages with their connectors, right where it runs: in Development with version 1 and the mode Enforce.](../images/flow-page-light.webp)

Here you see the whole process on one page:

- **Each box is a stage:** one request, and the service that handles it.
- **Each arrow says how long the user has** for the next stage.
- **A dashed arrow** means that the run is in an encrypted cookie. **A solid one** means that it is in Redis. [Client-side and server-side storage](../concepts/storage.md) explains the difference.
- **A seal** marks the stages that count exactly once.
- **Where it runs** says which version applies in which environment, and what it does there.

## Find the check that stopped you

Open the tab **Versions** and choose **Version 1**. Select the stage **Pay**, and look at **Check it** on the right.

**You should see** the two conditions that a payment has to meet:

```text
request.body.bookingId == context.bookingId
request.body.amount == context.price
```

`request` is the request that arrives. `context` is what earlier stages stored. The second condition blocked your payment of 1.

## Find the reason in the log

The answer to the user does not say which rule failed, because that would help somebody who cheats. The log of the service does:

```bash
docker compose --file examples/booking/compose.yaml logs payment-service
```

**You should see** lines like these at the end:

```text
Flow "Booking" (ID 1) blocked a request for stage "Pay": the request has no cookie of this flow
Flow "Booking" (ID 1) blocked a request for stage "Pay" of version 1: its request check failed. It is not true that request.body.amount == context.price
```

They name the flow, the stage and the condition, and never a value of the user.

**Next:** [Build the flow yourself](3-build-a-flow.md)
