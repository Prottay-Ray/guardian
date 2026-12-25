#!/bin/sh
# Creates the secrets of this installation once. A later start keeps them.
set -eu
cd /secrets

create() {
  if [ ! -s "$1" ]; then
    printf '%s' "$2" > "$1"
  fi
}

create GUARDIAN_DB_PASSWORD "$(head -c 24 /dev/urandom | base64 | tr '+/' '-_')"
create GUARDIAN_MASTER_KEY "$(head -c 32 /dev/urandom | base64)"
create GUARDIAN_BOOTSTRAP_ADMIN_PASSWORD "$(head -c 12 /dev/urandom | base64 | tr '+/' '-_')"

# guardian-server runs as this user. PostgreSQL reads its password as root.
chown 10001 ./*
chmod 400 ./*

cat <<END

  Guardian will be ready at $CONSOLE_URL

  Email     admin@example.com
  Password  $(cat GUARDIAN_BOOTSTRAP_ADMIN_PASSWORD)

  This password is for the first sign-in. Change it under Account.
  To see this again: docker compose logs setup

END
