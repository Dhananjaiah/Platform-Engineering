#!/usr/bin/env bash
# ./api.sh <path> [curl options]   e.g.  ./api.sh catalog/entities
source "$(dirname "$0")/.portal-env"
path="$1"; shift
curl -s -H "Authorization: Bearer $PORTAL_TOKEN" -H 'Content-Type: application/json' "$@" "localhost:7007/api/$path"
