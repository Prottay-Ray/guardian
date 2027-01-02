# Change the mode of a flow

The new mode applies with the next refresh, after 30 seconds at most, also to users who are in the middle of the flow.

The console calls the modes "Monitor", "Enforce" and "No checks". The last one is `CONTEXT_ONLY`.

| Change | Who has to start the flow again |
|---|---|
| `MONITOR` to `ENFORCE` | Only users whose run broke a rule. Nobody else notices anything |
| `CONTEXT_ONLY` to `ENFORCE` | Everybody who did a stage in `CONTEXT_ONLY`, because Guardian checked nothing there |
| To `MONITOR` or `CONTEXT_ONLY` | Nobody |

Without this, somebody could pay too little before the change, and confirm after it. Blocked requests of these runs have the reason `before_enforce`. They end when the users start again, or when their runs expire.

**Publish the first version of a flow in `MONITOR`.** When it starts, some people are in the middle of the flow, and Guardian does not know their earlier steps. In `ENFORCE` they would be blocked. The same happens to those whose steps reach different instances while these start the version, mostly up to 5 seconds apart. In `MONITOR`, the log and the metrics say `would block` for them, for as long as the time limits of the stages allow somebody to be in the middle. So wait that long before you judge these reports. [Decision 5](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/decisions.md#the-first-version-of-a-flow) has the details.

1. **From `CONTEXT_ONLY`, change to `MONITOR` first.** Wait until the runs from before have ended. This takes as long as your flow usually does.
2. **In `MONITOR`, look at `guardian_requests_total` with the result `would_block`.** These requests would fail. Correct the flow or the application until only those are left that should fail.
3. **Change to `ENFORCE`,** and look at `blocked`.

When users go back and forth through a loop to the first stage, they keep their run, and what it did before.

## Flows that share a request

Two flows of a project share a request, and both are in `MONITOR`. Each reports `would_block` for the users of the other one, with the reason `no_run`, because only an enforced flow can let a request pass for another. So these reports do not say that something is wrong. To enforce both:

1. Look at the reports of both flows for all other reasons and for all other stages. They have to be clean.
2. Change both flows to `ENFORCE` right after each other, at a quiet time. Until an instance knows both changes, the flow that changed first blocks the shared request for users of the other one. Instances ask for changes every 30 seconds, so this ends at the latest 30 seconds after the second change. Nothing is lost: these users can send the request again.
