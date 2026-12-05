#!/usr/bin/env bash
# ./watch-rollout.sh   print each change of the rollout's phase until it settles
start=$SECONDS; last=""; seen=0
for i in $(seq 1 90); do
  s=$(kubectl -n checkout get rollout eta-api -o jsonpath='{.status.phase} (step {.status.currentStepIndex})')
  if [ "$s" != "$last" ]; then printf '%3ss  %s\n' $((SECONDS-start)) "$s"; last="$s"; fi
  case "$s" in Progressing*) seen=1;; esac
  case "$s" in Degraded*) exit 0;; "Healthy (step 3)") [ $seen = 1 ] && exit 0;; esac
  sleep 2
done
