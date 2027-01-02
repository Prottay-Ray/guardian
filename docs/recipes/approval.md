# Approval by a second person

**The problem:** an expense, a contract or a deployment needs the approval of somebody else. Nobody should pay out what was not approved, or approve 100 and then pay out 10,000.

```mermaid
flowchart LR
    A["Submit expense<br/>POST /expenses<br/><i>employee</i>"] -->|"14 days<br/>server-side"| B["Approve<br/>POST /expenses/{}/approval<br/><i>manager</i>"]
    B -->|"14 days<br/>server-side"| C["Pay out<br/>POST /expenses/{}/payout<br/><i>accounting</i>"]
```

Three people send these requests, and none of them has the cookie of the others. So every later stage finds the run by the ID of the expense in its path.

## The code

```java
@PostMapping("/expenses")
Expense submit(@RequestBody NewExpense request, Principal user) {
    Expense expense = expenses.create(request, user);
    flowContext.put("expenseId", expense.id());
    flowContext.put("amount", expense.amount());
    flowContext.put("submittedBy", user.getName());
    return expense;
}

@PostMapping("/expenses/{id}/approval")
void approve(@PathVariable String id, Principal user) {
    if (user.getName().equals(flowContext.get("submittedBy", String.class).orElse(null))) {
        throw new ResponseStatusException(HttpStatus.FORBIDDEN);
    }
}
```

A refused approval answers 403. So the stage does not count, and another manager can still approve.

## Good to know

- **Guardian does not know roles.** Whether somebody is a manager is for Spring Security, as before. Guardian only makes sure that the approval happened, for this expense and this amount.
- **Use IDs that nobody can guess,** such as a UUID, because they are all that a lookup needs.
- **`context.expenseId` has to be a text** here, because it is compared with a part of a path. Store a number with `String.valueOf(id)`.
- **30 days is the longest time** for a whole run. For approvals that take longer, keep the state in your database.

## The flow file

```json
{
  "formatVersion": 1,
  "name": "Expense approval",
  "contextPropagationEnabled": true,
  "stages": [
    {
      "stageKey": "40000000-0000-4000-8000-000000000001",
      "name": "Submit expense",
      "service": "expense-service",
      "storagePolicy": "SERVER",
      "ttlMs": 1209600000,
      "identifier": {
        "requestMatcher": "request.method == \"POST\" && request.path == \"/expenses\"",
        "resolutionPolicy": "INITIALIZE",
        "indexParams": "{\"expense\": [context.expenseId]}"
      }
    },
    {
      "stageKey": "40000000-0000-4000-8000-000000000002",
      "name": "Approve",
      "service": "expense-service",
      "storagePolicy": "SERVER",
      "ttlMs": 1209600000,
      "identifier": {
        "requestMatcher": "request.method == \"POST\" && request.path.matches(\"^/expenses/[^/]+/approval$\")",
        "resolutionPolicy": "IDENTIFIER_ONLY",
        "lookupParams": "{\"expense\": [request.segments[1]]}",
        "indexParams": "{\"expense\": [context.expenseId]}"
      }
    },
    {
      "stageKey": "40000000-0000-4000-8000-000000000003",
      "name": "Pay out",
      "service": "expense-service",
      "identifier": {
        "requestMatcher": "request.method == \"POST\" && request.path.matches(\"^/expenses/[^/]+/payout$\")",
        "resolutionPolicy": "IDENTIFIER_ONLY",
        "lookupParams": "{\"expense\": [request.segments[1]]}"
      },
      "validator": {
        "requestValidator": "request.body.amount == context.amount"
      }
    }
  ],
  "connectors": [
    {
      "fromStageKey": "40000000-0000-4000-8000-000000000001",
      "toStageKey": "40000000-0000-4000-8000-000000000002"
    },
    {
      "fromStageKey": "40000000-0000-4000-8000-000000000002",
      "toStageKey": "40000000-0000-4000-8000-000000000003"
    }
  ]
}
```
