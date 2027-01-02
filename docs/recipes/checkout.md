# Checkout

**The problem:** the browser sends the amount of a payment. Somebody who changes it pays 1 for everything. Or they skip the payment and go straight to the last page.

```mermaid
flowchart LR
    A["Create order<br/>POST /orders"] -->|"30 min<br/>client-side"| B["Pay<br/>POST /orders/{}/payment"]
    B -->|"30 min<br/>server-side"| C["Place order<br/>POST /orders/{}/complete"]
```

| Stage | Request check | Storage |
|---|---|---|
| Create order | | Client-side, so that orders nobody pays for cost nothing |
| Pay | The order of this run, and its total | Server-side, so that it counts exactly once |
| Place order | The order of this run | |

## The code

Where the order is created, store what has to stay the same:

```java
flowContext.put("orderId", order.id());
flowContext.put("total", order.total());
```

The payment and the last step need no code for this.

## Good to know

- **Compare the ID in the path too.** Otherwise somebody pays for a cheap order and completes an expensive one. `string(…)` is there because a part of a path is always a text.
- **A payment that fails does not count,** when your service answers with a status of 400 or more. The user can try again with the same run.
- **Use whole numbers for money,** such as cents.
- **A cart that changes after the order** needs its new total in the run. Store it again in the request that changes the cart, and add that request as a stage that can repeat.

## The flow file

```json
{
  "formatVersion": 1,
  "name": "Checkout",
  "contextPropagationEnabled": true,
  "stages": [
    {
      "stageKey": "10000000-0000-4000-8000-000000000001",
      "name": "Create order",
      "service": "order-service",
      "storagePolicy": "CLIENT",
      "ttlMs": 1800000,
      "identifier": {
        "requestMatcher": "request.method == \"POST\" && request.path == \"/orders\"",
        "resolutionPolicy": "INITIALIZE"
      }
    },
    {
      "stageKey": "10000000-0000-4000-8000-000000000002",
      "name": "Pay",
      "service": "payment-service",
      "storagePolicy": "SERVER",
      "ttlMs": 1800000,
      "identifier": {
        "requestMatcher": "request.method == \"POST\" && request.path.matches(\"^/orders/[^/]+/payment$\")",
        "resolutionPolicy": "COOKIE_ONLY"
      },
      "validator": {
        "requestValidator": "request.segments[1] == string(context.orderId) && request.body.amount == context.total"
      }
    },
    {
      "stageKey": "10000000-0000-4000-8000-000000000003",
      "name": "Place order",
      "service": "order-service",
      "identifier": {
        "requestMatcher": "request.method == \"POST\" && request.path.matches(\"^/orders/[^/]+/complete$\")",
        "resolutionPolicy": "COOKIE_ONLY"
      },
      "validator": {
        "requestValidator": "request.segments[1] == string(context.orderId)"
      }
    }
  ],
  "connectors": [
    {
      "fromStageKey": "10000000-0000-4000-8000-000000000001",
      "toStageKey": "10000000-0000-4000-8000-000000000002"
    },
    {
      "fromStageKey": "10000000-0000-4000-8000-000000000002",
      "toStageKey": "10000000-0000-4000-8000-000000000003"
    }
  ]
}
```
