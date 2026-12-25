#!/bin/sh
# Starts Guardian and the two services as a separate project, and walks through the flow as a browser would. Checks
# what is blocked in ENFORCE and what only is reported in MONITOR. Removes everything it started.
# Settings, such as the sources of the images, come from the environment or from the file in COMPOSE_ENV_FILES.
set -eu

cd "$(dirname "$0")"
export COMPOSE_PROJECT_NAME="${COMPOSE_PROJECT_NAME:-guardian-booking-test}"
export GUARDIAN_CONSOLE_PORT="${GUARDIAN_CONSOLE_PORT:-18403}" GUARDIAN_SERVER_PORT="${GUARDIAN_SERVER_PORT:-18408}"
export BOOKING_SERVICE_PORT="${BOOKING_SERVICE_PORT:-18481}" PAYMENT_SERVICE_PORT="${PAYMENT_SERVICE_PORT:-18482}"
bookings="http://localhost:$BOOKING_SERVICE_PORT/bookings"
payments="http://localhost:$PAYMENT_SERVICE_PORT/payments"
work=$(mktemp -d)

clean_up() {
  docker compose down --volumes >/dev/null 2>&1 || true
  rm -rf "$work"
}

fail() {
  echo "$1" >&2
  docker compose logs --tail 50 booking-setup booking-service payment-service guardian-server >&2
  exit 1
}

# Cookies belong to a host and not to a port, so both services get the same ones.
new_browser() {
  : > "$work/cookies"
}

# expect <status> <what> <url> <body>
expect() {
  status=$(curl --silent --max-time 10 --cookie "$work/cookies" --cookie-jar "$work/cookies" --request POST \
    --header 'Content-Type: application/json' --data "$4" --output "$work/answer" --write-out '%{http_code}' "$3")
  [ "$status" = "$1" ] || fail "$2: expected $1, but it answers $status $(cat "$work/answer")"
  echo "$2: $status"
}

book() {
  expect 201 "Book a concert" "$bookings" '{"event":"concert"}'
  id=$(sed 's/.*"id":"\([^"]*\)".*/\1/' "$work/answer")
}

change_mode() {
  docker compose run --rm --no-deps booking-setup --mode "$1" >/dev/null 2>&1 || fail "The mode cannot be changed"
}

trap clean_up EXIT
docker compose down --volumes >/dev/null 2>&1
docker compose up --detach --wait --wait-timeout 300 >"$work/start" 2>&1 ||
  { tail -20 "$work/start" >&2; fail "The example did not start"; }

new_browser
expect 409 "Pay without a booking" "$payments" '{"bookingId":"unknown","amount":40}'
grep --quiet FLOW_RUN_NOT_FOUND "$work/answer" || fail "The answer does not say that the run is missing"
book
expect 409 "Confirm before paying" "$bookings/$id/confirm" '{}'
expect 409 "Pay less than the price" "$payments" "{\"bookingId\":\"$id\",\"amount\":1}"
expect 409 "Pay another booking" "$payments" '{"bookingId":"unknown","amount":40}'
expect 200 "Pay" "$payments" "{\"bookingId\":\"$id\",\"amount\":40}"
payment=$(sed 's/.*"id":"\([^"]*\)".*/\1/' "$work/answer")
expect 200 "Confirm" "$bookings/$id/confirm" '{}'
docker compose logs booking-service | grep --quiet "Confirmed booking $id with payment $payment" ||
  fail "The booking service did not get the ID of the payment"
expect 409 "Confirm again" "$bookings/$id/confirm" '{}'

change_mode MONITOR
new_browser
for _ in $(seq 35); do
  sleep 1
  docker compose logs payment-service | grep --quiet 'would block' && break
  curl --silent --output /dev/null --header 'Content-Type: application/json' --data '{"bookingId":"unknown","amount":40}' "$payments"
done
expect 200 "Pay without a booking, in MONITOR" "$payments" '{"bookingId":"unknown","amount":40}'

echo "The flow is enforced across both services, and only reported in MONITOR"
