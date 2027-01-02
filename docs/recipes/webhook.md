# Webhook of a payment provider

**The problem:** the provider tells your service that a payment was received. It has no cookie of the customer, and often sends the same message twice. And the amount in the message has to be the one that was due.

```mermaid
flowchart LR
    A["Start payment<br/>POST /payments"] -->|"1 hour<br/>server-side"| B["Payment received<br/>POST /webhooks/payment<br/><i>from the provider</i>"]
    B -->|"1 hour<br/>server-side"| C["Show receipt<br/>GET /receipt"]
```

| Stage | Find the run | Request check |
|---|---|---|
| Start payment | Starts a new one, and makes it findable by `context.paymentId` | |
| Payment received | Found by lookup, with `request.body.paymentId` | The amount that was due |
| Show receipt | Sent by the client | |

## The code

Where you create the payment at the provider, store its ID and the amount:

```java
flowContext.put("paymentId", payment.id());
flowContext.put("amount", payment.amount());
```

## Good to know

- **Check the signature of the provider before Guardian.** A lookup says which run is meant, and not who is asking. Do it with Spring Security or a filter before the one of Guardian, as [the booking example](../../examples/booking/payment-service/src/main/java/io/github/prottayray/guardian/example/payment/ProviderAuthentication.java) does.
- **A second message gets 409.** Your code runs once. Some providers repeat a message until they get a 2xx. Then [answer this case yourself](../java-sdk/blocked-requests.md).
- **The value must be new for every run, and hard to guess.** Two runs with the same value are both not found.
- **Types count:** the number 5 is not the text `"5"`.

## The flow file

```json
{
  "formatVersion": 1,
  "name": "Payment with webhook",
  "contextPropagationEnabled": true,
  "stages": [
    {
      "stageKey": "20000000-0000-4000-8000-000000000001",
      "name": "Start payment",
      "service": "payment-service",
      "storagePolicy": "SERVER",
      "ttlMs": 3600000,
      "identifier": {
        "requestMatcher": "request.method == \"POST\" && request.path == \"/payments\"",
        "resolutionPolicy": "INITIALIZE",
        "indexParams": "{\"payment\": [context.paymentId]}"
      }
    },
    {
      "stageKey": "20000000-0000-4000-8000-000000000002",
      "name": "Payment received",
      "service": "payment-service",
      "storagePolicy": "SERVER",
      "ttlMs": 3600000,
      "identifier": {
        "requestMatcher": "request.method == \"POST\" && request.path == \"/webhooks/payment\"",
        "resolutionPolicy": "IDENTIFIER_ONLY",
        "lookupParams": "{\"payment\": [request.body.paymentId]}"
      },
      "validator": {
        "requestValidator": "request.body.amount == context.amount"
      }
    },
    {
      "stageKey": "20000000-0000-4000-8000-000000000003",
      "name": "Show receipt",
      "service": "payment-service",
      "identifier": {
        "requestMatcher": "request.method == \"GET\" && request.path == \"/receipt\"",
        "resolutionPolicy": "COOKIE_ONLY"
      }
    }
  ],
  "connectors": [
    {
      "fromStageKey": "20000000-0000-4000-8000-000000000001",
      "toStageKey": "20000000-0000-4000-8000-000000000002"
    },
    {
      "fromStageKey": "20000000-0000-4000-8000-000000000002",
      "toStageKey": "20000000-0000-4000-8000-000000000003"
    }
  ]
}
```
