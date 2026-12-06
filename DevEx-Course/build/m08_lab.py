import sys, os, pathlib, shutil, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from common import *
import sandbox_prep as sp

VERS = check_versions()
MOD = ROOT / "Module08-GitOps-Progressive-Delivery"
(MOD / "img").mkdir(parents=True, exist_ok=True)
FILES = pathlib.Path(__file__).parent / "m08_files"
WORK = pathlib.Path(tempfile.mkdtemp(prefix="m08-"))
os.environ["PE_REWRITE"] = "5001:5000 registry:3=5001:5000 mirror.gcr.io/library/registry:3"

def heredoc(path, src, mode=None):
    body = f"mkdir -p {pathlib.Path(path).parent}\ncat > {path} <<'EOF'\n{(FILES / src).read_text().rstrip()}\nEOF"
    return body + (f"\nchmod +x {path}" if mode else "")

# ---- sandbox-only preparation: nodes have no internet, so copy images in from the host (see SANDBOX-NOTES.md)
for img in ("quay.io/argoproj/argocd:v3.6.4", VERS["redis_image"], "quay.io/argoproj/argo-rollouts:v1.10.2"):
    sp.pull(img); sp.load_into_nodes(img)
# ---- recreate what Module 7 left behind: arch-lab inventory, the registry, and the node registry mapping
shutil.copytree(ROOT / "Module03-Platform-Architecture" / "arch-lab", WORK / "arch-lab")
run("""sed -i 's/^data,\\(.*\\),planned$/data,\\1,built/; s/^portal,\\(.*\\),planned$/portal,\\1,built/; s/^build_test,\\(.*\\),planned$/build_test,\\1,built/; s/^artifact_storage,\\(.*\\),planned$/artifact_storage,\\1,built/' arch-lab/capabilities.csv
docker rm -f kind-registry > /dev/null 2>&1 || true
docker run -d --restart=always --name kind-registry --network kind -p 127.0.0.1:5001:5000 registry:3 > /dev/null
for node in $(kind get nodes --name fastbite-platform); do
  docker exec $node mkdir -p /etc/containerd/certs.d/localhost:5001
  printf '[host."http://kind-registry:5000"]\\n' | docker exec -i $node tee /etc/containerd/certs.d/localhost:5001/hosts.toml > /dev/null
done
sleep 2""", WORK)
L = Lab(WORK / "gitops-lab")
pre = run("kubectl -n checkout get database cart-db -o name; curl -s localhost:5001/v2/; git --version", WORK, allow_fail=True)
if "cart-db" not in pre or "{}" not in pre:
    raise SystemExit("Earlier-module state missing:\n" + pre)
PW = lambda: run("kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath='{.data.password}' | base64 -d", WORK)

# ------------------------------------------------------------------ 1
L.step("Check what Modules 3, 4 and 7 left behind",
       "Confirm the registry, the team namespace and how much of its quota is already in use.",
       ["Slide 3", "~4 min"],
       [("Terminal", """curl -s localhost:5001/v2/ && echo " <- registry answers"
kubectl -n checkout get deploy
kubectl -n checkout describe resourcequota checkout-quota | grep -E "limits.cpu|requests.cpu"
git --version""", {"from_parent": False}),
        ("Create this module's lab folder", 'mkdir -p gitops-lab && cd gitops-lab && echo "now in: $(basename "$PWD")"', {"from_parent": True})],
       why=["Module 7's registry is still running, and <code>checkout</code> still runs <code>cart-api</code> and <code>cart-db</code>.",
            "Look at the quota: <b>650m of 1 CPU</b> in limits is already used. Everything this module deploys must fit in the other 350m. A canary release briefly runs <i>extra</i> pods, so the quota matters.",
            "You also need <b>Git</b>. It is the heart of this module."],
       check="The registry answers, <code>cart-api</code> and <code>cart-db</code> are listed, and the quota shows <code>650m</code> used for limits.",
       story="<b>Thursday 09:00.</b> Last week Priya's service reached the cluster because she ran <code>deploy.sh</code>. Today she is on leave, and a customer-facing fix still has to ship. Marco wants shipping to <b>not depend on anyone being at a keyboard</b>.",
       folder="folder that holds portal-lab/ and arch-lab/")

# ------------------------------------------------------------------ 2
L.step("Install Argo CD with Helm 4",
       "Put a GitOps controller in the cluster.",
       ["Slides 5–6", "~5 min"],
       [("Install", """helm install argocd oci://ghcr.io/argoproj/argo-helm/argo-cd --version 10.20.4 \\
  --namespace argocd --create-namespace \\
  --set dex.enabled=false --set notifications.enabled=false \\
  --set-string 'configs.cm.timeout\\.reconciliation=15s' \\
  --set-string 'configs.cm.timeout\\.reconciliation\\.jitter=2s' \\
  --set-string 'configs.params.server\\.insecure=true' \\
  --wait --timeout 4m 2>&1 | grep -E "^(NAME|NAMESPACE|STATUS|REVISION|CHART)" """, {"max_lines": 6, "timeout": 300, "from_parent": False}),
        ("Check", "kubectl -n argocd get pods && helm list -n argocd -o json | python3 -c \"import json,sys; d=json.load(sys.stdin)[0]; print('chart', d['chart'], '| app', d['app_version'])\"", {"max_lines": 10})],
       why=["<b>Argo CD</b> runs <i>inside</i> the cluster and keeps it equal to what is in Git. Chart <code>10.20.4</code> installs Argo CD <b>v3.6.4</b>; the second command prints both so you can check.",
            "<code>timeout.reconciliation=15s</code> makes Argo CD look at Git every 15 seconds (the default is 3 minutes) so the lab is quick. The jitter spreads checks out so many apps do not all hit Git at once; we cut it to 2 s.",
            "<code>server.insecure</code> serves the web UI over plain HTTP, which is fine for a lab reached only through a local port-forward.",
            "Dex (single sign-on) and notifications are switched off to keep the install small; This course does not build single sign-on."],
       check="Five or six Argo CD pods are <b>Running</b>, and the chart line shows <code>argo-cd-10.20.4</code> with app <code>v3.6.4</code>.")

# ------------------------------------------------------------------ 3
L.step("Install Argo Rollouts",
       "Add the controller that performs gradual releases.",
       ["Slide 11", "~3 min"],
       [("Install", """helm install argo-rollouts oci://ghcr.io/argoproj/argo-helm/argo-rollouts --version 2.43.12 \\
  --namespace argo-rollouts --create-namespace --wait --timeout 3m 2>&1 | grep -E "^(NAME|NAMESPACE|STATUS)" """, {"max_lines": 4, "timeout": 250, "from_parent": False}),
        ("Check", "kubectl -n argo-rollouts get pods; kubectl get crd | grep -E 'rollouts|analysis' | awk '{print $1}'", {"max_lines": 10})],
       why=["<b>Argo Rollouts</b> (v1.10.2 from chart 2.43.12) adds a <code>Rollout</code> kind that works like a Deployment but releases <b>in steps</b>, can measure each step, and <b>rolls back by itself</b> when a measurement fails. It also adds <code>AnalysisTemplate</code>, the description of what to measure.",
            "Why install it now, before you need it: a <b>Rollout</b> manifest can only be applied once its kind exists. Order matters in GitOps, as you will see."],
       check="The controller pods are Running, and the CRD list includes <code>rollouts.argoproj.io</code> and <code>analysistemplates.argoproj.io</code>.")

# ------------------------------------------------------------------ 4
GITSRV = r'''git init -q --bare -b main gitserver/fastbite-config.git
git init -q -b main config
cd config
printf '# Fastbite configuration\\n\\nWhat should run in the cluster. Argo CD keeps the cluster equal to this repository.\\n' > README.md
git add README.md
git -c user.name=marco -c user.email=marco@fastbite.example commit -qm "Start the configuration repository"
git remote add origin ../gitserver/fastbite-config.git
git push -q origin main
cd ..
git ls-remote gitserver/fastbite-config.git'''
DAEMON = r'''setsid nohup git daemon --reuseaddr --listen=0.0.0.0 --port=9418 --base-path=$PWD/gitserver --export-all $PWD/gitserver > git-daemon.log 2>&1 < /dev/null &
sleep 2
git ls-remote git://127.0.0.1/fastbite-config.git'''
SERVICE = r'''GW=$(docker network inspect kind --format '{{(index .IPAM.Config 0).Gateway}}')
echo "the cluster reaches this machine at $GW"
kubectl apply -f - <<EOF
apiVersion: v1
kind: Service
metadata: {name: gitserver, namespace: argocd}
spec: {ports: [{port: 9418}]}
---
apiVersion: discovery.k8s.io/v1
kind: EndpointSlice
metadata:
  name: gitserver
  namespace: argocd
  labels: {kubernetes.io/service-name: gitserver}
addressType: IPv4
ports: [{port: 9418, protocol: TCP}]
endpoints: [{addresses: ["$GW"]}]
EOF
sleep 3
kubectl -n argocd exec deploy/argocd-repo-server -c repo-server -- git ls-remote git://gitserver.argocd.svc:9418/fastbite-config.git'''
L.step("Make a Git repository for the cluster's desired state",
       "Create the configuration repository, serve it, and prove the cluster can read it.",
       ["Slides 4, 7", "~7 min"],
       [("Create the repository and a working copy", GITSRV, {"max_lines": 6}),
        ("Serve it with git daemon", DAEMON, {"max_lines": 3}),
        ("Give the cluster a stable name for it, then test from inside", SERVICE, {"max_lines": 8})],
       why=["<b>GitOps in one sentence:</b> the desired state of the cluster lives in Git, and software inside the cluster makes reality match it. Nobody runs <code>kubectl apply</code> to release.",
            "We use a <b>bare</b> repository (the shared copy) and a <b>clone</b> called <code>config</code> (your working copy). A real company would host the shared copy on GitHub, GitLab or Gitea; the course has no Git host, so <code>git daemon</code> serves it read-only from your machine.",
            "Argo CD only needs to <b>read</b>. The daemon is read-only by default, so even a compromised cluster cannot change your repository. You push from your clone directly.",
            "The Service and EndpointSlice give your machine a cluster-internal name, <code>gitserver.argocd.svc</code>. <code>docker network inspect</code> finds your machine's address on the kind network. (On Docker Desktop, use <code>host.docker.internal</code> instead.)",
            "The last command runs <b>inside Argo CD's own pod</b>, so you know the cluster can reach it before you ask Argo CD to."],
       check="The final <code>git ls-remote</code> prints a commit hash for <code>HEAD</code> and <code>refs/heads/main</code> from <b>inside</b> the cluster.",
       story="<b>Thursday 09:30.</b> Marco creates one repository that will describe what should run, and nothing else.",
       folder="gitops-lab/")

# ------------------------------------------------------------------ 5
L.step("Build three versions of the service",
       "Make v1, v2 and a deliberately broken v3, and record their digests.",
       ["Slide 8", "~6 min"],
       [("Write the build script", heredoc("app/build.sh", "build.sh", mode=True)),
        ("Build and push three versions", """cd app
./build.sh v1
./build.sh v2
./build.sh v3 broken
cd ..
curl -s localhost:5001/v2/eta-api/tags/list; echo""", {"max_lines": 8, "timeout": 300})],
       why=["Module 7's pipeline builds these in real life. Here a short script does the same by hand so you control what each version contains.",
            "Every version serves a page that names its version, and answers <code>/eta</code>. <b>v1 and v2 answer correctly. v3 answers HTTP 503 on <code>/eta</code></b>, while its home page still looks fine. That is the kind of fault a home-page smoke test (Module 7) does not catch.",
            "Each digest is saved in <code>digests.txt</code>. Releases will point at digests, never at tags."],
       check="Three lines print, one per version, each with an <code>@sha256:</code> digest, and the registry lists tags <code>v1</code>, <code>v2</code>, <code>v3</code>.")

# ------------------------------------------------------------------ 6
V1FILES = r'''mkdir -p config/apps/eta-api
cat > config/apps/eta-api/deployment.yaml <<'EOF'
apiVersion: v1
kind: ServiceAccount
metadata: {name: eta-api}
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: eta-api
  labels: {app: eta-api, team: checkout}
spec:
  replicas: 2
  selector:
    matchLabels: {app: eta-api}
  template:
    metadata:
      labels: {app: eta-api, team: checkout}
    spec:
      serviceAccountName: eta-api
      securityContext:
        runAsNonRoot: true
        seccompProfile: {type: RuntimeDefault}
      containers:
        - name: app
          image: eta-api
          ports: [{containerPort: 8080}]
          readinessProbe: {httpGet: {path: /, port: 8080}, periodSeconds: 5}
          livenessProbe: {httpGet: {path: /, port: 8080}, initialDelaySeconds: 10}
          resources:
            requests: {cpu: 25m, memory: 32Mi}
            limits: {cpu: 50m, memory: 64Mi}
          securityContext:
            allowPrivilegeEscalation: false
            capabilities: {drop: [ALL]}
---
apiVersion: v1
kind: Service
metadata: {name: eta-api}
spec:
  selector: {app: eta-api}
  ports: [{port: 80, targetPort: 8080}]
EOF
V1=$(awk '$1=="v1" {print $2}' digests.txt | sed 's/.*@//')
cat > config/apps/eta-api/kustomization.yaml <<EOF
resources: [deployment.yaml]
images:
  - name: eta-api
    newName: localhost:5001/eta-api
    digest: $V1
EOF
cd config
git add -A
git -c user.name=priya -c user.email=priya@fastbite.example commit -qm "Run eta-api v1"
git push -q origin main
git log --oneline'''
L.step("Describe what should run, in Git",
       "Write the desired state of <code>eta-api</code> version 1 and commit it. Nothing is deployed yet.",
       ["Slide 9", "~6 min"],
       [("Write the manifests and commit them", V1FILES, {"max_lines": 6})],
       why=["Two files: the <b>Deployment</b> (the same safe defaults as every golden-path service) and a <b>kustomization</b> that says which image to use. The Deployment only says <code>image: eta-api</code>. The kustomization turns that into <code>localhost:5001/eta-api@sha256:…</code>.",
            "<b>That one line is the release.</b> A release is now a commit that changes a digest. The history of Git is the history of what ran.",
            "Check the cluster: nothing changed. A commit does not deploy by itself until something is told to watch it. That comes next."],
       check="<code>git log</code> shows two commits, and <code>kubectl -n checkout get deploy</code> still lists only <code>cart-api</code> and <code>cart-db</code>.")

# ------------------------------------------------------------------ 7
BADAPP = r'''cat > payments-app.yaml <<'EOF'
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata: {name: sneaky, namespace: argocd}
spec:
  project: checkout
  source: {repoURL: 'git://gitserver.argocd.svc:9418/fastbite-config.git', targetRevision: main, path: apps/eta-api}
  destination: {server: 'https://kubernetes.default.svc', namespace: payments}
EOF
kubectl apply -f payments-app.yaml
sleep 8
kubectl -n argocd get app sneaky -o jsonpath='{.status.conditions[*].message}'; echo
kubectl -n argocd delete app sneaky | cut -c1-70'''
L.step("Tell Argo CD to watch it, inside a boundary",
       "Create a project for the checkout team, then an Application that deploys from the repository.",
       ["Slides 9–10", "~9 min"],
       [("Create the project and the application", r'''cat > eta-api-app.yaml <<'EOF'
apiVersion: argoproj.io/v1alpha1
kind: AppProject
metadata: {name: checkout, namespace: argocd}
spec:
  description: Everything the checkout team deploys
  sourceRepos: ['git://gitserver.argocd.svc:9418/*']
  destinations: [{namespace: checkout, server: 'https://kubernetes.default.svc'}]
  clusterResourceWhitelist: []
---
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata: {name: eta-api, namespace: argocd}
spec:
  project: checkout
  source: {repoURL: 'git://gitserver.argocd.svc:9418/fastbite-config.git', targetRevision: main, path: apps/eta-api}
  destination: {server: 'https://kubernetes.default.svc', namespace: checkout}
  syncPolicy: {automated: {prune: true, selfHeal: true}}
EOF
start=$SECONDS
kubectl apply -f eta-api-app.yaml
for i in $(seq 1 60); do
  s=$(kubectl -n argocd get app eta-api -o jsonpath='{.status.sync.status}/{.status.health.status}' 2>/dev/null)
  [ "$s" = "Synced/Healthy" ] && break; sleep 2
done
echo "$s after $((SECONDS-start)) s"
kubectl -n checkout get deploy eta-api
kubectl -n checkout get deploy eta-api -o jsonpath='{.spec.template.spec.containers[0].image}'; echo''', {"max_lines": 12, "timeout": 200}),
        ("Try to escape the boundary", BADAPP, {"allow_fail": True, "max_lines": 6})],
       why=["<b>Two objects.</b> The <b>AppProject</b> is the boundary: the checkout team may deploy only from this repository, only into the <code>checkout</code> namespace, and may not create cluster-wide objects. The <b>Application</b> is the link: this folder of this repository → this namespace.",
            "<code>automated</code> with <code>prune</code> and <code>selfHeal</code> means: apply new commits by itself, <b>delete</b> things that were removed from Git, and <b>undo</b> manual changes.",
            "Look at what you did <b>not</b> do: you never ran <code>kubectl apply</code> on the Deployment. Argo CD read Git and created it, and it is running, from the digest, in seconds.",
            "The second command tries to point an application at the <code>payments</code> namespace. <b>Argo CD refuses</b>, and the message names the project. A team's application cannot reach another team's namespace by editing YAML."],
       check="The first block prints <code>Synced/Healthy</code> and the image is an <code>@sha256:</code> reference. The second prints a message that the destination <b>is not permitted</b> in project <code>checkout</code>.",
       story="<b>Thursday 10:15.</b> Marco hands Argo CD the keys, but only to one namespace.")

# ------------------------------------------------------------------ 8
DRIFT = r'''echo "--- someone scales the Deployment by hand to 5"
kubectl -n checkout scale deploy/eta-api --replicas=5 | cut -c1-70
start=$(date +%s%N)
for i in $(seq 1 100); do
  [ "$(kubectl -n checkout get deploy eta-api -o jsonpath='{.spec.replicas}')" = 2 ] && break
  sleep 0.1
done
echo "replicas back to 2 after about $(( ($(date +%s%N) - start) / 1000000 )) ms: Argo CD put it back"
echo "--- someone deletes the Service"
kubectl -n checkout delete svc eta-api | cut -c1-70
for i in $(seq 1 30); do
  kubectl -n checkout get svc eta-api > /dev/null 2>&1 && { echo "Service back after about $((i*2)) s: nobody ran anything"; break; }
  sleep 2
done
kubectl -n argocd get app eta-api'''
L.step("Change the cluster by hand, and watch Git win",
       "Scale the Deployment and delete its Service. Compare with Modules 4 and 7.",
       ["Slide 12", "~5 min"],
       [("Meddle", DRIFT, {"max_lines": 14, "timeout": 200})],
       why=["<b>Drift</b> is the cluster no longer matching what you declared. Module 4's OpenTofu only noticed when someone ran it. <b>Argo CD checks continuously</b>, sees the difference, and corrects it.",
            "This is the <code>selfHeal</code> setting. It is also a <b>safety net for people</b>: a hurried <code>kubectl edit</code> at 3 a.m. disappears. If the change was actually right, it must go through Git.",
            "Think about what this does for Priya's <b>access</b>. She no longer needs write access to the cluster at all. Only the repository."],
       check="The replicas return to <code>2</code> within about a second, the Service reappears, and the application ends <b>Synced / Healthy</b>.")

# ------------------------------------------------------------------ 9
REL = r'''./release.sh v2 "Release v2"
./wait-synced.sh
for i in $(seq 1 40); do
  kubectl -n checkout rollout status deploy/eta-api --timeout=1s > /dev/null 2>&1 && break; sleep 2
done
echo "image now: $(kubectl -n checkout get deploy eta-api -o jsonpath='{.spec.template.spec.containers[0].image}' | sed 's/sha256:\(.\{8\}\).*/sha256:\1…/')"
git -C config log --oneline'''
REV = r'''git -C config -c user.name=priya -c user.email=priya@fastbite.example revert --no-edit HEAD > /dev/null
git -C config push -q origin main
./wait-synced.sh
for i in $(seq 1 40); do
  kubectl -n checkout rollout status deploy/eta-api --timeout=1s > /dev/null 2>&1 && break; sleep 2
done
echo "image now: $(kubectl -n checkout get deploy eta-api -o jsonpath='{.spec.template.spec.containers[0].image}' | sed 's/sha256:\(.\{8\}\).*/sha256:\1…/')"
git -C config log --oneline'''
L.step("Release by commit, roll back by revert",
       "Ship v2, then undo it. Both are Git operations.",
       ["Slide 13", "~7 min"],
       [("Write the release script and wait script", "\n".join([heredoc("release.sh", "release.sh", mode=True), heredoc("wait-synced.sh", "wait-synced.sh", mode=True), heredoc("watch-rollout.sh", "watch-rollout.sh", mode=True)])),
        ("Release v2", REL, {"max_lines": 8, "timeout": 200}),
        ("Roll back", REV, {"max_lines": 8, "timeout": 200})],
       why=["<code>release.sh</code> is only <b>a text edit, a commit and a push</b>. In a real company, Module 7's pipeline would do this as its last step, which is the usual way CI hands over to GitOps. It also means a release has an <b>author, a time, a message and a review</b>, like any code change.",
            "The <b>rollback</b> is <code>git revert</code>: a new commit that undoes the last one. History stays honest (the bad release stays visible), and Argo CD rolls the cluster back by the same mechanism that rolled it forward.",
            "No special rollback procedure, no \"which version was running before?\". <b>Git remembers.</b>"],
       check="After the release the image digest changes; after the revert it returns to the first digest, and <code>git log</code> shows four commits including a <code>Revert</code> commit.",
       story="<b>Thursday 11:00.</b> v2 goes out with a commit. A teammate notices a typo in the release note and Marco reverts it. No one touches the cluster.")

# ------------------------------------------------------------------ 10
L.step("Describe a gradual release",
       "Replace the Deployment with a Rollout that sends the new version to half the pods first, measures it, and only then finishes.",
       ["Slides 11, 14", "~10 min"],
       [("Write the rollout, services and the measurement", r'''cd config/apps/eta-api
git rm -q deployment.yaml
cat > rollout.yaml <<'EOF'
apiVersion: v1
kind: ServiceAccount
metadata: {name: eta-api}
---
apiVersion: argoproj.io/v1alpha1
kind: Rollout
metadata:
  name: eta-api
  labels: {app: eta-api, team: checkout}
spec:
  replicas: 2
  selector:
    matchLabels: {app: eta-api}
  strategy:
    canary:
      stableService: eta-api
      canaryService: eta-api-canary
      steps:
        - setWeight: 50
        - analysis:
            templates: [{templateName: eta-endpoint}]
        - setWeight: 100
  template:
    metadata:
      labels: {app: eta-api, team: checkout}
    spec:
      serviceAccountName: eta-api
      securityContext:
        runAsNonRoot: true
        seccompProfile: {type: RuntimeDefault}
      containers:
        - name: app
          image: eta-api
          ports: [{containerPort: 8080}]
          readinessProbe: {httpGet: {path: /, port: 8080}, periodSeconds: 5}
          livenessProbe: {httpGet: {path: /, port: 8080}, initialDelaySeconds: 10}
          resources:
            requests: {cpu: 25m, memory: 32Mi}
            limits: {cpu: 50m, memory: 64Mi}
          securityContext:
            allowPrivilegeEscalation: false
            capabilities: {drop: [ALL]}
EOF
cat > services.yaml <<'EOF'
apiVersion: v1
kind: Service
metadata: {name: eta-api}
spec:
  selector: {app: eta-api}
  ports: [{port: 80, targetPort: 8080}]
---
apiVersion: v1
kind: Service
metadata: {name: eta-api-canary}
spec:
  selector: {app: eta-api}
  ports: [{port: 80, targetPort: 8080}]
EOF
cat > analysis.yaml <<'EOF'
apiVersion: argoproj.io/v1alpha1
kind: AnalysisTemplate
metadata: {name: eta-endpoint}
spec:
  metrics:
    - name: eta-endpoint
      interval: 5s
      count: 3
      failureLimit: 0
      provider:
        job:
          spec:
            backoffLimit: 0
            template:
              spec:
                restartPolicy: Never
                securityContext:
                  runAsNonRoot: true
                  seccompProfile: {type: RuntimeDefault}
                containers:
                  - name: probe
                    image: quay.io/nginx/nginx-unprivileged:1.31.10-alpine
                    command: [wget, -q, -T, "3", -O, /dev/null, "http://eta-api-canary/eta"]
                    resources:
                      requests: {cpu: 10m, memory: 16Mi}
                      limits: {cpu: 50m, memory: 32Mi}
                    securityContext:
                      allowPrivilegeEscalation: false
                      capabilities: {drop: [ALL]}
EOF
sed -i 's/resources: \[deployment.yaml\]/resources: [rollout.yaml, services.yaml, analysis.yaml]/' kustomization.yaml
git -C ../.. add -A
git -C ../.. -c user.name=marco -c user.email=marco@fastbite.example commit -qm "Release eta-api gradually: canary with a measurement"
git -C ../.. push -q origin main
cd ../../..
./wait-synced.sh
kubectl -n checkout get rollout,analysistemplate
kubectl -n checkout get deploy''', {"max_lines": 12, "timeout": 200})],
       why=["<b>A Rollout is a Deployment with a plan.</b> The plan (<code>steps</code>): send the new version to <b>half</b> the pods, <b>measure</b> it, and only then go to 100%. The canary pods are reachable on their own Service, <code>eta-api-canary</code>, so you can test them directly.",
            "<b>The measurement</b> is an <b>AnalysisTemplate</b>. It runs a small Job three times, five seconds apart. The Job asks the canary pods for <code>/eta</code>. If any attempt fails (<code>failureLimit: 0</code>), the release is <b>aborted</b>. The Job runs under the same restricted pod rules as everything else.",
            "Look at how the change arrived: you <b>committed</b>, and Argo CD removed the Deployment and created the Rollout. <b>Argo CD now knows how to show a Rollout's health</b> too.",
            "Quota check: two pods plus one extra canary pod plus the measurement Job stays inside the 350m left."],
       check="A <code>rollout/eta-api</code> and an <code>analysistemplate/eta-endpoint</code> exist, and the <code>deploy</code> list no longer includes <code>eta-api</code>.",
       story="<b>Thursday 13:00.</b> A release that breaks customers is the one thing Marco cannot undo after the fact. So he teaches the cluster to notice <i>before</i> everyone is on it.")

# ------------------------------------------------------------------ 11
GOODREL = r'''./release.sh v2 "Release v2 (canary)"
./wait-synced.sh
./watch-rollout.sh
kubectl -n checkout get analysisrun --no-headers | awk '{print "analysis run:", $2}'
(kubectl -n checkout port-forward svc/eta-api 18082:80 > /dev/null 2>&1 & echo $! > /tmp/pf-eta.pid)
sleep 3
curl -s localhost:18082 | grep Version
curl -s -o /dev/null -w "/eta -> HTTP %{http_code}\n" localhost:18082/eta
kill $(cat /tmp/pf-eta.pid) || true'''
L.step("Release the good version gradually",
       "Release v2 through the canary and watch each step.",
       ["Slide 15", "~6 min"],
       [("Release v2", GOODREL, {"max_lines": 14, "timeout": 300})],
       why=["Read the timeline: <b>Progressing</b> at step 0 (half the pods run v2), the measurement runs three times, then step 2 (finish the move), then <b>Healthy</b>. No one pressed a button after the commit.",
            "The analysis run is <b>Successful</b>, the home page reports <b>v2</b>, and <code>/eta</code> answers <b>200</b>. This is the happy path, and it takes under a minute.",
            "The <b>timeline is real</b>: seconds are measured from when the rollout started changing."],
       check="The phase goes Progressing, then Healthy, the analysis run is <code>Successful</code>, and the page says <b>Version v2</b>.",
       story="<b>Thursday 13:30.</b> Priya's colleague ships v2. Half the pods, three measurements, all good, the rest follow.")

# ------------------------------------------------------------------ 12
BADREL = r'''./release.sh v3 "Release v3 (has a hidden fault)"
./wait-synced.sh
./watch-rollout.sh
kubectl -n checkout get analysisrun --no-headers | awk '{print "analysis run:", $1, $2}' | sed 's/eta-api-[a-z0-9]*-/…-/'
kubectl -n argocd get app eta-api
echo "--- what do customers see?"
(kubectl -n checkout port-forward svc/eta-api 18082:80 > /dev/null 2>&1 & echo $! > /tmp/pf-eta.pid)
sleep 3
curl -s localhost:18082 | grep Version
curl -s -o /dev/null -w "/eta -> HTTP %{http_code}\n" localhost:18082/eta
kill $(cat /tmp/pf-eta.pid) || true'''
L.step("Release the broken version and watch it stop itself",
       "Release v3, which fails <code>/eta</code>, and see what customers experience.",
       ["Slide 16", "~7 min"],
       [("Release v3", BADREL, {"max_lines": 18, "timeout": 300})],
       why=["v3's home page looks fine, so its pod passes the readiness probe and Module 7's smoke test would have passed. The <b>measurement</b> asked a better question and got <b>HTTP 503</b>. The rollout was <b>aborted</b> and the extra pod removed.",
            "<b>Customers never saw v3.</b> The stable Service still points at v2: the page says <b>v2</b> and <code>/eta</code> answers 200. Half the pods ran v3 for a few seconds, and only the measurement Job (not a customer) talked to them, because the canary has its own Service.",
            "Look at Argo CD: <b>Synced</b> but <b>Degraded</b>. Synced means the cluster matches Git. Degraded means Git asks for something that is failing. The <b>desired state in Git is still broken</b>. The cluster protected itself but <b>it did not fix the repository</b>, which is what the next step does."],
       check="The phase ends <b>Degraded</b>, the newest analysis run is <b>Failed</b>, Argo CD shows <code>Synced</code> with <code>Degraded</code>, and customers still see <b>v2</b> with <code>/eta</code> returning 200.",
       story="<b>Thursday 14:30.</b> A change goes out that the smoke test could not catch. This time the cluster measures it and says no.")
SHOT = (r'''const {chromium}=require('playwright');
(async()=>{const [,, pw, out]=process.argv;const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1400,height:900}});
await pg.goto('http://localhost:18083/login');await pg.waitForSelector('input[type=password]',{timeout:60000});
await pg.waitForSelector('input[name=username]');await pg.fill('input[name=username]','admin');await pg.fill('input[type=password]',pw);await pg.click('button[type=submit]');
await pg.waitForTimeout(3000);await pg.goto('http://localhost:18083/applications/argocd/eta-api?view=tree');await pg.waitForTimeout(5000);
await pg.screenshot({path:out});await b.close()})();''')
(WORK / "argoshot.js").write_text(SHOT)
pw = PW()
run("(kubectl -n argocd port-forward svc/argocd-server 18083:80 > /dev/null 2>&1 & echo $! > /tmp/pf-argo.pid) ; for i in $(seq 1 20); do curl -s -o /dev/null localhost:18083 && break; sleep 1; done", WORK)
run(f"node {WORK}/argoshot.js '{pw}' {MOD}/img/argocd-degraded.png", WORK, timeout=120)
L.steps[-1]["blocks"].append(dict(type="html", html='<figure class="shot"><img src="img/argocd-degraded.png" alt="Argo CD showing eta-api Synced but Degraded after the aborted release" style="max-width:100%;border:1px solid #d5dde4;border-radius:8px"><figcaption>Argo CD\'s view of the aborted release, captured from this run. Open it yourself: <code>kubectl -n argocd port-forward svc/argocd-server 8080:80</code>, user <code>admin</code>, password from <code>kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath="{.data.password}" | base64 -d</code>.</figcaption></figure>'))
run("kill $(cat /tmp/pf-argo.pid) || true", WORK)

# ------------------------------------------------------------------ 13
FIXREL = r'''git -C config -c user.name=priya -c user.email=priya@fastbite.example revert --no-edit HEAD > /dev/null
git -C config push -q origin main
./wait-synced.sh
for i in $(seq 1 30); do
  p=$(kubectl -n checkout get rollout eta-api -o jsonpath='{.status.phase}')
  [ "$p" = Healthy ] && break; sleep 2
done
echo "rollout: $p"
kubectl -n argocd get app eta-api
git -C config log --oneline'''
L.step("Fix the repository: revert the bad release",
       "Make Git say what the cluster is already doing, and look at the history.",
       ["Slide 17", "~4 min"],
       [("Revert v3", FIXREL, {"max_lines": 14, "timeout": 200})],
       why=["The same tool as before: <code>git revert</code>. Now <b>Git, the cluster and the customers agree</b>: v2, Healthy.",
            "Read the log. It is a <b>complete, honest record</b> of what Fastbite tried to run: v1, v2, a revert, a canary conversion, v2 again, the bad v3, and the revert. Argo CD's job and the pipeline's job and your auditor's job are all answered by one history."],
       check="The rollout is <b>Healthy</b>, Argo CD is <b>Synced / Healthy</b>, and the log ends with a <code>Revert</code> commit for v3.")

# ------------------------------------------------------------------ 14
L.step("Record the capability, and clean up",
       "Update the inventory and snapshot, then remove the demo application and stop the Git daemon.",
       ["Slide 18", "~5 min"],
       [("Inventory and snapshot", """sed -i 's/^deliver_verify,\\(.*\\),planned$/deliver_verify,\\1,built/' ../arch-lab/capabilities.csv
(cd ../arch-lab && ./coverage.sh)
built=$(awk -F, 'NR>1 && $5=="built"' ../arch-lab/capabilities.csv | wc -l); total=$(($(wc -l < ../arch-lab/capabilities.csv)-1))
kubectl -n platform-system patch configmap platform-architecture --type merge \\
  -p "{\\"data\\":{\\"capabilities_built\\":\\"$built/$total\\",\\"delivery\\":\\"GitOps: Argo CD v3.6.4; progressive: Argo Rollouts v1.10.2 (canary + analysis)\\",\\"next_slice\\":\\"dev_environments\\"}}"
kubectl -n platform-system get cm platform-architecture -o jsonpath='{.data.delivery}'; echo""", {"max_lines": 10, "from_parent": False}),
        ("Remove the demo application", """kubectl -n argocd patch app eta-api --type merge -p '{"metadata":{"finalizers":["resources-finalizer.argocd.argoproj.io"]}}' | cut -c1-60
kubectl -n argocd delete app eta-api | cut -c1-60
sleep 6
pkill -f "[g]it daemon" || true
kubectl -n checkout get deploy,rollout,svc""", {"allow_fail": True, "max_lines": 10})],
       why=["<code>integration-delivery</code> reaches <b>3/3</b>: build, artifact storage, and now delivery. The platform's <b>delivery chain is complete</b>.",
            "The finalizer makes Argo CD delete what it created when the application is removed. Without it, deleting an Application leaves its resources running.",
            "Argo CD and Argo Rollouts stay installed, and the Git repository stays on disk. Start the daemon again with the command from step 4 when you need it."],
       check="Coverage shows <code>integration-delivery</code> at <b>3/3</b>, the snapshot names Argo CD, and only <code>cart-api</code>, <code>cart-db</code> and their Services remain in <code>checkout</code>.")

meta = ["Level: intermediate", "~110 min", "Needs: Modules 1–7, Docker, Git", "Uses: Helm 4, Argo CD 3.6.4, Argo Rollouts 1.10.2"]
mod = dict(
    title="Module 8 Lab — GitOps and Progressive Delivery",
    eyebrow="Platform Engineering & DevEx · Module 8",
    intro="Replace the person who runs deploy.sh. Put the desired state in Git, let Argo CD keep the cluster equal to it, and let Argo Rollouts release gradually and stop a bad version by itself.",
    meta=meta,
    story="<p>Last week a person ran <code>deploy.sh</code>. Today that person is on leave. Marco moves the <b>desired state into Git</b> and lets software in the cluster do the delivering: first a plain GitOps deployment, then gradual releases that measure themselves.</p>"
          "<p><b>What is real:</b> both controllers, every commit, every sync, the drift repair, the canary releases, the measurement Jobs, the aborted release and the screenshot all ran for real in this lab. Two simplifications: the Git server is a read-only <code>git daemon</code> on your machine (the course has no Git host), and the release script plays the role of Module 7's pipeline.</p>",
    steps=L.steps,
    cleanup="<p>The demo application is deleted and the Git daemon is stopped. <b>Keep</b> Argo CD, Argo Rollouts and <code>gitops-lab/</code>: later modules reuse them. If you want them gone: <code>helm uninstall argocd -n argocd</code> and <code>helm uninstall argo-rollouts -n argo-rollouts</code>.</p>",
    summary="<ul class=\"rules\"><li><b>Argo CD v3.6.4</b> and <b>Argo Rollouts v1.10.2</b> installed with Helm 4.</li><li>A configuration repository as the <b>single source of truth</b>; release = a commit, rollback = a revert.</li><li>A <b>project boundary</b> that refused a deploy into another team's namespace.</li><li><b>Self-healing</b> of manual changes.</li><li>A <b>canary</b> that shipped v2 and <b>stopped v3 by itself</b>, with customers unaffected.</li><li><b>Integration-delivery</b> at 3/3.</li></ul>",
)
(MOD / "demo.html").write_text(lab_page(mod))
dest = MOD / "gitops-lab"
if dest.exists(): shutil.rmtree(dest)
dest.mkdir()
for f in ("release.sh", "wait-synced.sh", "watch-rollout.sh", "eta-api-app.yaml", "digests.txt"):
    shutil.copy(WORK / "gitops-lab" / f, dest / f)
shutil.copytree(WORK / "gitops-lab" / "app", dest / "app", ignore=shutil.ignore_patterns("site", "Dockerfile", "default.conf"))
(dest / "config-final").mkdir()
shutil.copytree(WORK / "gitops-lab" / "config" / "apps", dest / "config-final" / "apps")
print("lab built:", len(L.steps), "steps")
