# Audit log

The audit log answers who did what, when, and from where. It covers sign-ins, also failed ones, accounts, access, credentials, allowed networks, environments, services, projects, flows, finalizing and publishing. Administrators read it with `GET /api/v1/audit-events` and filter by person, action, object, environment and time. They can also [let a coding agent read it](../agents/tools-and-limits.md#reading-the-audit-log).

- An entry is written in the same transaction as the change, so neither exists without the other.
- Entries can only be added. Once a day, Guardian removes those that are older than `GUARDIAN_AUDIT_RETENTION`, and records that it did. The history of publications is separate and stays.
- An entry can be understood years later. Entries about settings have the number of the version, and what was deleted keeps its last name.
- It contains no password, token or secret, and no email address. For descriptions and the names of people it says that they changed, but not what they were. The address of the client is kept, because it says from where something was done. Check with your rules on personal data how long that is allowed.
- When single sign-on is on, a sign-in with an emergency account is recorded as `EMERGENCY_SIGNED_IN`. What the provider decides, such as a role, has the `actorType` `SYSTEM`.
- For `SYSTEM`, `systemPart` says which part of Guardian acted: `SERVER_START` created an administrator from the variables, `IDENTITY_PROVIDER` did what the provider said, `AGENT_SIGN_IN` ended the token of a coding agent because somebody used a stolen part of it, and `SCHEDULE` removed old entries. It is null in entries of earlier versions.
- `objectDeleted` says that the object does not exist any more.
- Up to 500 failed sign-ins to existing accounts are recorded per hour, and up to 100 with an address that does not exist. After that, one entry says that others are missing. The address that somebody entered is not kept, because it could be a password in the wrong field.
- `actorType` tells what a person did from what a coding agent did with their rights (`AGENT`, with the `agentTokenId`) and from what Guardian did itself (`SYSTEM`).
- It has what coding agents changed, and not what they read or what was refused, because that would hide the changes and fill the database. The [log of the server, a metric and the list of tokens](../agents/tools-and-limits.md) show that an agent works.
- Whoever has the password of the database can still switch off its checks. To rule that out, collect [their lines in the log](#audit-entries-in-the-log) in a system that database administrators cannot change.

## Audit entries in the log

Each entry is also one line in the log of the server, at `INFO`, from the logger `guardian.audit`. After a restore from a backup, the entries since the backup are gone from the database, and only these lines say what happened since. So collect the log of all instances in a central place, and keep it at least as long as your backups.

```text
2026-12-27T09:14:03.512Z  INFO 1 --- [guardian-server] [     request-12] [4f1c…] guardian.audit                           : {"id":812,"at":"2026-12-27T09:14:03.498113Z","action":"SETTING_UPDATED","actorType":"PERSON","actorId":3,"address":"10.0.0.7","requestId":"4f1c…","objectType":"FLOW","objectId":7,"environmentId":3,"settingId":21,"version":4,"publicationId":95,"changes":[{"field":"enforcementMode","before":"MONITOR","after":"ENFORCE"}]}
```

- The message is JSON with the fields of `GET /api/v1/audit-events`, without the names of things and people. A field without a value is left out. `settingId` is only here, and says which setting of the flow changed.
- A line is written after the change is saved, so there is none for a change that failed. When an instance is killed in the moment between, a line can be missing.
- What people enter cannot start a new line or look like another entry, because everything special in it is escaped.
- The same is left out as in the audit log: passwords, tokens, secrets, email addresses, descriptions and the names of people. The address of the client is in the line. `GUARDIAN_AUDIT_RETENTION` does not apply to the log, so its own retention has to fit your rules on personal data.
- `GUARDIAN_AUDIT_LOG_LINES=false` switches the lines off. The audit log itself stays on.

This finds all credentials that were revoked and all settings that changed since a time, in UTC. It needs `sed` and [`jq`](https://jqlang.org):

```bash
sed -nE 's/^[^ ]+ +INFO [0-9]+ --- (\[[^]]*\] )+guardian\.audit +: (\{.*\})$/\2/p' guardian.log |
  jq -c 'select(.at >= "2026-12-27T08:00:00" and (.action | test("^(CREDENTIAL_REVOKED|SETTING_.*|VERSION_STARTED.*|PUBLICATION_CANCELLED)$")))'
```

| Changed since the backup | `action` | Where |
|---|---|---|
| Credentials | `CREDENTIAL_REVOKED`, `CREDENTIAL_ROTATED`, `CREDENTIAL_ISSUED` | `objectId` is the service. The `credentialId` in `changes` has the old one in `before` and the new one in `after` |
| Settings: mode, version, audiences, on or off | `SETTING_CREATED`, `SETTING_UPDATED`, `SETTING_REMOVED`, `PUBLICATION_CANCELLED` | `objectId` is the flow, with `environmentId` and `settingId` |
| Versions that started | `VERSION_STARTED` by itself, `VERSION_STARTED_ANYWAY` by a person | `objectId` is the flow, with `environmentId` and `version` |
| Accounts that were deactivated or got another role | `USER_UPDATED` | `objectId` is the person, with `status` or `role` in `changes` |
| Access that was taken away | `PROJECT_MEMBER_REMOVED`, `FLOW_MEMBER_REMOVED` | `objectId` is the project or flow, `affectedUserId` the person |
| Tokens of coding agents | `AGENT_TOKEN_REVOKED` | `objectId` is the token |
| Allowed networks | `ALLOWED_NETWORKS_REPLACED` | `objectId` is the service, with `networks` in `changes` |

What was created after the backup is not in the restored database, and its ID can be given to something else.
