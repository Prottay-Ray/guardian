# 6. Change a flow, and go back

You give users less time to pay, see exactly what changed, and then undo it.

**You need** *My booking* in the mode *Enforce*, from [lesson 5](5-publish.md).

## Make a new version

1. On the page of *My booking*, choose **New version**.
2. Select **Create booking**.
3. Under **Keep the run**, change **Keep it for** from 30 to `15` minutes.
4. Choose **Finalize**, and confirm.

**You should see** **within 15 min** between the first two stages. Version 1 still runs, and nobody has noticed anything.

## Compare

Go back to the flow, open the tab **Versions**, and choose **Compare** at version 2.

![Comparing version 1 and 2. Create booking is marked as changed: 30 minutes before, 15 minutes after.](../images/compare-light.webp)

**You should see** one changed stage, with the time before and after. Look at this page before you publish somebody else's change, like a diff in a pull request.

## Publish it

1. Choose **Publish version 2**.
2. Write a comment, such as `Shorter time to pay`. Everybody finds it in the history.
3. Choose **Publish to Development**.

Users who are in the middle of a booking **finish with version 1**. Only new bookings use version 2. So you can publish at any time of the day.

## Go back

Suppose that 15 minutes were too short, and users complain. Open the tab **History** of the flow.

![The history of the flow: every change with the version and mode before and after, who made it and why.](../images/history-light.webp)

1. Find the line in which version 1 ran in *Enforce*, and choose **Go back to this**.
2. The dialog shows what changes: from version 2 to version 1.
3. Choose **Publish to Development**.

![The dialog suggests version 1 in Enforce, and says what changes.](../images/roll-back-light.webp)

**You should see** that version 1 starts at once. All instances still know it, so nobody has to wait for it.

> [!TIP]
> When a flow blocks the wrong requests in an incident, do not look for the right version first. Change the mode to **Monitor**. This stops all blocking within 30 seconds, and you can look for the reason in peace.

**Next:** [Pass values between services](7-pass-values.md)
