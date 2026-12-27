# Guardian in production

This page leads from nothing to an installation that your company can rely on. [Architecture](architecture.md) explains the parts and what happens when one of them fails. [Operations](operations.md) covers everything after the first day.

> Guardian is not released yet, and no images are published. Until then, build them from the sources, as described [below](#images).

## What you need

| | Requirement | Size to begin with |
|---|---|---|
| **guardian-server** | Any place that runs containers | 2 instances with 2 CPUs and 768 MB each |
| **guardian-console** | The same | 2 instances with 0.1 CPU and 64 MB each |
| **PostgreSQL** | 14 or later, with backups. A database of its own, [which belongs to its user](https://github.com/Prottay-Ray/guardian-server/blob/main/docs/configuration.md#postgresql) | 1 CPU, 2 GB |
| **Redis of the server** | 7 or later, policy `noeviction` | 256 MB |
| **Redis for runs** | 6.2 or later, policy `noeviction`, `appendonly yes`, a replica. No Cluster | Only when a flow uses server-side storage. See [below](#redis-for-runs) |
| **HTTPS** | A load balancer or ingress with a certificate | |
| **Mail server** | Optional, for links to set a password | |

Use two separate Redis instances. The Redis of the server can lose its data without lasting harm. The Redis for runs cannot, and it receives traffic from your users.

The second instance of guardian-server is there so that updates and failures go unnoticed, not for the load. One is enough for [3,000 instances of your services](https://github.com/Prottay-Ray/guardian-server/blob/main/docs/deployment.md#sizing), also when all of them start at the same time. The CPUs are for such moments. Otherwise guardian-server needs only a small part of one.

## 1. Create the secrets

| Secret | Create it with | When it is lost |
|---|---|---|
| `GUARDIAN_MASTER_KEY` | `openssl rand -base64 32` | **Every service needs a new credential.** Keep a copy outside of the cluster |
| `GUARDIAN_DB_PASSWORD`, `GUARDIAN_REDIS_PASSWORD` | Your usual way | Set a new one |
| `GUARDIAN_BOOTSTRAP_ADMIN_PASSWORD` | Your usual way, at least 12 characters | Only needed until the first sign-in |

Give them to the containers as environment variables from your secret manager. guardian-server can also read them from files: with `SPRING_CONFIG_IMPORT=configtree:/secrets/`, every file in `/secrets` is a variable with the name of the file. User 10001 has to be able to read them. Only a second [master key](https://github.com/Prottay-Ray/guardian-server/blob/main/docs/configuration.md#master-key) needs another name.

[Single sign-on](https://github.com/Prottay-Ray/guardian-server/blob/main/docs/configuration.md#single-sign-on) and [email](https://github.com/Prottay-Ray/guardian-server/blob/main/docs/configuration.md#email) add a secret each, when you use them.

## 2. Start the server and the console

### On Kubernetes

The [Helm chart](../deploy/helm/guardian/README.md) in this repository creates both, with the settings of this page. It expects PostgreSQL and Redis to exist.

### Anywhere else

Run the two images. The guides of [guardian-server](https://github.com/Prottay-Ray/guardian-server/blob/main/docs/deployment.md#run-in-a-container) and of [guardian-console](https://github.com/Prottay-Ray/guardian-console/blob/main/docs/deployment.md) have the complete commands. These settings differ from a trial on one computer:

| Setting | Value |
|---|---|
| `GUARDIAN_CONSOLE_URL` | The public address of the console, such as `https://guardian.example.com`. Links in emails begin with it |
| `GUARDIAN_SDK_URL` | Where your services reach guardian-server. The console shows it to developers |
| `GUARDIAN_COOKIE_SECURE` | Leave it out. `false` is only for a computer without HTTPS |
| `GUARDIAN_TRUSTED_PROXIES` | On the server: the addresses of the console containers and of your load balancer. On the console: only those of your load balancer. Without it, everybody seems to have the same address, and they share one limit for wrong passwords |
| `GUARDIAN_DB_URL` | With `sslmode=verify-full`, so that the server checks who answers. [PostgreSQL](https://github.com/Prottay-Ray/guardian-server/blob/main/docs/configuration.md#postgresql) shows how to use your own certificate authority |
| `GUARDIAN_REDIS_SSL_ENABLED` | `true`. [Redis](https://github.com/Prottay-Ray/guardian-server/blob/main/docs/configuration.md#redis) has the settings for your own certificate authority, for Sentinel, and a user with only the rights that Guardian needs |
| `GUARDIAN_METRICS_PORT` | `9090`, reachable only for your monitoring |

Use the read-only file system and drop all capabilities, as the commands there do. Both images are made for it.

### Images

```bash
git clone https://github.com/Prottay-Ray/guardian-server.git
git clone https://github.com/Prottay-Ray/guardian-console.git
docker build --tag registry.example.com/guardian-server:$(git -C guardian-server rev-parse --short HEAD) guardian-server
docker build --tag registry.example.com/guardian-console:$(git -C guardian-console rev-parse --short HEAD) guardian-console
```

The tag names the commit, so it always means the same content. If your cluster has other processors than your computer, add for example `--platform linux/amd64`.

## 3. Let the right people and services in

There are two kinds of callers, and they need different doors:

| Path | For | Reachable from |
|---|---|---|
| `/` and `/api` through the console | People | The network of your company. `GUARDIAN_CONSOLE_NETWORKS` limits it in addition |
| `/sdk` directly on guardian-server | Your services | Only the network of your services. It does not have to be public |
| `/mcp` and `/.well-known/oauth-*` through the console | [Coding agents](coding-agents.md) | The network of your company. Off, unless you set `GUARDIAN_MCP_ENABLED=true` |
| `:9090/metrics` | Your monitoring | Only your monitoring. There is no sign-in |

Use HTTPS for `/sdk` as well when the traffic leaves a network that you trust. Requests are signed, but answers are not.

## 4. Set up access

1. Sign in as the first administrator, and change the password.
2. **Add a second administrator.** Otherwise nobody can help when the first one loses the password.
3. Remove `GUARDIAN_BOOTSTRAP_ADMIN_PASSWORD` from the deployment. With the Helm chart:

   ```bash
   kubectl --namespace guardian patch secret guardian --type json --patch '[{"op": "remove", "path": "/data/GUARDIAN_BOOTSTRAP_ADMIN_PASSWORD"}]'
   ```

4. With single sign-on, keep one [emergency account](https://github.com/Prottay-Ray/guardian-server/blob/main/docs/configuration.md#single-sign-on) with a password, for the time when the provider is down. Ten wrong passwords only lock the address they come from. Somebody with very many addresses can still lock an account for 15 minutes, and `GUARDIAN_CONSOLE_NETWORKS` prevents that.
5. Create a project for each team, and add its people. Editors can publish everywhere except to protected environments. Managers can publish there too.
6. Give each project its services. Only administrators can do that, because a flow can block every request of its services.
7. Production is always protected. **Protect every other environment with real users**, such as a second region, on the page **Environments**.

## 5. Connect the services

[Protect your first service](connect-a-service.md) shows the steps for one service. For production, also:

| Do | Because |
|---|---|
| Create one credential for each service and environment | It can then be replaced or revoked alone |
| Use one `GUARDIAN_KEYS_K1` for all services of an environment, and another one for each environment | The services read each other's cookies with it, and an environment cannot read those of another. Services that share no flow can have different keys, and a different store. A stolen key is then worth less |
| Give it [saved flows](#saved-flows) | Otherwise no new instance of it starts while guardian-server is down |
| Set [`guardian.run.owner=authenticated-user`](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/users.md) in services whose users sign in | A run belongs to nobody otherwise, so somebody with a stolen cookie can go on with it |
| Reach all services of a flow under one host name | The browser sends the cookie only there |
| Give a service only to projects whose managers may block its requests | Every flow of these projects can do that |
| Limit the [allowed networks](https://github.com/Prottay-Ray/guardian-server/blob/main/docs/configuration.md#allowed-networks) of each service | A stolen secret is then worthless elsewhere |

### Saved flows

Every service saves the flows that it got last. An instance that starts while guardian-server is down uses them. Where they are saved decides whether a **new** instance finds them:

| Your service | Do |
|---|---|
| Has a Redis for runs | Nothing. The flows are saved there, and all instances share them |
| Runs on a computer or a virtual machine that stays | Set `guardian.configuration.file` to a file that survives a deployment |
| Runs in containers without a Redis for runs | Set `guardian.configuration.file` to a file on a volume that outlives the container and that every instance can mount, for example a `PersistentVolumeClaim` with `ReadWriteMany`. Or give the service a small Redis only for this |

**The disk of a container does not count, and neither does an `emptyDir` on Kubernetes.** Both are empty in a new pod, and a deployment or a failed node always creates a new pod.

All instances of a service can share one file. Give every service and every environment a file of its own, because they would overwrite each other's flows.

### Redis for runs

Only stages with server-side storage use it. Use that for steps that must count exactly once, such as a payment, and client-side storage for everything else. **Never use server-side storage for the first stage of a public flow.** Everybody can call it as often as they like, and each call would take room in your Redis. The console warns about it.

A run of the booking example takes about 2 KB. It grows with the values that your application stores in it, which can have 16 KB at most. So 100,000 users who are between two such stages at the same time need about 200 MB. [Runs in Redis](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/redis.md) has the settings of this Redis and the rights of its user.

## 6. Introduce a flow

1. Publish it to a staging environment in *Enforce*, and run your tests.
2. Publish it to Production in *Monitor*. Nothing is blocked. Look at the page of the flow: it says when a service cannot use the flow or has no handler for a stage, and which stages had no request yet.
3. Read the log for a week: `would block a request` shows clients that you did not know about.
4. Switch to *Enforce*. Users who broke a rule of the flow before have to start it again, everybody else notices nothing. If something goes wrong, switch back. Both apply within 30 seconds, without a deployment.

## Before the first real user

- [ ] A backup of PostgreSQL was restored once, on another machine
- [ ] The master key and the shared keys of the services are in a second safe place
- [ ] A second administrator exists
- [ ] Every stage that must not happen twice, such as a payment, has the sign **Counts exactly once** in the console
- [ ] The audit log shows the real addresses of people, and not the one of the load balancer
- [ ] `/metrics` cannot be reached from outside
- [ ] Your monitoring has the [alerts of Guardian](../deploy/monitoring/README.md), and one of them has reached somebody
- [ ] A **new** instance of each service, with an empty disk, was started while guardian-server was stopped. On Kubernetes, delete a pod
- [ ] Everybody who is on call knows [how to switch a flow off](operations.md#when-a-flow-blocks-the-wrong-requests)
