# Expressions

An expression says which request a stage is, and what has to be true for it. The forms in the console write most of them for you. Choose **Expression** beside a form to write your own.

Expressions are in [CEL](https://cel.dev), a small language that looks like Java or JavaScript and cannot do anything except compare and calculate. Guardian checks them when you finalize a version, and in the editor all the time.

## Where you need them

| Setting in the console | In a flow file | Can read | Gives |
|---|---|---|---|
| Request | `requestMatcher` | `request` | True or false. Required |
| Request check | `requestValidator` | `request`, `context` | True or false |
| Response check | `responseValidator` | `request`, `response`, `context` | True or false |
| Values that make the run findable | `indexParams` | `context` | Groups of values |
| Values to look it up by | `lookupParams` | `request` | Groups of values |

An expression has at most 4,096 characters.

## What they can read

| Value | Example |
|---|---|
| `request.method` | `"POST"` |
| `request.path` | `"/trips/7/payment"` |
| `request.segments` | `["trips", "7", "payment"]` |
| `request.query` | `request.query["type"]` is the text of the parameter |
| `request.headers` | `request.headers["content-type"]`, with the name in lower case |
| `request.body` | `request.body.amount`, from JSON or a form. An empty map when there is no body |
| `response.statusCode`, `response.headers`, `response.body` | `response.statusCode == 201` |
| `context` | `context.bookingId`, which your code stored with [`flowContext.put`](../java-sdk/context.md) |

## Examples

| You want | Write |
|---|---|
| One path | `request.method == "POST" && request.path == "/payments"` |
| A path with a part that changes | `request.method == "POST" && request.path.matches("^/trips/[^/]+/payment$")` |
| Only some requests to a path | `request.path == "/payments" && "type" in request.query && request.query["type"] == "card"` |
| The amount is the price | `request.body.amount == context.price` |
| The ID in the path is the one of this run | `request.segments[1] == string(context.tripId)` |
| At most what was paid | `request.body.amount <= context.paid` |
| An optional field, when it is there | `!("coupon" in request.body) \|\| request.body.coupon == context.coupon` |
| A certain answer counts, also an error | `response.statusCode == 204 \|\| response.statusCode == 422` |
| Make a run findable | `{"payment": [context.paymentId]}` |
| Look it up | `{"payment": [request.body.paymentId]}` |

**Reading a value that is not there is an error, and never true.** In a check, the request is blocked then. In a matcher, nobody knows which stage it is, so it is blocked too. So ask with `in` first, as above, and test the method and the path before anything else.

## Groups of a lookup

All values of a group have to match, and one matching group is enough:

```text
{"booking_user": [request.body.bookingId, request.body.userId], "payment": [request.body.paymentId]}
```

The groups of both stages need the same name and the same values in the same order. The number 5 is not the text `"5"`.

## Rules

CEL never converts between texts and numbers: `"7" == 7` is false, and `"/trips/" + 7` fails. The parts of a path, query parameters and headers are always texts. So write `string(context.tripId)` to compare one of them with a number. Trying out a flow marks such a condition with `mixesTextAndNumber`.

A finalized version is not checked completely again when somebody publishes it, so a later release with stricter rules never prevents going back to a version that worked. Only these count again: its services are active and belong to the project, and no cookie can give away the run of a user (`COOKIE_AFTER_LOOKUP`).

- `request` has the fields `method`, `path`, `headers`, `query` and `body`, and `response` has `statusCode`, `headers` and `body`. Any other field is an error.
- A `HEAD` request appears as `GET`, a method is in upper case, and a path never ends with a slash and never has two slashes in a row. Comparing with another one is an error, because it can never be true.
- A request that fits no stage goes through without a check. So a matcher has to fit every request that reaches the same code. For an ID in the path, write `[^/]+` and not `[0-9]+`, because Spring also reads a number from `+7`, `0x7` or `#7`, and the application itself refuses an ID that is none. Upper and lower case in a path stay as they are. For an application that ignores case there, begin the pattern with `(?i)`.
- A matcher gets a warning with the code `INVALID_EXPRESSION` when a whole part of the path only fits digits, as in `request.path.matches("^/rentals/[0-9]+$")` or `request.segments[1].matches("^[0-9]+$")`. The version can still be finalized and published. There is no warning for a UUID, although Spring also reads one from capital letters or without its zeros, because a pattern with letters is often right. So write `[^/]+` there too.
- Other tools write a part of a path that changes as `:id`, `*`, `{id}` or `<id>`. An expression compares it as a text, so `request.path == "/orders/:id"` would never fit a request, and the stage would protect nothing. Such a whole part is an error, and the message has the pattern to write instead: `request.path.matches("^/orders/[^/]+$")`. A part that only contains such a character is allowed, as in `/users:search`. The same counts for a whole part of the pattern of `matches()` that only fits this text, as in `matches("^/orders/:id$")`, but not for a regular expression such as `:[0-9]+`. If a path really is like that, compare the part: `request.segments[1] == ":id"`.
- A request with `.` or `..` in its path, also an encoded one, has no `path`. An expression that reads it fails, so Guardian blocks the request. Otherwise somebody could get to a handler without the stage that protects it.
- Names of headers are in lower case, as in `request.headers["content-type"]`. Reading another one is an error, because it is never there.
- The pattern of `matches()` is a regular expression of [RE2](https://github.com/google/re2/wiki/Syntax), and a text in the expression itself. One that comes from the request, the context or a calculation is an error, because a caller could send a pattern that takes very long.
- All patterns of an expression together have up to 10,000 steps, about one for each character. A repetition counts as often as it repeats, and repetitions inside of each other multiply, so `(x{1000}){1000}` has a million.
- A matcher that tests neither the method nor the path gets the warning `BROAD_MATCHER`. When it reads a value that a request does not have, it fails and blocks a request that may have nothing to do with the flow.
- When a version does not propagate context, lookups, index parameters and expressions that read `context` are rejected with `CONTEXT_NOT_PROPAGATED`.

`request.segments` is the list of the parts of the path: `/trips/7/payment` gives `["trips", "7", "payment"]`. All of them are texts, so compare one with a value of the context as `request.segments[1] == string(context.tripId)`. An encoded slash stays `%2F` in its part. [`path-examples.json`](https://github.com/Prottay-Ray/guardian-server/blob/main/src/test/resources/path-examples.json) shows how paths are read.

What an SDK refuses, the server has to refuse first. Otherwise a version could be published and then not work. [`expression-examples.json`](https://github.com/Prottay-Ray/guardian-server/blob/main/src/test/resources/expression-examples.json) contains expressions that the server and every SDK have to accept or refuse in the same way.
