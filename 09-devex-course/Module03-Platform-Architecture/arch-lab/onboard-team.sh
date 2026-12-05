#!/usr/bin/env bash
# usage: onboard-team.sh <team>      (set ROLE to choose the ClusterRole; default: fastbite-developer)
set -euo pipefail
export TEAM=$1 ROLE=${ROLE:-fastbite-developer}
envsubst < "$(dirname "$0")/onboarding/team.tmpl.yaml" \
  | kubectl apply --server-side --field-manager=fastbite-platform --force-conflicts -f -
