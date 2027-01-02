# A price that expires

**The problem:** a price for a flight or a currency is only valid for some minutes. The browser sends it back with the order, so somebody can send an old price, or one that never existed.

```mermaid
flowchart LR
    A["Get price<br/>POST /quotes"] -->|"10 min<br/>client-side"| B["Order<br/>POST /orders"]
```

| Stage | Request check | Storage |
|---|---|---|
| Get price | | Client-side for 10 minutes |
| Order | The product and the price of this run | |

**It needs no Redis and no table for prices.** The price travels in the encrypted cookie of the customer, who cannot change it.

## The code

```java
flowContext.put("productId", product.id());
flowContext.put("price", price);
```

## Good to know

- **A new price replaces the old one.** A browser has one run of this flow at a time. Customers who compare several prices in tabs need an ID for each price, and server-side storage with a lookup.
- **The same price can be used for several orders** within the 10 minutes. When each price must count only once, switch on **Count exactly once** at *Order*. This needs a Redis.
- **After 10 minutes,** the order gets 409 with the code `FLOW_RUN_NOT_FOUND` or `FLOW_VIOLATION`. Ask for a new price, and let the customer confirm it.

## The flow file

```json
{
  "formatVersion": 1,
  "name": "Price with an end",
  "contextPropagationEnabled": true,
  "stages": [
    {
      "stageKey": "60000000-0000-4000-8000-000000000001",
      "name": "Get price",
      "service": "price-service",
      "storagePolicy": "CLIENT",
      "ttlMs": 600000,
      "identifier": {
        "requestMatcher": "request.method == \"POST\" && request.path == \"/quotes\"",
        "resolutionPolicy": "INITIALIZE"
      }
    },
    {
      "stageKey": "60000000-0000-4000-8000-000000000002",
      "name": "Order",
      "service": "order-service",
      "identifier": {
        "requestMatcher": "request.method == \"POST\" && request.path == \"/orders\"",
        "resolutionPolicy": "COOKIE_ONLY"
      },
      "validator": {
        "requestValidator": "request.body.productId == context.productId && request.body.price == context.price"
      }
    }
  ],
  "connectors": [
    {
      "fromStageKey": "60000000-0000-4000-8000-000000000001",
      "toStageKey": "60000000-0000-4000-8000-000000000002"
    }
  ]
}
```
