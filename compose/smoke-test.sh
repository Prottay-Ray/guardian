#!/bin/sh
# Starts compose.yaml as a separate project, signs in with the password that it created, adds an environment, and
# checks that password and data survive when everything is removed and started again. Removes everything it started.
# Settings, such as the sources of the images, come from the environment or from the file in COMPOSE_ENV_FILES.
set -eu

cd "$(dirname "$0")/.."
export COMPOSE_PROJECT_NAME="${COMPOSE_PROJECT_NAME:-guardian-smoke-test}"
export GUARDIAN_CONSOLE_PORT="${GUARDIAN_CONSOLE_PORT:-18403}"
export GUARDIAN_SERVER_PORT="${GUARDIAN_SERVER_PORT:-18408}"
api="http://localhost:$GUARDIAN_CONSOLE_PORT/api/v1"
cookies=$(mktemp)

clean_up() {
  docker compose down --volumes >/dev/null 2>&1 || true
  rm -f "$cookies"
}

fail() {
  echo "$1" >&2
  docker compose logs --tail 50 guardian-server guardian-console >&2
  exit 1
}

call() {
  curl --silent --max-time 10 --cookie "$cookies" --cookie-jar "$cookies" "$@"
}

post() {
  call --output /dev/null "$api/auth/csrf"
  token=$(awk '$6 == "XSRF-TOKEN" { print $7 }' "$cookies")
  call --header "X-XSRF-TOKEN: $token" --write-out '%{http_code}' --output /dev/null "$@"
}

start() {
  output=$(docker compose up --detach --wait --wait-timeout 120 2>&1) ||
    { echo "$output" | tail -20 >&2; fail "Guardian did not start"; }
}

sign_in() {
  password=$(docker compose exec --no-TTY postgres cat /secrets/GUARDIAN_BOOTSTRAP_ADMIN_PASSWORD)
  : > "$cookies"
  status=$(post --data-urlencode email=admin@example.com --data-urlencode "password=$password" "$api/auth/login")
  [ "$status" = 204 ] || fail "Signing in answers $status"
}

trap clean_up EXIT
docker compose down --volumes >/dev/null 2>&1

start
sign_in
first_password=$password
# Each start adds to this log, and the guides only show the last one.
start
shown=$(docker compose logs --tail 9 setup | grep --count --fixed-strings "$password") || true
[ "$shown" = 1 ] || fail "The command of the guides shows the password $shown times"
status=$(post --header 'Content-Type: application/json' --data '{"name":"Smoke test"}' "$api/environments")
[ "$status" = 201 ] || fail "Adding an environment answers $status"

docker compose down >/dev/null 2>&1
start
sign_in
[ "$password" = "$first_password" ] || fail "The second start created another password"
call "$api/environments" | grep --quiet '"Smoke test"' || fail "The environment is gone after the second start"

echo "Guardian starts, lets the first administrator sign in, and keeps its data"
