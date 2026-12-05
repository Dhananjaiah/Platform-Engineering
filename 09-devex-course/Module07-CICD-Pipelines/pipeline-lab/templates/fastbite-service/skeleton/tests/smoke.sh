#!/usr/bin/env bash
# Start the image, ask it for the home page, check what a customer would see.
set -euo pipefail
image="$1"
cid=$(docker run -d -P "$image")
trap 'docker rm -f "$cid" > /dev/null' EXIT
port=$(docker port "$cid" 8080/tcp | head -1 | sed 's/.*://')
for i in $(seq 1 20); do curl -sf "http://localhost:$port/" > page.html && break; sleep 0.5; done
check() {
  if grep -q "$1" page.html; then echo "PASS  home page contains: $1"
  else echo "FAIL  home page is missing: $1"; exit 1; fi
}
check "${{ values.name }}"
check "Owned by team ${{ values.team }}"
