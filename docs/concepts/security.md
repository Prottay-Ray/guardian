# What holds against an attacker

This page is for everybody who has to decide whether Guardian is safe enough. [Architecture](architecture.md#who-has-to-trust-whom) says who has to trust whom.

For everybody who has to decide whether Guardian is safe enough. Tests send all of these requests to a real server, with Spring Boot 3.5 and 4: `PathAttackTest`, `PathVariableAttackTest`, `BodyAttackTest`, `LoadAttackTest`, `RunCookiesTest` and `OldCookieSearchTest`.

## Getting around a flow

| Attempt | What happens |
|---|---|
| Write the path in another way: `/%70ay`, `/pay;a=b`, `//pay`, `/x/../pay` | It is the same stage, or the request is blocked |
| `HEAD` instead of `GET`, or `_method` in a form | Guardian sees the method that the handler sees |
| `OPTIONS`, or a method that nobody knows | A stage whose matcher names a method does not match. This is safe when the handler names the same method |
| JSON with duplicate names, two values, comments, another charset or another content type | An expression that needs the body fails, and the request is blocked |
| The same field in the address and in a form | Expressions see both values, joined with a comma |
| Change a cookie, or use one of another flow, environment or audience | It counts as no cookie |
| Send several cookies with the same name | The first one counts |
| Send an old cookie again | With client-side storage, a stage can be repeated until the run expires, but never skipped. With server-side storage, it counts once ([decision 27](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/decisions.md#27-old-cookies)) |
| Break a rule while the flow is in `MONITOR` or `CONTEXT_ONLY`, and go on in `ENFORCE` | The run is blocked, and has to start again ([decision 8](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/decisions.md#8-monitor-and-context-only-modes)) |
| Start another flow that has the same request | The first flow still blocks it. Only a flow that somebody has set to share its requests gives way, and only to a run from before, of an enforced flow of the same project ([decision 10](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/decisions.md#10-one-request-several-flows)) |
| Use the cookie of somebody else | Works, unless [runs belong to their users](../java-sdk/users.md) |
| Send many requests at the same time | With server-side storage, one of them gets the run. With client-side storage, all of them can pass |

**What Guardian cannot see.** These ways stay open, and the application has to close them:

- **A second way to the same handler.** Guardian checks requests of clients, not forwards inside the application. Do not forward to a path that the client chooses. A handler that accepts every method, or paths in capital letters, needs a matcher that does the same.
- **A handler that reads values differently.** `request.getParameter("action")` returns the first of several values, and `request.query.action` has all of them. A matcher with `request.query.action == 'pay'` misses `action=pay&action=x`. Tell stages apart by the path, and check fields in the `requestValidator`, where a mismatch blocks the request.
- **A matcher that is narrower than its handler.** Spring reads `+7` and `0x7` as numbers too, so a request with them passes a matcher with `[0-9]+` unchecked. [Write `[^/]+` for a part that changes](../java-sdk/applications.md#a-part-of-a-path-that-changes).
- **Requests that are answered before Guardian,** by a filter with an order below -50.

## Bringing the application down

| Attempt | What happens |
|---|---|
| A huge body | Guardian keeps at most 256 KiB, and only when an expression needs it |
| JSON that is nested thousands of times, or has huge numbers | It counts as unreadable |
| An expensive expression or regular expression | Its work is limited ([decision 28](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/decisions.md#28-failures-and-load)) |
| A body that arrives slowly | It keeps one thread of the server, as it does without Guardian. The timeouts of the server apply |
| Many cookies, or cookies that fill the headers | Guardian removes its own rather than let the server refuse the next request |
| Many bad requests | The log has the first ones and then their number |
| A response that never ends | `text/event-stream` and `application/x-ndjson` are sent at once. **All others are held back until 256 KiB,** so do not make them a stage |
| Redis or guardian-server is down | What happens [depends on the mode of the flow](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/decisions.md#28-failures-and-load), and other requests go on |

**What to plan for:**

- **Memory:** in the worst case, each request to a stage needs 256 KiB for its body and 256 KiB for its response. With 200 threads that is 100 MiB. `guardian.body.max-request-size` and `guardian.body.max-response-size` lower it.
- **Many runs:** everybody who can call the first stage can start runs. With server-side storage, each one needs room in Redis until it expires. Limit how often a client may call it, as for every other request that stores something.
- **A lookup locks the run that it finds** until its handler is done. Whoever knows the value can keep the user waiting. This is one more reason to [check the caller first](../java-sdk/server-side-storage.md#let-a-webhook-find-its-run) and to use values that nobody can guess.
