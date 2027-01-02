# Refund, only once

**The problem:** a customer can return an order within 14 days. Two clicks, or two employees at the same time, must not pay the money back twice. And never more than was paid.

```mermaid
flowchart LR
    A["Pay<br/>POST /orders/{}/payment"] -->|"14 days<br/>server-side"| B["Refund<br/>POST /orders/{}/refund"]
```

| Stage | Find the run | Request check |
|---|---|---|
| Pay | Starts a new one, and makes it findable by `context.orderId` | |
| Refund | Found by lookup, with the ID in the path | At most what was paid |

## The code

```java
flowContext.put("orderId", order.id());
flowContext.put("paid", payment.amount());
```

## Good to know

- **Why once?** The run ends with the refund. The second request finds no run and gets 409, also when both arrive at the same moment.
- **Why 14 days?** That is how long the stage *Pay* keeps the run. Afterwards, Redis forgets it. You do not need a job that cleans up.
- **Several partial refunds** need another flow: let the stage repeat, and let your code store what is left after each one.
- **Is money involved? Keep the idempotency key.** Guardian counts the request, and your payment provider should count the refund.

## The flow file

```json
{
  "formatVersion": 1,
  "name": "Refund",
  "contextPropagationEnabled": true,
  "stages": [
    {
      "stageKey": "50000000-0000-4000-8000-000000000001",
      "name": "Pay",
      "service": "payment-service",
      "storagePolicy": "SERVER",
      "ttlMs": 1209600000,
      "identifier": {
        "requestMatcher": "request.method == \"POST\" && request.path.matches(\"^/orders/[^/]+/payment$\")",
        "resolutionPolicy": "INITIALIZE",
        "indexParams": "{\"order\": [context.orderId]}"
      }
    },
    {
      "stageKey": "50000000-0000-4000-8000-000000000002",
      "name": "Refund",
      "service": "payment-service",
      "identifier": {
        "requestMatcher": "request.method == \"POST\" && request.path.matches(\"^/orders/[^/]+/refund$\")",
        "resolutionPolicy": "IDENTIFIER_ONLY",
        "lookupParams": "{\"order\": [request.segments[1]]}"
      },
      "validator": {
        "requestValidator": "request.body.amount <= context.paid"
      }
    }
  ],
  "connectors": [
    {
      "fromStageKey": "50000000-0000-4000-8000-000000000001",
      "toStageKey": "50000000-0000-4000-8000-000000000002"
    }
  ]
}
```
