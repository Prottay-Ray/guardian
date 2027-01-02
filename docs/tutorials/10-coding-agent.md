# 10. Let a coding agent prepare a flow

You connect Claude Code to Guardian, and let it explain and draft a flow.

**You need** the running example, and [Claude Code](https://code.claude.com/docs). Codex, Cursor and others work too: the console shows the steps for each of them under your name, in **Agent tokens**.

## Connect it

```bash
claude mcp add --transport http --scope user guardian http://localhost:3000/mcp
```

```bash
claude mcp login guardian
```

The browser opens a page of Guardian, where you decide what the agent can do:

1. Choose the project **Booking example**.
2. Choose **Read, save drafts and publish**.
3. Agree.

**You should see** in the terminal that the sign-in succeeded. Start a new session of Claude Code afterwards, because an agent only sees new tools at the start.

## Let it explain

Ask in the new session:

```text
Explain the flow "My booking" in Guardian. What does it protect, and what would still be possible for an attacker?
```

**You should see** an explanation of the four stages with their checks. The agent reads the real flow, and does not guess.

## Let it write

```text
In Guardian, make a new version of "My booking" in which users have 10 minutes to pay. Check it, and save it as a draft. Do not publish it.
```

**You should see** the draft in the console, on the page of the flow. The version names the agent beside you. Choose **Compare** to see what it changed, and then decide yourself: edit it, finalize it, or delete it.

## What it can never do

An agent works for you, and with **less** than your rights. It cannot change anything that runs in Production, cannot see or change accounts, access and credentials, and cannot delete anything. The server makes sure of it, and not the instructions of the agent.

End it at any time under your name, in **Agent tokens**, with **Revoke**. Or in the terminal:

```bash
claude mcp logout guardian
```

[Coding agents](../agents/connect.md) has more to ask for, and all rules.

**Next:** [See it in the metrics](11-metrics.md)
