# Operate Guardian

For everybody who keeps a Guardian installation running. [Guardian in production](production.md) describes how to set it up, and [Architecture](architecture.md) what happens when a part fails.

## When a flow blocks the wrong requests

Do this first, and look for the reason afterwards:

1. Open the flow in the console, and choose **Environments**.
2. Find the environment, choose **Change**, and select **Monitor**. Requests pass again within 30 seconds, and the log still says what is wrong with them.

This helps everybody at once, also users who are in the middle of the flow.

If the last version is the reason, publish the one before it afterwards. A version that was in use within the last 30 days is back at once, **but only for new runs.** Users who started with the wrong version go on with it until they start again or their run ends. So stay in *Monitor* until then: 24 hours at most, or longer when a flow has server-side storage with longer time limits.

### When you cannot change the flow

The flow may belong to another team, or guardian-server may be down. In the console, the tab **Flows** of your service shows every flow that can block it, with its ID and whom to ask. Whoever runs a service can also let its requests pass alone:

| Set in the service, and restart it | What happens |
|---|---|
| `guardian.monitored-flows=12`, with the ID of the flow. Several are separated by commas | This service only monitors the flow, and the console shows a warning at it. Other services still enforce it, also for users who broke a rule here. As an environment variable, it is `GUARDIAN_MONITOREDFLOWS`. **Remove it when the flow is corrected** |
| `guardian.enabled=false`, or the environment variable `GUARDIAN_ENABLED=false` | Guardian [does nothing at all in this service](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/operation.md#switch-guardian-off), and a warning at every start says so. The service also gets no values from earlier requests, so an application that needs them does not work. **Other services still enforce their flows, and block users who did a stage here.** To stop a whole flow without the console, set it in all of its services. In a native image, it is fixed when you build it |

## When something else is wrong

Look at the log of your service first. Guardian writes one clear line for each problem.

| You see | Reason and remedy |
|---|---|
| Users get 409 with `FLOW_RUN_NOT_FOUND` | They took longer than the time limit of a stage, or their client does not send the cookie. Or they sent a last step again that had already worked. The log of the service has the exact reason |
| Users get 409 with `FLOW_RUN_OUTDATED` | They sent a step again that is already done, for example because the response got lost, or used an old tab. When this happens often, let the application [show them the result](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/blocked-requests.md#when-the-last-step-comes-twice) |
| Users get 409 with `FLOW_VIOLATION` | The request came in the wrong order, too early or too often, or its content failed a check. The log says which |
| Users get 503 with `FLOW_UNAVAILABLE` | Guardian could not check the request. Usually the Redis for runs cannot be reached, or the service has none configured. The log names the flows and the missing properties |
| Only some services accept a run | Their keys differ. Compare the *Fingerprints of the Guardian keys* that each service logs at its start |
| `The Guardian configuration cannot be loaded` | guardian-server cannot be reached, or refuses the service. The service goes on with the flows that it has |
| guardian-server answers a service with 401 | The answer never says why. The log of guardian-server does, and so does the metric `guardian_sdk_rejections_total`. Often it is a revoked credential, or a clock that is more than 5 minutes wrong |
| `The clock of this computer is … seconds behind the clock of guardian-server` | Synchronise the clocks. Time limits of flows depend on them |
| A change does not arrive | The page of the flow says how many instances have received it, and names the services that are missing |
| Everybody is signed out | The Redis of the server lost its data. They sign in again |
| Everybody has to wait after wrong passwords of one person | guardian-server does not know your load balancer. Set [`GUARDIAN_TRUSTED_PROXIES`](https://github.com/Prottay-Ray/guardian-server/blob/main/docs/configuration.md#behind-a-proxy) |

## Monitoring

[deploy/monitoring](../deploy/monitoring/README.md) has alerts for Prometheus and a dashboard for Grafana, and explains how to collect the metrics of guardian-server and of your services.

These alerts cannot wait. The first three mean that your users have a problem now:

| Alert | What to do |
|---|---|
| `GuardianCannotUseRedis` | Check the Redis for runs, and the network between it and the service. Until it is back, enforced stages with server-side storage answer 503. Everything else works |
| `GuardianDoesNotSaveRuns` | Look into the log of the service. Usually Redis answered too late, or a cookie would have been too large |
| `GuardianEnforcedFlowCannotBeChecked` | Set the flow to *Monitor*, or publish the version before. Then update the SDK of the service. Its log says what it does not understand |
| `GuardianLetsRequestsPassUnchecked` | Go back to the release of the service before. Its log has the error, usually a library in a version that does not fit. Until then, its flows protect nothing |
| `GuardianSettingCannotBeRead` | Update the SDK of the service. The console cannot change this flow there until then, but [the service itself](#when-you-cannot-change-the-flow) can |
| `GuardianServerIsDown` | Running services go on, but new instances only start with [saved flows](production.md#saved-flows). Until guardian-server is back, do not deploy or scale down services that have none |

`GuardianBlocksManyRequests` needs a decision. Look at **Where requests are refused** in the dashboard. If the flow no longer fits the application, set it to *Monitor* in the console, which takes effect within 30 seconds, and correct it in a new version.

All others can wait until the morning.

## Backup and restore

Back up two things, and keep them in different places:

1. **PostgreSQL**, at least daily
2. **The master key.** Without it, the backup has everything except the secrets of the services, and each of them needs a new credential

The Redis of the server needs no backup. A backup of the Redis for runs does not help either, because an old state lets users repeat stages.

```bash
pg_dump --host=<host> --username=guardian --format=custom --file=guardian.dump guardian
```

**Keep the log of guardian-server in another place too,** for longer than the time between two backups. Every entry of the audit log is also a line in it, and after a restore only these lines say what has changed since the backup. PostgreSQL can also be restored to the last minute, with point-in-time recovery. Then hardly anything is missing.

### Restore

A backup brings the past back: **revoked credentials work again, people who left can sign in again, and flows have the mode and version of that time.** So correct this before your services and people reach guardian-server. There is no hurry, because running services go on with the flows that they have.

1. Create an empty database, and load the backup:

   ```bash
   pg_restore --host=<host> --username=guardian --dbname=guardian --exit-on-error guardian.dump
   ```

2. Start **one** guardian-server and one console with this database, the same master key and an empty Redis, **where only you can reach them,** for example on your computer. Leave the usual ones stopped.
3. Find out what changed after the backup. The last entry in the audit log of the console, before you signed in now, says when it was made. With this time, in UTC, search the log of guardian-server. It needs [`jq`](https://jqlang.org):

   ```bash
   sed -nE 's/^[^ ]+ +INFO [0-9]+ --- (\[[^]]*\] )+guardian\.audit +: (\{.*\})$/\2/p' guardian-server.log |
     jq -r 'select(.at > "2026-12-27T02:00:00" and (.action | test("^(SIGN|DRAFT|PASSWORD_CHECK)") | not))
       | [.at, .action, "\(.objectType) \(.objectId)", "person \(.affectedUserId)", "environment \(.environmentId)",
          (.changes | map("\(.field): \(.before) -> \(.after)") | join(", "))] | @tsv'
   ```

   The lines have IDs instead of names. The address of a page in the console has the ID of a flow, a project or a service, and this shows the people:

   ```bash
   psql --host=<host> --username=guardian --dbname=guardian --command='select id, display_name, email, status from app_user order by id'
   ```

   What was created after the backup is not there, and new things get its IDs. So look at the time and the kind of an entry, and not only at the number. [The configuration of the server](https://github.com/Prottay-Ray/guardian-server/blob/main/docs/configuration.md#audit-entries-in-the-log) explains the lines.
4. Do the same again, in this order:

   | What | Why first |
   |---|---|
   | Deactivate people, and take away access and administrator rights | They could sign in as soon as the console is open |
   | Revoke credentials and tokens of coding agents | A stolen one works again |
   | Set the allowed networks | |
   | Publish the version and mode of each flow, above all those that were lowered to *Monitor* or switched off because they blocked the wrong requests | Your services get them within 30 seconds |

   Credentials that were created after the backup are gone. The services with them get 401 and go on with the flows that they have, until you give them a new one. Versions that were finalized after it are gone too, so finalize them again from an exported file or a draft.
5. Stop it, start the usual guardian-server and console with the restored database and an empty Redis, and look at **Services**: it shows which instances are connected.

If nobody has the log, treat all credentials as stolen: rotate them, and go through the lists of people and flows with their teams.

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

During the update, both releases of the server can run at the same time.

**To go back,** start the release that ran before. It works with the changed database, and what people did meanwhile stays. This is true for one minor version, so go through each of them in turn, also when you update. You need the backup only when something destroyed data. [Updates](https://github.com/Prottay-Ray/guardian-server/blob/main/docs/deployment.md#updates) has the details.

## Replace secrets

### The secret of a service

Do this when somebody leaves who knew it, or as often as your rules say.

1. In the console, open the service and choose **Rotate** in the environment. The old secret keeps working for the grace period of the service.
2. Give the service the new secret, and deploy it.
3. **Show instances** in the environment says which credential each instance uses. When none uses the old one any more, you can revoke it in the menu beside it.

If the secret was stolen, revoke it at once. Running instances go on with the flows that they have, but an instance that starts needs the new secret.

### The key that services share

`guardian.keys.k1` protects the runs of your users. Replace it without an interruption in three deployments of **all** services of the environment:

| Step | Set | Then wait until |
|---|---|---|
| 1. Everybody accepts the new key | `GUARDIAN_KEYS_K2`, and `GUARDIAN_ACTIVE_KEY_ID=k1` | Every instance has it, and all have the same one |
| 2. Everybody uses the new key | `GUARDIAN_ACTIVE_KEY_ID=k2` | No run with the old key is left: 24 hours, or with server-side storage the longest time that a run can take in your flows |
| 3. The old key goes | Remove `GUARDIAN_KEYS_K1` | |

The metric `guardian_keys` shows which keys each instance has and which one it uses. [Replace the key](https://github.com/Prottay-Ray/guardian-java-sdk/blob/main/docs/operation.md#replace-the-key) has a query for each step, which finds the instances that are still missing.

If the key was stolen, remove it at once instead. All users then have to start their flows again.

### The master key

It encrypts the secrets of the services in the database. guardian-server can know several master keys, so you can replace it without an interruption, and no service needs a new secret:

| Step | Do | Then |
|---|---|---|
| 1. Every instance knows the new key | Add `GUARDIAN_SECRETS_KEYS_K2`, created with `openssl rand -base64 32` | Restart all instances |
| 2. New secrets use it | Set `GUARDIAN_MASTER_KEY_ID=k2` | Restart all instances |
| 3. The old secrets move | In the console, open **Services**, then **Master keys**, and select **Move all secrets to the active key** | The page says that `k1` can be removed |
| 4. The old key goes | Remove `GUARDIAN_MASTER_KEY` | Restart all instances. If something still needs the key, the server does not start, and says so |

Keep the old key as long as you keep backups from before step 3, because they need it. If nobody has the key any more, [Master key](https://github.com/Prottay-Ray/guardian-server/blob/main/docs/configuration.md#master-key) says what to do.

### Passwords of PostgreSQL and Redis

Change them there, then in the deployment, and restart guardian-server. Your users notice nothing.

## Grow

- **guardian-server** keeps no state of its own. Add instances behind the load balancer as you like. Two servers with 2 CPUs and 768 MB each are enough for more than 20,000 instances of your services that ask for changes. What costs most is when very many of them start at the same moment: 3,000 are ready after 13 seconds with one server. [Sizing](https://github.com/Prottay-Ray/guardian-server/blob/main/docs/deployment.md#sizing) has the measurements.
- **The SDK** grows with your services, because every instance decides alone.
- **The Redis for runs** is the only part that grows with your users, and only with those who are between stages with server-side storage.
- **PostgreSQL** stays small. It has flows and their history, and no requests of users. The audit log is the largest part, and `GUARDIAN_AUDIT_RETENTION` limits it.
