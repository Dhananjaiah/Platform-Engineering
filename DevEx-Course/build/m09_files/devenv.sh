#!/usr/bin/env bash
# ./devenv.sh up <name> | down <name> | list      the platform's self-service for personal environments
set -euo pipefail
cmd="${1:-list}"; name="${2:-}"
case "$cmd" in
  up)
    ns="dev-$name"
    kubectl apply -f - > /dev/null <<YAML
apiVersion: v1
kind: Namespace
metadata:
  name: $ns
  labels:
    platform.fastbite.io/kind: personal-environment
    platform.fastbite.io/owner: $name
    pod-security.kubernetes.io/enforce: restricted
---
apiVersion: v1
kind: ResourceQuota
metadata: {name: personal-quota, namespace: $ns}
spec:
  hard: {limits.cpu: 200m, limits.memory: 256Mi, requests.cpu: 100m, requests.memory: 128Mi, pods: "6"}
YAML
    echo "ready: namespace $ns (restricted pods, 200m CPU, 6 pods)" ;;
  down)
    kubectl delete namespace "dev-$name" --wait=false | cut -c1-60 ;;
  list)
    kubectl get ns -l platform.fastbite.io/kind=personal-environment -L platform.fastbite.io/owner ;;
esac
