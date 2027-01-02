# Set up your agent

Coding agents such as Claude Code, Codex and Cursor can read this documentation, connect a service, and work in Guardian for you. This page has everything to copy.

## Let it read the documentation

| Address | What it has |
|---|---|
| [llms.txt](https://prottay-ray.github.io/guardian/llms.txt) | A list of all pages with one line about each. Begin here |
| [llms-full.txt](https://prottay-ray.github.io/guardian/llms-full.txt) | All pages in one file |
| Any page with `.md` | The page as Markdown, such as `https://prottay-ray.github.io/guardian/concepts/flows.md` |

Every page also has **Copy page** at the top, to paste it into a conversation.

The same files are in [the repository](https://github.com/Prottay-Ray/guardian/tree/main/docs), so an agent can also clone it and read them there. The website is not public yet. Until it is, use the repository.

## Tell it about Guardian in your repository

Put this into the `AGENTS.md` or `CLAUDE.md` of a service that uses Guardian. Then your agent knows it in every session:

```markdown
## Guardian

Guardian checks the order and the values of requests to this service, before the controllers run.
Documentation: https://github.com/Prottay-Ray/guardian/tree/main/docs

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

Give one of these to an agent that can run commands on your computer. To see Guardian at work first, use [the prompt in the README](../../README.md#with-your-ai-agent), which starts the example.

### Connect a service

In the folder of a Spring Boot service:

```text
Connect the Spring Boot service in this folder to Guardian, which makes sure that requests
arrive in the right order and with the right values:
https://github.com/Prottay-Ray/guardian

1. Check that the service has Java 17 or later, Spring Boot 3.5 or 4, and Spring MVC, not
   WebFlux. If not, say so and stop. Clone the repository next to this folder. Read
   docs/start/first-service.md, then applications.md, context.md and testing.md in
   docs/java-sdk, and docs/reference/flow-file.md.
2. Look at the endpoints and propose one flow: its stages, the time for each, the values that
   later requests need or must match, such as an ID or a price, what it would block, and whether
   it needs a Redis. List the files you want to change. Then stop, ask me, and go on with the
   next steps only after I agree.
3. Add the dependencies and the settings, and the code that keeps the values. Never ask for,
   print or save a secret. Do not stop or change anything that already runs here.
4. Write the flow as a flow file, and tests for the right order, a wrong order, a wrong value
   and the ID of somebody else. They need no Guardian server and no secret. Run all tests of
   the service.
5. Show me the results, and what only I can do: set up the Redis if the flow needs one, create
   the service and its credential in the console, import the flow file there as a new flow, set
   the address of the server, the credential ID and the two secrets as environment variables,
   finalize the flow, and publish it in Monitor, which blocks nothing. Show the line in the log
   that then says what Guardian would block. Say how the service starts until then. Never
   publish, and never switch a flow to Enforce.
```

The tests show that the flow works before you set up anything. The rest takes a few minutes in the console.

### Prepare a flow

When Guardian runs and [your agent is connected](connect.md):

```text
Prepare a flow in Guardian for the service in this folder, so that its requests have to come in
the right order and with the right values. My console is at http://localhost:3000, and this
explains how agents use it:
https://github.com/Prottay-Ray/guardian/blob/main/docs/agents/connect.md

1. Check that you have the tools of Guardian, such as flow_guide. If not, tell me how to connect
   you, that you need "Read, save drafts and publish" and the project of the flow, and to give
   you this again in a new session. Then stop. Only I can agree in the browser. Never ask me for
   a token or a password.
2. Read flow_guide and all endpoints of this service. Find requests that have to come in an
   order, and values that have to fit an earlier request, such as a price. Do not change any code.
3. Show me your proposal: the stages, how long each one waits for the next, which values it
   checks, what somebody can do today in the wrong order or with a wrong value, what changes for
   honest users, and which endpoints stay out and why. You can use check_flow for it, which saves
   nothing. Then wait for my yes.
4. After my yes, save the valid flow as a new draft. If the service is missing in Guardian, tell
   me what to add in the console, and wait. Do not publish anything or change other flows.
5. Give me the link to the draft. Say which warnings are left, what the code and the setup of
   the service still need, and that I can try the flow out in the console. I publish it myself,
   first with MONITOR, which only reports.
```

### Run Guardian for your team

This prepares all settings for production, and installs nothing:

```text
Prepare Guardian for my team in production, but install nothing:
https://github.com/Prottay-Ray/guardian

1. Clone the repository into a temporary folder and read docs/operate/production.md completely. Then
   read what it links to for my case: kubernetes.md, or containers.md, and then databases.md,
   networks.md and secrets.md, all in docs/operate, and docs/reference/server-settings.md.
2. Ask me in one message what you have to know: Kubernetes or containers, the registry for the
   images, the public address, PostgreSQL and Redis with their versions and who issued their
   certificates, the proxies in front, how people sign in, email, and which networks may
   connect. Wait for my answer. Never ask for a secret, and never guess: list what is open.
3. Write the settings into a new folder guardian-production where you were started. Where a
   secret belongs, write only its name. Add a README.md that says why each setting is as it is.
4. Check the settings: with helm lint and helm template for Kubernetes, and otherwise with
   docker compose config. Do not connect to a cluster, a registry or a database, and do not
   change anything that already exists.
5. Finish with what is open, and with the commands that I run myself, in order, from building
   the images to the first sign-in, and how I see that each one worked. Do not run them. Then
   say what I do in the console, and that a flow starts in MONITOR and not in ENFORCE.
```

### Find out why a request is refused

```text
A request to this service gets an error with a code that begins with FLOW_. Find out why. Read
https://raw.githubusercontent.com/Prottay-Ray/guardian/main/docs/java-sdk/blocked-requests.md and
https://raw.githubusercontent.com/Prottay-Ray/guardian/main/docs/java-sdk/troubleshooting.md. Look for the line in the log that
names the flow, the stage and the rule, and compare it with what the client sends. Tell me whether the
client, this service or the flow is wrong, and how you know. Change nothing yet.
```

### Review a flow before it is published

```text
Look at the newest version of the flow "<name>" in Guardian with your tools. Compare it with the code of
this service: does every stage fit a real endpoint, are the values stored that the checks read, and is
every ID and amount that a client sends again compared with the run? Name what an attacker could still
do. Change nothing.
```
