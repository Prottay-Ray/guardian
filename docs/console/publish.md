# Publish, compare and go back

Publishing says which version runs in an environment, and in which mode. [Tutorial 5](../tutorials/5-publish.md) and [6](../tutorials/6-change-and-go-back.md) do it step by step.

## Publish a version

Choose **Publish** on the page of a version, or in an environment of the flow.

![The dialog with version, environment, audiences, mode and comment.](../images/publish-light.webp)

| Field | Meaning |
|---|---|
| **Version** | Only finalized versions can run |
| **Environment** | The dialog suggests the first one that does not have this version yet |
| **Applies to** | The whole environment, or some [audiences](../concepts/environments.md#audiences). Not in protected environments |
| **Mode** | [*Monitor*, *Enforce* or *No checks*](../concepts/modes.md) |
| **Comment** | Why. It is in the history |

Below them, the dialog says what changes, and what you should know: other flows that check the same requests, services that are not connected, and users who have to start again.

**In Production**, you get a summary to confirm. Editors cannot publish there, and [managers](../concepts/access.md) can.

## A version waits, starts, and is in use

1. **It waits** until every connected instance of every service in the flow has it. So no user meets an instance that does not know the version. Until then, the version before goes on.
2. **It starts** by itself, usually after 20 to 30 seconds.
3. **It is in use** when all instances know that it has started. Only try requests after that.

You can close the dialog. The page of the flow shows the same.

**Does it wait for longer than 5 minutes?** Then the page names the service and the reason, usually an instance that cannot use the version. It offers two ways:

- **Start anyway.** These instances go on with the version before. Where there is none, they refuse the requests of the flow in *Enforce*.
- **Cancel.** What ran before stays.

Users who are in the middle of the flow always finish with the version they started with.

## Compare versions

In the tab **Versions**, choose **Compare**. You see which stages are new, changed or gone, and each setting before and after.

![Two versions side by side. One stage has a shorter time.](../images/compare-light.webp)

## Change the mode, or switch a flow off

In the tab **Environments**, choose **Change** for the mode, and use the switch to turn the flow off. Both take effect within 30 seconds, without waiting.

**In an incident, choose *Monitor* and do not switch the flow off.** Both stop the blocking. But a flow that is off passes no values between requests any more, so code that needs them fails.

## Go back

In the tab **History**, choose **Go back to this** at an earlier line. It publishes that version again with its mode. When the version ran recently, all instances still have it, and it starts at once.

![The history with every publication, who made it, and why.](../images/history-light.webp)
