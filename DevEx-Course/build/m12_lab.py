import sys, os, pathlib, shutil, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from common import *
import sandbox_prep as sp

VERS = check_versions()
MOD = ROOT / "Module12-Security-Policy"
MOD.mkdir(parents=True, exist_ok=True)
WORK = pathlib.Path(tempfile.mkdtemp(prefix="m12-"))
os.environ["PE_REWRITE"] = "5001:5000 registry:3=5001:5000 mirror.gcr.io/library/registry:3;grype docker-archive=/tmp/m12-bin/grype docker-archive"
GRYPE = f"ghcr.io/anchore/grype:{VERS['grype_image']}"
APP = VERS["app_image"]
PG = "docker.io/library/" + VERS["postgres_image"]
WHO = "--as=priya --as-group=team-checkout"

# ---- sandbox-only preparation (see SANDBOX-NOTES.md): the scanner image and a saved copy of the images to scan
sp.pull(GRYPE)
pathlib.Path("/tmp/m12-bin").mkdir(exist_ok=True)
pathlib.Path("/tmp/m12-bin/grype").write_text("#!/bin/sh\nexec docker run --rm --network host -v \"$PWD:$PWD\" -w \"$PWD\" -v /tmp/grype-cache:/cache -e GRYPE_DB_CACHE_DIR=/cache -e HTTPS_PROXY -e https_proxy -e NO_PROXY -e no_proxy -e SSL_CERT_FILE=/ca.crt -v /root/.ccr/ca-bundle.crt:/ca.crt:ro " + GRYPE + " \"$@\"\n")
os.chmod("/tmp/m12-bin/grype", 0o755)
sp.pull(APP)
sp.pull("mirror.gcr.io/library/" + VERS["postgres_image"])
run(f"docker tag mirror.gcr.io/library/{VERS['postgres_image']} {PG}; mkdir -p /tmp/grype-cache", WORK)
shutil.copytree(ROOT / "Module04-Infrastructure-Foundations" / "infra-lab", WORK / "infra-lab")
shutil.copytree(ROOT / "Module03-Platform-Architecture" / "arch-lab", WORK / "arch-lab")
run("""sed -i 's/^data,\\(.*\\),planned$/data,\\1,built/; s/^portal,\\(.*\\),planned$/portal,\\1,built/; s/^build_test,\\(.*\\),planned$/build_test,\\1,built/; s/^artifact_storage,\\(.*\\),planned$/artifact_storage,\\1,built/; s/^deliver_verify,\\(.*\\),planned$/deliver_verify,\\1,built/; s/^dev_environments,\\(.*\\),planned$/dev_environments,\\1,built/; s/^observability,\\(.*\\),planned$/observability,\\1,built/; s/^cli_api,\\(.*\\),planned$/cli_api,\\1,built/' arch-lab/capabilities.csv
docker rm -f kind-registry > /dev/null 2>&1 || true
docker run -d --restart=always --name kind-registry --network kind -p 127.0.0.1:5001:5000 registry:3 > /dev/null
for node in $(kind get nodes --name fastbite-platform); do
  docker exec $node mkdir -p /etc/containerd/certs.d/localhost:5001
  printf '[host."http://kind-registry:5000"]\\n' | docker exec -i $node tee /etc/containerd/certs.d/localhost:5001/hosts.toml > /dev/null
done
sleep 2""", WORK)
L = Lab(WORK / "sec-lab")
pre = run("kubectl get crd databases.platform.fastbite.io -o name; kubectl -n checkout get database cart-db -o name", WORK, allow_fail=True)
if "databases.platform" not in pre or "cart-db" not in pre:
    raise SystemExit("Earlier-module state missing:\n" + pre)
# ------------------------------------------------------------------ 1
L.step("Check what Module 4 left behind",
       "Confirm the Database API and the team namespaces are there, and see what the cluster already enforces.",
       ["Slide 3", "~3 min"],
       [("Terminal", """kubectl -n checkout get database,deploy
kubectl get ns checkout payments -L pod-security.kubernetes.io/enforce
kubectl get netpol -A --no-headers | awk '{print $1, $2}'""", {"from_parent": True, "max_lines": 12}),
        ("Create this module's lab folder", 'mkdir -p sec-lab && cd sec-lab && echo "now in: $(basename "$PWD")"', {"from_parent": True})],
       why=["Two controls already exist from earlier modules: <b>team namespaces</b> with Pod Security set to <code>restricted</code>, and a <b>default-deny network policy</b> (Module 3). This module looks for what is <b>still missing</b>.",
            "Security work starts with a question, not a tool: <i>what could go wrong here, and who could do it?</i>"],
       check="<code>cart-db</code> is listed as a Database, and both namespaces show <code>restricted</code>.",
       story="<b>Wednesday 09:00.</b> A customer's security team sends Fastbite a questionnaire: who can read our data, how are secrets stored, what stops a bad image? Marco has two days to answer, and wants answers he has <b>tested</b>.",
       folder="folder that holds arch-lab/")

# ------------------------------------------------------------------ 2
L.step("Try to break out, as Priya",
       "Use a developer's identity and try five things she should not be able to do.",
       ["Slides 5–6", "~5 min"],
       [("Five attempts", f"""W="{WHO}"
echo "--- 1. read secrets in her own namespace"
kubectl get secrets -n checkout $W 2>&1 | sed 's/^Error from server (Forbidden): //'
echo "--- 2. look at another team's pods"
kubectl get pods -n payments $W 2>&1 | sed 's/^Error from server (Forbidden): //'
echo "--- 3. make herself an administrator"
kubectl create clusterrolebinding x --clusterrole=cluster-admin --user=priya $W 2>&1 | sed 's/^error: failed to create clusterrolebinding: //' | cut -c1-150
echo "--- 4. run a privileged container"
kubectl -n checkout run p --image=quay.io/nginx/nginx-unprivileged:1.31.10-alpine $W --overrides='{{"spec":{{"containers":[{{"name":"p","image":"quay.io/nginx/nginx-unprivileged:1.31.10-alpine","securityContext":{{"privileged":true}}}}]}}}}' 2>&1 | sed 's/^Error from server (Forbidden): //' | cut -c1-120
echo "--- 5. open a shell in a running pod"
kubectl -n checkout exec deploy/cart-api $W -- id 2>&1 | sed 's/^Error from server (Forbidden): //' | cut -c1-140""", {"max_lines": 18, "allow_fail": True})],
       why=["Each attempt is stopped by a <b>different layer</b>: attempts 1 and 5 by <b>RBAC</b> (the role does not include <code>secrets</code> or <code>pods/exec</code>), attempt 2 by <b>tenancy</b> (the role only exists in her own namespace), attempt 3 by RBAC again (a developer cannot create cluster-wide bindings), and attempt 4 by <b>Pod Security</b> (the namespace is <code>restricted</code>).",
            "Testing from the <b>attacker's side</b> is the only way to know. A role that looks right in YAML may allow more than you meant. Marco's questionnaire answers come from <b>commands like these</b>, not from reading the manifests.",
            "Notice what is <b>not</b> on the list: nothing here protects <i>data inside</i> the namespace. The next two steps look at the one thing Priya <i>can</i> still reach."],
       check="All five attempts print a refusal. None creates anything.",
       story="<b>Wednesday 09:20.</b> Question 1 on the questionnaire: \"Can a developer escalate their own privileges?\" Marco does not answer from memory. He tries.")

# ------------------------------------------------------------------ 3
L.step("Find the weak spot: the database password",
       "Priya cannot read the database secret. Check whether she can still work out the password.",
       ["Slides 7–8", "~5 min"],
       [("Can she read it?", f"""kubectl auth can-i get secrets -n checkout {WHO}
kubectl get secret cart-db-credentials -n checkout {WHO} 2>&1 | cut -c1-110""", {"max_lines": 6, "allow_fail": True}),
        ("What she can read", f"""kubectl get database cart-db -n checkout {WHO} -o jsonpath='{{.metadata.uid}}'; echo""", {"max_lines": 3}),
        ("Work out the password from that", f"""UID_=$(kubectl get database cart-db -n checkout {WHO} -o jsonpath='{{.metadata.uid}}')
echo "worked out by Priya:  $(printf '%s-fastbite' "$UID_" | sha256sum | cut -c1-24)"
echo "the real secret:      $(kubectl -n checkout get secret cart-db-credentials -o jsonpath='{{.data.password}}' | base64 -d)"
""", {"max_lines": 4})],
       why=["Priya <b>cannot read the Secret</b>. RBAC says no, as the last step showed.",
            "But Module 4 made the password <b>from the Database's unique ID</b>, and a developer is allowed to read her own Database object, ID included. The recipe is public to anyone who can read the Composition. So she can <b>calculate the password</b>. The two lines match.",
            "This is a real flaw in Module 4's lab, and Module 4 said so. It is a good example of a <b>derived secret</b>: anything computed from information that is not itself secret is <b>not secret</b>. The fix is to make the password <b>random and unguessable</b>, and keep it stable once chosen.",
            "<b>Whoever can read the Secret can read the data</b>. But here nobody <i>needed</i> to read the Secret."],
       check="<code>can-i</code> prints <code>no</code>, the Secret is refused, and the two passwords printed are <b>identical</b>.",
       story="<b>Wednesday 09:50.</b> Question 4: \"Can a developer read production credentials?\" The honest answer is \"not the Secret, but\" ... and Marco does not like the \"but\".")

# ------------------------------------------------------------------ 4
PATCH = r'''cp ../infra-lab/database-composition.yaml composition-v2.yaml
python3 - <<'PY'
s = open("composition-v2.yaml").read()
old = '{{- $pw := sha256sum (printf "%s-fastbite" $xr.metadata.uid) | trunc 24 }}\n            {{- $obs := .observed.resources | default (dict) }}\n'
new = """{{- $obs := .observed.resources | default (dict) }}
            {{- $cred := index $obs "credentials" | default (dict) }}
            {{- $pw := dig "resource" "data" "password" "" $cred | b64dec }}
            {{- if not $pw }}{{- $pw = randAlphaNum 24 }}{{- end }}
"""
assert old in s
open("composition-v2.yaml", "w").write(s.replace(old, new))
PY
diff ../infra-lab/database-composition.yaml composition-v2.yaml | cut -c1-110'''
L.step("Fix it: a random password that stays put",
       "Change the recipe so a new password is random, kept once chosen, and impossible to work out.",
       ["Slide 9", "~8 min"],
       [("Change the recipe", PATCH, {"max_lines": 14, "allow_fail": True}),
        ("Install it and create a new database", f"""kubectl apply -f composition-v2.yaml
cat > ledger-db.yaml <<'EOF'
apiVersion: platform.fastbite.io/v1alpha1
kind: Database
metadata:
  name: ledger-db
  namespace: checkout
spec:
  size: small
EOF
kubectl apply -f ledger-db.yaml {WHO}
kubectl -n checkout wait database/ledger-db --for=condition=Ready --timeout=150s""", {"max_lines": 8, "timeout": 300}),
        ("Try the same trick again", f"""UID_=$(kubectl get database ledger-db -n checkout {WHO} -o jsonpath='{{.metadata.uid}}')
echo "worked out by Priya:  $(printf '%s-fastbite' "$UID_" | sha256sum | cut -c1-24)"
echo "the real secret:      $(kubectl -n checkout get secret ledger-db-credentials -o jsonpath='{{.data.password}}' | base64 -d)"
echo "--- the database accepts the real password"
kubectl -n checkout exec deploy/ledger-db -- sh -c 'PGPASSWORD="$POSTGRES_PASSWORD" psql -h 127.0.0.1 -U app -d app -tc "select 1 as connected"' | tr -d ' '""", {"max_lines": 6}),
        ("Does it stay put? And the old database?", """sleep 70
echo "after a reconcile, ledger-db password: $(kubectl -n checkout get secret ledger-db-credentials -o jsonpath='{.data.password}' | base64 -d)"
echo "--- the first database was not touched"
kubectl -n checkout get database""", {"max_lines": 6, "timeout": 200}),
        ("Remove the demo database", f"""kubectl -n checkout delete database ledger-db {WHO} | sed 's/ "/ /; s/" deleted.*/ deleted/'
kubectl -n checkout wait deploy/ledger-db --for=delete --timeout=90s 2>&1 | tail -1
kubectl -n checkout get database""", {"max_lines": 6, "timeout": 200})],
       why=["The new recipe does two things. If the platform has <b>already stored a password</b> (it looks at the Secret it made before), it keeps it. If not, it makes a <b>random 24-character one</b>. Nothing in it can be worked out from public information.",
            "The keep-it-stable half matters: the database set its password <b>when it first started</b>. A recipe that picks a new random value each time would change the Secret and lock everyone out. The last block shows the password is <b>the same after a reconcile</b>.",
            "The <b>old</b> database (<code>cart-db</code>) is <b>untouched</b>: it already has a stored password, so the recipe keeps it. That password was derived and stays guessable. <b>Changing a recipe does not repair what it already made.</b> Fixing existing databases means moving data to new ones, which is a planned job, not an edit.",
            "<b>What this is not:</b> a secret manager. The password still lives in a Kubernetes Secret. A real one adds rotation, audit and a separate store, and is the next step for Fastbite. Say that out loud in the questionnaire."],
       check="The new database's worked-out password does <b>not</b> match the real one, the database accepts the real password, it is unchanged after a minute, and <code>cart-db</code> is still Ready.",
       story="<b>Wednesday 11:30.</b> Marco changes the recipe, creates a new database, and tries Priya's trick again. It fails. He writes in the questionnaire: \"New databases: yes. Existing: scheduled migration.\"")

# ------------------------------------------------------------------ 5
SETUP = r'''docker pull -q quay.io/nginx/nginx-unprivileged:1.31.10-alpine
docker pull -q postgres:18-alpine
grype() {
  docker run --rm -v "$PWD:/scan" -w /scan -v grype-cache:/cache -e GRYPE_DB_CACHE_DIR=/cache ghcr.io/anchore/grype:v0.122.1 "$@"
}
grype version | grep -E '^(Application|Version)' '''
SCAN = r'''docker save quay.io/nginx/nginx-unprivileged:1.31.10-alpine -o app.tar
docker save postgres:18-alpine -o db.tar
grype docker-archive:app.tar --only-fixed -o json -q > app.json
grype docker-archive:db.tar  --only-fixed -o json -q > db.json
python3 - <<'PY'
import json, collections
for name, label in (("app", "golden-path base image"), ("db", "database image")):
    m = json.load(open(name + ".json"))["matches"]
    c = collections.Counter(x["vulnerability"]["severity"] for x in m)
    print(f"{label:24}", ", ".join(f"{k} {c[k]}" for k in ("Critical", "High", "Medium", "Low") if c[k]) or "none", " (fix available)")
PY'''
L.step("Scan the images for known vulnerabilities",
       "Scan the golden path's base image and the database image, and count what has a fix.",
       ["Slides 10–11", "~6 min"],
       [("Get the scanner", SETUP), ("Scan both", SCAN, {"max_lines": 12, "timeout": 420}),
        ("The serious ones in the base image", """python3 - <<'PY'
import json
seen = {}
for x in json.load(open("app.json"))["matches"]:
    v = x["vulnerability"]
    if v["severity"] in ("Critical", "High"):
        seen.setdefault((x["artifact"]["name"], x["artifact"]["version"], v["fix"]["versions"][0]), v["severity"])
for (n, ver, fix), sev in sorted(seen.items(), key=lambda kv: (kv[1] != "Critical", kv[0]))[:8]:
    print(f"{sev:9}{n:14}{ver:12} -> {fix}")
print(f"({len(seen)} packages with a Critical or High finding that has a fix)")
PY""", {"max_lines": 12}),
        ("A gate a pipeline could use", """grype docker-archive:app.tar --only-fixed --fail-on high -q > /dev/null
echo "exit code with --fail-on high: $?"
grype docker-archive:app.tar --only-fixed --fail-on critical -q > /dev/null
echo "exit code with --fail-on critical: $?" """, {"max_lines": 4})],
       why=["<code>grype</code> compares what is <b>inside</b> an image with a database of known vulnerabilities. <code>--only-fixed</code> hides findings with no fix yet, because a team cannot act on those. What is left is <b>work someone can do today</b>: update the package. The last line of the table counts package and fix pairs: <b>8 fixes in 6 different packages</b>, because <code>libcrypto3</code> and <code>libssl3</code> each appear twice.",
            "The golden path's own base image has findings. That is normal: <b>images age</b>, and new vulnerabilities appear in old software every week. A one-time clean scan means little. The scan must run <b>every build</b>, and again on what is <b>already deployed</b>.",
            "The gate turns a report into a <b>decision</b>. The same image <b>fails</b> at both <code>high</code> and <code>critical</code> today. Which level to enforce is a choice the platform team has to make: too strict and every build fails and people bypass it, too loose and it is decoration. Starting at <code>critical</code> and tightening later is a common path.",
            "Where it belongs: in the <b>pipeline from Module 7</b>, next to the SBOM step. The platform owns the <b>base image</b>, so one update fixes every service built from it. That is the strongest reason for a golden path to <b>own its base image</b>."],
       check="Both images show counts, the table lists packages with fixes, and both gates exit with <code>2</code>, meaning a pipeline would stop.",
       story="<b>Wednesday 14:00.</b> Question 7: \"Do you scan images?\" Marco runs the scanner on the image every one of Fastbite's services is built from. He did not expect it to find anything.")

# ------------------------------------------------------------------ 6
VAP = r'''cat > approved-images.yaml <<'EOF'
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingAdmissionPolicy
metadata: {name: approved-images}
spec:
  failurePolicy: Fail
  matchConstraints:
    resourceRules:
      - apiGroups: ["apps"]
        apiVersions: ["v1"]
        operations: ["CREATE", "UPDATE"]
        resources: ["deployments"]
      - apiGroups: [""]
        apiVersions: ["v1"]
        operations: ["CREATE"]
        resources: ["pods"]
  variables:
    - name: images
      expression: "has(object.spec.template) ? object.spec.template.spec.containers.map(c, c.image) : object.spec.containers.map(c, c.image)"
  validations:
    - expression: "variables.images.all(i, i.startsWith('localhost:5001/') || i.startsWith('quay.io/nginx/') || i.startsWith('postgres:') || i.startsWith('docker.io/library/postgres:'))"
      message: "image is not from an approved source (localhost:5001/, quay.io/nginx/, postgres)"
    - expression: "variables.images.all(i, i.split('/')[size(i.split('/')) - 1].matches('.+[:@].+') && !i.endsWith(':latest'))"
      message: "image needs a version tag or digest, and ':latest' is not allowed"
---
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingAdmissionPolicyBinding
metadata: {name: approved-images}
spec:
  policyName: approved-images
  validationActions: [Deny]
  matchResources:
    namespaceSelector:
      matchExpressions: [{key: team, operator: Exists}]
EOF
kubectl apply -f approved-images.yaml
sleep 6'''
TRY = f'''W="{WHO} -n checkout"
for img in nginx:latest docker.io/evil/miner:1.0 quay.io/nginx/nginx-unprivileged quay.io/nginx/nginx-unprivileged:1.31.10-alpine; do
  printf '%-50s' "$img"
  kubectl create deployment t1 --image=$img $W --dry-run=server 2>&1 | grep -v '^Warning' | sed -E 's/.*denied request: /REFUSED: /; s/.*created \\(server dry run\\).*/accepted/' | cut -c1-90
done'''
L.step("Policy as code: only approved images",
       "Write a rule the API server runs on every Deployment and Pod in a team namespace, then test it as Priya.",
       ["Slides 12–13", "~8 min"],
       [("Write and apply the rule", VAP, {"max_lines": 6}),
        ("Try four images as Priya", TRY, {"max_lines": 8, "allow_fail": True}),
        ("What the rule does not break", """kubectl -n checkout rollout restart deploy/cart-db
kubectl -n checkout rollout status deploy/cart-db --timeout=90s | tail -1
kubectl -n checkout wait database/cart-db --for=condition=Ready --timeout=90s
kubectl -n checkout get database""", {"max_lines": 6, "timeout": 150})],
       why=["A <b>ValidatingAdmissionPolicy</b> is a rule written in CEL that the API server checks before it stores an object. You met one in Module 10 for ownership. This one says two things: an image must come from an <b>approved source</b>, and it must carry a <b>version tag or digest</b>, never <code>:latest</code>.",
            "Two checks, on purpose. A <b>trusted source</b> says who built it. A <b>pinned version</b> says <i>which</i> build: <code>:latest</code> means the same Deployment can run different software tomorrow, and a scan done today says nothing about it.",
            "The binding applies it to every namespace <b>with a <code>team</code> label</b>, so system namespaces are not touched. It applies to <b>everyone</b>, platform tools included: the last block restarts <code>cart-db</code>, whose image is <code>postgres:18-alpine</code>, and it still starts.",
            "Why check Deployments <i>and</i> Pods? Refusing only the Pod would let <code>kubectl apply</code> succeed and the problem appear <b>later, in a ReplicaSet's events</b>, which developers rarely read. Refusing the Deployment gives the error <b>at the moment of the mistake</b>.",
            "<b>Honest note:</b> an allow-list of prefixes is simple, not complete. This rule reads the normal containers only; it does not check <b>init containers</b>. <code>quay.io/nginx/</code> is trusted because the platform decided so. A real setup also verifies <b>signatures</b>, which is a separate tool."],
       check="The two untrusted images and the untagged one are <b>refused with a reason</b>, the pinned approved image is accepted, and <code>cart-db</code> restarts normally.",
       story="<b>Wednesday 16:00.</b> Question 8: \"What stops someone running an unapproved image?\" Until today, nothing did. Marco writes a rule and tests it with the person it is meant to stop.")

# ------------------------------------------------------------------ 7
NETPOL = r'''cat > cart-db-network.yaml <<'EOF'
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata: {name: cart-db-only-from-cart-api, namespace: checkout}
spec:
  podSelector: {matchLabels: {app: cart-db}}
  policyTypes: [Ingress]
  ingress:
    - from: [{podSelector: {matchLabels: {app: cart-api}}}]
      ports: [{port: 5432}]
EOF'''
PROBEPOD = '''kubectl -n checkout run probe --image=quay.io/nginx/nginx-unprivileged:1.31.10-alpine --labels=app=probe --overrides='{"spec":{"securityContext":{"runAsNonRoot":true,"seccompProfile":{"type":"RuntimeDefault"}},"containers":[{"name":"probe","image":"quay.io/nginx/nginx-unprivileged:1.31.10-alpine","command":["sleep","900"],"resources":{"requests":{"cpu":"10m","memory":"16Mi"},"limits":{"cpu":"20m","memory":"32Mi"}},"securityContext":{"allowPrivilegeEscalation":false,"capabilities":{"drop":["ALL"]}}}]}}' | sed 's/ created//'
kubectl -n checkout wait pod/probe --for=condition=Ready --timeout=60s'''
PROBE = '''kubectl -n checkout exec probe -- sh -c 'nc -z -w3 cart-db 5432 && echo "probe (not cart-api) -> cart-db: REACHED" || echo "probe (not cart-api) -> cart-db: BLOCKED"'
kubectl -n checkout exec deploy/cart-api -- sh -c 'nc -z -w3 cart-db 5432 && echo "cart-api            -> cart-db: REACHED" || echo "cart-api            -> cart-db: BLOCKED"' '''
L.step("Limit who can talk to the database, and test it",
       "Write a network policy so only the cart service can reach the cart database, then test it from another pod in the same namespace.",
       ["Slides 14–15", "~7 min"],
       [("Start a pod that should not reach the database", PROBEPOD, {"max_lines": 4, "timeout": 120}),
        ("Before any policy", PROBE, {"max_lines": 4}),
        ("Write and apply the policy", NETPOL + "\nkubectl apply -f cart-db-network.yaml\nsleep 8", {"max_lines": 6}),
        ("After the policy", PROBE, {"max_lines": 4}),
        ("Take the policy and the probe out again", "kubectl delete -f cart-db-network.yaml | sed 's/ \"/ /; s/\" deleted.*/ deleted/'\nkubectl -n checkout delete pod probe --wait=false | sed 's/ \"/ /; s/\" deleted.*/ deleted/'", {"max_lines": 4})],
       why=["Module 3's default-deny is meant to keep <b>other teams</b> out of <code>checkout</code>, on clusters whose network plugin enforces it. Inside the namespace, <b>every pod can still reach every other pod</b>: any workload the team runs, including a compromised one, can open a connection to the database. A <b>NetworkPolicy</b> on <code>cart-db</code> says: <b>only</b> pods labelled <code>app: cart-api</code>, and only on the database port.",
            "A policy is <b>only a request</b>: it is carried out by the cluster's <b>network plugin</b>, not by the API server. If the plugin does not enforce policies, the API server accepts the object and <b>nothing changes</b>.",
            "<b>This is why the lab tests it.</b> The same probe runs before and after, from a pod that is <b>not</b> the cart service. On a cluster whose network plugin enforces policies, the second probe prints <code>BLOCKED</code> while <code>cart-api</code> still prints <code>REACHED</code>.",
            "<b>Accepted is not enforced</b>, the same lesson as Modules 3 and 10, now for networking. A policy that was never tested is a document, not a control.",
            "The policy is removed at the end because it was only needed for the demonstration. A real rollout adds a policy like it for <b>every database</b>, from the <b>template in Module 6</b>, after listing what each service really needs to reach, including the Prometheus scrape from Module 11."],
       check="Before the policy both probes print <code>REACHED</code>. After it, read the <code>probe</code> line: it tells you whether your cluster's network plugin enforces policies.",
       story="<b>Wednesday 17:30.</b> Question 9: \"Can one workload reach another team's, or its own team's, database?\" Marco writes the policy, then tests it, because a policy nobody has tested is a guess.")
net_out = L.steps[-1]["blocks"][3]["out"]
if "probe (not cart-api) -> cart-db: BLOCKED" not in net_out:
    L.steps[-1]["check"] += " <b>In the environment that built this page it printed <code>REACHED</code>: the cluster's network plugin did not enforce the policy.</b> Enforcement depends on the plugin, which is the lesson."

# ------------------------------------------------------------------ 8
L.step("Record the capability, and clean up",
       "Update the inventory and snapshot, then remove the scan files.",
       ["Slide 17", "~4 min"],
       [("Inventory and snapshot", """sed -i 's/^identity_secrets,\\(.*\\),planned$/identity_secrets,\\1,built/' ../arch-lab/capabilities.csv
(cd ../arch-lab && ./coverage.sh)
built=$(awk -F, 'NR>1 && $5=="built"' ../arch-lab/capabilities.csv | wc -l); total=$(($(wc -l < ../arch-lab/capabilities.csv)-1))
kubectl -n platform-system patch configmap platform-architecture --type merge \\
  -p "{\\"data\\":{\\"capabilities_built\\":\\"$built/$total\\",\\"security\\":\\"random database passwords; approved-images admission policy; grype scan gate; tested RBAC and Pod Security\\",\\"next_slice\\":\\"operating-as-a-product\\"}}"
kubectl -n platform-system get cm platform-architecture -o jsonpath='{.data.security}'; echo""", {"max_lines": 12}),
        ("Remove the scan files", f"""rm -f app.tar db.tar app.json db.json && echo "scan files removed"
kubectl -n checkout get database""", {"max_lines": 6})],
       why=["<code>security</code> reaches <b>2/2</b>. Module 1 had Pod Security. This module adds identity and secrets. The architecture record names what was added.",
            "What <b>stays</b>: the new Composition (every new database gets a random password) and the <code>approved-images</code> policy. What goes: the scan files.",
            "What is <b>not done</b>, and should be said plainly: existing databases still have derived passwords, secrets live in Kubernetes rather than a secret manager, nothing verifies image <b>signatures</b>, and the network policy could not be shown enforcing here."],
       check="Coverage shows <code>security</code> at <b>2/2</b>, and <code>cart-db</code> is still Ready.")

meta = ["Level: intermediate", "~100 min", "Needs: Modules 1–4, 10, Docker, kubectl", f"Uses: grype {VERS['grype_image']}, ValidatingAdmissionPolicy, NetworkPolicy, Crossplane {VERS['crossplane']}"]
mod = dict(
    title="Module 12 Lab — Security and Policy",
    eyebrow="Platform Engineering & DevEx · Module 12",
    intro="Test what the platform really enforces: try to break out as a developer, find the one secret that was guessable, scan the images, write a rule for what may run, and check whether the network policy does anything.",
    meta=meta,
    story="<p>A customer's security team sends Fastbite a questionnaire. Marco does not want to answer from memory. He <b>tests each answer as the person it is meant to stop</b>, finds one real weakness, closes it, and writes down what is still open.</p>",
    outro="<p><b>What is real:</b> the five refused attempts, the password calculation, the new recipe, the scans, the admission policy and the network test all ran for real. Three limits: the <b>network plugin in the build environment did not enforce network policies</b> (the lab says so and keeps the lesson), the scan results are <b>from the day of the build</b>, and a Kubernetes Secret is <b>not</b> a secret manager.</p>",
    steps=L.steps,
    cleanup="<p>Keep the new Composition and the <code>approved-images</code> policy: they are the platform's now. The demo database, probe pod and scan files were removed. To remove the policy: <code>kubectl delete validatingadmissionpolicybinding,validatingadmissionpolicy approved-images</code>. The cluster can stay up for Module 13.</p>",
    summary="<ul class=\"rules\"><li><b>Test from the attacker's side</b>: RBAC, tenancy and Pod Security each stopped a different attempt.</li><li><b>A secret computed from public data is not secret.</b> Make it random, and keep it stable.</li><li><b>Scan every build</b> and decide a gate. The platform should own the base image.</li><li><b>Policy as code</b> gives the error at the moment of the mistake.</li><li><b>Accepted is not enforced.</b> Test the control, not the YAML.</li></ul>",
)
(MOD / "demo.html").write_text(lab_page(mod))
dest = MOD / "sec-lab"
if dest.exists(): shutil.rmtree(dest)
dest.mkdir()
for f in ("composition-v2.yaml", "ledger-db.yaml", "approved-images.yaml", "cart-db-network.yaml"):
    if (WORK / "sec-lab" / f).exists(): shutil.copy(WORK / "sec-lab" / f, dest / f)
print("lab built:", len(L.steps), "steps")
