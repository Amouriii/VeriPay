#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
docker compose up -d --wait --wait-timeout 180
docker compose exec -T producer python smoke_test.py
