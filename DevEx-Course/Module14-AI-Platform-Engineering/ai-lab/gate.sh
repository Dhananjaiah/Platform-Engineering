#!/usr/bin/env bash
# The platform's gate for any proposed change, written by a person or a model.
for f in "$@"; do
  out=$(kubectl apply --dry-run=server -f "$f" --as=priya --as-group=team-checkout 2>&1)
  reason=$(echo "$out" | grep -iE "denied request|forbidden|would violate" | head -1 | sed -E 's/.*denied request: //; s/^Warning: would violate PodSecurity "[^"]*": /PodSecurity: /' | cut -c1-90)
  if [ -n "$reason" ]; then printf 'REFUSED  %-20s %s\n' "$f" "$reason"; else printf 'PASS     %-20s\n' "$f"; fi
done
