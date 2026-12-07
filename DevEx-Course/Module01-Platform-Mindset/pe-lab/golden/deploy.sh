#!/usr/bin/env bash
# usage: deploy.sh <name> <team> <image> <port>
set -euo pipefail
NAME=$1 TEAM=$2 IMAGE=$3 PORT=$4
# The team's namespace belongs to the platform: it is created with the guardrail label.
kubectl apply -f - <<NS
apiVersion: v1
kind: Namespace
metadata:
  name: $TEAM
  labels: {team: $TEAM, pod-security.kubernetes.io/enforce: restricted}
NS
helm upgrade --install "$NAME" "$(dirname "$0")/chart" --namespace "$TEAM" \
  --set name="$NAME" --set team="$TEAM" --set image="$IMAGE" --set port="$PORT" \
  --wait --timeout 120s
