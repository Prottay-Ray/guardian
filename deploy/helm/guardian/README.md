# Guardian on Kubernetes

This chart runs guardian-server and guardian-console. PostgreSQL, Redis and the secrets are yours: the chart needs their addresses and never creates or deletes them. [Guardian in production](../../../docs/production.md) explains the decisions behind the settings.

It needs Kubernetes 1.30 or later and Helm 3.

## Install

1. Create a Secret. Every key in it becomes an environment variable of guardian-server:

   ```bash
   kubectl create namespace guardian
   printf 'Password of PostgreSQL: '; read -rs database; echo
   printf 'Password of Redis: '; read -rs redis; echo
   printf 'First password of the administrator, at least 12 characters: '; read -rs administrator; echo
   kubectl --namespace guardian create secret generic guardian \
     --from-literal=GUARDIAN_MASTER_KEY="$(openssl rand -base64 32)" \
     --from-literal=GUARDIAN_DB_PASSWORD="$database" \
     --from-literal=GUARDIAN_REDIS_PASSWORD="$redis" \
     --from-literal=GUARDIAN_BOOTSTRAP_ADMIN_EMAIL=admin@example.com \
     --from-literal=GUARDIAN_BOOTSTRAP_ADMIN_PASSWORD="$administrator"
   ```

   It asks for the passwords, so that they do not stay in the history of your shell. Use your own email address.

   Keep a copy of the master key outside of the cluster. Without it, every service needs a new credential.

2. Save your settings as `values.yaml`:

   ```yaml
   publicUrl: https://guardian.example.com
   existingSecret: guardian
   database:
     url: jdbc:postgresql://postgres.example.com:5432/guardian?sslmode=verify-full&sslrootcert=/certificates/postgres.pem
   redis:
     host: redis.example.com
     tls: true
     certificateAuthority: /certificates/redis.pem
   certificatesSecret: guardian-certificates
   # The range of the pods, because the console and the ingress controller are among them.
   trustedProxies: [10.42.0.0/16]
   networkPolicy:
     # Your ingress controller, and the namespaces of your services.
     consoleFrom: [{namespaceSelector: {matchLabels: {kubernetes.io/metadata.name: ingress-nginx}}}]
     sdkFrom: [{namespaceSelector: {matchLabels: {kubernetes.io/metadata.name: shop}}}]
   ingress:
     enabled: true
     className: nginx
     tlsSecret: guardian-tls
   ```

3. If your databases have certificates of your own authorities, create the Secret with them. Otherwise leave out `sslrootcert`, `certificateAuthority` and `certificatesSecret`, and add `&sslfactory=org.postgresql.ssl.DefaultJavaSSLFactory` to the address of PostgreSQL:

   ```bash
   kubectl --namespace guardian create secret generic guardian-certificates \
     --from-file=postgres.pem --from-file=redis.pem
   ```

4. Create the Secret with the certificate of the public address. If your ingress controller already has one, skip this step and leave out `tlsSecret`:

   ```bash
   kubectl --namespace guardian create secret tls guardian-tls --cert=guardian.example.com.pem --key=guardian.example.com.key
   ```

5. Install the chart from a clone of this repository:

   ```bash
   helm install guardian deploy/helm/guardian --namespace guardian --values values.yaml
   ```

The images are not published yet. Until then, [build them](../../../docs/production.md#images), push them to your registry, and set `server.image` and `console.image`.

## Settings

[values.yaml](values.yaml) has all of them, each with its meaning. The ones that deserve a thought:

| Setting | Why |
|---|---|
| `trustedProxies` | Without it, everybody seems to have the address of the console. They then share one limit for wrong passwords, and the audit log does not say where somebody was |
| `networkPolicy.consoleFrom` | Names the pods that may connect to the console, usually only your ingress controller. By default, every pod may. **A pod in a trusted range can claim any address**, also one from `GUARDIAN_CONSOLE_NETWORKS`. So set this and `sdkFrom` when `trustedProxies` is the range of all pods |
| `networkPolicy.sdkFrom` | Names the pods that may connect to guardian-server: those of your services. By default, every pod may. They reach all of port 8080, not only `/sdk`, and everything else there asks for a sign-in. With `sdkIngress`, your ingress controller belongs into it as well |
| `networkPolicy.metricsFrom` | Names your monitoring. By default, nobody can read the metrics |
| `redis.username` | Gives Guardian [only the rights that it needs](https://github.com/Prottay-Ray/guardian-server/blob/main/docs/configuration.md#rights-in-redis) in Redis |
| `sdkIngress` | For services outside of the cluster. It makes only `/sdk` reachable, at a host of its own |
| `server.env` | Everything else that [guardian-server](https://github.com/Prottay-Ray/guardian-server/blob/main/docs/configuration.md#configuration) can do, such as email |

## What it takes care of

- Two instances of each part, on different nodes when possible, and never both away at once
- Updates without an interruption: a new pod is ready before an old one stops, and a stopping pod finishes its requests
- No root, no capabilities, a read-only file system, and no access to the API of Kubernetes. This meets the *restricted* level of the Pod Security Standards

## Update

Read the [changelog](https://github.com/Prottay-Ray/guardian-server/blob/main/CHANGELOG.md), make a [backup](../../../docs/operations.md#backup-and-restore), and then:

```bash
git pull
helm upgrade guardian deploy/helm/guardian --namespace guardian --values values.yaml
```

To go back, use `helm rollback guardian --namespace guardian`. The release before works with the changed database.

When a value in the Secret changes, Kubernetes does not restart anything. Do it with `kubectl --namespace guardian rollout restart deployment/guardian-server`.

## Test the chart

This installs it into a Kubernetes that runs in Docker, next to a PostgreSQL and a Redis that only accept TLS. It signs in, updates the chart while requests are sent, and removes everything:

```bash
docker compose build
./deploy/helm/test.sh
```
