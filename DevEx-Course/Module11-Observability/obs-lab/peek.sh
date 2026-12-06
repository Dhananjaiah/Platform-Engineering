#!/usr/bin/env bash
# ./peek.sh <path>   fetch one page from the service through a short-lived tunnel
kubectl -n checkout port-forward svc/eta-api 18090:80 > /dev/null 2>&1 &
pf=$!
for i in $(seq 1 20); do curl -s -o /dev/null localhost:18090/healthz && break; sleep 0.5; done
curl -s "localhost:18090$1"
kill $pf; wait $pf 2>/dev/null || true
