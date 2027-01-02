#!/bin/sh
# Starts Guardian and the two services as a separate project, and walks through the flow as a browser would. Checks
# what is blocked in ENFORCE and what only is reported in MONITOR. Before that, runs the tests that the payment service
# has of its own. Removes everything it started.
# Settings, such as the sources of the images, come from the environment or from the file in COMPOSE_ENV_FILES.
set -eu

cd "$(dirname "$0")"
export COMPOSE_PROJECT_NAME="${COMPOSE_PROJECT_NAME:-guardian-booking-test}"
export GUARDIAN_CONSOLE_PORT="${GUARDIAN_CONSOLE_PORT:-18403}" GUARDIAN_SERVER_PORT="${GUARDIAN_SERVER_PORT:-18408}"
export BOOKING_SERVICE_PORT="${BOOKING_SERVICE_PORT:-18481}" PAYMENT_SERVICE_PORT="${PAYMENT_SERVICE_PORT:-18482}"
export PROMETHEUS_PORT="${PROMETHEUS_PORT:-18490}"
bookings="http://localhost:$BOOKING_SERVICE_PORT/bookings"
payments="http://localhost:$PAYMENT_SERVICE_PORT/payments"
provider_secret=only-for-this-example
work=$(mktemp -d)

clean_up() {
  docker compose --profile monitoring down --volumes >/dev/null 2>&1 || true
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

# Sends what the payment provider would send, so without a cookie: expect_from_provider <status> <what> <secret> <body>
expect_from_provider() {
  status=$(curl --silent --max-time 10 --header "Provider-Secret: $3" --header 'Content-Type: application/json' \
    --data "$4" --dump-header "$work/headers" --output "$work/answer" --write-out '%{http_code}' "$payments/received")
  [ "$status" = "$1" ] || fail "$2: expected $1, but it answers $status $(cat "$work/answer")"
  ! grep --quiet --ignore-case '^set-cookie' "$work/headers" || fail "$2: the provider got a cookie"
  echo "$2: $status"
}

book() {
  expect 201 "Book a concert" "$bookings" '{"event":"concert"}'
  id=$(sed 's/.*"id":"\([^"]*\)".*/\1/' "$work/answer")
}

# Sends ten payments at once with the same cookie. Exactly one may reach the payment service.
pay_at_the_same_time() {
  for number in $(seq 10); do
    curl --silent --max-time 10 --cookie "$work/cookies" --header 'Content-Type: application/json' \
      --data "{\"bookingId\":\"$id\",\"amount\":40}" --output /dev/null --write-out '%{http_code}\n' \
      "$payments" >"$work/payment-$number" &
  done
  wait
  paid=$(cat "$work"/payment-* | grep --count '^200$' || true)
  [ "$paid" = 1 ] || fail "Ten payments at the same time: $paid passed instead of 1"
  echo "Pay ten times at the same moment: 1 passes"
}

count_stored() {
  docker compose exec -T runs-redis redis-cli dbsize
}

# After several failures, the SDK asks Redis only every 5 seconds.
pay_when_redis_is_back() {
  for _ in $(seq 20); do
    sleep 1
    status=$(curl --silent --max-time 10 --cookie "$work/cookies" --header 'Content-Type: application/json' \
      --data "{\"bookingId\":\"$id\",\"amount\":40}" --output /dev/null --write-out '%{http_code}' "$payments")
    [ "$status" = 503 ] || break
  done
  [ "$status" = 200 ] || fail "Pay when Redis is back: expected 200, but it answers $status"
  echo "Pay when Redis is back: 200"
}

# Whether Prometheus has a result for this query.
has_metric() {
  curl --silent --max-time 10 --get --data-urlencode "query=$1" "http://localhost:$PROMETHEUS_PORT/api/v1/query" |
    grep --quiet '"value":'
}

# What the dashboard and the alerts ask for must exist. The exceptions only exist after something went wrong.
check_metrics() {
  for query in 'up{job="guardian-server"} == 1' 'guardian_requests_total{result="allowed"} > 0' \
    'guardian_requests_total{result="blocked", reason="no_run"} > 0' 'guardian_requests_total{result="would_block"} > 0' \
    'guardian_requests_total{job="booking-service"}' 'guardian_requests_total{job="payment-service"}' \
    'guardian_configuration_age_seconds < 60' 'guardian_redis_available == 1'; do
    has_metric "$query" || { sleep 10; has_metric "$query"; } || fail "Prometheus has nothing for $query"
  done
  used=$(grep --only-matching --no-filename 'guardian_[a-z_]*' ../../deploy/monitoring/alerts.yaml \
    ../../deploy/monitoring/dashboard.json | sort --unique)
  for metric in $used; do
    case $metric in guardian_unusable_versions | guardian_unreadable_settings) continue ;; esac
    has_metric "$metric" || fail "The dashboard or an alert uses $metric, which does not exist"
  done
  echo "Metrics: everything that the dashboard and the alerts need is there"
}

check_recipes() {
  docker compose run --rm --no-deps --volume "$PWD/check_recipes.py:/example/check_recipes.py:ro" \
    --volume "$PWD/../../docs/recipes:/recipes:ro" --entrypoint python booking-setup /example/check_recipes.py \
    2>"$work/recipes" || { cat "$work/recipes" >&2; fail "A recipe in docs/recipes is wrong"; }
}

change_mode() {
  docker compose run --rm --no-deps booking-setup --mode "$1" >/dev/null 2>&1 || fail "The mode cannot be changed"
}

trap clean_up EXIT
docker build --target tests --build-context \
  "guardian-java-sdk=${GUARDIAN_JAVA_SDK_SOURCE:-https://github.com/Prottay-Ray/guardian-java-sdk.git#main}" . \
  >"$work/tests" 2>&1 || { tail -40 "$work/tests" >&2; exit 1; }
echo "The tests of the payment service pass without guardian-server"
docker compose --profile monitoring down --volumes >/dev/null 2>&1
docker compose up --detach --wait --wait-timeout 300 booking-service payment-service guardian-console prometheus >"$work/start" 2>&1 ||
  { tail -20 "$work/start" >&2; fail "The example did not start"; }

check_recipes

new_browser
expect 409 "Pay without a booking" "$payments" '{"bookingId":"unknown","amount":40}'
grep --quiet FLOW_RUN_NOT_FOUND "$work/answer" || fail "The answer does not say that the run is missing"
book
expect 409 "Confirm before paying" "$bookings/$id/confirm" '{}'
expect 409 "Pay less than the price" "$payments" "{\"bookingId\":\"$id\",\"amount\":1}"
expect 409 "Pay another booking" "$payments" '{"bookingId":"unknown","amount":40}'
cp "$work/cookies" "$work/cookies-before-payment"
expect 200 "Pay" "$payments" "{\"bookingId\":\"$id\",\"amount\":40}"
payment=$(sed 's/.*"id":"\([^"]*\)".*/\1/' "$work/answer")
received="{\"paymentId\":\"$payment\",\"amount\":40}"
expect 409 "Confirm before the provider received the payment" "$bookings/$id/confirm" '{}'
expect_from_provider 401 "The user claims that the provider received it" "guessed" "$received"
expect_from_provider 409 "The provider reports an unknown payment" "$provider_secret" '{"paymentId":"unknown","amount":40}'
expect_from_provider 409 "The provider received less than the price" "$provider_secret" "{\"paymentId\":\"$payment\",\"amount\":1}"
expect_from_provider 204 "The provider received the payment" "$provider_secret" "$received"
docker compose logs payment-service | grep --quiet "Received payment $payment for booking $id" ||
  fail "The message of the provider did not find the run of the user"
expect_from_provider 409 "The provider reports it again" "$provider_secret" "$received"
expect 200 "Confirm" "$bookings/$id/confirm" '{}'
docker compose logs booking-service | grep --quiet "Confirmed booking $id with payment $payment" ||
  fail "The booking service did not get the ID of the payment"
expect 409 "Confirm again" "$bookings/$id/confirm" '{}'
cp "$work/cookies-before-payment" "$work/cookies"
expect 409 "Pay again with the cookie from before the payment" "$payments" "{\"bookingId\":\"$id\",\"amount\":40}"
grep --quiet FLOW_RUN_OUTDATED "$work/answer" || fail "The answer does not say that the payment may already be done"

new_browser
book
pay_at_the_same_time

stored=$(count_stored)
for _ in $(seq 50); do
  curl --silent --output /dev/null --header 'Content-Type: application/json' --data '{"event":"concert"}' "$bookings"
done
[ "$(count_stored)" = "$stored" ] || fail "Bookings without a payment are stored in Redis"
echo "50 bookings without a payment: nothing stored in Redis"

new_browser
book
docker compose stop runs-redis >/dev/null 2>&1
expect 503 "Pay while Redis is down" "$payments" "{\"bookingId\":\"$id\",\"amount\":40}"
cp "$work/cookies" "$work/cookies-redis-down"
new_browser
expect 201 "Book while Redis is down" "$bookings" '{"event":"concert"}'
docker compose start runs-redis >/dev/null 2>&1
cp "$work/cookies-redis-down" "$work/cookies"
pay_when_redis_is_back

change_mode MONITOR
new_browser
for _ in $(seq 35); do
  sleep 1
  docker compose logs payment-service | grep --quiet 'would block' && break
  curl --silent --output /dev/null --header 'Content-Type: application/json' --data '{"bookingId":"unknown","amount":40}' "$payments"
done
expect 200 "Pay without a booking, in MONITOR" "$payments" '{"bookingId":"unknown","amount":40}'
check_metrics

echo "The flow is enforced across both services, also when somebody cheats with old cookies, and only reported in MONITOR"
