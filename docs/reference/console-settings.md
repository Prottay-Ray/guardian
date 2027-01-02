# Settings of the console

The image of guardian-console has few settings, because the browser asks guardian-server for everything else.

| Variable | Default | Meaning |
|---|---|---|
| `GUARDIAN_SERVER_URL` | `http://guardian-server:8080` | Where the image finds the server |
| `GUARDIAN_PUBLIC_SCHEME` | `https` | How browsers reach the console. `http` only on your own computer |
| `GUARDIAN_TRUSTED_PROXIES` | empty | The load balancers and proxies in front of the console, as addresses and ranges. [Behind a proxy](../operate/networks.md#behind-a-proxy) |

[Run the console](../operate/containers.md#run-the-console) explains them.

Each person chooses the theme for their own browser: light, dark, or as the system. It is under their name at the bottom left, and under **Account**.
