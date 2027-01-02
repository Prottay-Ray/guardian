# 4. Try it out before anybody else does

You send invented requests through your flow. No application gets them, and nothing is stored.

**You need** the editor with your flow from [lesson 3](3-build-a-flow.md).

## Try the whole flow

1. Choose **Try it out** in the bar at the top.
2. Choose **Try the whole flow**.

![The panel Try it out below the flow. All four stages are marked as done.](../images/try-out-light.webp)

Guardian writes one request for each stage that fits your rules, and sends them in order.

**You should see** **Done** at all four stages.

## Cheat

Guardian cannot know what a booking costs, so it stored the word `example` as the price. Say that it is 40, and pay only 1:

1. Select the first request, `POST /bookings`. Under **Stored in the context**, change the value of `price` to `40`.
2. Select the second request, `POST /payments`. Under **Request**, replace the amount in **Body** with `1`, without quotation marks.

![The request for Pay is blocked with status 409. The panel shows that the amount in the request is 1, and the price in the context is 40.](../images/try-out-blocked-light.webp)

**You should see** **Pay is blocked with status 409** after a moment. Below it are the conditions, and for the one that failed, both values. The later stages are blocked too, because the payment is missing.

Change the amount to `40`, and the payment is done.

**Go to this check** leads to the setting behind it.

## Look at more

- **Run after it** shows what the run contains after a request, and where it is kept.
- **Response** is what your application would answer. Change the status to `500`, and the stage no longer counts.
- **Time since the request before** lets time pass. Set it to 31 minutes, and the run has expired.
- **Paste curl** takes commands that you have already. Guardian takes cookies, tokens and the address out before it reads them.

> [!NOTE]
> A request that fits no stage is marked in amber as **No stage matches**. It is not blocked: Guardian lets it through unchecked. Most mistakes in real flows are a path that fits nothing, and here you find them.

## Finalize

When you are happy with the flow, choose **Finalize**, and confirm.

![The question before finalizing.](../images/finalize-light.webp)

A finalized version never changes again. So what you have tested is exactly what will run.

**Next:** [Publish: first watch, then enforce](5-publish.md)
