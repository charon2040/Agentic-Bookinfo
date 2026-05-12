#!/usr/bin/env sh
set -eu

docker compose -f docker-compose.dev.yml config >/dev/null
docker compose -f docker-compose.dev.yml up --build
