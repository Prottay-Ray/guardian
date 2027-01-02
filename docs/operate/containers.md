# Run the containers

How to run guardian-server and guardian-console without Kubernetes. [Guardian in production](production.md) covers the whole product, and [the settings of the server](../reference/server-settings.md) has all variables.

## Run the server

The image contains only a Java runtime and the application, for amd64 and arm64. It is not published to a registry yet, so build it first:

```bash
docker build --tag guardian-server .
```

It needs a PostgreSQL and a Redis that it can reach:

```bash
docker run --detach --name guardian-server --publish 8080:8080 \
  --read-only --tmpfs /tmp --cap-drop ALL --security-opt no-new-privileges --stop-timeout 45 \
  --env GUARDIAN_DB_URL=jdbc:postgresql://<host>:5432/guardian \
  --env GUARDIAN_DB_USERNAME=<user> \
  --env GUARDIAN_DB_PASSWORD=<password> \
  --env GUARDIAN_REDIS_HOST=<host> \
  --env GUARDIAN_MASTER_KEY=<key> \
  --env GUARDIAN_CONSOLE_URL=<address of the console> \
  --env GUARDIAN_BOOTSTRAP_ADMIN_EMAIL=<email> \
  --env GUARDIAN_BOOTSTRAP_ADMIN_PASSWORD=<at least 12 characters> \
  guardian-server
```

- The process runs as user 10001. It writes only to `/tmp`, so the root file system can be read-only.
- The heap takes up to 75% of the memory limit of the container. 768 MB is a good start. `JAVA_TOOL_OPTIONS` adds options for the JVM.
- The database schema is created and updated at startup. Several instances can start at the same time.
- The first administrator is only created while no accounts exist. After the first sign-in, change the password and remove both variables. All instances can have them, and only one creates the account.

| Probe | Path | Answers `UP` while |
|---|---|---|
| Liveness | `/actuator/health/liveness` | The process works. A failure means that it has to be restarted |
| Readiness | `/actuator/health/readiness` | The instance accepts requests, PostgreSQL answers, and Redis answered at least once since the start |

An instance stays ready [while Redis is down](databases.md#when-postgresql-or-redis-is-down). Otherwise a load balancer would take all instances away, and with them the flows of the SDKs. A new instance only becomes ready after it reached Redis, so an update with a wrong address or password does not replace those that work. `/actuator/health` also says whether Redis answers now.

The health check of the image uses the readiness probe. When the server is asked to stop, it accepts no new requests, finishes the current ones within 20 seconds, and sends the emails it has started within another 20. Give it 45 seconds before it is killed: `--stop-timeout 45` in Docker, or `terminationGracePeriodSeconds: 45` in Kubernetes.

## Several instances

Several instances can run behind one load balancer, with the same PostgreSQL, Redis and variables. Any of them can answer any request, so sticky sessions are not needed. Sessions, unsaved work and rate limits are in Redis, and the nightly removal of old audit entries can run on all of them at once.

One limit is per instance: how many people can have a whole flow checked or tried at the same moment.

## Run the console

```bash
docker build --tag guardian-console .
```

The image serves the app on port 8080 without root, and passes `/api` on to the server,
and `/mcp` and `/.well-known/oauth-…` for coding agents. It only writes
below `/tmp`, so it can run with a read-only file system:

```bash
docker run --read-only --tmpfs /tmp --cap-drop ALL --publish 8080:8080 guardian-console
```

`/healthz` answers while the console itself runs, and is the health check of the image.

When the server or its database is down, someone who signs in with single sign-on gets a page that says so.
The image does that, not the console: the browser asks for `/api/v1/auth/sso` itself. If you serve the console in another way, send the answers 502,
503 and 504 of `/api/v1/auth/sso` and `/api/v1/auth/sso/callback` to
`/sign-in?error=DEPENDENCY_UNAVAILABLE`, as [default.conf.template](https://github.com/Prottay-Ray/guardian-console/blob/main/docker/default.conf.template) does.

| Variable                   | Default                       | Meaning                                                        |
| -------------------------- | ----------------------------- | -------------------------------------------------------------- |
| `GUARDIAN_SERVER_URL`      | `http://guardian-server:8080` | Where the image finds the server                               |
| `GUARDIAN_PUBLIC_SCHEME`   | `https`                       | How browsers reach the console                                 |
| `GUARDIAN_TRUSTED_PROXIES` | empty                         | The load balancers and proxies in front of the console, if any |

**Behind a load balancer or another proxy, set `GUARDIAN_TRUSTED_PROXIES`.** Otherwise everyone seems to
have the address of the load balancer. All sign-ins then share one rate limit, and allowed networks and
the audit log are wrong.

- It takes addresses and ranges, separated by commas, such as `10.0.3.7, 10.0.4.0/24, 2001:db8:1::/64`.
  The rules are those of the same variable of guardian-server. A wrong value stops the start and the log
  says why.
- Name every proxy between the browsers and the console. The image reads `X-Forwarded-For` from the end
  and takes the first address that is not one of them.
- Everyone who can connect from a trusted address can claim any other address. So name the proxies
  themselves, not a network that they share with others.
- Without such a proxy, leave it empty. The header is then ignored.

**When the server gets another address**, for example because Docker Compose creates its container again,
the console finds it within about ten seconds. For that, DNS has to know the name in `GUARDIAN_SERVER_URL` as it
stands. The console asks once when it starts. Otherwise, it keeps the address of its start, and you have to
restart it after a change:

- A short name in Kubernetes, such as `guardian-server`, only works because of a search domain. That is fine
  for a normal Service, because its address stays the same. For a headless Service, use the full name, such as
  `http://guardian-server.guardian.svc.cluster.local:8080`.
- Names from `/etc/hosts`, for example from `extra_hosts` in Compose, are only read at the start.

The console does not start while nobody knows the name. The log then says `host not found in upstream`. So start
the server first, or let the console restart until the server is there.

Set these on `guardian-server`:

- `GUARDIAN_CONSOLE_URL` to the public address of the console. Setup and reset links start with it.
- `GUARDIAN_TRUSTED_PROXIES` to the address of the console container, as the server sees it. This is not
  the value that the console itself gets, because the server is behind the console. Otherwise
  every request seems to come from the console itself, so all sign-ins share one rate limit, and
  neither `GUARDIAN_CONSOLE_NETWORKS` nor the allowed networks of a service see the real address.
  [Networks](networks.md) explains both, [the proxies](networks.md#behind-a-proxy)
  and [the allowed networks](networks.md#allowed-networks).

The image speaks plain HTTP, so put something in front of it that handles HTTPS, such as your load balancer or
Ingress. **That part also has to send `Strict-Transport-Security`**, because the console does not. It tells browsers
to use only HTTPS for this address. Begin with one day:

```text
Strict-Transport-Security: max-age=86400
```

Browsers remember it for that time, even if you remove the header, so a problem with your certificate locks people
out for at most a day. When everything has worked for a while, raise it to a year with `max-age=31536000`. Only add
`includeSubDomains` when every address below this one has HTTPS too.
