# Protect your first service

You connect a Spring Boot application to Guardian, build a flow with two requests, and see how Guardian blocks the second one when the first is missing. It takes about ten minutes.

You need:

- Guardian on your computer. [This guide](quickstart.md) starts it with one command
- Java 17 or later
- An application with Spring Boot 4 or 3.5 that handles requests with Spring MVC, not with WebFlux. Step 1 creates one if you only want to try it

## 1. Create an application

Skip this step if you use your own. Otherwise go to the folder that contains `guardian`, so that `shop` gets a place next to it, and not inside:

```bash
mkdir shop && cd shop
curl https://start.spring.io/starter.tgz -d type=gradle-project-kotlin -d javaVersion=17 -d dependencies=web -d artifactId=shop -d packageName=com.example.shop | tar -xzf -
```

Save this as `src/main/java/com/example/shop/OrderController.java`:

```java
package com.example.shop;

import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
class OrderController {

    @PostMapping("/orders")
    String order() {
        return "Ordered\n";
    }

    @PostMapping("/checkout")
    String checkOut() {
        return "Paid\n";
    }
}
```

Nothing stops anybody from calling `/checkout` without an order. That is what Guardian will do.

## 2. Install the SDK on your computer

The SDK is not published yet, so build it once. Stay in the folder of your application. The SDK gets a folder next to it:

```bash
git clone https://github.com/Prottay-Ray/guardian-java-sdk.git ../guardian-java-sdk
../guardian-java-sdk/gradlew --project-dir ../guardian-java-sdk publishToMavenLocal
```

In `build.gradle.kts` of your application, add the local repository and the starter. [This is how it looks with Maven](https://github.com/Prottay-Ray/guardian-java-sdk#by-hand):

```kotlin
repositories {
    mavenLocal()
    mavenCentral()
}

dependencies {
    implementation("io.github.prottay-ray:guardian-spring-boot-starter:1.0.0-SNAPSHOT")
}
```

## 3. Connect the application

Open <http://localhost:3000> and sign in. **Projects** shows four steps to your first flow. Follow the first two:

1. Choose **Add service** and call it `shop`.
2. Choose **Open the service**, and then **Create credential** for *Development*. The dialog shows the secret once. Leave it open until the application has connected.

Add this to `src/main/resources/application.properties`. The ID of the credential is in the dialog. The port is only needed because Guardian uses 8080 itself:

```properties
server.port=8081
guardian.service-name=shop
guardian.server-url=http://localhost:8080
guardian.credential-id=1
```

Set the two secrets as environment variables, and start the application in the same terminal. The dialog has the first line with your secret to copy:

```bash
export GUARDIAN_CREDENTIAL_SECRET=<the secret from the dialog>
export GUARDIAN_KEYS_K1=$(openssl rand -base64 32)
./gradlew bootRun
```

Without guardian-server and these values, the application does not start. On a computer that has neither, set `GUARDIAN_ENABLED=false`. Then nothing is checked.

The dialog says **Connected** as soon as the application has asked for its flows. The log of the application says the same:

```text
Loaded Guardian configuration … for environment Development with 0 flows
```

## 4. Build the flow

If you have a [flow file](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/flow-file.md), for example from your coding agent, choose **Import** next to **New flow**. Choose the file or paste its JSON, look at the flow, and go on with **Finalize**. Otherwise build it here.

Select **I have stored the secret** in the dialog, and close it with **Done**. Then go back to **Projects** and choose **New flow**. Call it `Order`, and choose **Start building**.

1. Choose **Add the first stage**. Name it `Order`, and set the path to `/orders`. The method is already `POST`.
2. Choose the **+** at the corner of the stage. Name the new one `Check out`, and set the path to `/checkout`.
3. The bar at the top says **No problems**. Choose **Finalize**, and confirm.

You did not have to set anything else. The user has 30 minutes for the second request, and the state of the flow travels in an encrypted cookie, so no Redis is needed.

## 5. See what Guardian would block

Choose **Publish version 1**. *Development* and the mode *Monitor* are already selected, so choose **Publish to Development**. The version starts when your running application has it, usually within half a minute. Wait until the dialog says **Version 1 is in use by the connected instance**.

Then skip the order:

```bash
curl -X POST http://localhost:8081/checkout
```

The request still works, because *Monitor* only reports. The log of the application says what would happen:

```text
Flow "Order" (ID 1) would block a request for stage "Check out": the request has no cookie of this flow
```

**This is how every flow should begin in a real application.** You see which requests do not fit before a user notices.

## 6. Block it

Close the dialog, choose **Order** above the title to get to the page of the flow, and open its tab **Environments**. Choose **Change** there. Select **Enforce**, and choose **Apply to Development**. Your application gets it within 30 seconds. Wait again until the dialog says that the version **is in use**.

```bash
curl -i -X POST http://localhost:8081/checkout
```

```text
HTTP/1.1 409
Content-Type: application/problem+json

{"type":"about:blank","title":"Conflict","status":409,"detail":"This step has no beginning, took too long, or is already done. Check that before you start again.","code":"FLOW_RUN_NOT_FOUND"}
```

Your code was never called. In the right order, both requests work. `-c` and `-b` keep the cookie, as a browser does:

```bash
curl -c cookies.txt -X POST http://localhost:8081/orders
curl -b cookies.txt -X POST http://localhost:8081/checkout
```

```text
Ordered
Paid
```

A second `/checkout` with the same cookie works too, because the order was made. Whoever must not pay twice chooses storage on the server for this stage. It needs a Redis, and then [a request counts exactly once](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/redis.md#choose-who-keeps-a-run).

## Before you use it for something real

**The right order is not enough when requests name something.** This flow makes sure that somebody ordered before they check out. It does not know *what* they ordered. With paths such as `/trips/{}/payment`, a user could start with trip 1 and pay for trip 77.

So let your code keep the ID in the first request, with [`flowContext.put("tripId", id)`](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/context.md#pass-values-on), and compare it in the **Request check** of the later stage. The console offers each `{}` of the path there, and writes this for you:

```text
request.segments[1] == string(context.tripId)
```

**A path that is written wrong protects nothing.** Guardian leaves requests alone that fit no stage. Write `{}` for a part that changes, such as `/trips/{}/payment`. In an expression of your own, that is `[^/]+` and not `[0-9]+`, because Spring also reads `0x7` as a number. For most applications, the page of the flow says when no handler fits a stage, and it always says which stages had no request yet with the path that they have now. To be sure, send one request in the wrong order to each stage in *Monitor*, and see that the log names it.

**Only choose server-side storage when the service has a Redis.** Otherwise the stage answers 503 in *Enforce*. The page of the flow warns about it.

## Where to go next

| You want to | Read |
|---|---|
| Use a value of the first request in the second one | [Pass values on](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/context.md#pass-values-on) |
| Answer blocked requests in your own way, for example with a redirect | [Answer blocked requests](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/blocked-requests.md#answer-blocked-requests) |
| Let a flow cover several services | [Several services in one flow](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/several-services.md#several-services-in-one-flow) |
| Make sure that a payment counts exactly once | [Runs in Redis](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/redis.md), and the [booking example](../examples/booking/README.md#try-to-pay-twice) |
| Test your application without a Guardian server | [Test your application](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/testing.md#test-your-application) |
| Protect the runs of users who sign in | [Let a run belong to its user](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/users.md) |
| Run Guardian for your company | [Guardian in production](production.md) |

## If something does not work

| You see | Reason |
|---|---|
| `Could not find io.github.prottay-ray:guardian-spring-boot-starter` | `mavenLocal()` is missing in `repositories`, or the second step was skipped |
| The application does not start, and the log says that guardian-server refused it | The name of the service, the ID or the secret does not match. They belong to one environment |
| `Loaded Guardian configuration … with 0 flows`, although you published one | The flow was published to another environment than the one of the credential, or for an audience. The page of the flow says which instances have received it |
| Every request passes, also in the wrong order | The new version is not in effect yet, or the flow runs in *Monitor*. Or the path does not match: Guardian leaves requests alone that are not part of a flow |
| Every second request is blocked, also in the right order | The client does not send the cookie back. Use `-c` and `-b` with curl. Safari needs [a setting](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/several-services.md#several-services-in-one-flow) for `http://localhost` |
