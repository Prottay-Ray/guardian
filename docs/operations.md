# Operate Guardian

For everybody who keeps a Guardian installation running. [Guardian in production](production.md) describes how to set it up, and [Architecture](architecture.md) what happens when a part fails.

## When a flow blocks the wrong requests

Do this first, and look for the reason afterwards:

1. Open the flow in the console, and choose **Environments**.
2. Find the environment, choose **Change**, and select **Monitor**. Requests pass again within 30 seconds, and the log still says what is wrong with them.

If the last version is the reason, publish the one before it instead. A version that was in use within the last 30 days is back at once.

If guardian-server cannot be reached, set `guardian.enabled=false` in the services, and restart them. This switches off all flows, and applications get no values from earlier requests.

## When something else is wrong

Look at the log of your service first. Guardian writes one clear line for each problem.

| You see | Reason and remedy |
|---|---|
| Users get 409 with `FLOW_RUN_NOT_FOUND` | They took longer than the time limit of a stage, or their client does not send the cookie. The log of the service has the exact reason |
| Users get 409 with `FLOW_VIOLATION` | The request came in the wrong order, too early or too often, or its content failed a check. The log says which |
| Users get 503 with `FLOW_UNAVAILABLE` | Guardian could not check the request. Usually the Redis for runs cannot be reached, or the service has none configured. The log names the flows and the missing properties |
| Only some services accept a run | Their keys differ. Compare the *Fingerprints of the Guardian keys* that each service logs at its start |
| `The Guardian configuration cannot be loaded` | guardian-server cannot be reached, or refuses the service. The service goes on with the flows that it has |
| guardian-server answers a service with 401 | The answer never says why. The log of guardian-server does, and so does the metric `guardian_sdk_rejections_total`. Often it is a revoked credential, or a clock that is more than 5 minutes wrong |
| `The clock of this computer is … seconds behind the clock of guardian-server` | Synchronise the clocks. Time limits of flows depend on them |
| A change does not arrive | The page of the flow says how many instances have received it, and names the services that are missing |
| Everybody is signed out | The Redis of the server lost its data. They sign in again |
| Everybody has to wait after wrong passwords of one person | guardian-server does not know your load balancer. Set [`GUARDIAN_TRUSTED_PROXIES`](https://github.com/Prottay-Ray/guardian-server#behind-a-proxy) |

## Monitoring

guardian-server serves metrics for Prometheus on the port in `GUARDIAN_METRICS_PORT`. [Its README](https://github.com/Prottay-Ray/guardian-server#metrics) lists them. These alerts are a good start:

| Alert | Expression | What it means |
|---|---|---|
| Guardian is down | `absent(up{job="guardian-server"} == 1)` | Nobody can change flows, and new instances of services depend on their saved flows. Your users notice nothing |
| Requests fail | `sum(rate(http_server_requests_seconds_count{job="guardian-server", status=~"5.."}[5m])) > 0.1` | Usually PostgreSQL or Redis |
| Services are refused | `sum by (reason) (increase(guardian_sdk_rejections_total[15m])) > 0` | A service has a wrong or revoked credential, or somebody tries to get in |
| Somebody tries passwords | `sum(increase(guardian_sign_ins_total{result="rejected"}[15m])) > 0` | Look into the audit log for the address |
| The database is too slow | `max(hikaricp_connections_pending) > 0` for 5 minutes | Requests wait for a connection |

Also watch the Redis for runs like any database that your application depends on: whether it answers, how much memory is free, and whether the replica follows. When it is full, stages with `SERVER` storage are blocked.

For blocked requests, search the log of your services for `Flow "` and `blocked a request`. The SDK has no metrics yet.

## Backup and restore

Back up two things, and keep them in different places:

1. **PostgreSQL**, at least daily
2. **The master key.** Without it, the backup has everything except the secrets of the services, and each of them needs a new credential

The Redis of the server needs no backup. A backup of the Redis for runs does not help either, because an old state lets users repeat stages.

```bash
pg_dump --host=<host> --username=guardian --format=custom --file=guardian.dump guardian
```

To restore it, create an empty database, and then:

```bash
pg_restore --host=<host> --username=guardian --dbname=guardian --exit-on-error guardian.dump
```

Start guardian-server with this database and the same master key. Services sign in with the secrets that they already have. They notice nothing, except that they get the flows of the backup: publish again what was changed after it.

## Update

Server, console and SDK are released together under one version number.

| Combination | Works |
|---|---|
| Server and console | Only with the same version |
| SDK and server | When both have the same major version, and the server is at least as new |

Read the changelog of the server, make a backup, and then update in this order:

1. guardian-server. It changes the database when it starts. Several instances can start at the same time
2. guardian-console
3. The SDK in your services, whenever it suits them

Your users notice nothing, because running services do not need guardian-server.

**To go back** to the version before, restore the backup that you made. The changes to the database only go forward.

## Replace secrets

### The secret of a service

Do this when somebody leaves who knew it, or as often as your rules say.

1. In the console, open the service and choose **Rotate** in the environment. The old secret keeps working for the grace period of the service.
2. Give the service the new secret, and deploy it.
3. The page of the service shows which credential each instance uses. When none uses the old one any more, you can revoke it.

If the secret was stolen, revoke it at once. Running instances go on with the flows that they have, but an instance that starts needs the new secret.

### The key that services share

`guardian.keys.k1` protects the runs of your users. Replace it without an interruption in three deployments of **all** services of the environment:

| Step | Set | Then wait until |
|---|---|---|
| 1. Everybody accepts the new key | `GUARDIAN_KEYS_K2`, and `GUARDIAN_ACTIVE_KEY_ID=k1` | Every instance has it |
| 2. Everybody uses the new key | `GUARDIAN_ACTIVE_KEY_ID=k2` | No run with the old key is left: 24 hours, or with `SERVER` storage the longest time that a run can take in your flows |
| 3. The old key goes | Remove `GUARDIAN_KEYS_K1` | |

If the key was stolen, remove it at once instead. All users then have to start their flows again.

### The master key

It encrypts the secrets of the services in the database. guardian-server can know several master keys, and uses one of them for new secrets:

1. Add the new key as `GUARDIAN_SECRETS_KEYS_K2`, and set `GUARDIAN_MASTER_KEY_ID=k2`. Keep `GUARDIAN_MASTER_KEY`, which is `k1`.
2. Rotate the credentials of all services. New secrets use the new key.
3. When all old credentials have expired or were revoked, remove the old key.

### Passwords of PostgreSQL and Redis

Change them there, then in the deployment, and restart guardian-server. Your users notice nothing.

## Grow

- **guardian-server** keeps no state of its own. Add instances behind the load balancer as you like. Each service instance asks for changes every 30 seconds, so 1,000 of them make about 33 requests in a second. Nearly all of them are answered with "nothing changed".
- **The SDK** grows with your services, because every instance decides alone.
- **The Redis for runs** is the only part that grows with your users, and only with those who are between stages with `SERVER` storage.
- **PostgreSQL** stays small. It has flows and their history, and no requests of users. The audit log is the largest part, and `GUARDIAN_AUDIT_RETENTION` limits it.
