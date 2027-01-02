# Replace secrets

Every secret of Guardian can be replaced without an interruption for your users.

## The secret of a service

Do this when somebody leaves who knew it, or as often as your rules say.

1. In the console, open the service and choose **Rotate** in the environment. The old secret keeps working for the grace period of the service.
2. Give the service the new secret, and deploy it.
3. **Show instances** in the environment says which credential each instance uses. When none uses the old one any more, you can revoke it in the menu beside it.

If the secret was stolen, revoke it at once. Running instances go on with the flows that they have, but an instance that starts needs the new secret.

## The key that services share

`guardian.keys.k1` protects the runs of your users. Replace it without an interruption in three deployments of **all** services of the environment:

| Step | Set | Then wait until |
|---|---|---|
| 1. Everybody accepts the new key | `GUARDIAN_KEYS_K2`, and `GUARDIAN_ACTIVE_KEY_ID=k1` | Every instance has it, and all have the same one |
| 2. Everybody uses the new key | `GUARDIAN_ACTIVE_KEY_ID=k2` | No run with the old key is left: 24 hours, or with server-side storage the longest time that a run can take in your flows |
| 3. The old key goes | Remove `GUARDIAN_KEYS_K1` | |

The metric `guardian_keys` shows which keys each instance has and which one it uses. [Replace the key](../java-sdk/replace-the-key.md) has a query for each step, which finds the instances that are still missing.

If the key was stolen, remove it at once instead. All users then have to start their flows again.

## The master key

It encrypts the secrets of the services in the database. guardian-server can know several master keys, so you can replace it without an interruption, and no service needs a new secret:

| Step | Do | Then |
|---|---|---|
| 1. Every instance knows the new key | Add `GUARDIAN_SECRETS_KEYS_K2`, created with `openssl rand -base64 32` | Restart all instances |
| 2. New secrets use it | Set `GUARDIAN_MASTER_KEY_ID=k2` | Restart all instances |
| 3. The old secrets move | In the console, open **Services**, then **Master keys**, and select **Move all secrets to the active key** | The page says that `k1` can be removed |
| 4. The old key goes | Remove `GUARDIAN_MASTER_KEY` | Restart all instances. If something still needs the key, the server does not start, and says so |

Keep the old key as long as you keep backups from before step 3, because they need it.

Without the console, `POST /api/v1/master-keys/re-encrypt` does step 3, and `GET /api/v1/master-keys` shows how many credentials still use each key.

For a script, `GET /api/v1/master-keys` says for each key how many `credentials` still need it, and in `removable` whether it can go.

### What to know about it

The server does not start with a key that somebody could guess, such as one that repeats a few bytes, counts or is readable text, or with the same key under two IDs. The message says how to create one.

When the server reads its secrets from files with `SPRING_CONFIG_IMPORT=configtree:…`, the file of the first key is called `GUARDIAN_MASTER_KEY`, but that of every other one `guardian.secrets.keys.k2`. A file with the name of the variable is ignored.

The next key is then `GUARDIAN_SECRETS_KEYS_K3`. An ID has lower case letters and digits, and is never used for another key.

A secret only works for the service and the environment it was made for, also when somebody copies it in the database. Secrets from before 1.0 were only bound to their service. Step 3 binds them to their environment too, also without a new key.

- **A key that is removed too early** stops the server at the start, with a message that names the key and the number of credentials. So does another key under the same ID. Instances that still run are not affected.
- **When nobody has the key any more**, name it in `GUARDIAN_LOST_MASTER_KEYS=k1`. The server then starts, and refuses the services whose credentials used it until somebody rotates them.
- Copies of the database from before step 3 still need the old key. Keep it in a safe place for as long as you keep them.

## Passwords of PostgreSQL and Redis

Change them there, then in the deployment, and restart guardian-server. Your users notice nothing.
