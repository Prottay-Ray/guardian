# Does Guardian fit?

Guardian fits when **one user goes through several requests**, and a later one is only right because of an earlier one.

## It fits well

- Checkouts, bookings and payments, also with the message of a payment provider
- Sign-ups, password resets and everything else with a code
- Approvals by a second person
- Refunds, coupons and everything that must happen only once
- Prices and offers that expire
- Processes across several services, where nobody wants to call the others

[Recipes](../recipes/index.md) has flows for these.

## Values that only matter for some minutes

Some values are important between two requests, and worthless afterwards:

| One request gets | A later one needs it to | What you keep |
|---|---|---|
| A hold on a seat, from the system of a venue | Turn exactly this hold into a ticket | The ticket number |
| The ID of a payment session, from a payment provider | Finish exactly this payment | The payment ID |
| A phone number that was confirmed with a code | Create the account with this number | The account |

You do not want a table with a cleanup job for them, and the browser must not change them. With Guardian, the code that gets such a value stores it in one line, and it reaches the next service by itself. It expires with the run.

**The rules around it need no change to your code.** Which request checks a value, which values a stage keeps and for how long: you change this in the console, and your services usually have it within a minute, without a deployment.

**When you do not need it:** if a service can check a value against a table that it has anyway, do that. The price of the [booking example](../tutorials/1-start-and-cheat.md) could be such a value. The example is simple on purpose, to show how Guardian works. Guardian still helps there when another service has the table, or when many requests need the same check and nobody may forget it.

## It does not fit

| You need | Use instead |
|---|---|
| To run a process: call services, wait, try again | A workflow engine, such as Temporal or Camunda |
| To know who somebody is, and what their role is | Your login and Spring Security |
| To limit how often somebody calls | Your API gateway |
| To check the form of a request | A schema, or Bean Validation |
| To remember something for longer than 30 days | The database of your application |
| To protect messages of a queue, or calls that are not HTTP | Not possible with Guardian |

## Technical requirements

- Services with Java 17 or later, and Spring Boot 3.5 or 4 with Spring MVC. Not WebFlux. SDKs for more languages and frameworks are planned
- Services of one flow that the browser reaches under the same host name, or under one shared parent domain
- PostgreSQL and Redis for guardian-server
- A Redis of your services, only for stages that must count exactly once, and for lookups. Redis Cluster does not work for it

[Compatibility](../reference/compatibility.md) has all versions.

## Questions before you draw a flow

| Question | If the answer is yes |
|---|---|
| Is there more than 24 hours between two requests? | The stage before needs [server-side storage](../java-sdk/server-side-storage.md). With a cookie, all requests together have 24 hours at most, and no request renews them |
| Does the whole process take more than 30 days? | It does not fit into one flow. Leave the late requests out |
| Does another device, a colleague or another system send a later request? | It does not have the cookie. It has to [find the run by a value](../java-sdk/server-side-storage.md#let-a-webhook-find-its-run), which needs server-side storage. Guardian then does not check who sends the request |
| Can one user go through it twice at the same time, for example in two tabs? | Only the run that began last goes on through the cookie. Starting again replaces the one before |
| Can the last request come again, such as a download or a printout? | The last stage ends the run, so it works only once. Let the flow end one request earlier, and let your code check the rest |
| Must a request count exactly once? | It needs [server-side storage](../java-sdk/server-side-storage.md#choose-who-keeps-a-run). With a cookie, a client can send an older state again |

**Server-side storage on the first stage** lets everybody who can call it take room in your Redis. Only choose it when not everybody can, or when you limit how often one client can call it. [What it costs](../operate/production.md) is in the guide for production.

If you are not sure, start in `MONITOR`. The flow then blocks nothing, and the log says which requests do not fit.
