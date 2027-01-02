# Build a flow

The editor has the services on the left, the flow in the middle, and the settings of the selected stage on the right. [Tutorial 3](../tutorials/3-build-a-flow.md) builds a complete flow step by step. This page explains every setting.

![The editor with a flow of four stages. The stage Pay is selected, and its settings are open on the right.](../images/editor-light.webp)

## Start

- **A new flow:** choose **New flow** under **Flows** or in a project.
- **A change:** choose **New version** on the page of the flow. What runs stays as it is until you publish.
- **From a file:** [Import](import-and-export.md).

## Add and connect stages

| You want to | Do this |
|---|---|
| Add a stage after the selected one | Choose a service on the left, or **+** at the corner of the stage |
| Add one between two others | Choose **+** on their connector |
| Connect two stages | Drag from the lower point of one to the other, or use **Goes to** in the settings |
| Let a stage repeat | Switch on **Can repeat** |
| Delete a stage | The bin on the stage, or the Delete key |
| Order them | **Tidy up** in the commands |

**Outline** in the bar at the top shows the same flow as a list, which is easier with the keyboard, with a screen reader and on a phone.

## Match the request

*Which request belongs to this stage?* Choose the method and the path. Write `{}` for a part that changes, such as `/trips/{}/payment`. `{id}`, `:id`, `<id>` and `*` mean the same here, and the field shows what it understood.

**Conditions** tell requests apart that share a method and a path, by a query parameter, a header, a cookie or a field of the body.

> [!WARNING]
> A path that fits no request protects nothing, and nobody gets an error. [Try the flow out](try-out.md), and look at [what its page says](flow-health.md) after publishing.

With a context path such as `/shop`, leave it out. [Applications of every kind](../java-sdk/applications.md) has more such cases.

## Find the run

*Which user is it?*

| Choice | For |
|---|---|
| **Starts a new run** | The first stage |
| **Sent by the client** | Every later request of the same browser or app |
| **Found by lookup** | Requests from elsewhere, such as a webhook or a colleague |
| **Sent by the client, otherwise found by lookup** | A request that both send |

For a lookup, both sides name the same value. At the stage before, **Add a group** makes the run findable by a value of its context, such as `context.paymentId`. At this stage, **Use “payment”** takes over that group, and you say where the request has the value, such as `request.body.paymentId`. Choose a value that is new for every run and hard to guess.

## Check it

*Is the request allowed now?*

- **Earliest and latest after the previous stage** limit the time. Without a latest time, it is the time that the stage before keeps the run.
- **Can repeat** allows the stage several times, and **At most** limits it. With client-side storage, this limit is not exact.
- **Request check** has to be true before your code runs. Each row compares a value of the request with the context or a fixed value. The form offers the parts of the path that change, too.
- **Response check** decides whether the step counts. Without one, every status below 400 counts. With one, **only the check decides**. So with your first condition, the console also switches on **The status is from 200 to 299**. Leave it on, because otherwise an error can count too.

**Expression** beside a form shows what it writes, and lets you [write your own](../reference/expressions.md).

## Keep the run

*Where is it until the next stage, and for how long?* **Client-side** keeps it in an encrypted cookie, and **Server-side** in the Redis of your services. [Which one to choose](../concepts/storage.md#which-one-to-choose) depends on whether the step has to count exactly once. The settings say what it means for this stage.

**Keep it for** is the time until the next stage has to succeed: up to 24 hours client-side, and up to 30 days server-side.

**Context to keep** limits what the next stage gets. Everything is the usual choice. **Only these** keeps a cookie small.

A last stage keeps nothing. It has the switch **Count exactly once**, which needs a Redis.

## Settings of the flow

Select an empty place of the canvas to see them:

- **Pass context between stages** is on. Without it, the flow only checks the order.
- **Share requests with other flows** is for a request that is a stage of two flows. [Read this first](../reference/flow-rules.md#requests-that-several-flows-have), because the request is then only as safe as the weaker flow.

## Problems

The bar at the top says **No problems**, or counts what is missing or wrong. Select it for the list. Each problem leads to its setting, and some can be fixed there with one click. Errors prevent finalizing, and warnings do not. [All codes](../reference/error-codes.md#problems-of-a-flow).

## Saving

| State | Who sees it | How long it stays |
|---|---|---|
| **Working copy:** kept by itself while you edit | Only you, in every browser | Some time after your last change. The console says how long when you leave |
| **Draft:** with **Save draft** | Everybody who can see the flow | Until somebody deletes it |
| **Version:** with **Finalize** | Everybody who can see the flow | For ever, and nobody can change it |

- **Somebody else changed the flow meanwhile?** Then the console stops editing, and lets you load the newest version or download your copy. It never mixes two changes by itself.
- **You are signed out while you edit?** Sign in above the canvas, and go on.

## Shortcuts

Use `Ctrl` instead of `⌘` on Windows and Linux.

| Keys | Does |
|---|---|
| `⌘ K` | Opens all commands, with a search |
| `⌘ S` | Saves the draft |
| `⌘ Z`, `⌘ ⇧ Z` | Undo and redo |
| `⌘ C`, `⌘ V` | Copy and paste stages |
| `⌘ A` | Select all stages |
| `Delete` | Delete what is selected |
