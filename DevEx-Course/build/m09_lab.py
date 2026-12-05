import sys, os, pathlib, shutil, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from common import *
import sandbox_prep as sp

VERS = check_versions()
MOD = ROOT / "Module09-Developer-Environments"
(MOD / "img").mkdir(parents=True, exist_ok=True)
FILES = pathlib.Path(__file__).parent / "m09_files"
WORK = pathlib.Path(tempfile.mkdtemp(prefix="m09-"))
os.environ["PE_REWRITE"] = "5001:5000 registry:3=5001:5000 mirror.gcr.io/library/registry:3"

def heredoc(path, src, mode=None):
    body = f"mkdir -p {pathlib.Path(path).parent}\ncat > {path} <<'EOF'\n{(FILES / src).read_text().rstrip()}\nEOF"
    return body + (f"\nchmod +x {path}" if mode else "")

# ---- sandbox-only preparation: recreate what Modules 7 and 8 left behind (see SANDBOX-NOTES.md)
for img in ("quay.io/argoproj/argocd:v3.6.4", VERS["redis_image"]):
    sp.pull(img); sp.load_into_nodes(img)
shutil.copytree(ROOT / "Module03-Platform-Architecture" / "arch-lab", WORK / "arch-lab")
run("""pkill -f "[g]it daemon" || true
sed -i 's/^data,\\(.*\\),planned$/data,\\1,built/; s/^portal,\\(.*\\),planned$/portal,\\1,built/; s/^build_test,\\(.*\\),planned$/build_test,\\1,built/; s/^artifact_storage,\\(.*\\),planned$/artifact_storage,\\1,built/; s/^deliver_verify,\\(.*\\),planned$/deliver_verify,\\1,built/' arch-lab/capabilities.csv
docker rm -f kind-registry > /dev/null 2>&1 || true
docker run -d --restart=always --name kind-registry --network kind -p 127.0.0.1:5001:5000 registry:3 > /dev/null
for node in $(kind get nodes --name fastbite-platform); do
  docker exec $node mkdir -p /etc/containerd/certs.d/localhost:5001
  printf '[host."http://kind-registry:5000"]\\n' | docker exec -i $node tee /etc/containerd/certs.d/localhost:5001/hosts.toml > /dev/null
done
helm install argocd oci://ghcr.io/argoproj/argo-helm/argo-cd --version 10.20.4 --namespace argocd --create-namespace \\
  --set dex.enabled=false --set notifications.enabled=false \\
  --set-string 'configs.cm.timeout\\.reconciliation=15s' --set-string 'configs.cm.timeout\\.reconciliation\\.jitter=2s' \\
  --set-string 'configs.params.server\\.insecure=true' --wait --timeout 5m > /dev/null
mkdir -p gitops-lab/gitserver seed
git init -q --bare -b main gitops-lab/gitserver/fastbite-config.git
git init -q -b main seed && cd seed
printf '# Fastbite configuration\\n' > README.md && git add README.md
git -c user.name=marco -c user.email=marco@fastbite.example commit -qm "Start the configuration repository"
git remote add origin ../gitops-lab/gitserver/fastbite-config.git && git push -q origin main
cd .. && GW=$(docker network inspect kind --format '{{(index .IPAM.Config 0).Gateway}}')
kubectl apply -f - > /dev/null <<EOF
apiVersion: v1
kind: Service
metadata: {name: gitserver, namespace: argocd}
spec: {ports: [{port: 9418}]}
---
apiVersion: discovery.k8s.io/v1
kind: EndpointSlice
metadata: {name: gitserver, namespace: argocd, labels: {kubernetes.io/service-name: gitserver}}
addressType: IPv4
ports: [{port: 9418, protocol: TCP}]
endpoints: [{addresses: ["$GW"]}]
---
apiVersion: argoproj.io/v1alpha1
kind: AppProject
metadata: {name: checkout, namespace: argocd}
spec:
  description: Everything the checkout team deploys
  sourceRepos: ['git://gitserver.argocd.svc:9418/*']
  destinations: [{namespace: checkout, server: 'https://kubernetes.default.svc'}]
  clusterResourceWhitelist: []
EOF""", WORK, timeout=600)
L = Lab(WORK / "devenv-lab")
pre = run("kubectl -n argocd get deploy argocd-repo-server -o name; curl -s localhost:5001/v2/", WORK, allow_fail=True)
if "repo-server" not in pre or "{}" not in pre:
    raise SystemExit("Earlier-module state missing:\n" + pre)

REPO = "git://gitserver.argocd.svc:9418/fastbite-config.git"

# ------------------------------------------------------------------ 1
L.step("Check what Module 8 left behind",
       "Confirm Argo CD, the registry and the Git repository are still there, and start the Git server again.",
       ["Slide 3", "~4 min"],
       [("Look around", """kubectl -n argocd get pods --no-headers | awk '{print $1, $3}'
curl -s localhost:5001/v2/ && echo " <- registry answers"
kubectl -n checkout describe resourcequota checkout-quota | grep limits.cpu
ls gitops-lab/gitserver""", {"from_parent": True, "max_lines": 14}),
        ("Start the Git server and test it from inside the cluster", """setsid nohup git daemon --reuseaddr --listen=0.0.0.0 --port=9418 --base-path=$PWD/gitops-lab/gitserver --export-all $PWD/gitops-lab/gitserver > git-daemon.log 2>&1 < /dev/null &
sleep 2
kubectl -n argocd exec deploy/argocd-repo-server -c repo-server -- git ls-remote git://gitserver.argocd.svc:9418/fastbite-config.git""", {"from_parent": True, "max_lines": 4}),
        ("Create this module's lab folder", 'mkdir -p devenv-lab && cd devenv-lab && echo "now in: $(basename "$PWD")"', {"from_parent": True})],
       why=["Module 8's pieces are all still here: <b>Argo CD</b> running, the registry answering, the configuration repository on disk. The Git server was stopped at the end of Module 8, so you start it again. It is read-only and serves from your machine.",
            "The quota line matters again: the <code>checkout</code> team already uses <b>650m of 1 CPU</b>. Environments are not free. Every preview you create takes real capacity, which is why this module sets a quota on each one.",
            "The last command runs <b>inside Argo CD's own pod</b>, which proves the cluster can read the repository."],
       check="Argo CD pods are <b>Running</b>, the registry answers, and <code>git ls-remote</code> prints a hash for <code>refs/heads/main</code> from inside the cluster.",
       story="<b>Friday 09:00.</b> Priya's service ships safely now. But she still cannot <i>try</i> anything. To see a change she has to push it all the way to the shared environment. Marco's question for the day: where does a change live before it is ready?",
       folder="folder that holds gitops-lab/ and arch-lab/")

# ------------------------------------------------------------------ 2
L.step("Build three versions of the service",
       "Make three small images so each environment has something different to show.",
       ["Slide 4", "~4 min"],
       [("Write the build script", heredoc("app/build.sh", "build.sh", mode=True)),
        ("Build and push", """cd app
./build.sh v1
./build.sh v2
./build.sh v3 broken
cd ..
curl -s localhost:5001/v2/eta-api/tags/list; echo""", {"max_lines": 8, "timeout": 300})],
       why=["The same three versions as Module 8: <b>v1</b> and <b>v2</b> are fine; <b>v3</b> starts and shows its home page but answers HTTP 503 on <code>/eta</code>. A reviewer looking at the home page would never notice. Later you will see a preview expose it.",
            "Each digest is written to <code>digests.txt</code>. Every environment in this module runs a <b>digest</b>, never a tag, as in Module 7."],
       check="Three lines print, each with an <code>@sha256:</code> digest, and the registry lists tags <code>v1</code>, <code>v2</code> and <code>v3</code>.")

# ------------------------------------------------------------------ 3
STAGING = r'''git clone -q ../gitops-lab/gitserver/fastbite-config.git config
mkdir -p config/apps/eta-api-staging
cat > config/apps/eta-api-staging/deployment.yaml <<'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: eta-api
  labels: {app: eta-api, team: checkout}
spec:
  replicas: 1
  selector:
    matchLabels: {app: eta-api}
  template:
    metadata:
      labels: {app: eta-api, team: checkout}
    spec:
      securityContext:
        runAsNonRoot: true
        seccompProfile: {type: RuntimeDefault}
      containers:
        - name: app
          image: eta-api
          ports: [{containerPort: 8080}]
          readinessProbe: {httpGet: {path: /, port: 8080}, periodSeconds: 2}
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
cat > config/apps/eta-api-staging/kustomization.yaml <<EOF
resources: [deployment.yaml]
images:
  - name: eta-api
    newName: localhost:5001/eta-api
    digest: $V1
EOF
git -C config add -A
git -C config -c user.name=priya -c user.email=priya@fastbite.example commit -qm "Staging runs eta-api v1"
git -C config push -q origin main
cat > staging-app.yaml <<EOF
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata: {name: eta-api-staging, namespace: argocd}
spec:
  project: checkout
  source: {repoURL: 'git://gitserver.argocd.svc:9418/fastbite-config.git', targetRevision: main, path: apps/eta-api-staging}
  destination: {server: 'https://kubernetes.default.svc', namespace: checkout}
  syncPolicy: {automated: {prune: true, selfHeal: true}}
EOF
kubectl apply -f staging-app.yaml
for i in $(seq 1 60); do
  s=$(kubectl -n argocd get app eta-api-staging -o jsonpath='{.status.sync.status}/{.status.health.status}' 2>/dev/null)
  [ "$s" = "Synced/Healthy" ] && break; sleep 2
done
echo "staging: $s"
kubectl -n checkout get deploy eta-api'''
L.step("The shared staging environment, from Git",
       "Run version 1 in the checkout namespace through Argo CD, as Module 8 taught. This is where changes go today.",
       ["Slide 5", "~6 min"],
       [("Describe staging in Git and register it", STAGING, {"max_lines": 12, "timeout": 200})],
       why=["This is <b>one environment shared by the whole team</b>. It runs <code>eta-api</code> from Git through Argo CD, with one replica to respect the quota.",
            "Nothing new here: it is Module 8 in a smaller package. The point of this module is what Priya does <i>before</i> her change is good enough to go here."],
       check="The line <code>staging: Synced/Healthy</code> prints and the Deployment <code>eta-api</code> shows <code>1/1</code> ready.")

# ------------------------------------------------------------------ 4
L.step("The slow loop, measured",
       "Ship two small changes to staging the only way available today, and time each one.",
       ["Slide 5", "~6 min"],
       [("Write the release script", heredoc("stage.sh", "stage.sh", mode=True)),
        ("Change, ship, and wait", """./stage.sh v2
./stage.sh v1
echo; echo "recorded so far:"; cat timings.txt""", {"max_lines": 8, "timeout": 400})],
       why=["Each run does what a normal change does: <b>build the image, commit, wait for Argo CD to sync, wait for the new pod to be ready</b>. The printed time is from the moment Priya starts until the change is live.",
            "Two things add to the time that have nothing to do with her code: Argo CD's polling interval (15 s here, <b>three minutes by default</b>) and the rollout itself.",
            "Remember this number. It is the cost of every single \"does this work?\" question if staging is the only place to ask it."],
       check="Both runs print a time in seconds, and <code>timings.txt</code> lists two <code>slow</code> lines.",
       story="<b>Friday 09:30.</b> Priya wants to check one wording change. Her only option is to push it to staging and wait. She watches the clock.")

# ------------------------------------------------------------------ 5
DEVENV_RUN = r'''./devenv.sh up priya
./devenv.sh list
kubectl -n dev-priya describe resourcequota personal-quota | grep -E "limits.cpu|pods"'''
L.step("A personal environment, in one command",
       "Give Priya a private namespace with safe limits, without a ticket.",
       ["Slide 6", "~6 min"],
       [("Write the platform's self-service script", heredoc("devenv.sh", "devenv.sh", mode=True)),
        ("Create the environment", DEVENV_RUN, {"max_lines": 12})],
       why=["A personal environment is just a <b>namespace with rules attached</b>: pods must follow the <code>restricted</code> security profile, and a quota caps it at 200m CPU and 6 pods, so one developer cannot take the cluster.",
            "The label <code>platform.fastbite.io/owner</code> records whose it is. That is what lets the platform list them, count them, and remove abandoned ones later.",
            "In a real company this script sits behind the portal's template from Module 6. Here it is a script so you can read every line."],
       check="<code>ready: namespace dev-priya</code> prints, the list shows <code>dev-priya</code> with owner <code>priya</code>, and the quota shows <code>200m</code> and <code>6</code> pods.",
       story="<b>Friday 10:00.</b> Marco gives Priya her own corner of the cluster. She did not file anything.")

# ------------------------------------------------------------------ 6
DEVYAML = r'''mkdir -p dev
cat > dev/eta-api.yaml <<'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: eta-api
  labels: {app: eta-api}
spec:
  replicas: 1
  selector:
    matchLabels: {app: eta-api}
  template:
    metadata:
      labels: {app: eta-api}
    spec:
      securityContext:
        runAsNonRoot: true
        seccompProfile: {type: RuntimeDefault}
      containers:
        - name: app
          image: IMAGE
          ports: [{containerPort: 8080}]
          readinessProbe: {httpGet: {path: /, port: 8080}, periodSeconds: 1}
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
EOF'''
L.step("The inner loop: edit, run, look",
       "Run Priya's change in her own namespace, straight from her machine, and time it.",
       ["Slide 7", "~9 min"],
       [("Write the dev manifest and the loop script", DEVYAML + "\n" + heredoc("inner.sh", "inner.sh", mode=True) + "\n" + heredoc("peek.sh", "peek.sh", mode=True), {"max_lines": 4}),
        ("Three edits in a row", """./inner.sh dev1 dev-priya
./inner.sh dev2 dev-priya
./inner.sh dev3 dev-priya
./peek.sh dev-priya 18090""", {"max_lines": 8, "timeout": 400}),
        ("What happens when she asks for too much", """kubectl -n dev-priya scale deploy/eta-api --replicas=6 | cut -c1-60
sleep 5
kubectl -n dev-priya get deploy eta-api
kubectl -n dev-priya get rs -o jsonpath='{range .items[*]}{.status.conditions[?(@.type=="ReplicaFailure")].message}{"\\n"}{end}' | grep exceeded | head -1 | sed -E 's/.*(exceeded quota: [^,]*), requested: limits.cpu=([^,]*),.*used: limits.cpu=([^,]*),.*limited: limits.cpu=([^,]*),.*/\\1: asked for \\2 more CPU, \\3 of \\4 already used/'
kubectl -n dev-priya scale deploy/eta-api --replicas=1 | cut -c1-60""", {"max_lines": 8})],
       why=["There is <b>no Git commit and no Argo CD</b> in this loop. The script builds the image, pushes it to the registry, applies the manifest to <code>dev-priya</code>, and waits for the pod. Priya sees her change in seconds, <b>in a real cluster</b>, with real networking and the same security rules as production.",
            "Look at the times against the last step. The inner loop is much shorter because it removes the waiting that is only there to protect <b>shared</b> environments.",
            "The last block shows the quota doing its job: asking for six pods stops at the limit, and the message names the quota. <b>A private place still has rules.</b> The scale is put back to one."],
       check="Three <code>dev</code> runs print times in seconds, the page shows <code>Version dev3</code> with <code>/eta -> HTTP 200</code>, and the quota message appears.",
       story="<b>Friday 10:20.</b> Priya changes a line, runs one command, and sees it on a real cluster before she has finished her coffee.")

# ------------------------------------------------------------------ 7
L.step("Compare the two loops",
       "Put the measured numbers next to each other.",
       ["Slide 8", "~3 min"],
       [("Summarise", """awk '{n[$1]++; s[$1]+=$2; if (!($1 in m) || $2<m[$1]) m[$1]=$2; if ($2>M[$1]) M[$1]=$2}
END {for (k in n) printf "%-6s %d runs, average %.0f s (fastest %d s, slowest %d s)\\n", (k=="slow"?"staging":"inner"), n[k], s[k]/n[k], m[k], M[k]}' timings.txt | sort""", {"max_lines": 6})],
       why=["Both loops include building the image. The difference is everything after it: <b>the Git commit, Argo CD's polling, and the rollout through a shared environment</b>.",
            "The inner loop is not a replacement. It answers \"does my code work?\" The staging path answers \"is it safe to ship?\" A good platform gives developers <b>both</b>, and makes the first one fast.",
            "These are measured on this machine. Your numbers will differ; the <b>shape</b> will not."],
       check="Two lines print: one for staging and one for the inner loop, with the inner loop clearly faster.")

# ------------------------------------------------------------------ 8
BASE = r'''mkdir -p config/apps/eta-api-preview config/previews
printf 'One folder per preview environment. Argo CD makes a namespace for each.\n' > config/previews/README.md
cat > config/apps/eta-api-preview/namespace.yaml <<'EOF'
apiVersion: v1
kind: Namespace
metadata:
  name: preview
  labels:
    platform.fastbite.io/kind: preview
    pod-security.kubernetes.io/enforce: restricted
EOF
cat > config/apps/eta-api-preview/quota.yaml <<'EOF'
apiVersion: v1
kind: ResourceQuota
metadata: {name: preview-quota}
spec:
  hard: {limits.cpu: 100m, limits.memory: 128Mi, pods: "3"}
EOF
sed -n '/^apiVersion: apps\/v1/,$p' config/apps/eta-api-staging/deployment.yaml > config/apps/eta-api-preview/app.yaml
cat > config/apps/eta-api-preview/kustomization.yaml <<'EOF'
resources: [namespace.yaml, quota.yaml, app.yaml]
EOF
git -C config add -A
git -C config -c user.name=marco -c user.email=marco@fastbite.example commit -qm "Add the preview environment template"
git -C config push -q origin main
cat > previews.yaml <<'EOF'
apiVersion: argoproj.io/v1alpha1
kind: AppProject
metadata: {name: previews, namespace: argocd}
spec:
  description: Short-lived preview environments
  sourceRepos: ['git://gitserver.argocd.svc:9418/*']
  destinations: [{namespace: 'preview-*', server: 'https://kubernetes.default.svc'}]
  clusterResourceWhitelist: [{group: '', kind: Namespace}]
---
apiVersion: argoproj.io/v1alpha1
kind: ApplicationSet
metadata: {name: previews, namespace: argocd}
spec:
  goTemplate: true
  goTemplateOptions: ["missingkey=error"]
  generators:
    - git:
        repoURL: git://gitserver.argocd.svc:9418/fastbite-config.git
        revision: main
        requeueAfterSeconds: 15
        directories: [{path: 'previews/*'}]
  template:
    metadata:
      name: 'preview-{{.path.basename}}'
      finalizers: [resources-finalizer.argocd.argoproj.io]
    spec:
      project: previews
      source:
        repoURL: git://gitserver.argocd.svc:9418/fastbite-config.git
        targetRevision: main
        path: '{{.path.path}}'
      destination: {server: 'https://kubernetes.default.svc', namespace: 'preview-{{.path.basename}}'}
      syncPolicy: {automated: {prune: true, selfHeal: true}}
EOF
kubectl apply -f previews.yaml
sleep 6
kubectl -n argocd get applicationset previews
echo "applications created so far: $(kubectl -n argocd get applications --no-headers | grep -c preview-)"'''
L.step("The platform side: a recipe and a rule for previews",
       "Write the preview template once, and tell Argo CD to make one environment for every folder under <code>previews/</code>.",
       ["Slides 10–11", "~9 min"],
       [("Write the template, the project and the ApplicationSet", BASE, {"max_lines": 8, "timeout": 200})],
       why=["<b>The template</b> (<code>apps/eta-api-preview</code>) is what every preview contains: a <b>namespace</b> with the restricted profile, a <b>quota</b> of 100m CPU and 3 pods, and the app. Safe by default, as in Module 6.",
            "<b>The ApplicationSet</b> is a factory. Its <code>git</code> generator lists the folders under <code>previews/</code>; for each folder it makes an Argo CD application named <code>preview-&lt;folder&gt;</code> that deploys into the namespace <code>preview-&lt;folder&gt;</code>. No folders yet, so <b>zero applications</b>.",
            "<b>The project</b> <code>previews</code> is the boundary from Module 8 again: previews may only deploy into namespaces that start with <code>preview-</code>.",
            "The <b>finalizer</b> in the template means: when an application goes away, Argo CD deletes what it created, including the namespace."],
       check="The ApplicationSet <code>previews</code> is listed and the count of preview applications is <code>0</code>.",
       story="<b>Friday 11:00.</b> Marco wants every pull request to get its own copy of the service. He does not want to create them. He wants a folder in Git to be enough.")

# ------------------------------------------------------------------ 9
L.step("Priya opens a preview",
       "Create a preview for a pull request by adding one folder to Git, and time how long until it works.",
       ["Slide 12", "~7 min"],
       [("Write the preview script", heredoc("preview.sh", "preview.sh", mode=True) + "\n" + heredoc("janitor.sh", "janitor.sh", mode=True), {"max_lines": 2}),
        ("Open preview pr-101 with version 2", """start=$SECONDS
./preview.sh open pr-101 v2 8
for i in $(seq 1 120); do
  r=$(kubectl -n preview-pr-101 get deploy eta-api -o jsonpath='{.status.readyReplicas}' 2>/dev/null)
  [ "$r" = "1" ] && break; sleep 1
done
echo "preview ready $((SECONDS-start)) s after the push"
kubectl get ns preview-pr-101 -L platform.fastbite.io/kind | cut -c1-90
kubectl -n argocd get application preview-pr-101 --no-headers | awk '{print $1, $2, $3}'
./peek.sh preview-pr-101 18101""", {"max_lines": 12, "timeout": 300})],
       why=["Priya did <b>one thing</b>: <code>preview.sh open</code> wrote a folder, with a digest and an expiry time, committed it and pushed. The ApplicationSet saw the new folder, made an application, Argo CD created the <b>namespace, quota and app</b>, and the pod came up.",
            "Nobody ran <code>kubectl</code> to make it. <b>The folder in Git is the environment.</b> Delete the folder and the environment goes away, as you will see.",
            "The expiry is a number of seconds written to a file in the folder. The janitor, later in the module, reads it."],
       check="The ready time prints, the namespace <code>preview-pr-101</code> exists, the application is <code>Synced</code> and <code>Healthy</code>, and the page shows <code>Version v2</code> with <code>/eta -> HTTP 200</code>.",
       story="<b>Friday 11:30.</b> Priya opens a pull request. A reviewer can now see her change running before reading a line of code.")

# ------------------------------------------------------------------ 10
SHOT = r'''const {chromium}=require('playwright');
(async()=>{const [,, pw, out]=process.argv;const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1400,height:900}});
await pg.goto('http://localhost:18083/login');await pg.waitForSelector('input[type=password]',{timeout:60000});
await pg.waitForSelector('input[name=username]');await pg.fill('input[name=username]','admin');await pg.fill('input[type=password]',pw);await pg.click('button[type=submit]');
await pg.waitForTimeout(3000);await pg.goto('http://localhost:18083/applications?proj=previews');await pg.waitForTimeout(5000);
await pg.screenshot({path:out});await b.close()})();'''
L.step("A second preview shows a fault the first one cannot",
       "Open a preview with the faulty version 3, and compare both environments side by side.",
       ["Slide 13", "~7 min"],
       [("Open pr-102 with version 3", """./preview.sh open pr-102 v3 8
for i in $(seq 1 120); do
  r=$(kubectl -n preview-pr-102 get deploy eta-api -o jsonpath='{.status.readyReplicas}' 2>/dev/null)
  [ "$r" = "1" ] && break; sleep 1
done
echo "--- pr-101"; ./peek.sh preview-pr-101 18101
echo "--- pr-102"; ./peek.sh preview-pr-102 18102
echo "--- staging, untouched"; ./peek.sh checkout 18103
kubectl get ns -l platform.fastbite.io/kind=preview --no-headers | awk '{print $1}'""", {"max_lines": 14, "timeout": 300})],
       why=["Two previews run <b>at the same time</b>, each in its own namespace, each with its own copy of the service. <b>pr-101</b> is healthy. <b>pr-102</b> shows its home page, but <code>/eta</code> returns <b>HTTP 503</b>.",
            "A reviewer who only looked at the page would approve it. A reviewer who has a <b>live environment</b> and a check finds the fault <b>before the code is merged</b>. That is the value of a preview.",
            "<b>Staging was not touched.</b> It still runs the version it had. Previews are isolated from it, and from each other."],
       check="Three sections print: pr-101 with <code>HTTP 200</code>, pr-102 with <code>HTTP 503</code>, staging unchanged, then two preview namespaces are listed.")
pw = run("kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath='{.data.password}' | base64 -d", WORK)
(WORK / "argoshot.js").write_text(SHOT)
run("(kubectl -n argocd port-forward svc/argocd-server 18083:80 > /dev/null 2>&1 & echo $! > /tmp/pf-argo9.pid) ; for i in $(seq 1 20); do curl -s -o /dev/null localhost:18083 && break; sleep 1; done", WORK)
run(f"node {WORK}/argoshot.js '{pw}' {MOD}/img/argocd-previews.png", WORK, timeout=120)
L.steps[-1]["blocks"].append(dict(type="html", html='<figure class="shot"><img src="img/argocd-previews.png" alt="Argo CD showing the two preview applications created by the ApplicationSet" style="max-width:100%;border:1px solid #d5dde4;border-radius:8px"><figcaption>Argo CD: one application per folder, made by the ApplicationSet. Screenshot taken during this lab.</figcaption></figure>'))
run("kill $(cat /tmp/pf-argo9.pid) || true", WORK)

# ------------------------------------------------------------------ 11
EVIL = r'''mkdir -p config/previews/pr-evil
cat > config/previews/pr-evil/kustomization.yaml <<'EOF'
resources: [stolen.yaml]
EOF
cat > config/previews/pr-evil/stolen.yaml <<'EOF'
apiVersion: v1
kind: ConfigMap
metadata: {name: not-yours, namespace: payments}
data: {note: "a preview tried to write into payments"}
EOF
echo $(( $(date +%s) + 3600 )) > config/previews/pr-evil/expires
git -C config add -A
git -C config -c user.name=priya -c user.email=priya@fastbite.example commit -qm "Open preview pr-evil"
git -C config push -q origin main
for i in $(seq 1 40); do
  m=$(kubectl -n argocd get application preview-pr-evil -o jsonpath='{.status.operationState.message}' 2>/dev/null)
  echo "$m" | grep -q "not permitted" && break; sleep 1
done
echo "$m" | sed 's/\. Retrying.*//'
echo "in payments: $(kubectl -n payments get configmap not-yours --no-headers 2>&1 | cut -c1-60)"
./preview.sh close pr-evil
sleep 20
kubectl -n argocd get application preview-pr-evil --no-headers | awk '{print "closed, but the application is still there:", $1, $2, $3}'
kubectl -n argocd patch application preview-pr-evil --type merge -p '{"metadata":{"finalizers":null}}' | cut -c1-60
sleep 3
echo "applications named pr-evil left: $(kubectl -n argocd get applications --no-headers | grep -c pr-evil)"'''
L.step("A preview cannot reach outside its boundary",
       "Try to make a preview write into the <code>payments</code> namespace, and see who stops it.",
       ["Slide 14", "~6 min"],
       [("Try it", EVIL, {"max_lines": 8, "timeout": 200, "allow_fail": True})],
       why=["The folder <code>pr-evil</code> contains a ConfigMap aimed at <code>payments</code>. The ApplicationSet happily makes an application for it, because it makes one for <b>every</b> folder.",
            "But the <b>project</b> says previews may only touch <code>preview-*</code> namespaces. Argo CD <b>refuses</b> to apply the resource and the message names the project. Nothing appears in <code>payments</code>.",
            "That is the same idea as Modules 3 and 8: a mistake, or an attack from inside a pull request, is stopped by a <b>rule the platform owns</b>, not by everyone remembering.",
            "<b>A real finding:</b> closing the folder does <i>not</i> remove the refused application. Its finalizer waits to delete resources that were never created, so it hangs. Because nothing was ever applied, it is safe to clear the finalizer by hand, which the last two commands do. A platform that allows previews should watch for applications stuck like this."],
       check="The message says the resource <b>is not permitted in project 'previews'</b>, and <code>not-yours</code> is <b>not found</b> in <code>payments</code>. The last line shows <code>0</code> applications left after the manual clean-up.")

# ------------------------------------------------------------------ 12
L.step("Previews must not live forever",
       "Make one preview expire, run the janitor, and watch the environment disappear. Then close the other by hand.",
       ["Slide 15", "~8 min"],
       [("List previews and age one past its time", """./preview.sh list
echo $(( $(date +%s) - 60 )) > config/previews/pr-101/expires
git -C config -c user.name=priya -c user.email=priya@fastbite.example commit -qam "Pretend pr-101 expired"
git -C config push -q origin main
echo "--- after pr-101 expires"
./preview.sh list""", {"max_lines": 8}),
        ("Run the janitor and watch the namespace go", """start=$SECONDS
./janitor.sh
for i in $(seq 1 90); do kubectl get ns preview-pr-101 > /dev/null 2>&1 || break; sleep 1; done
echo "preview-pr-101 gone $((SECONDS-start)) s after the janitor ran"
kubectl get ns -l platform.fastbite.io/kind=preview --no-headers | awk '{print $1}'""", {"max_lines": 8, "timeout": 200}),
        ("Close the other one by hand", """start=$SECONDS
./preview.sh close pr-102
for i in $(seq 1 90); do kubectl get ns preview-pr-102 > /dev/null 2>&1 || break; sleep 1; done
for i in $(seq 1 60); do kubectl -n argocd get applications --no-headers | grep -q preview- || break; sleep 1; done
echo "preview-pr-102 gone $((SECONDS-start)) s after closing"
echo "previews left: $(kubectl get ns -l platform.fastbite.io/kind=preview --no-headers | wc -l)"
echo "applications left: $(kubectl -n argocd get applications --no-headers | grep -c preview-)" """, {"max_lines": 6, "timeout": 200})],
       why=["Every preview folder holds an <b>expiry time</b>. The janitor reads it, and for each expired folder <b>removes the folder from Git</b>. The ApplicationSet then deletes the application, and Argo CD deletes the namespace and everything in it.",
            "The janitor made its own commit as <code>platform-bot</code>. <b>Cleaning up is also a Git operation</b>, so it has a history and can be audited.",
            "Previews that live forever are the usual way this goes wrong. They cost CPU, they run old code, and nobody remembers them. <b>The default must be that they die.</b> In a real platform the janitor runs on a schedule."],
       check="After the expiry <code>./preview.sh list</code> shows a negative time, the namespace <code>preview-pr-101</code> is gone, closing pr-102 removes it too, and <b>0 previews and 0 applications</b> remain.",
       story="<b>Friday 14:00.</b> Three days later nobody remembers pr-101. The platform does, and removes it.")

# ------------------------------------------------------------------ 13
L.step("Record the capability, and clean up",
       "Update the inventory and snapshot, then remove everything this module created.",
       ["Slide 17", "~5 min"],
       [("Inventory and snapshot", """sed -i 's/^dev_environments,\\(.*\\),planned$/dev_environments,\\1,built/' ../arch-lab/capabilities.csv
(cd ../arch-lab && ./coverage.sh)
built=$(awk -F, 'NR>1 && $5=="built"' ../arch-lab/capabilities.csv | wc -l); total=$(($(wc -l < ../arch-lab/capabilities.csv)-1))
kubectl -n platform-system patch configmap platform-architecture --type merge \\
  -p "{\\"data\\":{\\"capabilities_built\\":\\"$built/$total\\",\\"dev_environments\\":\\"personal namespaces (devenv.sh) + per-folder previews (Argo CD ApplicationSet), quota per environment, janitor\\",\\"next_slice\\":\\"cli_api\\"}}"
kubectl -n platform-system get cm platform-architecture -o jsonpath='{.data.dev_environments}'; echo""", {"max_lines": 12, "from_parent": False}),
        ("Remove the demo environments", """kubectl -n argocd delete applicationset previews | cut -c1-60
kubectl -n argocd patch app eta-api-staging --type merge -p '{"metadata":{"finalizers":["resources-finalizer.argocd.argoproj.io"]}}' > /dev/null 2>&1
kubectl -n argocd delete app eta-api-staging | cut -c1-60
./devenv.sh down priya
for i in $(seq 1 60); do kubectl get ns dev-priya > /dev/null 2>&1 || break; sleep 1; done
pkill -f "[g]it daemon" || true
kubectl get ns --no-headers | awk '{print $1}' | grep -E "preview|dev-" || echo "no preview or personal environments left"
kubectl -n checkout get deploy""", {"allow_fail": True, "max_lines": 10})],
       why=["<code>developer-control</code> moves again, and the snapshot in the cluster now records <b>how developers get environments</b>.",
            "Everything the module created is removed: the ApplicationSet, the staging application, the personal namespace. Argo CD, the registry and the Git repository stay for later modules.",
            "Next, Module 10 gives developers a <b>CLI and an API</b> so they do not have to remember any of these scripts."],
       check="Coverage shows <code>developer-control</code> at <b>3/4</b>, and only <code>cart-api</code> and <code>cart-db</code> remain in <code>checkout</code>.")

meta = ["Level: intermediate", "~100 min", "Needs: Modules 1–8, Docker, Git", "Uses: Argo CD 3.6.4 (ApplicationSet), registry, kubectl"]
mod = dict(
    title="Module 9 Lab — Developer Environments",
    eyebrow="Platform Engineering & DevEx · Module 9",
    intro="Give developers somewhere to try a change before it reaches anyone else: a fast personal environment for the inner loop, and a preview environment for every pull request that cleans up after itself.",
    meta=meta,
    story="<p>Priya's changes now ship safely, but she cannot <i>try</i> anything without pushing it to the one shared staging environment. Marco builds two answers: a <b>personal namespace</b> she can use in seconds, and a <b>preview environment</b> that appears when a pull request opens and disappears when it is done.</p>"
          "<p><b>What is real:</b> every timing, every namespace, the ApplicationSet that makes the previews, the refused attempt to reach <code>payments</code>, and the janitor all ran for real in this lab. Two simplifications: a <b>folder in Git stands in for a pull request</b> (the course has no Git host), and the janitor is run by hand instead of on a schedule.</p>",
    steps=L.steps,
    cleanup="<p>The previews, the staging application, the ApplicationSet and the personal namespace are removed and the Git server is stopped. <b>Keep</b> Argo CD, the registry and <code>gitops-lab/</code>; later modules reuse them.</p>",
    summary="<ul class=\"rules\"><li>Measured the <b>slow loop</b> (through Git and a shared staging) against the <b>inner loop</b> (a personal namespace).</li><li>A <b>personal environment</b> in one command, with a quota and the restricted security profile.</li><li><b>Preview environments</b> made by an Argo CD ApplicationSet from folders in Git, isolated from each other and from staging.</li><li>A faulty version <b>found in a preview</b>, before merge.</li><li>A <b>project boundary</b> that refused a preview writing into <code>payments</code>.</li><li>A <b>janitor</b> so nothing lives forever. The inventory records <code>dev_environments</code> as built.</li></ul>",
)
(MOD / "demo.html").write_text(lab_page(mod))
dest = MOD / "devenv-lab"
if dest.exists(): shutil.rmtree(dest)
dest.mkdir()
for f in ("devenv.sh", "inner.sh", "peek.sh", "preview.sh", "janitor.sh", "stage.sh", "staging-app.yaml", "previews.yaml", "digests.txt", "timings.txt"):
    if (WORK / "devenv-lab" / f).exists(): shutil.copy(WORK / "devenv-lab" / f, dest / f)
shutil.copytree(WORK / "devenv-lab" / "app", dest / "app", ignore=shutil.ignore_patterns("site", "Dockerfile", "default.conf"))
print("lab built:", len(L.steps), "steps")
