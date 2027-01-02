# Sign-up with a code

**The problem:** a new user gets a code by email or text message. A code of six digits is easy to guess for a program that can try as often as it likes. And the last step must not work without the right code.

```mermaid
flowchart LR
    A["Send code<br/>POST /sign-up"] -->|"10 min<br/>server-side"| B["Enter code<br/>POST /sign-up/code"]
    B -->|"up to 5 times"| B
    B -->|"30 min<br/>server-side"| C["Create account<br/>POST /sign-up/account"]
```

| Stage | What is special |
|---|---|
| Send code | Server-side storage, so that the tries are counted exactly |
| Enter code | Can repeat up to 5 times. **A wrong code counts too,** because of its response check |
| Create account | Only when the code was right, and for the address that got it |

## The code

```java
@PostMapping("/sign-up")
void sendCode(@RequestBody SignUp request) {
    String code = codes.create();
    mail.send(request.email(), code);
    flowContext.put("email", request.email());
    flowContext.put("code", code);
}

@PostMapping("/sign-up/code")
ResponseEntity<Void> enterCode(@RequestBody Code request) {
    boolean right = request.code().equals(flowContext.get("code", String.class).orElseThrow());
    flowContext.put("verified", right);
    return right ? ResponseEntity.noContent().build() : ResponseEntity.unprocessableEntity().build();
}
```

The context is encrypted, so the code can be in it. The user only has a reference to the run.

## Good to know

- **Why does a wrong code count?** Usually, a status of 400 or more means that the step did not happen. Here a try must count, also when it fails. So the response check is `response.statusCode == 204 || response.statusCode == 422`. An error of your service, such as 500, still does not count.
- **After five wrong codes,** the user has to start again and gets a new code. So also limit how often `/sign-up` can be called, for example in your API gateway. Every call sends a message and needs room in Redis.
- The same flow works for resetting a password, or confirming a new phone number.

## The flow file

```json
{
  "formatVersion": 1,
  "name": "Sign-up with a code",
  "contextPropagationEnabled": true,
  "stages": [
    {
      "stageKey": "30000000-0000-4000-8000-000000000001",
      "name": "Send code",
      "service": "account-service",
      "storagePolicy": "SERVER",
      "ttlMs": 600000,
      "identifier": {
        "requestMatcher": "request.method == \"POST\" && request.path == \"/sign-up\"",
        "resolutionPolicy": "INITIALIZE"
      }
    },
    {
      "stageKey": "30000000-0000-4000-8000-000000000002",
      "name": "Enter code",
      "service": "account-service",
      "storagePolicy": "SERVER",
      "ttlMs": 1800000,
      "identifier": {
        "requestMatcher": "request.method == \"POST\" && request.path == \"/sign-up/code\"",
        "resolutionPolicy": "COOKIE_ONLY"
      },
      "validator": {
        "repeatMax": 5,
        "responseValidator": "response.statusCode == 204 || response.statusCode == 422"
      }
    },
    {
      "stageKey": "30000000-0000-4000-8000-000000000003",
      "name": "Create account",
      "service": "account-service",
      "identifier": {
        "requestMatcher": "request.method == \"POST\" && request.path == \"/sign-up/account\"",
        "resolutionPolicy": "COOKIE_ONLY"
      },
      "validator": {
        "requestValidator": "context.verified == true && request.body.email == context.email"
      }
    }
  ],
  "connectors": [
    {
      "fromStageKey": "30000000-0000-4000-8000-000000000001",
      "toStageKey": "30000000-0000-4000-8000-000000000002"
    },
    {
      "fromStageKey": "30000000-0000-4000-8000-000000000002",
      "toStageKey": "30000000-0000-4000-8000-000000000002"
    },
    {
      "fromStageKey": "30000000-0000-4000-8000-000000000002",
      "toStageKey": "30000000-0000-4000-8000-000000000003"
    }
  ]
}
```
