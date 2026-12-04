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
     ["Slide 12", "~3 min"],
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
     ["Slides 13–14", "~4 min"],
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
     ["Slide 14", "~3 min"],
     [("cmd", "Terminal", "kubectl wait --for=condition=Ready node --all --timeout=120s\nkubectl config current-context\nkubectl get nodes -o wide --show-labels | cut -c1-170\nkubectl get pods -A")],
     why=["<code>kubectl wait</code> blocks until both nodes are <code>Ready</code> — a freshly joined worker can take a few seconds. Two nodes, both <code>Ready</code>. The control plane runs <code>kube-apiserver</code>, <code>etcd</code>, scheduler and controller-manager as pods in <code>kube-system</code>.",
          "There are <b>no application pods</b> and no namespaces for teams yet. Everything above that line is what a platform team builds."],
     check="You can name the 2 nodes and see pods only in <code>kube-system</code> and <code>local-path-storage</code>.")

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
step("Before the platform: Priya deploys by hand",
     "Write everything a developer must know to deploy <b>one</b> small service safely on raw Kubernetes — and count it.",
     ["Slides 6–8", "~6 min"],
     [("cmd", "Create the manual manifest", manual)],
     why=["This is a <b>correct, production-minded</b> manifest — non-root user, dropped capabilities, probes, resource limits, a disruption budget. It is not a bad example.",
          "It is also <b>5 Kubernetes objects and 73 lines</b> that Priya must write, review and keep in sync. Each field is a decision she can get wrong.",
          "This is <b>cognitive load</b> (Module 2): knowledge required that has nothing to do with payments logic."],
     check="The file has the line count printed above and <b>5</b> objects (<code>kind:</code> lines).",
     story="<b>Monday 11:30.</b> A wiki page from 2022 says <i>“copy another team's YAML.”</i> Priya copies one. It runs as root, has no limits, and uses a deprecated API. She spends the morning fixing it. This is what the file looks like when it is finally right.")

step("Deploy it and time it",
     "Apply the manual manifest, wait for the rollout, and measure how long the cluster takes (the people time is separate).",
     ["Slide 8", "~3 min"],
     [("cmd", "Terminal", """start=$(date +%s)
kubectl apply -f manual/payments-api.yaml
kubectl -n payments rollout status deploy/payments-api --timeout=120s
echo "cluster time: $(( $(date +%s) - start ))s"
kubectl -n payments get deploy,svc,pdb,pods"""),
      ],
     why=["<code>apply</code> returns instantly — Kubernetes is <b>declarative</b>: it records what you want and controllers converge.",
          "<code>rollout status</code> waits for both replicas to pass readiness. With <code>maxUnavailable: 0</code> old pods are never removed before new ones are ready.",
          "The <b>machine</b> part takes seconds. The <b>human</b> part — knowing what to write — took Priya a morning. That asymmetry is what platform engineering attacks."],
     check="<code>payments-api</code> shows <b>2/2</b> ready and two pods are <code>Running</code>.")

# ---- 6 golden path teaser
tmpl = """mkdir -p golden && cat > golden/app.tmpl.yaml <<'EOF'
apiVersion: v1
kind: Namespace
metadata:
  name: ${TEAM}
  labels: {team: ${TEAM}, pod-security.kubernetes.io/enforce: restricted}
---
apiVersion: v1
kind: ServiceAccount
metadata: {name: ${NAME}, namespace: ${TEAM}}
automountServiceAccountToken: false
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ${NAME}
  namespace: ${TEAM}
  labels: {app: ${NAME}, team: ${TEAM}}
spec:
  replicas: 2
  selector: {matchLabels: {app: ${NAME}}}
  strategy: {rollingUpdate: {maxSurge: 1, maxUnavailable: 0}}
  template:
    metadata: {labels: {app: ${NAME}, team: ${TEAM}}}
    spec:
      serviceAccountName: ${NAME}
      securityContext: {runAsNonRoot: true, seccompProfile: {type: RuntimeDefault}}
      containers:
        - name: app
          image: ${IMAGE}
          ports: [{containerPort: ${PORT}}]
          resources: {requests: {cpu: 50m, memory: 64Mi}, limits: {cpu: 200m, memory: 128Mi}}
          readinessProbe: {httpGet: {path: /, port: ${PORT}}, periodSeconds: 5}
          livenessProbe: {httpGet: {path: /, port: ${PORT}}, initialDelaySeconds: 10}
          securityContext: {allowPrivilegeEscalation: false, capabilities: {drop: [ALL]}}
---
apiVersion: v1
kind: Service
metadata: {name: ${NAME}, namespace: ${TEAM}}
spec:
  selector: {app: ${NAME}}
  ports: [{port: 80, targetPort: ${PORT}}]
---
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata: {name: ${NAME}, namespace: ${TEAM}}
spec:
  minAvailable: 1
  selector: {matchLabels: {app: ${NAME}}}
EOF
cat > golden/deploy.sh <<'EOF'
#!/usr/bin/env bash
# usage: deploy.sh <name> <team> <image> <port>
set -euo pipefail
export NAME=$1 TEAM=$2 IMAGE=$3 PORT=$4
envsubst < "$(dirname "$0")/app.tmpl.yaml" | kubectl apply -f -
kubectl -n "$TEAM" rollout status "deploy/$NAME" --timeout=120s
EOF
chmod +x golden/deploy.sh
wc -l golden/app.tmpl.yaml golden/deploy.sh"""
step("After the platform: the first golden path",
     "Capture the same decisions <b>once</b>, in a template, so a developer supplies only four values.",
     ["Slides 9–10", "~6 min"],
     [("cmd", "Create the golden-path template and script", tmpl),
      ("cmd", "Deploy a brand-new service with four inputs", "./golden/deploy.sh menu-api catalog quay.io/nginx/nginx-unprivileged:1.31.10-alpine 8080\nkubectl -n catalog get deploy,svc,pdb,pods", {"max_lines": 25})],
     why=["The 73 lines of decisions now live in <b>one reviewed template</b> owned by the platform team. Security fixes happen there, once, for everyone.",
          "The developer's interface shrank from 73 lines to <b>4 values</b>: <code>NAME TEAM IMAGE PORT</code>.",
          "This is a <b>golden path</b>: the easiest route is also the safe route. It is not a gate — Priya can still write raw YAML when she needs to.",
          "In Module 6 this shell script becomes a Backstage software template with a UI."],
     check="<code>menu-api</code> in namespace <code>catalog</code> is <b>2/2</b> and has the same security settings as <code>payments-api</code> — without Priya writing them.",
     story="<b>Tuesday 09:30.</b> Marco on the platform team sees Priya's struggle. “Give me an hour.” He turns her YAML into a template and hands her a script. Her colleague Sam, on the catalog team, deploys <code>menu-api</code> with it in under a minute.")

# ---- 7 verify via port-forward
step("Prove both services work",
     "Call each service through the cluster to show the golden-path service behaves like the hand-written one.",
     ["Slide 10", "~3 min"],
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
     "Try to start a pod that breaks the rules — the namespace the template created refuses it, with no human reviewer involved.",
     ["Slide 10", "~3 min"],
     [("cmd", "Terminal", """kubectl -n catalog run root-test --image=quay.io/nginx/nginx-unprivileged:1.31.10-alpine --restart=Never
echo "exit code: $?"
kubectl -n catalog get pods -l run=root-test --no-headers | wc -l | sed 's/^/root-test pods created: /'""", {"allow_fail": True})],
     why=["The template labelled the namespace <code>pod-security.kubernetes.io/enforce: restricted</code>. That turns on the built-in <b>Pod Security Admission</b> controller for it.",
          "<code>kubectl run</code> sends a bare pod: no <code>runAsNonRoot</code>, no seccomp profile, no dropped capabilities. The API server rejects it at <b>admission</b>, before anything is scheduled, and lists every violated rule.",
          "The golden path's own pods pass, because the template sets exactly those fields. This is a <b>guardrail, not a gate</b>: the safe path is the easy path, and the unsafe path fails fast with a clear message.",
          "We use <code>restricted</code>, the strictest standard profile, because Priya's manifest already meets it. <code>baseline</code> would have let an unsafe pod through."],
     check="The output contains <b>forbidden: violates PodSecurity \"restricted:latest\"</b> and <b>root-test pods created: 0</b>.",
     story="<b>Wednesday 14:00.</b> Priya tests a quick debug pod in the catalog namespace. It is rejected in milliseconds, with the exact fields to fix. No ticket, no reviewer, no waiting.")

# ---- 8 measure & record
step("Measure the difference and record a baseline",
     "Turn the comparison into numbers and save them in the cluster. Module 2 builds on this baseline.",
     ["Slides 15–16", "~4 min"],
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
awk -v m=$manual_lines -v g=$golden_inputs 'BEGIN{printf "Developer-facing surface: %d lines  ->  %d values  (%.0f%% less)\\n", m, g, (1-g/m)*100}'""")],
     why=["A <code>ConfigMap</code> is a handy place to keep small facts. Module 2 reads this baseline to compute a DevEx score; Module 11 charts it.",
          "<b>You cannot improve what you do not measure</b> — the first rule of platform-as-a-product."],
     check="The ConfigMap prints the line count, object count and <code>golden_path_inputs: 4</code>.")

meta = ["Level: beginner", "~45 min", "Runs on: kind (local)", "Needs: Docker"]
mod = dict(
    title="Module 1 Lab — The Platform Engineering Mindset",
    eyebrow="Platform Engineering & DevEx · Module 1",
    intro="Feel the problem before building the solution. You deploy a service the hard way, then collect the same decisions into a first <b>golden path</b>, and measure the difference.",
    meta=meta,
    story="<p>Priya is a new developer at <b>Fastbite</b>, a 40-developer food-delivery startup. Over this course she will go from “it took me 11 days to deploy” to a self-service platform where a new service is live in minutes. You will build every piece of that platform. This lab is Monday and Tuesday of her first week.</p>"
          "<p>Everything runs on a local <b>kind</b> cluster named <code>fastbite-platform</code>. Keep it — every later module builds on it.</p>",
    steps=steps,
    cleanup="<p><b>Keep the cluster</b> — Module 2 uses it. To remove everything later:</p><div class=\"code\"><div class=\"code-bar\"><span>Terminal</span><button class=\"copy\" type=\"button\">Copy</button></div><pre><code>kind delete cluster --name fastbite-platform</code></pre></div>",
    summary="<ul class=\"rules\"><li>A working <b>platform cluster</b> from a config file (<code>kind-cluster.yaml</code>).</li><li>A <b>manual deployment</b> that shows the real cognitive load of raw Kubernetes.</li><li>Your first <b>golden path</b>: template + script, 73 lines → 4 inputs.</li><li>A recorded <b>baseline</b> (<code>platform-baseline</code> ConfigMap) for Module 2.</li></ul>",
)
(MOD / "demo.html").write_text(lab_page(mod))
# keep the artifacts students create, for the repo
print("lab built:", len(steps), "steps")
