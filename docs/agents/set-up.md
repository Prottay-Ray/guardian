# Set up your agent

Coding agents such as Claude Code, Codex and Cursor can read this documentation, connect a service, and work in Guardian for you. This page has everything to copy.

## Let it read the documentation

| Address | What it has |
|---|---|
| [llms.txt](https://prottay-ray.github.io/guardian/llms.txt) | A list of all pages with one line about each. Begin here |
| [llms-full.txt](https://prottay-ray.github.io/guardian/llms-full.txt) | All pages in one file |
| Any page with `.md` | The page as Markdown, such as `https://prottay-ray.github.io/guardian/concepts/flows.md` |

Every page also has **Copy page** at the top, to paste it into a conversation.

The same files are in [the folder docs of the repository](https://github.com/Prottay-Ray/guardian/tree/main/docs). So an agent that has cloned it needs no website.

## Tell it about Guardian in your repository

Put this into the `AGENTS.md` or `CLAUDE.md` of a service that uses Guardian. Then your agent knows it in every session:

```markdown
## Guardian

Guardian checks the order and the values of requests to this service, before the controllers run.
Documentation: https://prottay-ray.github.io/guardian/llms.txt

- A request that gets 409 or 503 with a `code` that begins with `FLOW_` was refused by Guardian, and
  not by this code. The log names the flow, the stage and the rule.
- Later requests need the values that `flowContext.put` stores. Do not remove or rename one before
  you know which flows read it.
- A new path, or another method or field of a request, can make a stage fit nothing. Nothing
  fails then, but the request is no longer protected. Say so when you change an endpoint.
- Tests with flows use `@GuardianFlows`, and need neither guardian-server nor Redis.
- Never print or commit `GUARDIAN_CREDENTIAL_SECRET` or a key in `GUARDIAN_KEYS_…`.
```

## Let it work in Guardian

With the tools of Guardian, an agent explains real flows, writes drafts and checks them. Two commands connect Claude Code to the Guardian on your computer:

```bash
claude mcp add --transport http --scope user guardian http://localhost:3000/mcp
```

```bash
claude mcp login guardian
```

[Coding agents](connect.md) has the steps for other agents, and what an agent can never do.

## Ask for a whole task

Copy one of these into your agent, in the folder of the service.

**Connect this service to Guardian:**

```text
Connect the Spring Boot service in this folder to Guardian, which makes sure that requests arrive in
the right order and with the right values. Read https://prottay-ray.github.io/guardian/llms.txt,
and then the pages that you need, first "Protect your first service" and "Applications of every kind".

1. Check that the service has Java 17 or later, Spring Boot 3.5 or 4, and Spring MVC, not WebFlux.
   If not, say so and stop.
2. Look at the endpoints and propose one flow: its stages, the time for each, the values that later
   requests need or must match, what it would block, and whether it needs a Redis. List the files you
   want to change. Then stop, and go on only after I agree.
3. Add the dependencies, the settings, and the code that stores the values. Never ask for, print or
   save a secret. Do not stop or change anything that already runs here.
4. Write the flow as a flow file, and tests for the right order, a wrong order, a wrong value and the
   ID of somebody else. Run all tests of the service.
5. Show me the results, and what only I can do: create the service and its credential, import the flow,
   set the secrets, and publish it in Monitor. Never publish, and never switch a flow to Enforce.
```

**Find out why a request is refused:**

```text
A request to this service gets an error with a code that begins with FLOW_. Find out why. Read
https://prottay-ray.github.io/guardian/java-sdk/blocked-requests.md and
https://prottay-ray.github.io/guardian/java-sdk/troubleshooting.md. Look for the line in the log that
names the flow, the stage and the rule, and compare it with what the client sends. Tell me whether the
client, this service or the flow is wrong, and how you know. Change nothing yet.
```

**Review a flow before it is published:**

```text
Look at the newest version of the flow "<name>" in Guardian with your tools. Compare it with the code of
this service: does every stage fit a real endpoint, are the values stored that the checks read, and is
every ID and amount that a client sends again compared with the run? Name what an attacker could still
do. Change nothing.
```
