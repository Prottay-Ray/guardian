# Limits

Most flows never come near them. They are fixed, unless a setting is named.

## Flows

| What | At most |
|---|---|
| Time of a run, from its start | 30 days |
| Time that a run stays in a cookie, for all stages together | 24 hours |
| Stages of a flow | 200 |
| Connectors of a flow | 2,000 |
| Characters of an expression | 4,096 |
| Size of a flow file | 1,000,000 characters |
| Audiences of one setting | 100 |
| Characters of a name, and of a description | 128, and 2,000 |

## Runs

| What | At most | Setting |
|---|---|---|
| All cookies of Guardian together | 4 KB, which leaves about 2,500 bytes for your values | `guardian.cookie.max-total-size` |
| Headers of a request, when Guardian adds a cookie | 7 KB | `guardian.cookie.max-request-headers-size` |
| Values of a run in Redis | 16 KB | `guardian.redis.max-context-size` |
| Body of a request that a check reads | 256 KB | `guardian.body.max-request-size` |
| Body of a response that a check reads | 256 KB | `guardian.body.max-response-size` |

[Properties of the Java SDK](sdk-properties.md) has the settings.

## Trying out

| What | At most |
|---|---|
| Requests in one trial | 20 |
| Body of a request | 65,536 characters |
| All requests together | 262,144 characters |
| Trials of one person | 900 in 15 minutes |

## People, services and agents

| What | At most |
|---|---|
| Wrong passwords for one account from one address | 10 in 15 minutes. [All limits](api.md#passwords) |
| Password | 12 to 128 characters |
| Allowed networks of a service in an environment | 100 |
| Time of a token for a coding agent | 90 days, and 30 when nobody chooses |
| Projects, and single flows, of such a token | 100 each |
| Requests of such a token | 600 in 15 minutes |

How many services one server can handle is in [How large it has to be](../operate/sizing.md).
