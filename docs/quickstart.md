# Start Guardian on your computer

This starts guardian-server, the console, PostgreSQL and Redis with one command. It is for trying Guardian out, not for production. To see a flow at work first, start the [booking example](../examples/booking/README.md) instead, which includes all of this.

You need Git and a current version of Docker, which includes Compose.

## Start

```bash
git clone https://github.com/Prottay-Ray/guardian.git
cd guardian
docker compose up --detach --wait
```

No images are published yet, so the first start says `denied` for the two images of Guardian and then builds them from the sources. That takes a few minutes. Later starts take less than a minute.

## Sign in

The first start created an administrator with a random password. This shows it:

```bash
docker compose logs --tail 9 setup
```

Open <http://localhost:3000> and sign in. The console then leads you from the empty installation to your first published flow. [Protect your first service](connect-a-service.md) goes the same way with an application of your own.

## If a port is taken

The console uses port 3000 and the server port 8080, both only on this computer. Choose others like this, and use the same ones for every later command:

```bash
GUARDIAN_CONSOLE_PORT=3100 GUARDIAN_SERVER_PORT=8180 docker compose up --detach --wait
```

## Update

```bash
git pull
docker compose build --pull
docker compose up --detach --wait
```

## Stop

This stops Guardian and keeps your flows and secrets:

```bash
docker compose down
```

This also deletes them, and cannot be undone:

```bash
docker compose down --volumes
```
