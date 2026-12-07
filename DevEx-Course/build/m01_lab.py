import sys, pathlib, shutil, subprocess
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from common import *

MOD = ROOT / "Module01-Platform-Mindset"
LAB = MOD / "pe-lab"
if LAB.exists(): shutil.rmtree(LAB)
LAB.mkdir()
VERS = check_versions()
APP_IMG = VERS["app_image"]

steps = []
def step(title, goal, tags, blocks, why=None, check=None, story=None, folder="pe-lab/"):
    out_blocks = []
    for b in blocks:
        if b[0] == "cmd":
            _, label, cmd, opts = (b + ({},))[:4] if len(b) == 3 else b
            out = run(cmd, LAB, **opts)
            out_blocks.append(dict(type="cmd", label=label, cmd=cmd, out=out))
        elif b[0] == "silent":
            run(b[1], LAB)
    steps.append(dict(title=title, goal=goal, tags=tags, blocks=out_blocks, why=why, check=check, story=story, folder=folder))

# ---- 1
step("Check your toolbelt",
     "Confirm the four tools every platform engineer uses daily are installed: Docker, kind, kubectl, Helm.",
     ["Slide 14", "~3 min"],
     [("cmd", "Terminal", "mkdir -p pe-lab && cd pe-lab\ndocker --version\nkind version\nkubectl version --client\nhelm version --short")],
     why=["<b>Docker</b> runs the containers. <b>kind</b> (Kubernetes in Docker) turns Docker containers into cluster nodes — a throwaway platform on your laptop.",
          "<b>kubectl</b> is the CLI for the Kubernetes API. <b>Helm</b> installs packaged software. This course uses <b>Helm 4</b>; Helm 3 reached the end of its feature releases in September 2026.",
          "Versions in your terminal may be newer. Any recent release works for this module."],
     check="All four commands print a version and none say <code>command not found</code>.",
     story="<b>Monday 09:05.</b> Priya joins Fastbite, a food-delivery startup with 40 developers. Her laptop is ready. Her manager says: <i>“Ship the new <code>payments-api</code> this week.”</i> Nobody has told her <i>how</i>. Before she asks, she checks her tools.",
     folder="anywhere")
steps[-1]["blocks"][0]["cmd"] = steps[-1]["blocks"][0]["cmd"]  # shown == executed

# ---- 2
step("Create the Fastbite platform cluster",
     "Build the cluster that every later module in this course adds to: one control-plane node and one worker.",
     ["Slides 15–16", "~4 min"],
     [("cmd", "Create kind-cluster.yaml", """cat > kind-cluster.yaml <<'EOF'
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
name: fastbite-platform
nodes:
  - role: control-plane
  - role: worker
    labels:
      fastbite.io/pool: apps
EOF
cat kind-cluster.yaml"""),
      ("cmd", "Create the cluster (takes 1–2 minutes)", "kind create cluster --config kind-cluster.yaml --wait 180s", {"max_lines": 30})],
     why=["The config file is the first <b>platform-as-code</b> artifact: anyone on the team can recreate this cluster with one command.",
          "The worker has a label so later modules can <b>schedule platform tools and apps onto different nodes</b>.",
          "<code>--wait 180s</code> blocks until the control plane reports Ready, so the next step never races the cluster."],
     check="The output contains <b>Set kubectl context to \"kind-fastbite-platform\"</b>. (The friendly closing line varies between kind versions.)")

# hidden prep: preload app image (the sandbox nodes cannot reach registries directly)
run(f"docker pull -q {APP_IMG} >/dev/null && docker save --platform linux/amd64 {APP_IMG} -o /tmp/appimg.tar && "
    "for n in $(kind get nodes --name fastbite-platform); do docker exec -i $n ctr -n k8s.io images import --digests - < /tmp/appimg.tar >/dev/null 2>&1; done", LAB, timeout=300)

# ---- 3
step("Meet your cluster",
     "Look at what a fresh cluster contains, so you know what is <i>already</i> there before you add anything.",
     ["Slide 16", "~3 min"],
     [("cmd", "Terminal", "kubectl wait --for=condition=Ready node --all --timeout=120s\nkubectl config current-context\nkubectl get nodes -o wide --show-labels | cut -c1-170\nkubectl get pods -A")],
     why=["<code>kubectl wait</code> blocks until both nodes are <code>Ready</code> — a freshly joined worker can take a few seconds. Two nodes, both <code>Ready</code>. The control plane runs <code>kube-apiserver</code>, <code>etcd</code>, scheduler and controller-manager as pods in <code>kube-system</code>.",
          "There are <b>no application pods</b> and no namespaces for teams yet. Everything above that line is what a platform team builds."],
     check="You can name the 2 nodes and see pods only in <code>kube-system</code> and <code>local-path-storage</code>.")

# ---- 4a the ticket trail
step("Before the platform: what Priya has to ask for",
     "See the wall a new developer hits before writing any YAML: no permissions yet, and a list of approvals to chase.",
     ["Slide 4", "~6 min"],
     [("cmd", "Try as Priya, a developer, not an admin", """echo "--- what Priya is allowed to do on day one ---"
kubectl auth can-i create namespaces --all-namespaces --as=priya
kubectl auth can-i create deployments --namespace payments --as=priya
echo "--- so she tries anyway ---"
kubectl create namespace payments --as=priya""", {"allow_fail": True, "max_lines": 12}),
      ("cmd", "Write down the ticket trail and add it up", """cat > tickets.csv <<'EOF'
ticket,asked_of,what_priya_needs,example_wait_days
1,Developer tooling,Access to the payments Git repository,1
2,Platform,A Kubernetes namespace for payments,2
3,Platform,Permission to deploy into that namespace,2
4,DevOps,A CI pipeline for the repository,2
5,DevOps,Permission to push to the container registry,1
6,Security,A safe place to keep the database password,2
7,Network,A DNS name for the service,1
EOF
awk -F, '{printf "%-7s %-18s %-48s %s\\n", $1, $2, $3, $4}' tickets.csv
echo
awk -F, 'NR>1{n++; w+=$4; t[$2]=1} END{c=0; for(k in t)c++; printf "%d tickets to %d different teams, about %d days of waiting (illustrative)\\n", n, c, w}' tickets.csv""", {"max_lines": 14})],
     why=["Priya is a <b>developer</b>, so on day one the cluster says no. <code>--as=priya</code> asks the API server to answer <i>as if</i> she had run the command. She cannot create a namespace, and she cannot deploy anywhere. The answer is a real <b>Forbidden</b> from Kubernetes.",
          "So she does what everyone does: she raises a ticket. And another. <code>tickets.csv</code> is the trail from the Fastbite story. <b>The wait times are illustrative sample data, not a measurement</b>: replace them with your own company's numbers, which Module 2 shows you how to collect.",
          "None of these tickets is hard. Each team is doing its job. But the developer waits on <b>five teams, one after another</b>. That waiting, not the YAML, is usually the biggest part of the delay, and it is the part a platform removes with <b>self-service</b>.",
          "The next steps look at the <i>other</i> half of the problem: even with every approval, what does she have to <b>know</b> to deploy safely?"],
     check="The first two checks print <b>no</b>, the create attempt ends in <b>Forbidden</b>, and the tally prints <b>7 tickets to 5 different teams, about 11 days of waiting (illustrative)</b>.",
     story="<b>Monday 09:30.</b> Priya has the repo link, but no namespace and no permissions. She opens the first of seven tickets.")

# ---- 4
manual = """mkdir -p manual && cat > manual/payments-api.yaml <<'EOF'
apiVersion: v1
kind: Namespace
metadata:
  name: payments
  labels:
    team: payments
    pod-security.kubernetes.io/enforce: restricted
---
apiVersion: v1
kind: ServiceAccount
metadata:
  name: payments-api
  namespace: payments
automountServiceAccountToken: false
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: payments-api
  namespace: payments
  labels: {app: payments-api, team: payments}
spec:
  replicas: 2
  selector:
    matchLabels: {app: payments-api}
  strategy:
    rollingUpdate: {maxSurge: 1, maxUnavailable: 0}
  template:
    metadata:
      labels: {app: payments-api, team: payments}
    spec:
      serviceAccountName: payments-api
      securityContext:
        runAsNonRoot: true
        seccompProfile: {type: RuntimeDefault}
      containers:
        - name: app
          image: quay.io/nginx/nginx-unprivileged:1.31.10-alpine
          ports:
            - containerPort: 8080
          resources:
            requests: {cpu: 50m, memory: 64Mi}
            limits: {cpu: 200m, memory: 128Mi}
          readinessProbe:
            httpGet: {path: /, port: 8080}
            periodSeconds: 5
          livenessProbe:
            httpGet: {path: /, port: 8080}
            initialDelaySeconds: 10
          securityContext:
            allowPrivilegeEscalation: false
            capabilities: {drop: [ALL]}
---
apiVersion: v1
kind: Service
metadata:
  name: payments-api
  namespace: payments
spec:
  selector: {app: payments-api}
  ports:
    - port: 80
      targetPort: 8080
---
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: payments-api
  namespace: payments
spec:
  minAvailable: 1
  selector:
    matchLabels: {app: payments-api}
EOF
wc -l manual/payments-api.yaml
grep -c '^kind:' manual/payments-api.yaml"""
step("Before the platform: Priya writes the YAML by hand",
     "With the approvals done, write everything a developer must know to deploy <b>one</b> small service safely on raw Kubernetes, and count it.",
     ["Slides 7–8", "~6 min"],
     [("cmd", "Create the manual manifest", manual)],
     why=["This is a <b>correct, production-minded</b> manifest — non-root user, dropped capabilities, probes, resource limits, a disruption budget. It is not a bad example.",
          "It is also <b>5 Kubernetes objects and 73 lines</b> that Priya must write, review and keep in sync. Each field is a decision she can get wrong.",
          "This is <b>cognitive load</b> (Module 2): knowledge required that has nothing to do with payments logic."],
     check="The file has the line count printed above and <b>5</b> objects (<code>kind:</code> lines).",
     story="<b>Monday 11:30.</b> A wiki page from 2022 says <i>“copy another team's YAML.”</i> Priya copies one. It runs as root, has no limits, and uses a deprecated API. She spends the morning fixing it. This is what the file looks like when it is finally right.")

step("Deploy it and time it",
     "Apply the manual manifest, wait for the rollout, and measure how long the cluster takes (the people time is separate).",
     ["Slide 9", "~3 min"],
     [("cmd", "Terminal", """start=$(date +%s)
kubectl apply -f manual/payments-api.yaml
kubectl -n payments rollout status deploy/payments-api --timeout=120s
echo "cluster time: $(( $(date +%s) - start ))s"
kubectl -n payments get deploy,svc,pdb,pods"""),
      ],
     why=["<code>apply</code> returns instantly — Kubernetes is <b>declarative</b>: it records what you want and controllers converge.",
          "<code>rollout status</code> waits for both replicas to pass readiness. With <code>maxUnavailable: 0</code> old pods are never removed before new ones are ready.",
          "The <b>machine</b> part takes seconds. The <b>human</b> part — knowing what to write — took Priya a morning. That asymmetry is what platform engineering attacks.",
          "<b>Why <code>kubectl apply</code> and not GitOps?</b> To keep every step visible while you learn. Many organisations deliver the same YAML through <b>GitOps</b>: it is committed to Git and a controller such as Argo CD applies it. That changes <i>who runs the apply</i>, not <i>who has to write the YAML</i>, so Priya's problem is the same either way. Module 8 adds GitOps on top of this cluster."],
     check="<code>payments-api</code> shows <b>2/2</b> ready and two pods are <code>Running</code>.")

# ---- 6 golden path: a Helm chart
chart = """mkdir -p golden/chart/templates
cat > golden/chart/Chart.yaml <<'EOF'
apiVersion: v2
name: fastbite-service
description: The Fastbite golden path for a small HTTP service
version: 0.1.0
EOF
cat > golden/chart/values.yaml <<'EOF'
# The four things a developer supplies. Everything else is decided by the platform team.
name: my-service
team: my-team
image: example/image:1.0
port: 8080
EOF
cat > golden/chart/templates/serviceaccount.yaml <<'EOF'
apiVersion: v1
kind: ServiceAccount
metadata: {name: {{ .Values.name }}, namespace: {{ .Release.Namespace }}}
automountServiceAccountToken: false
EOF
cat > golden/chart/templates/deployment.yaml <<'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ .Values.name }}
  namespace: {{ .Release.Namespace }}
  labels: {app: {{ .Values.name }}, team: {{ .Values.team }}}
spec:
  replicas: 2
  selector: {matchLabels: {app: {{ .Values.name }}}}
  strategy: {rollingUpdate: {maxSurge: 1, maxUnavailable: 0}}
  template:
    metadata: {labels: {app: {{ .Values.name }}, team: {{ .Values.team }}}}
    spec:
      serviceAccountName: {{ .Values.name }}
      securityContext: {runAsNonRoot: true, seccompProfile: {type: RuntimeDefault}}
      containers:
        - name: app
          image: {{ .Values.image }}
          ports: [{containerPort: {{ .Values.port }}}]
          resources: {requests: {cpu: 50m, memory: 64Mi}, limits: {cpu: 200m, memory: 128Mi}}
          readinessProbe: {httpGet: {path: /, port: {{ .Values.port }}}, periodSeconds: 5}
          livenessProbe: {httpGet: {path: /, port: {{ .Values.port }}}, initialDelaySeconds: 10}
          securityContext: {allowPrivilegeEscalation: false, capabilities: {drop: [ALL]}}
EOF
cat > golden/chart/templates/service.yaml <<'EOF'
apiVersion: v1
kind: Service
metadata: {name: {{ .Values.name }}, namespace: {{ .Release.Namespace }}}
spec:
  selector: {app: {{ .Values.name }}}
  ports: [{port: 80, targetPort: {{ .Values.port }}}]
EOF
cat > golden/chart/templates/pdb.yaml <<'EOF'
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata: {name: {{ .Values.name }}, namespace: {{ .Release.Namespace }}}
spec:
  minAvailable: 1
  selector: {matchLabels: {app: {{ .Values.name }}}}
EOF
cat > golden/deploy.sh <<'EOF'
#!/usr/bin/env bash
# usage: deploy.sh <name> <team> <image> <port>
set -euo pipefail
NAME=$1 TEAM=$2 IMAGE=$3 PORT=$4
# The team's namespace belongs to the platform: it is created with the guardrail label.
kubectl apply -f - <<NS
apiVersion: v1
kind: Namespace
metadata:
  name: $TEAM
  labels: {team: $TEAM, pod-security.kubernetes.io/enforce: restricted}
NS
helm upgrade --install "$NAME" "$(dirname "$0")/chart" --namespace "$TEAM" \\
  --set name="$NAME" --set team="$TEAM" --set image="$IMAGE" --set port="$PORT" \\
  --wait --timeout 120s
EOF
chmod +x golden/deploy.sh
helm lint golden/chart
cat golden/chart/values.yaml | grep -v '^#'
wc -l golden/chart/templates/*.yaml golden/deploy.sh | tail -6"""
step("After the platform: the first golden path, a Helm chart",
     "Capture the same decisions <b>once</b>, in a Helm chart, so a developer supplies only four values.",
     ["Slides 10–13", "~8 min"],
     [("cmd", "Create the chart and the command that uses it", chart, {"max_lines": 24}),
      ("cmd", "Deploy a brand-new service with four inputs", "./golden/deploy.sh menu-api catalog " + APP_IMG + " 8080\nkubectl -n catalog get deploy,svc,pdb,pods", {"max_lines": 30})],
     why=["<b>What is the 'template' here?</b> A <b>Helm chart</b>. It is Priya's 73 lines of YAML with the parts that change turned into <code>{{ .Values.name }}</code>-style placeholders, plus a <code>values.yaml</code> that lists the four things a developer may set. The platform team owns the chart, in one place.",
          "<b>What are the four inputs?</b> <code>name</code>, <code>team</code>, <code>image</code> and <code>port</code>. The security settings, limits, probes and rollout rules are <i>inside</i> the chart, so the developer cannot forget them.",
          "<b>What does <code>deploy.sh</code> do?</b> It creates the team's namespace with the Pod Security label (the platform's job), then runs <code>helm upgrade --install</code>. Module 3 turns that namespace step into proper team onboarding, and Module 6 puts a Backstage form in front of the same chart.",
          "<b>Why Helm?</b> It is what most teams already use for packaging, and you know it from DevOps. Kustomize, or a Backstage template that generates manifests, are other ways to package the same idea. The lesson is not the tool: it is <b>deciding once, reviewing once, and fixing once</b>.",
          "<b>What about GitOps?</b> Helm here installs straight into the cluster so you can see every step. In many companies the chart's output is committed to Git and Argo CD applies it. That changes who applies the YAML, not who has to write it. Module 8 builds that.",
          "This is a <b>golden path</b>: the easiest route is also the safe route. It is not a gate: Priya can still write raw YAML when she needs to."],
     check="<code>helm lint</code> reports <b>0 chart(s) failed</b>, and <code>menu-api</code> in namespace <code>catalog</code> is <b>2/2</b> with the same security settings as <code>payments-api</code>, without Priya writing them.",
     story="<b>Tuesday 09:30.</b> Marco on the platform team sees Priya's struggle. “Give me an hour.” He turns her YAML into a Helm chart and hands her one command. Her colleague Sam, on the catalog team, deploys <code>menu-api</code> with it in under a minute.")

# ---- 7 verify via port-forward
step("Prove both services work",
     "Call each service through the cluster to show the golden-path service behaves like the hand-written one.",
     ["Slide 12", "~3 min"],
     [("cmd", "Terminal", """for t in payments/payments-api catalog/menu-api; do
  ns=${t%/*}; svc=${t#*/}
  kubectl -n $ns port-forward svc/$svc 8081:80 >/dev/null 2>&1 &
  pf=$!; sleep 3
  printf '%-22s ' "$svc"; curl -s -o /dev/null -w 'HTTP %{http_code}\\n' localhost:8081/
  kill $pf; wait $pf 2>/dev/null
done
echo '--- security settings, side by side ---'
for t in payments/payments-api catalog/menu-api; do
  ns=${t%/*}; svc=${t#*/}
  printf '%-14s runAsNonRoot=%s  drop=%s\\n' "$svc" \\
    "$(kubectl -n $ns get deploy $svc -o jsonpath='{.spec.template.spec.securityContext.runAsNonRoot}')" \\
    "$(kubectl -n $ns get deploy $svc -o jsonpath='{.spec.template.spec.containers[0].securityContext.capabilities.drop}')"
done""")],
     why=["<code>kubectl port-forward</code> tunnels a local port to a Service through the API server — a quick way to test without an Ingress (Module 7 adds one).",
          "Same HTTP 200, same hardening. Consistency is the platform's product."],
     check="Both services print <b>HTTP 200</b> and both show <code>runAsNonRoot=true</code>.")

# ---- 7b guardrail
step("Guardrails: the platform rejects an unsafe pod",
     "Try to start a pod that breaks the rules — the namespace the platform created refuses it, with no human reviewer involved.",
     ["Slide 12", "~3 min"],
     [("cmd", "Terminal", """kubectl -n catalog run root-test --image=quay.io/nginx/nginx-unprivileged:1.31.10-alpine --restart=Never
echo "exit code: $?"
kubectl -n catalog get pods -l run=root-test --no-headers | wc -l | sed 's/^/root-test pods created: /'""", {"allow_fail": True})],
     why=["The platform's <code>deploy.sh</code> labelled the namespace <code>pod-security.kubernetes.io/enforce: restricted</code>. That turns on the built-in <b>Pod Security Admission</b> controller for it.",
          "<code>kubectl run</code> sends a bare pod: no <code>runAsNonRoot</code>, no seccomp profile, no dropped capabilities. The API server rejects it at <b>admission</b>, before anything is scheduled, and lists every violated rule.",
          "The golden path's own pods pass, because the chart sets exactly those fields. This is a <b>guardrail, not a gate</b>: the safe path is the easy path, and the unsafe path fails fast with a clear message.",
          "We use <code>restricted</code>, the strictest standard profile, because Priya's manifest already meets it. <code>baseline</code> would have let an unsafe pod through."],
     check="The output contains <b>forbidden: violates PodSecurity \"restricted:latest\"</b> and <b>root-test pods created: 0</b>.",
     story="<b>Wednesday 14:00.</b> Priya tests a quick debug pod in the catalog namespace. It is rejected in milliseconds, with the exact fields to fix. No ticket, no reviewer, no waiting.")

# ---- 8 measure & record
step("Measure the difference and record a baseline",
     "Turn the comparison into numbers and save them in the cluster. Module 2 builds on this baseline.",
     ["Slides 17–18", "~4 min"],
     [("cmd", "Terminal", """manual_lines=$(wc -l < manual/payments-api.yaml)
golden_inputs=4
manual_objs=$(grep -c '^kind:' manual/payments-api.yaml)
kubectl create namespace platform-system
kubectl -n platform-system create configmap platform-baseline \\
  --from-literal=manual_yaml_lines=$manual_lines \\
  --from-literal=manual_k8s_objects=$manual_objs \\
  --from-literal=golden_path_inputs=$golden_inputs \\
  --from-literal=measured_on="$(date -u +%F)"
kubectl -n platform-system get cm platform-baseline -o jsonpath='{.data}' ; echo
echo
awk -v m=$manual_lines -v g=$golden_inputs 'BEGIN{printf "Developer-facing surface: %d lines  ->  %d values  (%.0f%% less)\\n", m, g, (1-g/m)*100}'
echo "Ticket trail (example data from tickets.csv): $(awk -F, 'NR>1{n++; w+=$4} END{print n" tickets, about "w" days of waiting"}' tickets.csv)" """)],
     why=["A <code>ConfigMap</code> is a handy place to keep small facts. Module 2 reads this baseline to compute a DevEx score; Module 11 charts it.",
          "<b>You cannot improve what you do not measure</b> — the first rule of platform-as-a-product."],
     check="The ConfigMap prints the line count, object count and <code>golden_path_inputs: 4</code>.")

meta = ["Level: beginner", "~45 min", "Runs on: kind (local)", "Needs: Docker"]
mod = dict(
    title="Module 1 Lab — The Platform Engineering Mindset",
    eyebrow="Platform Engineering & DevEx · Module 1",
    intro="Feel the problem before building the solution. You deploy a service the hard way, then collect the same decisions into a first <b>golden path</b> as a Helm chart, and measure the difference.",
    meta=meta,
    story="<p>Priya is a new developer at <b>Fastbite</b>, a 40-developer food-delivery startup. Over this course she will go from “it took me 11 days to deploy” to a self-service platform where a new service is live in minutes. You will build every piece of that platform. This lab is Monday and Tuesday of her first week.</p>"
          "<p>Everything runs on a local <b>kind</b> cluster named <code>fastbite-platform</code>. Keep it — every later module builds on it.</p>",
    steps=steps,
    cleanup="<p><b>Keep the cluster</b> — Module 2 uses it. To remove everything later:</p><div class=\"code\"><div class=\"code-bar\"><span>Terminal</span><button class=\"copy\" type=\"button\">Copy</button></div><pre><code>kind delete cluster --name fastbite-platform</code></pre></div>",
    summary="<ul class=\"rules\"><li>A working <b>platform cluster</b> from a config file (<code>kind-cluster.yaml</code>).</li><li>The <b>ticket trail</b> a new developer faces (7 tickets, example data), and a <b>manual deployment</b> that shows the cognitive load of raw Kubernetes.</li><li>Your first <b>golden path</b>: a Helm chart, 73 lines → 4 inputs.</li><li>A recorded <b>baseline</b> (<code>platform-baseline</code> ConfigMap) for Module 2.</li></ul>",
)
(MOD / "demo.html").write_text(lab_page(mod))
# keep the artifacts students create, for the repo
print("lab built:", len(steps), "steps")
