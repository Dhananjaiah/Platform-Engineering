#!/usr/bin/env bash
# ./inner.sh <version> <namespace>   the inner loop: build, push, run in your own namespace, check it
set -euo pipefail
ver="$1"; ns="$2"
start=$SECONDS
(cd app && ./build.sh "$ver" > /dev/null)
ref=$(awk -v v="$ver" '$1==v {print $2}' digests.txt | tail -1)
sed "s#IMAGE#$ref#" dev/eta-api.yaml | kubectl -n "$ns" apply -f - > /dev/null
kubectl -n "$ns" rollout status deploy/eta-api --timeout=120s > /dev/null
t=$((SECONDS-start)); echo "inner $t" >> timings.txt
echo "$ver is running in $ns after $t s"
