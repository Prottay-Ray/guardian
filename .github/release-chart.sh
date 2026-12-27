#!/usr/bin/env bash
# Packages the Helm chart as the version of a tag and pushes it, for example
#   release-chart.sh v1.0.0 oci://ghcr.io/prottay-ray/charts
# The chart then starts the images of the same version. A version that exists already is refused, because it never
# changes. PLAIN_HTTP=true is for a registry on this computer.
set -euo pipefail

fail() {
  echo "${GITHUB_ACTIONS:+::error::}$1" >&2
  exit 1
}

tag="${1:-}"
registry="${2:-}"
[[ "$registry" == oci://* ]] || fail "Usage: release-chart.sh <tag> oci://<registry>"
[[ "$tag" =~ ^v[0-9]+\.[0-9]+\.[0-9]+(-rc\.[0-9]+)?$ ]] || fail "\"$tag\" is no tag such as v1.0.0"
version="${tag#v}"
options=()
[[ "${PLAIN_HTTP:-false}" != true ]] || options=(--plain-http)

cd "$(dirname "$0")/.."
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

# "Not found" has to be said clearly. A registry that is down or refuses to answer must not look like it.
if answer="$(helm show chart "$registry/guardian" --version "$version" ${options[@]+"${options[@]}"} 2>&1)"; then
  fail "Version $version of the chart exists already, and a released version never changes. Choose a new version"
elif [[ "$answer" != *": not found" ]]; then
  fail "Nobody knows whether version $version of the chart exists already. The registry says: ${answer##*$'\n'}"
fi

helm package deploy/helm/guardian --version "$version" --app-version "$version" --destination "$work"
helm push "$work/guardian-$version.tgz" "$registry" ${options[@]+"${options[@]}"} 2>&1 | tee "$work/pushed"
digest="$(sed -n 's/^Digest: //p' "$work/pushed")"
[[ "$digest" == sha256:* ]] || fail "The chart was pushed, but its digest is unknown"
tee -a "${GITHUB_STEP_SUMMARY:-/dev/null}" <<END
### Helm chart $version

\`\`\`
helm install guardian $registry/guardian --version $version --namespace guardian --values values.yaml
\`\`\`

$digest
END
