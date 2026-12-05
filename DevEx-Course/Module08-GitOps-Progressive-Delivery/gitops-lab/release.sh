#!/usr/bin/env bash
# ./release.sh <version> "<message>"   point the config repo at that version's digest, commit, push
set -euo pipefail
ver="$1"; msg="$2"
digest=$(awk -v v="$ver" '$1==v {print $2}' digests.txt | tail -1 | sed 's/.*@//')
sed -i "s#digest: .*#digest: $digest#" config/apps/eta-api/kustomization.yaml
git -C config -c user.name=priya -c user.email=priya@fastbite.example commit -qam "$msg"
git -C config push -q origin main
echo "pushed $(git -C config rev-parse --short HEAD): $msg"
