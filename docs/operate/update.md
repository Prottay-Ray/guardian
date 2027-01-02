# Update Guardian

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

## Go back

Start the release that ran before. It works with the changed database, and what people did meanwhile stays. This is true for one minor version, so go through each of them in turn, also when you update. You need the backup only when something destroyed data.

## What to know about the server

Start new instances first and stop the old ones when the new ones are ready. Both releases can run at the same time: a new release only adds to the database what the previous one can ignore. So you can also go back to the previous release, without restoring the database.

- Go through each minor version in turn. What a release no longer needs is removed one release later at the earliest, so skipping one can break the instances that still run.
- After going back, the audit log leaves out entries about actions that the older release does not know. They are there again after the next update.
- Somebody whose session the other release cannot read has to sign in again.
- Make a copy of the database before an update all the same.
