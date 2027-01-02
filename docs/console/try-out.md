# Try a flow out

Send invented requests through a flow and see what Guardian would do with each, and why. No application gets a request, and nothing is stored. It works in the editor, also with an unfinished flow, and on the page of every version.

![A payment with the wrong amount is blocked. The panel shows the failed condition with both values.](../images/try-out-blocked-light.webp)

## Start

Choose **Try it out**, and then:

- **Try the whole flow** writes one request for each stage on the shortest way to the end.
- **Try only** *a stage* begins with a user who has just reached it.
- **Paste curl** takes commands that you have already, such as from the developer tools of your browser. The address and the values of cookies, tokens and keys are taken out before anything is sent.

Change any request, and the result follows after a moment.

## What you can change

| Tab | What it has |
|---|---|
| **Request** | Method, path, headers and body, and the time since the request before |
| **Response** | What your application would answer. Status 200 at first |
| **Stored in the context** | What your code would store with `flowContext.put` |
| **Run after it** | Not to change: what the run now contains, and where it is |

Untick **Sent by the client of the user** for a webhook, which has no cookie.

## What the results mean

| Result | Meaning |
|---|---|
| **Done** | The request passes and the step counts |
| **Blocked** | Guardian would answer with this status. The panel names the rule, and the values of a failed condition |
| **Not counted** | The request passes, but your application answered with an error, so the step did not happen |
| **No stage matches** | Guardian lets it through **unchecked**. If that is not meant, the panel shows which part of the closest stage did not fit |

## What it cannot show

- It always shows *Enforce*. In *Monitor*, all requests pass.
- Two requests at the same moment, and other flows that check the same request, are not part of it.
- Only a real request proves that the path fits your application. Look at [the page of the flow](flow-health.md) after publishing.

To test your own code together with a flow, use [the test support of the SDK](../java-sdk/testing.md).
