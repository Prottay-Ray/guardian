# How a request is checked

The SDK is a filter inside your service. It runs after Spring Security and before your controllers, with the flows already in memory.

```mermaid
flowchart TB
    request(["A request arrives"]) --> match{"Is it a stage<br/>of a flow?"}
    match -->|No| code["Your code runs"]
    match -->|Yes| find["Find the run: start one, read the cookie,<br/>or look it up in Redis"]
    find --> check{"Order, time, repetition<br/>and values right?"}
    check -->|No, Enforce| blocked(["409, your code never runs"])
    check -->|No, Monitor| report["Report: would block"] --> code
    check -->|Yes| code
    code --> answer{"Did it succeed?"}
    answer -->|Yes| save["Save the new state of the run"] --> response(["Your response"])
    answer -->|No| response
```

1. **Find the stages** of this service whose request matcher fits. Without one, the request goes on untouched, after about 0.02 ms. Redis is not asked.
2. **Find the run:** start a new one, read the one that the client sent, or look it up by values in the request.
3. **Check** the order, the time, the repetition and the values. When the run is in Redis before or after this stage, Guardian locks it first, so that two requests at the same moment cannot both count.
4. **Run your code** once. It can read and write the context.
5. **Look at the response.** When the step succeeded, save the new state in Redis or give it to the client, and then send the response.

No request ever waits for guardian-server. The SDK asks it for changes every 30 seconds in the background.

## Next

- [What it costs](../java-sdk/performance.md) in time and memory
- [What holds against an attacker](security.md)
- [When something fails](../java-sdk/troubleshooting.md)
