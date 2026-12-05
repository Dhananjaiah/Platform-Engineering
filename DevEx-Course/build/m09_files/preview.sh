#!/usr/bin/env bash
# ./preview.sh open <name> <version> [ttl-hours] | close <name> | list
# A preview environment is a folder in Git. Argo CD's ApplicationSet turns each folder into a namespace.
set -euo pipefail
cmd="${1:-list}"; name="${2:-}"
git_ () { git -C config -c user.name=priya -c user.email=priya@fastbite.example "$@"; }
case "$cmd" in
  open)
    ver="$3"; ttl="${4:-8}"
    digest=$(awk -v v="$ver" '$1==v {print $2}' digests.txt | tail -1 | sed 's/.*@//')
    mkdir -p "config/previews/$name"
    cat > "config/previews/$name/kustomization.yaml" <<YAML
namespace: preview-$name
resources: [../../apps/eta-api-preview]
images:
  - name: eta-api
    newName: localhost:5001/eta-api
    digest: $digest
YAML
    echo $(( $(date +%s) + ttl * 3600 )) > "config/previews/$name/expires"
    git_ add -A; git_ commit -qm "Open preview $name ($ver, ${ttl}h)"; git_ push -q origin main
    echo "opened preview-$name: $ver, expires in ${ttl}h" ;;
  close)
    git_ rm -rq "previews/$name"; git_ commit -qm "Close preview $name"; git_ push -q origin main
    echo "closed preview-$name" ;;
  list)
    now=$(date +%s)
    for d in config/previews/*/; do
      [ -d "$d" ] || continue
      n=$(basename "$d"); left=$(( ($(cat "$d/expires") - now) / 60 ))
      echo "preview-$n  expires in ${left} min"
    done ;;
esac
