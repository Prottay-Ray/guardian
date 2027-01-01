# Coding agents

An agent such as Claude Code can explain your flows, prepare a new one from the code of a service, and help to connect a service. It works in Guardian for one person and has less than the rights of that person.

## Switch it on

Agents are off by default. An administrator sets `GUARDIAN_MCP_ENABLED=true` on guardian-server, or `codingAgents: true` in the [Helm chart](../deploy/helm/guardian/README.md). On your own computer, with [the quickstart](quickstart.md), they are already on.

## Connect an agent

With Claude Code, use the address of your console and add `/mcp`:

```bash
claude mcp add --transport http --scope user guardian http://localhost:3000/mcp
```

```bash
claude mcp login guardian
```

The browser opens a page of Guardian. There you choose what the agent can do, for how long, and which flows it can reach: whole projects, single flows, or all your flows. It never reaches more than you do. To create a new flow, it needs a project. Choose **Read, save drafts and publish** if it should prepare flows, because with **Only read** it can save nothing. Only agree when you have just started this yourself, because every program can call itself Claude Code.

Administrators can also select **Also read the audit log**. Then the agent can answer who changed what, and it receives the names of people and the network addresses they worked from. So does whoever runs its model. It is off unless you select it, and an agent that is already connected has to connect again to get it. An agent for some projects or flows only gets the entries about these.

Then start a new session of the agent. Most agents only see new tools at the start.

For agents without this sign-in, such as Cursor, open **Agent tokens** in the menu under your name, and create a token. The console shows the steps for Claude Code, Codex, Cursor and others.

Then ask for something:

- "Which flows are there in Guardian? Explain what each one protects."
- "Look at the endpoints of this service and prepare a flow for them in Guardian. Save it as a draft."
- "Why is this flow not valid?"
- "Connect this service to Guardian."
- "Who changed this flow last week?", when it can read the audit log.

## What an agent can do

| It can | It can never |
|---|---|
| Read projects, flows, versions, differences, environments and the history | Change anything that runs in Production |
| Write drafts and check them, when you allowed more than reading | See or change accounts, access, credentials or networks |
| Publish to every environment that is not Production, when you allowed it and can do it yourself | Delete, archive or move anything |
| Explain how a service uses the SDK, and see whether it is connected | See a secret |
| Read the audit log, when an administrator allowed it | Change the audit log |

guardian-server enforces this for every request of the token. It does not depend on what the agent was told.

What an agent changed stays visible: versions, the history of a flow and the audit log name it beside its person. What it only read is not recorded.

## End it

Revoke the agent under **Agent tokens**, or run `claude mcp logout guardian`. It also ends by itself after the time that you chose, and when your password, your role or your account changes. Administrators see the agents of everybody and can revoke each one. Without `GUARDIAN_MCP_ENABLED`, all of them stop at once.

[Coding agents](https://github.com/Prottay-Ray/guardian-server/blob/main/docs/coding-agents.md#coding-agents) in guardian-server has the tools, the limits, and what a proxy has to pass on.
