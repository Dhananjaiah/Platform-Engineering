#!/usr/bin/env bash
# Production-readiness review for a team on the Fastbite platform. Usage: readiness.sh <team>
T=${1:?usage: readiness.sh <team>}
DEV="--as=dev-$T --as-group=team-$T"
pass=0; fail=0
check() { local name=$1 fn=$2
  if $fn >/dev/null 2>&1; then printf 'PASS  %s\n' "$name"; pass=$((pass+1)); else printf 'FAIL  %s\n' "$name"; fail=$((fail+1)); fi; }
has_ns()      { kubectl get ns "$T" -o jsonpath='{.metadata.labels.team}' | grep -qx "$T"; }
psa()         { kubectl get ns "$T" -L pod-security.kubernetes.io/enforce --no-headers | grep -q restricted; }
quota()       { kubectl -n "$T" get resourcequota -o name | grep -q .; }
limits()      { kubectl -n "$T" get limitrange -o name | grep -q .; }
netpol()      { kubectl -n "$T" get networkpolicy default-deny-ingress -o name; }
rolebinding() { kubectl -n "$T" get rolebinding team-developers -o name; }
no_secrets()  { has_ns && ! kubectl auth can-i get secrets -n "$T" $DEV; }
no_neighbour(){ has_ns && ! kubectl auth can-i get pods -n checkout $DEV; }
no_weaken()   { has_ns && ! kubectl auth can-i delete networkpolicies -n "$T" $DEV && ! kubectl auth can-i delete resourcequotas -n "$T" $DEV; }
workload()    { [ "$(kubectl -n "$T" get deploy -o name | wc -l)" -gt 0 ]; }
defaults()    { kubectl -n "$T" get deploy -o json | python3 -c '
import json, sys
items = json.load(sys.stdin)["items"]; ok = bool(items)
for x in items:
    s = x["spec"]["template"]["spec"]; c = s["containers"][0]
    ok = ok and bool(s.get("securityContext", {}).get("runAsNonRoot") or c.get("securityContext", {}).get("runAsNonRoot")) \
        and bool(c.get("resources", {}).get("limits")) and "readinessProbe" in c \
        and ":" in c["image"].split("/")[-1] and not c["image"].endswith(":latest")
sys.exit(0 if ok else 1)'; }
image_rule()  { has_ns && kubectl create deployment probe --image=nginx:latest -n "$T" $DEV --dry-run=server 2>&1 | grep -q "denied request"; }
db_ready()    { kubectl -n "$T" get database -o jsonpath='{.items[*].status.conditions[?(@.type=="Ready")].status}' | grep -q True; }
db_random()   { dbs=$(kubectl -n "$T" get database -o name | cut -d/ -f2); [ -n "$dbs" ] || return 1
  for db in $dbs; do
    uid=$(kubectl -n "$T" get database "$db" -o jsonpath='{.metadata.uid}')
    derived=$(printf '%s-fastbite' "$uid" | sha256sum | cut -c1-24)
    real=$(kubectl -n "$T" get secret "$db-credentials" -o jsonpath='{.data.password}' | base64 -d)
    [ -n "$real" ] && [ "$real" != "$derived" ] || return 1
  done; }
check "namespace exists and belongs to the team"        has_ns
check "pod security is restricted"                      psa
check "team has a resource quota"                       quota
check "containers get default limits"                   limits
check "other teams are kept out (default deny)"         netpol
check "the team's group is bound to the developer role" rolebinding
check "developers cannot read secrets"                  no_secrets
check "developers cannot reach other teams' namespaces" no_neighbour
check "developers cannot weaken their own guardrails"   no_weaken
check "the team runs at least one workload"             workload
check "every workload follows the golden-path defaults" defaults
check "an unapproved image is refused"                  image_rule
check "the team's database is ready"                    db_ready
check "database passwords are random, not derived"      db_random
echo "--- $pass of $((pass+fail)) checks pass for team $T"
[ "$fail" -eq 0 ]
