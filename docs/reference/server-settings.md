# Settings of the server

guardian-server reads its settings from environment variables. Every variable of Spring Boot works too. With the [Helm chart](../operate/kubernetes.md), write them below `server.env`.

| Variable | Default | Purpose |
|---|---|---|
| `GUARDIAN_DB_URL`, `GUARDIAN_DB_USERNAME`, `GUARDIAN_DB_PASSWORD` | local compose values | [PostgreSQL](../operate/databases.md#postgresql) |
| `GUARDIAN_REDIS_HOST`, `GUARDIAN_REDIS_PORT` | `localhost`, `6379` | [Redis](../operate/databases.md#redis), which has more variables; use the `noeviction` policy |
| `GUARDIAN_MASTER_KEY` | required | Base64 of 32 bytes. The [master key](../operate/secrets.md#the-master-key) with the ID `k1` |
| `GUARDIAN_MASTER_KEY_ID` | `k1` | ID of the key used for new secrets |
| `GUARDIAN_LOST_MASTER_KEYS` | empty | IDs of keys that nobody has any more |
| `GUARDIAN_CONSOLE_URL` | `https://localhost:3000` | Base URL of password links and of links to flows |
| `GUARDIAN_COOKIE_SECURE` | `true` | Set to `false` only for local HTTP |
| `GUARDIAN_TRUSTED_PROXIES` | empty | Addresses and ranges of the proxies in front of Guardian, separated by commas. See [Behind a proxy](../operate/networks.md#behind-a-proxy) |
| `GUARDIAN_SDK_URL` | empty | Where services reach Guardian, for example `https://guardian.example.com`. The console shows it to people who connect a service |
| `GUARDIAN_METRICS_PORT` | off | The port for [metrics](../operate/monitoring.md#metrics-of-guardian-server), for example `9090` |
| `GUARDIAN_AUDIT_RETENTION` | `365d` | How long the [audit log](../operate/audit-log.md) keeps its entries. More than 30 days |
| `GUARDIAN_AUDIT_LOG_LINES` | `true` | Writes each entry of the audit log [also into the log of the server](../operate/audit-log.md#audit-entries-in-the-log) |
| `GUARDIAN_CONSOLE_NETWORKS` | empty | Limits the console to these addresses and ranges. See [Allowed networks](../operate/networks.md#allowed-networks) |
| `GUARDIAN_API_DOCS_ENABLED` | `false` | Serves the [description of the API](api.md) |
| `GUARDIAN_MCP_ENABLED` | `false` | Lets [coding agents](../agents/tools-and-limits.md) connect |
| `GUARDIAN_MCP_URL` | `/mcp` below the console | Where coding agents reach Guardian, when that is another address |
| `GUARDIAN_MCP_CLIENT_HOSTS` | empty | Hosts that may describe programs for the [sign-in with the browser](../agents/tools-and-limits.md#sign-in-of-coding-agents), for example `claude.ai` |

## Redis

| Variable | Default | Purpose |
|---|---|---|
| `GUARDIAN_REDIS_DATABASE` | `0` | The number of the database |
| `GUARDIAN_REDIS_USERNAME`, `GUARDIAN_REDIS_PASSWORD` | empty | A user with [few rights](../operate/databases.md#rights-in-redis), or only the password |
| `GUARDIAN_REDIS_SSL_ENABLED` | `false`, `true` with a certificate | Uses TLS |
| `GUARDIAN_REDIS_SSL_CERTIFICATE_AUTHORITY` | those that Java knows | A PEM file with your own certificate authority |
| `GUARDIAN_REDIS_SSL_CERTIFICATE`, `GUARDIAN_REDIS_SSL_PRIVATE_KEY` | empty | PEM files, when Redis asks its clients for a certificate |
| `GUARDIAN_REDIS_SENTINEL_MASTER`, `GUARDIAN_REDIS_SENTINEL_NODES` | empty | The name of the master, and the Sentinels as `host:port` |
| `GUARDIAN_REDIS_SENTINEL_USERNAME`, `GUARDIAN_REDIS_SENTINEL_PASSWORD` | empty | When the Sentinels need them |

## First and emergency administrator

| Variable | Default | Purpose |
|---|---|---|
| `GUARDIAN_BOOTSTRAP_ADMIN_EMAIL`, `GUARDIAN_BOOTSTRAP_ADMIN_PASSWORD` | empty | Create the first administrator while no account exists. Remove them after the first sign-in |
| `GUARDIAN_BOOTSTRAP_ADMIN_NAME` | `Administrator` | The name of this account |
| `GUARDIAN_EMERGENCY_ADMIN_EMAIL`, `GUARDIAN_EMERGENCY_ADMIN_PASSWORD` | empty | For the day when [nobody can sign in any more](../operate/single-sign-on.md) |

## Email and single sign-on

Only the switches are here. [Email](../operate/email.md) and [single sign-on](../operate/single-sign-on.md) have tables with all variables that begin with `GUARDIAN_SMTP_` and `GUARDIAN_SSO_`.

| Variable | Default | Purpose |
|---|---|---|
| `GUARDIAN_SMTP_ENABLED` | `false` | Turns [email](../operate/email.md) on |
| `GUARDIAN_SSO_ENABLED` | `false` | Turns [single sign-on](../operate/single-sign-on.md) on |

## More master keys

`GUARDIAN_SECRETS_KEYS_K2`, `GUARDIAN_SECRETS_KEYS_K3` and so on are needed while you [replace the master key](../operate/secrets.md#the-master-key).
