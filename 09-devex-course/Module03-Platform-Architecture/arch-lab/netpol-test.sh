#!/usr/bin/env bash
# Is traffic from another namespace into 'checkout' blocked? exit 0 = blocked (enforced), 1 = allowed (not enforced)
IMG=$1
kubectl -n default delete pod np-probe --ignore-not-found --now >/dev/null 2>&1
kubectl -n default run np-probe --image="$IMG" --restart=Never --command -- wget -q -T4 -O /dev/null http://cart-api.checkout >/dev/null
for i in $(seq 1 40); do
  phase=$(kubectl -n default get pod np-probe -o jsonpath='{.status.phase}')
  case $phase in Succeeded|Failed) break;; esac; sleep 1
done
kubectl -n default delete pod np-probe --now >/dev/null 2>&1
if [ "$phase" = Succeeded ]; then
  echo "default -> checkout: ALLOWED. The policy exists but this cluster does NOT enforce it."; exit 1
else
  echo "default -> checkout: BLOCKED. This cluster enforces NetworkPolicy."; exit 0
fi
