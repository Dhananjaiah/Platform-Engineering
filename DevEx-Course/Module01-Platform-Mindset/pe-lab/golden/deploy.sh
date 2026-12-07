#!/usr/bin/env bash
# usage: deploy.sh <name> <team> <image> <port>
set -euo pipefail
export NAME=$1 TEAM=$2 IMAGE=$3 PORT=$4
envsubst < "$(dirname "$0")/app.tmpl.yaml" | kubectl apply -f -
kubectl -n "$TEAM" rollout status "deploy/$NAME" --timeout=120s
