# PostgreSQL and Redis

guardian-server keeps flows, access and history in PostgreSQL, and sessions and unsaved work in Redis. This page is about these two. The Redis for the runs of your users is [another one](../java-sdk/server-side-storage.md#set-up-redis).

## PostgreSQL

Guardian creates and changes its tables itself, so its user needs the right to do that. Since PostgreSQL 15, only the owner of a database has it by default. Give Guardian a database that belongs to its user:

```sql
CREATE DATABASE guardian OWNER guardian;
```

Outside of a private network, let Guardian check the certificate of PostgreSQL. `verify-full` encrypts the connection, and refuses a server with another name or a certificate from somebody else:

```bash
GUARDIAN_DB_URL='jdbc:postgresql://db.example.com:5432/guardian?sslmode=verify-full&sslrootcert=/certificates/ca.pem'
```

- `sslrootcert` is a PEM file with the certificate authority. In a container, mount it, for example with `--volume ./certificates:/certificates:ro`. The user 10001 has to be able to read it.
- For a certificate from a public authority, use `sslfactory=org.postgresql.ssl.DefaultJavaSSLFactory` instead of `sslrootcert`.
- `sslmode=require` only encrypts. Somebody in between could still pretend to be PostgreSQL.

## Redis

Redis keeps sessions, unsaved work, rate limits, and what is known about connected instances. It needs version 7 or later. SDKs get their flows [also without it](#when-postgresql-or-redis-is-down).

| Variable | Default | Purpose |
|---|---|---|
| `GUARDIAN_REDIS_HOST`, `GUARDIAN_REDIS_PORT` | `localhost`, `6379` | Where Redis is. Not used with Sentinel |
| `GUARDIAN_REDIS_DATABASE` | `0` | The number of the database |
| `GUARDIAN_REDIS_USERNAME`, `GUARDIAN_REDIS_PASSWORD` | empty | A user with [few rights](#rights-in-redis), or only the password |
| `GUARDIAN_REDIS_SSL_ENABLED` | `false`, `true` with a certificate below | Uses TLS, and checks the certificate and the name of Redis |
| `GUARDIAN_REDIS_SSL_CERTIFICATE_AUTHORITY` | those that Java knows | A PEM file with your own certificate authority |
| `GUARDIAN_REDIS_SSL_CERTIFICATE`, `GUARDIAN_REDIS_SSL_PRIVATE_KEY` | empty | PEM files, when Redis asks its clients for a certificate |
| `GUARDIAN_REDIS_SENTINEL_MASTER`, `GUARDIAN_REDIS_SENTINEL_NODES` | empty | The name of the master, and the Sentinels as `host:port`, separated by commas |
| `GUARDIAN_REDIS_SENTINEL_USERNAME`, `GUARDIAN_REDIS_SENTINEL_PASSWORD` | empty | When the Sentinels need them. They are not those of Redis |

With TLS, the Sentinels have to use it too. Redis Cluster is not supported.

### Rights in Redis

This user can do what Guardian needs and nothing else. All tests of Guardian run with it.

```text
user guardian on ><password> resetchannels ~AUTH:* ~GUARDIAN:* ~SDK:* ~spring:session:* -@all +ping +info +get +mget +set +incr +decr +del +exists +rename +time +hget +hgetall +hvals +hset +hmset +hdel +pexpire +pexpireat +pttl +zadd +zrem +zcard +zrange +zrevrange +zrangebyscore +zremrangebyscore +eval +evalsha +client|setinfo +client|setname
```

The user of the Sentinels only needs `-@all +ping +sentinel|get-master-addr-by-name +client|setinfo +client|setname`.

## When PostgreSQL or Redis is down

| Part | PostgreSQL is down | Redis is down |
|---|---|---|
| SDKs that ask for flows and versions | 503. Applications that run go on with the flows they have | Work as always, without the check for repeated requests |
| Reports of SDKs about [their instance](../reference/api.md#connected-instances) | 503. No application waits for them | 503 at once. No application waits for them |
| Console and coding agents | 503 | 503, because sessions, limits and unsaved work are in Redis |
| [Connected instances](../reference/api.md#connected-instances) | 503 | Nothing is known, and requests of this time are not counted |
| Readiness | `DOWN` | Stays `UP` |

- 503 comes within a few seconds, and Guardian works again by itself afterwards. Nothing has to be restarted.
- The first requests after Redis stops answering can wait up to 2 seconds. Then Guardian knows it, and asks Redis once per second whether it is back, while the requests of SDKs no longer wait for it. Redis also counts as down when it is full or refuses to write.
- The log has one line when Redis stops working and one when it is back. `guardian_sdk_without_redis_total` counts the requests of SDKs that were answered without it.
- Without the check for repeated requests, somebody who recorded a signed request can send it again while its `X-Timestamp` is valid. They only get the same settings that the service gets. A request that changes something is never accepted without the check.
- Redis can come back at another address, for example after a failover. Guardian looks up the name again after 5 seconds at most, and gives up a connection on which nothing arrived for 10 seconds.

A parameter in `GUARDIAN_DB_URL`, such as `?socketTimeout=10`, replaces the timeout that Guardian sets. It then also applies to migrations.
