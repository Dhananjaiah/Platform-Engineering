#!/usr/bin/env bash
# ./peek.sh <namespace> <local-port>   look at an environment's home page and /eta, then close the tunnel
ns="$1"; port="$2"
kubectl -n "$ns" port-forward svc/eta-api "$port":80 > /dev/null 2>&1 &
pf=$!
for i in $(seq 1 20); do curl -s -o /dev/null "localhost:$port" && break; sleep 0.5; done
curl -s "localhost:$port" | grep -o "Version [a-z0-9]*"
curl -s -o /dev/null -w "/eta -> HTTP %{http_code}\n" "localhost:$port/eta"
kill $pf; wait $pf 2>/dev/null || true
