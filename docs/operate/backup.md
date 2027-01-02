# Backup and restore

Back up two things, and keep them in different places:

1. **PostgreSQL**, at least daily
2. **The master key.** Without it, the backup has everything except the secrets of the services, and each of them needs a new credential

The Redis of the server needs no backup. A backup of the Redis for runs does not help either, because an old state lets users repeat stages.

```bash
pg_dump --host=<host> --username=guardian --format=custom --file=guardian.dump guardian
```

**Keep the log of guardian-server in another place too,** for longer than the time between two backups. Every entry of the audit log is also a line in it, and after a restore only these lines say what has changed since the backup. PostgreSQL can also be restored to the last minute, with point-in-time recovery. Then hardly anything is missing.

## Restore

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

   What was created after the backup is not there, and new things get its IDs. So look at the time and the kind of an entry, and not only at the number. [The configuration of the server](audit-log.md#audit-entries-in-the-log) explains the lines.
4. Do the same again, in this order:

   | What | Why first |
   |---|---|
   | Deactivate people, and take away access and administrator rights | They could sign in as soon as the console is open |
   | Revoke credentials and tokens of coding agents | A stolen one works again |
   | Set the allowed networks | |
   | Publish the version and mode of each flow, above all those that were lowered to *Monitor* or switched off because they blocked the wrong requests | Your services get them within 30 seconds |

   Credentials that were created after the backup are gone. The services with them get 401 and go on with the flows that they have, until you give them a new one. Versions that were finalized after it are gone too, so finalize them again from an exported file or a draft. Users who are in the middle of a flow with such a version have to start it again.
5. Stop it, start the usual guardian-server and console with the restored database and an empty Redis, and look at **Services**: it shows which instances are connected.

If nobody has the log, treat all credentials as stolen: rotate them, and go through the lists of people and flows with their teams.
