# 3. Build the flow yourself

You build the same flow again from an empty page. Afterwards you know every important setting of a stage.

**You need** the running example from [lesson 1](1-start-and-cheat.md), and you are [signed in](2-read-a-flow.md#sign-in).

## Create the flow

1. Choose **Flows**, and then **New flow**.
2. Call it `My booking`.
3. Choose the project **Booking example**. It has the two services.
4. Choose **Start building**.

![The dialog New flow with the name My booking and the project Booking example.](../images/new-flow-light.webp)

The editor is empty. On the left are the services of the project.

![The empty editor. It offers to add the first stage, and has the services booking-service and payment-service on the left.](../images/editor-empty-light.webp)

## Add the first stage

1. Choose **booking-service** on the left.
2. On the right, name the stage `Create booking`.
3. Set **Path** to `/bookings`. **Method** is already `POST`.

![The editor with its first stage. The settings on the right ask four questions: match the request, find the run, check it, and keep the run.](../images/editor-first-stage-light.webp)

**You should see** the stage on the canvas with `POST /bookings`. It says that **Every matching request begins its own run**, because it is the first one.

The settings on the right always ask the same four questions:

| Question | Meaning |
|---|---|
| **Match the request** | Which request is this stage? |
| **Find the run** | Which user is it? |
| **Check it** | Is the request allowed now, with these values? |
| **Keep the run** | Where does Guardian remember it until the next stage, and for how long? |

## Add the other stages

A new stage follows the one that is selected, and Guardian connects them. So choose the services in this order:

| Service on the left | Name | Path |
|---|---|---|
| **payment-service** | `Pay` | `/payments` |
| **payment-service** | `Payment received` | `/payments/received` |
| **booking-service** | `Confirm booking` | `/bookings/{}/confirm` |

`{}` stands for a part of the path that changes, here the ID of the booking.

**You should see** four connected stages, each with **within 30 min** to the next one.

Right now the flow knows only the order. Somebody could still pay 1, or pay for one booking and confirm another. So add the values.

## Check the payment

Select **Pay**. Go to **Check it** and then to **Request check**.

1. Choose **Expression**.
2. Enter:

   ```text
   request.body.bookingId == context.bookingId && request.body.amount == context.price
   ```

Where do `context.bookingId` and `context.price` come from? The booking service stores them with [one line of code each](7-pass-values.md).

## Let the payment count once

Still at **Pay**, go to **Keep the run** and choose **Server-side**. The run is now in Redis from here on, and nobody can use an old cookie again.

The provider has to find this run later. So go to the values that make the run findable, below the storage:

1. Choose **Add a group**, and name it `payment`.
2. Enter `context.paymentId` as its value.

## Let the provider find the run

Select **Payment received**. The provider has no cookie of the user.

1. Under **Find the run**, choose **Found by lookup**.
2. Choose **Use “payment”**. This is the group from before.
3. Enter `request.body.paymentId` as its value.
4. Under **Request check**, choose **Expression** and enter `request.body.amount == context.price`.

**You should see** the sentence *Finds the runs that Pay made findable*. Guardian has changed the storage of this stage to server-side by itself. Otherwise it would give the run of a customer to whoever sends the request.

## Check the confirmation

Select **Confirm booking**, and enter this as the expression of its **Request check**:

```text
request.path == "/bookings/" + context.bookingId + "/confirm"
```

Without it, somebody could pay for one booking and confirm another.

## Done

![The finished flow in the editor: four stages, the first connector dashed and the others solid, and No problems in the bar at the top.](../images/editor-light.webp)

**You should see** **No problems** in the bar at the top, and the seal on the last three stages, because they count exactly once.

Does it say something else? Select it, and Guardian shows what is missing and where.

Your work is kept while you are signed in, and **Save draft** keeps it for everybody in the project. Leave the editor open for the next lesson.

**Next:** [Try it out before anybody else does](4-try-it-out.md)
