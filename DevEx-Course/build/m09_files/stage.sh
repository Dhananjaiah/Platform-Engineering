#!/usr/bin/env bash
# ./stage.sh <version>   release to the shared staging environment the slow way: through Git and Argo CD
set -euo pipefail
ver="$1"; start=$SECONDS
(cd app && ./build.sh "$ver" > /dev/null)
digest=$(awk -v v="$ver" '$1==v {print $2}' digests.txt | tail -1 | sed 's/.*@//')
sed -i "s#digest: .*#digest: $digest#" config/apps/eta-api-staging/kustomization.yaml
git -C config -c user.name=priya -c user.email=priya@fastbite.example commit -qam "Staging: $ver"
git -C config push -q origin main
want=$(git -C config rev-parse HEAD)
for i in $(seq 1 90); do
  got=$(kubectl -n argocd get app eta-api-staging -o jsonpath='{.status.sync.revision} {.status.sync.status}' 2>/dev/null)
  [ "$got" = "$want Synced" ] && break; sleep 1
done
kubectl -n checkout rollout status deploy/eta-api --timeout=120s > /dev/null
t=$((SECONDS-start)); echo "slow $t" >> timings.txt
echo "$ver is live in staging after $t s (build, commit, Argo CD sync, rollout)"
