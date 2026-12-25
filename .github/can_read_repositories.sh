#!/usr/bin/env bash
# Finds out whether this workflow can read the other repositories of Guardian. It uses the token in GH_TOKEN, and
# writes "available=true" or "available=false" for the next steps.
# HAS_OWN_TOKEN is "true" when someone set up a token for them.
set -euo pipefail

available=true
for repository in guardian-server guardian-console guardian-java-sdk; do
  # The first line of the answer, such as "HTTP/2.0 200 OK".
  answer=$(gh api --include "repos/Prottay-Ray/$repository/commits/main" 2>/dev/null || true)
  status=$(head -n 1 <<<"$answer" | cut -d ' ' -f 2)
  if [[ "$status" == 200 ]]; then
    continue
  fi
  if [[ "$status" != 404 || "${HAS_OWN_TOKEN:-false}" == true ]]; then
    # A token that expired must not look like a test that nobody set up.
    echo "::error title=$repository cannot be read::GitHub answered ${status:-nothing}. Check the secret GUARDIAN_READ_TOKEN."
    exit 1
  fi
  available=false
done

if [[ "$available" == false ]]; then
  reason="Skipped: the other repositories are private, and there is no token to read them. Add one with read access to their contents as the secret GUARDIAN_READ_TOKEN. Once they are public, no token is needed."
  echo "::notice title=The example was not tested::$reason"
  echo "$reason" >>"${GITHUB_STEP_SUMMARY:-/dev/null}"
fi
echo "available=$available" >>"${GITHUB_OUTPUT:-/dev/stdout}"
