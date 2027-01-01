#!/bin/sh
# Creates the secrets of this installation once. A later start keeps them.
set -eu
cd /secrets

create() {
  if [ ! -s "$1" ]; then
    printf '%s' "$2" > "$1"
  fi
}

# Only letters and digits, so that a double-click selects all of it. Without the ones that look alike.
password() {
  tr -dc 'a-km-zA-HJ-NP-Z2-9' < /dev/urandom | head -c "$1"
}

create GUARDIAN_DB_PASSWORD "$(password 32)"
create GUARDIAN_MASTER_KEY "$(head -c 32 /dev/urandom | base64)"
create GUARDIAN_BOOTSTRAP_ADMIN_PASSWORD "$(password 20)"

# guardian-server runs as this user. PostgreSQL reads its password as root.
chown 10001 ./*
chmod 400 ./*

cat <<END

  Guardian will be ready at $CONSOLE_URL

  Email     admin@example.com
  Password  $(cat GUARDIAN_BOOTSTRAP_ADMIN_PASSWORD)

  This password is for the first sign-in. Change it under Account.
  To see this again: docker compose logs --tail 9 setup

END
