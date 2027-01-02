# Proxies and networks

Guardian limits sign-ins by address, and can limit from where people and services reach it. For both, it has to know which proxies are in front of it.

## Behind a proxy

Behind a proxy, every request comes from the address of the proxy. The proxy names the real one in `X-Forwarded-For`, but everyone can send this header. Guardian therefore only believes the proxies in `GUARDIAN_TRUSTED_PROXIES`, for example `10.0.3.7, 10.0.4.0/24, 2001:db8:1::/64`. Rate limits and allowed networks depend on it.

- Name every proxy between the clients and Guardian. Guardian reads the header from the end and takes the first address that is not one of them.
- `X-Forwarded-Proto` from a trusted proxy says that a request came through HTTPS.
- Without a proxy, leave the variable empty. The headers are then ignored.
- Everyone who can connect from a trusted address can claim any other address. So name the proxies themselves, not a network that they share with other services.

| Setup | Value |
|---|---|
| Reverse proxy or load balancer | Its address, or the subnet that only load balancers use |
| One proxy in front of the console, which also passes on `/sdk` to Guardian directly | The address of the console container and that of the proxy. Give the container a fixed address |
| Console image | The address of its container. When another proxy is in front of the console, also name that proxy in the variable `GUARDIAN_TRUSTED_PROXIES` of the console, so that the console passes on the real address |
| Kubernetes | The addresses of the console and of the ingress controller. If only the range of all pods is known, a `NetworkPolicy` has to keep other pods away from Guardian. The ingress needs `externalTrafficPolicy: Local` or a load balancer that passes on the address |

## Allowed networks

Two lists limit from where Guardian can be used. Both are optional, take single addresses and ranges of IPv4 and IPv6, and allow everything while they are empty. They never replace a sign-in or a signature.

| Setting | Console | Services |
|---|---|---|
| Limits | The console, its API and coding agents | The SDK of one service in one environment |
| Changed by | `GUARDIAN_CONSOLE_NETWORKS` in the deployment, for example `203.0.113.0/24, 2001:db8::/32`. So nobody can lock everyone out in the console | Administrators, in the console or with `PUT /api/v1/services/{serviceId}/environments/{environmentId}/allowed-networks` |
| Answer to others | 403 `NETWORK_NOT_ALLOWED` | 401, as for every request that fails authentication. The log has the reason |

- Behind a proxy, set `GUARDIAN_TRUSTED_PROXIES` first. Otherwise everyone seems to have the address of the proxy. If a console network contains that address, everyone is allowed.
- Health checks are never limited.
- The networks of a service stay when its credential is rotated.
- A range has to start at its first address. `10.1.2.3/8` is rejected, because it could mean `10.0.0.0/8` or `10.1.2.3`. So are ranges of one service that overlap.
