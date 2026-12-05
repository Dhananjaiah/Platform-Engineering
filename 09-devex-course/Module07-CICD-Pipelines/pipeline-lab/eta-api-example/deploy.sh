#!/usr/bin/env bash
# Deploy the image the pipeline recorded. Usage: ./deploy.sh [kubectl flags, e.g. --as=priya]
set -euo pipefail
image=$(cat image.txt)
sed "s#__IMAGE__#$image#" k8s/app.yaml | kubectl apply -f - "$@"
kubectl -n checkout rollout status deploy/eta-api --timeout=120s "$@"
