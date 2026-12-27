#!/bin/sh
# Installs the chart into a Kubernetes that runs in Docker, uses it, and removes everything again.
# It needs Docker and Helm, and the two images. Build them with: docker compose build
set -eu
cd "$(dirname "$0")"

version=${GUARDIAN_VERSION:-main}
cluster=${CLUSTER_NAME:-guardian-helm-test}
api_port=${API_PORT:-18443}
web_port=${WEB_PORT:-18480}
host=guardian.example.test
work=$(mktemp -d)

# Its own file, so that no other cluster of this computer can be reached.
export KUBECONFIG="$work/kubeconfig"

clean_up() {
  docker rm --force --volumes "$cluster" > "$work/removed" 2>&1 || true
  rm -rf "$work"
}
trap clean_up EXIT

fail() {
  echo "FAILED: $1" >&2
  kube get pods --all-namespaces >&2 || true
  kube --namespace guardian logs --selector app.kubernetes.io/component=server --tail 20 >&2 || true
  exit 1
}

# Runs kubectl of the cluster itself, so that it has the right version.
kube() {
  docker exec --interactive "$cluster" kubectl "$@"
}

# Waits up to two minutes until a command succeeds.
eventually() {
  tries=0
  until "$@" > "$work/last" 2>&1; do
    tries=$((tries + 1))
    [ "$tries" -lt 120 ] || { cat "$work/last" >&2; return 1; }
    sleep 1
  done
}

# A certificate authority of its own, and a certificate from it for PostgreSQL and Redis. Both ask for a password too.
create_certificates() {
  openssl req -x509 -newkey rsa:2048 -nodes -days 2 -subj "/CN=Test authority" \
    -keyout "$work/ca.key" -out "$work/ca.pem" 2> "$work/openssl"
  openssl req -newkey rsa:2048 -nodes -subj "/CN=databases" \
    -keyout "$work/tls.key" -out "$work/tls.csr" 2> "$work/openssl"
  echo "subjectAltName=DNS:postgres.default,DNS:redis.default" > "$work/names"
  openssl x509 -req -in "$work/tls.csr" -days 2 -CA "$work/ca.pem" -CAkey "$work/ca.key" -CAcreateserial \
    -extfile "$work/names" -out "$work/tls.pem" 2> "$work/openssl"
  # The rights are those in docs/configuration.md of guardian-server.
  echo "user default off" > "$work/users.acl"
  echo "user guardian on >$password resetchannels ~AUTH:* ~GUARDIAN:* ~SDK:* ~spring:session:* -@all +ping +info +get +mget +set +incr +decr +del +exists +rename +time +hget +hgetall +hvals +hset +hmset +hdel +pexpire +pexpireat +pttl +zadd +zrem +zcard +zrange +zrevrange +zrangebyscore +zremrangebyscore +eval +evalsha +client|setinfo +client|setname" \
    >> "$work/users.acl"
  kube create secret generic databases --from-literal=password="$password" \
    --from-literal=ca.pem="$(cat "$work/ca.pem")" --from-literal=tls.pem="$(cat "$work/tls.pem")" \
    --from-literal=tls.key="$(cat "$work/tls.key")" --from-literal=users.acl="$(cat "$work/users.acl")" > "$work/secret"
  kube create secret generic certificates --namespace guardian \
    --from-literal=ca.pem="$(cat "$work/ca.pem")" > "$work/secret"
}

status_of() {
  curl --silent --output "$work/answer" --write-out '%{http_code}' --header "Host: $host" "$@"
}

echo "Start Kubernetes"
docker run --detach --privileged --name "$cluster" \
  --publish "127.0.0.1:$api_port:6443" --publish "127.0.0.1:$web_port:80" \
  rancher/k3s:v1.32.5-k3s1 server --disable=metrics-server > "$work/started"
for image in postgres:17-alpine redis:7-alpine; do
  docker image inspect "$image" > "$work/image" 2>&1 || docker pull --quiet "$image" > "$work/image"
done
docker save "ghcr.io/prottay-ray/guardian-server:$version" "ghcr.io/prottay-ray/guardian-console:$version" \
  postgres:17-alpine redis:7-alpine > "$work/images.tar"
eventually kube get nodes || fail "Kubernetes does not start"
docker exec --interactive "$cluster" ctr --namespace k8s.io images import - < "$work/images.tar" > "$work/imported"
rm "$work/images.tar"
docker exec "$cluster" cat /etc/rancher/k3s/k3s.yaml | sed "s/:6443/:$api_port/" > "$KUBECONFIG"
chmod 600 "$KUBECONFIG"

echo "Start PostgreSQL and Redis"
password=$(openssl rand -hex 16)
eventually kube get serviceaccount default || fail "Kubernetes is not ready"
kube create namespace guardian > "$work/namespace"
# Refuses every pod that asks for more than it needs.
kube label namespace guardian pod-security.kubernetes.io/enforce=restricted > "$work/namespace"
kube create secret generic guardian --namespace guardian \
  --from-literal=GUARDIAN_MASTER_KEY="$(openssl rand -base64 32)" \
  --from-literal=GUARDIAN_DB_PASSWORD="$password" \
  --from-literal=GUARDIAN_REDIS_PASSWORD="$password" \
  --from-literal=GUARDIAN_BOOTSTRAP_ADMIN_EMAIL=admin@example.com \
  --from-literal=GUARDIAN_BOOTSTRAP_ADMIN_PASSWORD="$password" > "$work/secret"
create_certificates
kube apply --filename - < databases.yaml > "$work/databases"
kube wait --for=condition=Ready pod/postgres pod/redis --timeout=90s > "$work/ready" || fail "The databases do not start"

echo "Install the chart"
helm install guardian guardian --namespace guardian --values test-values.yaml \
  --set server.image.tag="$version" --set console.image.tag="$version" > "$work/installed"
kube --namespace guardian rollout status deployment/guardian-server --timeout=150s > "$work/rollout" || fail "The server does not get ready"
kube --namespace guardian rollout status deployment/guardian-console --timeout=60s > "$work/rollout" || fail "The console does not get ready"

echo "Sign in through the ingress"
eventually sh -c "curl --silent --fail --header 'Host: $host' http://localhost:$web_port/healthz" \
  || fail "The ingress does not reach the console"
status_of --cookie-jar "$work/jar" --cookie "$work/jar" "http://localhost:$web_port/api/v1/auth/csrf" > "$work/status"
token=$(awk '$6 == "XSRF-TOKEN" { print $7 }' "$work/jar")
status=$(status_of --cookie-jar "$work/jar" --cookie "$work/jar" --header "X-XSRF-TOKEN: $token" \
  --data-urlencode email=admin@example.com --data-urlencode "password=$password" \
  "http://localhost:$web_port/api/v1/auth/login")
[ "$status" = 204 ] || fail "Signing in answered $status: $(cat "$work/answer")"

echo "Remove the first password, as production.md says. The update below then starts without it"
kube --namespace guardian patch secret guardian --type json \
  --patch '[{"op": "remove", "path": "/data/GUARDIAN_BOOTSTRAP_ADMIN_PASSWORD"}]' > "$work/secret" \
  || fail "The first password cannot be removed"

echo "Only what is meant to be reached can be reached"
address=$(kube --namespace guardian get pod --selector app.kubernetes.io/component=server --output 'jsonpath={.items[0].status.podIP}')
kube exec redis -- wget -q -T 5 -O - "http://$address:8080/actuator/health/liveness" > "$work/answer" \
  || fail "Another pod cannot reach the server, although sdkFrom allows it"
console=$(kube --namespace guardian get pod --selector app.kubernetes.io/component=console --output 'jsonpath={.items[0].status.podIP}')
if kube exec redis -- wget -q -T 5 -O - "http://$console:8080/healthz" > "$work/answer" 2>&1; then
  fail "Another pod can reach the console, although consoleFrom does not name it"
fi
if kube exec redis -- wget -q -T 5 -O - "http://$address:9090/metrics" > "$work/answer" 2>&1; then
  fail "Another pod can read the metrics"
fi

echo "Update and go back without an interruption"
(
  while [ ! -e "$work/updated" ]; do
    status_of --max-time 5 "http://localhost:$web_port/api/v1/auth/csrf" || true
    echo
    sleep 0.1
  done > "$work/statuses"
) &
helm upgrade guardian guardian --namespace guardian --reuse-values --set server.podAnnotations.updated=yes > "$work/upgraded"
kube --namespace guardian rollout status deployment/guardian-server --timeout=180s > "$work/rollout" || fail "The update does not finish"
helm rollback guardian --namespace guardian > "$work/upgraded"
kube --namespace guardian rollout status deployment/guardian-server --timeout=180s > "$work/rollout" || fail "Going back does not finish"
sleep 8
touch "$work/updated"
wait
total=$(wc -l < "$work/statuses" | tr -d ' ')
failed=$(grep --count --invert-match '^2' "$work/statuses" || true)
[ "$failed" = 0 ] || fail "$failed of $total requests failed during the update and back"

echo "The chart works. $total requests during the update and back, and none failed."
