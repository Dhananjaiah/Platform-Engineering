#!/usr/bin/env bash
# ./wait-synced.sh   wait until Argo CD has applied the newest commit
want=$(git -C config rev-parse HEAD)
for i in $(seq 1 60); do
  got=$(kubectl -n argocd get app eta-api -o jsonpath='{.status.sync.revision} {.status.sync.status}' 2>/dev/null)
  [ "$got" = "$want Synced" ] && { echo "Argo CD applied ${want:0:7}"; exit 0; }
  sleep 2
done
echo "timed out waiting for Argo CD"; exit 1
