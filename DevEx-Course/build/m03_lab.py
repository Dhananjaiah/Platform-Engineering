import sys, pathlib, shutil, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from common import *

VERS = check_versions()
IMG = VERS["app_image"]
MOD = ROOT / "Module03-Platform-Architecture"
# Students keep pe-lab/ (Module 1) and devex-lab/ (Module 2) beside the new arch-lab/. Recreate that layout.
WORK = pathlib.Path(tempfile.mkdtemp(prefix="m03-"))
shutil.copytree(ROOT / "Module01-Platform-Mindset" / "pe-lab", WORK / "pe-lab")
shutil.copytree(ROOT / "Module02-DevEx-Fundamentals" / "devex-lab", WORK / "devex-lab")
L = Lab(WORK / "arch-lab")

pre = run("kubectl -n platform-system get cm devex-scorecard -o name; kubectl -n catalog get deploy menu-api -o name", WORK, allow_fail=True)
if "devex-scorecard" not in pre:
    raise SystemExit("Module 1+2 cluster state missing. Run build/m01_lab.py and build/m02_lab.py first.")

# ------------------------------------------------------------------ 1
L.step("Check what Modules 1 and 2 left behind",
       "Confirm the cluster, your scorecard and the two earlier lab folders are in place. This module reads all of them.",
       ["Slide 3", "~2 min"],
       [("Terminal", """ls
kubectl -n platform-system get cm
kubectl -n platform-system get cm devex-scorecard -o jsonpath='{.data.top_friction}'; echo""", {"from_parent": True}),
        ("Create this module's lab folder", 'mkdir -p arch-lab && cd arch-lab && echo "now in: $(basename "$PWD")"', {"from_parent": True})],
       why=["Your folder should contain <code>pe-lab/</code> (Module 1), <code>devex-lab/</code> (Module 2) and, after this step, <code>arch-lab/</code>. Later commands refer to the others as <code>../pe-lab</code> and <code>../devex-lab</code>.",
            "The scorecard's <code>top_friction</code> — the number-one pain from Module 2 — is the starting point for every decision in this module."],
       check="<code>ls</code> shows <code>pe-lab</code> and <code>devex-lab</code>, and the scorecard prints <code>deploy_yaml</code>.",
       story="<b>Thursday 09:15.</b> A brand-new team, <b>checkout</b>, joins Fastbite. Their lead files a ticket for a namespace, quotas, access and network rules. In the old days that took three days and four people. Marco opens a terminal instead.",
       folder="folder that holds pe-lab/ and devex-lab/")

# ------------------------------------------------------------------ 2
L.step("Write the capability inventory",
       "List every capability the platform should offer, which of the five planes it lives on, and whether it exists yet.",
       ["Slides 5–8", "~6 min"],
       [("Create the inventory", """cat > capabilities.csv <<'EOF'
capability,cncf_domain,plane,module,status
golden_paths,Golden path templates and docs,developer-control,1,built
portal,Web portals,developer-control,5,planned
cli_api,APIs and CLIs,developer-control,10,planned
dev_environments,Development environments,developer-control,9,planned
build_test,Automation for building and testing,integration-delivery,7,planned
deliver_verify,Automation for delivering and verifying,integration-delivery,8,planned
artifact_storage,Artifact storage,integration-delivery,7,planned
compute,Infrastructure services (compute),resource,1,built
tenancy,Infrastructure services (team tenancy),resource,3,planned
data,Data services,resource,4,planned
messaging,Messaging and event services,resource,-,later
observability,Observability,monitoring-logging,11,planned
identity_secrets,Identity and secret management,security,12,planned
policy,Security services (policy enforcement),security,1,built
EOF
wc -l capabilities.csv"""),
        ("Create the coverage report", r"""cat > coverage.sh <<'EOF'
#!/usr/bin/env bash
# Coverage per plane: how many of its capabilities are built.
awk -F, 'NR>1 { t[$3]++; if ($5=="built") b[$3]++ }
  END { for (p in t) { bar=""; for (i=0;i<t[p];i++) bar = bar (i<b[p] ? "#" : ".")
        printf "%-22s %d/%d built  [%s]\n", p, b[p]+0, t[p], bar } }' capabilities.csv | sort
EOF
chmod +x coverage.sh && ./coverage.sh""")],
       why=["The <b>domain names</b> come from the CNCF Platforms White Paper's list of 13 platform capabilities. The <b>plane</b> column uses the five-plane reference architecture popularised by platform vendors and community groups — a useful way to draw the map, not an official standard.",
            "Only three capabilities are built today: golden paths and compute and policy (Module 1). Everything else is a candidate, not a commitment. The <code>messaging</code> row is marked <code>later</code> on purpose — a platform that offers everything is a platform nobody can run.",
            "<code>tenancy</code> is not in the CNCF list as its own item; it is how <i>infrastructure services</i> become safe for many teams. We add it because it is what the checkout team needs <b>today</b>."],
       check="The report shows five planes. <code>developer-control</code> and <code>resource</code> and <code>security</code> each have something built; <code>monitoring-logging</code> and <code>integration-delivery</code> have <b>0</b>.")

# ------------------------------------------------------------------ 3
L.step("Choose the thinnest viable platform from data",
       "Join your Module 2 survey to the capability list and let the evidence say what to build next.",
       ["Slides 9–10", "~5 min"],
       [("Map each friction to a capability", """cat > friction_to_capability.csv <<'EOF'
area,capability
deploy_yaml,golden_paths
finding_docs,portal
ci_wait,build_test
env_setup,dev_environments
local_test_speed,dev_environments
oncall_toil,observability
unclear_ownership,portal
code_review_wait,(team practice)
interruptions,(team practice)
meeting_load,(team practice)
EOF
cat friction_to_capability.csv | head -3"""),
        ("Rank unaddressed pain", r"""cat > next-slice.sh <<'EOF'
#!/usr/bin/env bash
# Highest-pain friction areas, the capability that addresses each, and whether it is built.
awk -F, 'FILENAME=="friction_to_capability.csv" && FNR>1 { cap[$1]=$2; next }
         FILENAME=="capabilities.csv"            && FNR>1 { st[$1]=$5; next }
         FILENAME=="../devex-lab/survey.csv" && FNR==1 { for(i=2;i<=NF;i++) n[i]=$i; next }
         FILENAME=="../devex-lab/survey.csv" { for(i=2;i<=NF;i++) s[i]+=$i; c++ }
         END { for(i=2;i<=NF;i++) { a=n[i]; k=cap[a]; status=(k ~ /^\(/) ? "n/a" : st[k]
                printf "%.2f %-18s %-18s %s\n", s[i]/c, a, k, status } }' \
  friction_to_capability.csv capabilities.csv ../devex-lab/survey.csv | sort -nr
EOF
chmod +x next-slice.sh
echo "pain  friction            capability         status"; ./next-slice.sh""")],
       why=["The survey from Module 2 is now an <b>input</b>, not a report. <code>deploy_yaml</code> (the worst pain) is already <code>built</code> — Module 1's golden path. The top <i>unbuilt</i> capability is whatever appears next with status <code>planned</code>.",
            "That is the <b>thinnest viable platform</b> idea from <i>Team Topologies</i>: build just enough to remove the pain you can prove, and no thicker. The CNCF white paper agrees: a platform can be 'the thinnest reasonable layer', and even a wiki page of links can qualify.",
            "Notice the trade-off in this course's own outline: the data puts build automation first, but we teach the portal (Module 5) earlier because later modules plug into it. A real platform team makes — and writes down — exactly this kind of call. That is what an ADR is for (next step)."],
       check="The first row is <code>deploy_yaml … built</code> and the highest <code>planned</code> row below it is <code>ci_wait → build_test</code>.")

L.step("Record the decision as an ADR",
       "Write down what you chose, what you rejected, and why, so the reasoning outlives the meeting.",
       ["Slide 10", "~3 min"],
       [("Terminal", """top=$(kubectl -n platform-system get cm devex-scorecard -o jsonpath='{.data.top_friction}')
cat > adr-0001-thin-platform.md <<EOF
# ADR 0001: Start with the thinnest viable platform

Status: accepted
Date: $(date +%F)

## Context
Module 2 measured developer friction. The worst pain is \\`$top\\`, already removed by the Module 1 golden path.
A new team (checkout) needs a safe environment now.

## Decision
Build, in order: (1) team tenancy as code, (2) build automation, (3) a developer portal.
Do not build messaging, data services or a service mesh yet — no measured pain requires them.

## Consequences
- Every team gets the same guardrails on day one (quota, Pod Security, RBAC, network policy).
- The portal arrives after CI even though the survey ranks CI higher, because later modules attach to it.
- Revisit after the next survey. If pain moves, the order moves.
EOF
cat adr-0001-thin-platform.md""")],
       why=["An <b>Architecture Decision Record</b> is short on purpose: context, decision, consequences. The <b>rejected</b> options are as valuable as the chosen ones — they stop the same debate re-opening every quarter.",
            "The backslashes before the backticks stop the shell from running <code>$top</code> as a command inside the heredoc; <code>$top</code> itself is filled in from the cluster."],
       check="The ADR prints with the friction name <code>deploy_yaml</code> filled in under <b>Context</b>.")

# ------------------------------------------------------------------ 5 onboarding
L.step("Build team onboarding as code",
       "Replace the ticket with a template: one command gives any team a namespace with quota, defaults, access and network rules.",
       ["Slides 11–12", "~8 min"],
       [("Create the onboarding template", r"""mkdir -p onboarding && cat > onboarding/team.tmpl.yaml <<'EOF'
apiVersion: v1
kind: Namespace
metadata:
  name: ${TEAM}
  labels:
    team: ${TEAM}
    pod-security.kubernetes.io/enforce: restricted
    platform.fastbite.io/managed-by: onboard-team
    platform.fastbite.io/plane: resource
---
apiVersion: v1
kind: ResourceQuota
metadata:
  name: ${TEAM}-quota
  namespace: ${TEAM}
  labels: {platform.fastbite.io/managed-by: onboard-team, platform.fastbite.io/plane: resource}
spec:
  hard: {pods: "10", requests.cpu: 500m, requests.memory: 512Mi, limits.cpu: "1", limits.memory: 1Gi}
---
apiVersion: v1
kind: LimitRange
metadata:
  name: ${TEAM}-defaults
  namespace: ${TEAM}
  labels: {platform.fastbite.io/managed-by: onboard-team, platform.fastbite.io/plane: resource}
spec:
  limits:
    - type: Container
      defaultRequest: {cpu: 50m, memory: 64Mi}
      default: {cpu: 200m, memory: 128Mi}
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny-ingress
  namespace: ${TEAM}
  labels: {platform.fastbite.io/managed-by: onboard-team, platform.fastbite.io/plane: security}
spec:
  podSelector: {}
  policyTypes: [Ingress]
  ingress:
    - from:
        - podSelector: {}
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: team-developers
  namespace: ${TEAM}
  labels: {platform.fastbite.io/managed-by: onboard-team, platform.fastbite.io/plane: security}
roleRef: {apiGroup: rbac.authorization.k8s.io, kind: ClusterRole, name: ${ROLE}}
subjects:
  - {apiGroup: rbac.authorization.k8s.io, kind: Group, name: team-${TEAM}}
EOF
cat > onboard-team.sh <<'EOF'
#!/usr/bin/env bash
# usage: onboard-team.sh <team>      (set ROLE to choose the ClusterRole; default: edit)
set -euo pipefail
export TEAM=$1 ROLE=${ROLE:-edit}
envsubst < "$(dirname "$0")/onboarding/team.tmpl.yaml" \
  | kubectl apply --server-side --field-manager=fastbite-platform --force-conflicts -f -
EOF
chmod +x onboard-team.sh
wc -l onboarding/team.tmpl.yaml onboard-team.sh"""),
        ("Onboard the new team — and retrofit the two existing ones", """for t in checkout payments catalog; do echo "== $t"; ./onboard-team.sh $t; done""", {"max_lines": 30})],
       why=["One file defines the <b>resource-plane</b> and <b>security-plane</b> basics: a namespace enforcing Pod Security <code>restricted</code>, a <b>ResourceQuota</b> (a hard ceiling for the whole team), a <b>LimitRange</b> (defaults for careless manifests), a <b>NetworkPolicy</b> (default-deny between namespaces) and a <b>RoleBinding</b> (the team's group gets access to <i>its own namespace only</i>).",
            "<code>--server-side</code> is Kubernetes' <b>server-side apply</b>; <code>--field-manager</code> names this tool as the owner of the fields it sets. Helm 4 uses server-side apply by default for the same reason: when several tools touch one object, the server can tell who owns what — client-side apply cannot.",
            "<code>checkout</code> is created. <code>payments</code> and <code>catalog</code> already existed from Module 1 and were <b>retrofitted</b> — the same command is safe to re-run. Platforms must improve what already exists, not only greenfield.",
            "Every object carries <code>platform.fastbite.io/plane</code> so you can ask the cluster which plane an object belongs to (step 10)."],
       check="Each of the three teams prints <code>serverside-applied</code> lines for namespace, resourcequota, limitrange, networkpolicy and rolebinding.",
       story="<b>Thursday 10:30.</b> Marco turns the ticket into a template. The checkout team is ready in seconds. Then he does something the ticket process never did: he runs the same command against the two teams that already existed, and brings them up to the same standard.")

# ------------------------------------------------------------------ 6 deploy in new tenancy
L.step("Deploy the checkout team's first service",
       "Use the Module 1 golden path inside the new tenancy, then see the quota track it.",
       ["Slide 12", "~3 min"],
       [("Terminal", f"""../pe-lab/golden/deploy.sh cart-api checkout {IMG} 8080
kubectl -n checkout get deploy,pods
kubectl -n checkout describe resourcequota checkout-quota | sed -n '1,16p'""", {"max_lines": 34})],
       why=["The golden path and the tenancy template are <b>independent products</b> that compose: the template makes the safe room; the path puts a safe service in it.",
            "<b>About the warning:</b> <code>checkout</code> was created by <b>server-side</b> apply (the onboarding script), and the Module 1 script re-applies the namespace with <b>client-side</b> apply, which expects a saved 'last-applied' note that server-side apply never writes. kubectl patches it automatically, so nothing breaks — but it is the same two-tools-one-object drift you met in Module 2. Module 8 (GitOps) removes it by giving each object exactly one owner.",
            "The quota's <code>Used</code> column is the live bill: two pods at 50m/64Mi requests and 200m/128Mi limits each. The limits quota is the tight one — it will hit its ceiling first."],
       check="<code>cart-api</code> is <b>2/2</b> and the quota shows <code>limits.cpu 400m / 1</code> and <code>pods 2 / 10</code>.")

# ------------------------------------------------------------------ 7 quota test
L.step("Test the guardrails: quota and defaults",
       "Try to exceed the team's quota, and apply a sloppy manifest with no resource settings. See the platform contain both.",
       ["Slide 13", "~5 min"],
       [("Scale past the quota", """kubectl -n checkout scale deploy/cart-api --replicas=8
sleep 6
kubectl -n checkout get deploy cart-api
kubectl -n checkout get events --field-selector reason=FailedCreate -o custom-columns=MESSAGE:.message | head -3 | cut -c1-230
kubectl -n checkout scale deploy/cart-api --replicas=2 >/dev/null
# terminating pods still count against the quota: wait until it is released
until [ "$(kubectl -n checkout get resourcequota checkout-quota -o jsonpath='{.status.used.pods}')" = 2 ]; do sleep 1; done
kubectl -n checkout get resourcequota checkout-quota""", {"max_lines": 14}),
        ("Apply a manifest with no resources", """cat > sloppy.yaml <<'EOF'
apiVersion: v1
kind: Pod
metadata: {name: sloppy, namespace: checkout, labels: {app: sloppy}}
spec:
  securityContext: {runAsNonRoot: true, seccompProfile: {type: RuntimeDefault}}
  containers:
    - name: app
      image: quay.io/nginx/nginx-unprivileged:1.31.10-alpine
      securityContext: {allowPrivilegeEscalation: false, capabilities: {drop: [ALL]}}
EOF
kubectl apply -f sloppy.yaml
kubectl -n checkout get pod sloppy -o jsonpath='{.spec.containers[0].resources}'; echo
kubectl -n checkout delete pod sloppy --now >/dev/null""")],
       why=["Asking for 8 replicas, the Deployment controller creates only as many pods as the <b>quota</b> allows (5 at 200m CPU limit each) and records a <code>FailedCreate</code> event naming the exact limit. The platform said no — politely, precisely, with no human involved.",
            "<b>Watch the last two lines.</b> After scaling back down, the loop waits until the quota shows <code>pods: 2</code>. Pods that are <i>terminating</i> still count against the quota until they are fully gone — if you apply something immediately, it can be rejected for quota you thought you had freed. That is a real surprise worth knowing before you debug it in production.",
            "The sloppy pod has <b>no resource settings</b>, yet the API server filled in <code>requests</code> and <code>limits</code> from the <b>LimitRange</b>. Without defaults, a quota would reject it outright (a quota on CPU requires every pod to declare CPU). Defaults make quotas <i>usable</i>.",
            "Both controls are <b>automatic and preventive</b>: they run at admission, before anything is scheduled. That is the difference between a guardrail and an incident report."],
       check="You see <code>exceeded quota: checkout-quota</code>, the deployment short of 8 ready pods, and the sloppy pod's resources printed with <code>200m</code>/<code>128Mi</code> limits and <code>50m</code>/<code>64Mi</code> requests.")

# ------------------------------------------------------------------ 8 RBAC
L.step("Test access control — and find a gap",
       "Impersonate a checkout developer and ask Kubernetes what they may do. Check the answers against what the team <i>should</i> be allowed.",
       ["Slide 14", "~5 min"],
       [("Ask what priya can do", """who="--as=priya --as-group=team-checkout"
echo "create deployments in checkout : $(kubectl auth can-i create deployments -n checkout $who)"
echo "create deployments in payments : $(kubectl auth can-i create deployments -n payments $who)"
echo "list nodes (cluster-wide)      : $(kubectl auth can-i list nodes $who)"
echo "create rolebindings in checkout: $(kubectl auth can-i create rolebindings -n checkout $who)"
echo "delete networkpolicies in checkout: $(kubectl auth can-i delete networkpolicies -n checkout $who)"
echo "delete resourcequotas in checkout : $(kubectl auth can-i delete resourcequotas -n checkout $who)"
""", {"max_lines": 10})],
       why=["<code>--as</code> and <code>--as-group</code> make the API server evaluate a request <b>as that identity</b>, without needing their credentials. It is the safest way to test RBAC.",
            "The first four answers are right: the team can run its own workloads, cannot touch another team's namespace or the cluster, and cannot grant itself more access.",
            "<b>The fifth answer is a gap.</b> The built-in <code>edit</code> role lets a team <i>delete its own NetworkPolicy</i> — the very guardrail we just installed. The quota is safe (the team cannot delete it), the network rule is not. Built-in roles are convenient defaults, not a security design. The next step closes the gap."],
       check="Four answers match expectations; <code>delete networkpolicies in checkout</code> prints <b>yes</b> — the gap.",
       story="<b>Thursday 13:30.</b> Priya asks, as a joke, whether she could delete the network rule. Marco laughs, then checks. She can. The guardrail he shipped three hours ago is removable by the people it constrains.")

L.step("Close the gap with a purpose-built role",
       "Replace <code>edit</code> with a role that grants exactly what developers need, and re-run onboarding for every team.",
       ["Slide 14", "~4 min"],
       [("Create the role and re-onboard", """cat > onboarding/developer-role.yaml <<'EOF'
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: fastbite-developer
  labels: {platform.fastbite.io/managed-by: onboard-team, platform.fastbite.io/plane: security}
rules:
  - apiGroups: [""]
    resources: [pods, pods/log, services, configmaps, persistentvolumeclaims]
    verbs: [get, list, watch, create, update, patch, delete]
  - apiGroups: [""]
    resources: [events]
    verbs: [get, list, watch]
  - apiGroups: [apps]
    resources: [deployments, replicasets, statefulsets]
    verbs: [get, list, watch, create, update, patch, delete]
  - apiGroups: [batch]
    resources: [jobs, cronjobs]
    verbs: [get, list, watch, create, update, patch, delete]
  - apiGroups: [policy]
    resources: [poddisruptionbudgets]
    verbs: [get, list, watch, create, update, patch, delete]
EOF
kubectl apply --server-side --field-manager=fastbite-platform -f onboarding/developer-role.yaml
sed -i 's/ROLE=${ROLE:-edit}/ROLE=${ROLE:-fastbite-developer}/; s/default: edit/default: fastbite-developer/' onboard-team.sh
# a RoleBinding's roleRef cannot be changed in place, so delete the old bindings first
for t in checkout payments catalog; do kubectl -n $t delete rolebinding team-developers --ignore-not-found >/dev/null; ./onboard-team.sh $t >/dev/null; done
who="--as=priya --as-group=team-checkout"
echo "create deployments in checkout    : $(kubectl auth can-i create deployments -n checkout $who)"
echo "delete networkpolicies in checkout: $(kubectl auth can-i delete networkpolicies -n checkout $who)"
echo "create deployments in payments    : $(kubectl auth can-i create deployments -n payments $who)"
""", {"max_lines": 14})],
       why=["<code>fastbite-developer</code> lists <b>exactly</b> the verbs and resources a developer needs: workloads, services, config, jobs, disruption budgets, and read-only events. NetworkPolicy, ResourceQuota, LimitRange and RoleBinding are <b>absent</b>, so the team cannot weaken its own guardrails.",
            "A <code>RoleBinding</code>'s <code>roleRef</code> is <b>immutable</b>, which is why the old bindings are deleted before onboarding re-runs. Knowing which fields cannot change in place is exactly the kind of detail that makes an upgrade script fail at 2 a.m.",
            "The same <code>onboard-team.sh</code> now applies the fixed role to <b>all three teams</b> — one change, no tickets. That is the payoff of tenancy as code."],
       check="<code>create deployments in checkout: yes</code>, <code>delete networkpolicies in checkout: no</code>, <code>create deployments in payments: no</code>.")

# ------------------------------------------------------------------ 10 netpol
L.step("Test whether the network policy is actually enforced",
       "A NetworkPolicy is only a request. Check whether your cluster's network plugin honours it.",
       ["Slide 15", "~5 min"],
       [("Create the test script", """cat > netpol-test.sh <<'EOF'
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
EOF
chmod +x netpol-test.sh"""),
        ("Run both checks", f"""echo "same namespace (cart-api -> itself):"
kubectl -n checkout exec deploy/cart-api -- wget -q -T4 -O /dev/null http://cart-api && echo "  ALLOWED (expected: same-namespace traffic is permitted)"
echo "other namespace:"
./netpol-test.sh {IMG}; echo "exit code: $?"
""", {"allow_fail": True})],
       why=["The API server <b>accepts</b> a NetworkPolicy no matter what network plugin is installed. Enforcement is the plugin's job. A cluster whose plugin ignores policies shows <b>zero errors</b> and <b>zero protection</b>.",
            "<b>Read your own result.</b> In the environment where this page's output was captured, kind's default network plugin did <b>not</b> block the request — the policy was accepted but not enforced. If your run prints <code>BLOCKED</code>, your cluster enforces policies. Either answer is a valid learning outcome; the unsafe outcome is never checking.",
            "Sources disagree on whether kind's default plugin enforces policies, so you test instead of trusting. Module 12 tests a real network policy the same way, and shows that the answer depends on the network plugin of the cluster you run.",
            "In a real platform, this test belongs in CI for the cluster itself: <b>every guardrail needs a test that proves it works</b>."],
       check="Same-namespace traffic is allowed. The other-namespace line tells you honestly whether your cluster enforces policy (it is not enforced in the captured run).",
       story="<b>Thursday 15:00.</b> Marco writes a probe. The request goes straight through. The guardrail he thought he had was only a request. It goes on the Module 12 list.")

# ------------------------------------------------------------------ 11 map + record
L.step("Map the cluster back onto the five planes and record the architecture",
       "Ask the cluster what the platform consists of, mark tenancy as built, and save the architecture snapshot.",
       ["Slides 16–17", "~5 min"],
       [("List what onboarding created, by plane", """for plane in resource security; do
  echo "== plane: $plane"
  kubectl get ns,resourcequota,limitrange,networkpolicy,rolebinding -A \\
    -l platform.fastbite.io/plane=$plane,platform.fastbite.io/managed-by=onboard-team \\
    --no-headers -o custom-columns=KIND:.kind,NAMESPACE:.metadata.namespace,NAME:.metadata.name
done""", {"max_lines": 30}),
        ("Update the inventory and save a snapshot", """sed -i 's/^tenancy,\\(.*\\),planned$/tenancy,\\1,built/' capabilities.csv
./coverage.sh
./netpol-test.sh quay.io/nginx/nginx-unprivileged:1.31.10-alpine >/dev/null; enforced=$([ $? -eq 0 ] && echo true || echo false)
built=$(awk -F, 'NR>1 && $5=="built"' capabilities.csv | wc -l); total=$(($(wc -l < capabilities.csv)-1))
kubectl -n platform-system create configmap platform-architecture \\
  --from-literal=capabilities_built="$built/$total" \\
  --from-literal=teams_onboarded="checkout,payments,catalog" \\
  --from-literal=developer_role="fastbite-developer" \\
  --from-literal=netpol_enforced="$enforced" \\
  --from-literal=next_slice="build_test"
kubectl -n platform-system get cm platform-architecture -o jsonpath='{.data}'; echo""", {"max_lines": 20})],
       why=["The labels you put on every object let the cluster itself answer 'what does the resource plane consist of?' — the architecture diagram is <b>queryable</b>, not just a slide.",
            "The inventory's <code>tenancy</code> row flips to <code>built</code>, so the <code>resource</code> plane's coverage rises. The coverage report is how the platform team shows progress against the map.",
            "<code>netpol_enforced</code> is recorded <b>as measured</b>, not as hoped. Module 12 tests a network policy again; the answer depends on the network plugin of the cluster you run.",
            "You now have three ConfigMaps side by side in <code>platform-system</code>: <b>baseline</b> (Module 1), <b>scorecard</b> (Module 2), <b>architecture</b> (Module 3)."],
       check="<code>kubectl -n platform-system get cm</code> lists <code>platform-baseline</code>, <code>devex-scorecard</code> and <code>platform-architecture</code>; the resource plane's coverage is higher than in step 2.")

meta = ["Level: beginner–intermediate", "~75 min", "Needs: Modules 1 and 2", "Uses: kubectl, envsubst, awk"]
mod = dict(
    title="Module 3 Lab — Platform Architecture and Reference Design",
    eyebrow="Platform Engineering & DevEx · Module 3",
    intro="Draw the map, then make it real. You inventory the platform's capabilities across the five planes, choose the thinnest viable slice from evidence, and build safe multi-team tenancy as code — testing every guardrail, including the one that turns out not to work.",
    meta=meta,
    story="<p>A new team, <b>checkout</b>, joins Fastbite on Thursday. The old process is a ticket and three days. In this lab Marco replaces it with code, and Priya tries to break it. You work on the <code>fastbite-platform</code> cluster from Module 1 and the data from Module 2.</p>"
          "<p><b>What is real and what is sample:</b> every deployment, quota, role check and network test is real, run on your cluster. The Module 2 survey it reads is the sample data from that module.</p>",
    steps=L.steps,
    cleanup="<p><b>Keep everything</b> — Module 4 and later build on these namespaces. To start this lab over: <code>kubectl delete ns checkout</code> and <code>kubectl -n platform-system delete cm platform-architecture</code>.</p>",
    summary="<ul class=\"rules\"><li>A <b>capability inventory</b> mapped to the CNCF capability list and five planes, with a coverage report.</li><li>A <b>data-driven</b> choice of the thinnest viable platform, recorded as an ADR.</li><li><b>Team onboarding as code</b>: namespace, Pod Security, quota, defaults, network policy and RBAC — applied to a new team and retrofitted to two existing ones.</li><li><b>Tested guardrails</b>: quota and defaults work; an RBAC gap was found and fixed; network policy enforcement was <i>measured</i>, not assumed.</li></ul>",
)
(MOD / "demo.html").write_text(lab_page(mod))
dest = MOD / "arch-lab"
if dest.exists(): shutil.rmtree(dest)
shutil.copytree(WORK / "arch-lab", dest)
print("lab built:", len(L.steps), "steps")
