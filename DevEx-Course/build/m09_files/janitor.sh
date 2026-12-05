#!/usr/bin/env bash
# ./janitor.sh   close every preview whose time is up (the platform runs this on a schedule)
set -euo pipefail
now=$(date +%s); removed=0
git -C config pull -q --rebase origin main
for d in config/previews/*/; do
  [ -d "$d" ] || continue
  n=$(basename "$d")
  if [ "$(cat "$d/expires")" -lt "$now" ]; then
    git -C config rm -rq "previews/$n"; echo "expired: preview-$n"; removed=$((removed+1))
  fi
done
if [ "$removed" -gt 0 ]; then
  git -C config -c user.name=platform-bot -c user.email=bot@fastbite.example commit -qm "Janitor: close $removed expired preview(s)"
  git -C config push -q origin main
else echo "nothing expired"; fi
