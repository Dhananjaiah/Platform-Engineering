import sys, os, pathlib, shutil, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from common import *

VERS = check_versions()
MOD = ROOT / "Module15-Capstone"
MOD.mkdir(parents=True, exist_ok=True)
FILES = pathlib.Path(__file__).parent / "m15_files"
WORK = pathlib.Path(tempfile.mkdtemp(prefix="m15-"))
os.environ["PE_REWRITE"] = "5001:5000 registry:3=5001:5000 mirror.gcr.io/library/registry:3"
DEV = "--as=dev-loyalty --as-group=team-loyalty"

def heredoc(path, src, mode=None):
    body = f"cat > {path} <<'EOF'\n{(FILES / src).read_text().rstrip()}\nEOF"
    return body + (f"\nchmod +x {path}" if mode else "")

shutil.copytree(ROOT / "Module03-Platform-Architecture" / "arch-lab", WORK / "arch-lab")
run("""sed -i 's/^data,\\(.*\\),planned$/data,\\1,built/; s/^portal,\\(.*\\),planned$/portal,\\1,built/; s/^build_test,\\(.*\\),planned$/build_test,\\1,built/; s/^artifact_storage,\\(.*\\),planned$/artifact_storage,\\1,built/; s/^deliver_verify,\\(.*\\),planned$/deliver_verify,\\1,built/; s/^dev_environments,\\(.*\\),planned$/dev_environments,\\1,built/; s/^identity_secrets,\\(.*\\),planned$/identity_secrets,\\1,built/; s/^observability,\\(.*\\),planned$/observability,\\1,built/; s/^cli_api,\\(.*\\),planned$/cli_api,\\1,built/' arch-lab/capabilities.csv
docker rm -f kind-registry > /dev/null 2>&1 || true
docker run -d --restart=always --name kind-registry --network kind -p 127.0.0.1:5001:5000 registry:3 > /dev/null
for node in $(kind get nodes --name fastbite-platform); do
  docker exec $node mkdir -p /etc/containerd/certs.d/localhost:5001
  printf '[host."http://kind-registry:5000"]\\n' | docker exec -i $node tee /etc/containerd/certs.d/localhost:5001/hosts.toml > /dev/null
done
sleep 2""", WORK)

# ---- hidden setup: the state Modules 12 and 13 leave behind (see SANDBOX-NOTES.md)
run("kubectl apply -f " + str(ROOT / "Module12-Security-Policy" / "sec-lab" / "composition-v2.yaml") + " -f " + str(ROOT / "Module12-Security-Policy" / "sec-lab" / "approved-images.yaml") + " > /dev/null; sleep 6", WORK)
L = Lab(WORK / "capstone-lab")
pre = run("kubectl get validatingadmissionpolicy approved-images -o name; kubectl get composition database-postgres -o name; ls arch-lab/onboard-team.sh", WORK, allow_fail=True)
if "approved-images" not in pre or "database-postgres" not in pre or "onboard-team.sh" not in pre:
    raise SystemExit("Earlier-module state missing:\n" + pre)
# ------------------------------------------------------------------ 1
L.step("Meet the new team, and check the platform",
       "Confirm what the platform offers, and meet the team that is about to use all of it for the first time.",
       ["Slide 3", "~3 min"],
       [("Terminal", """(cd arch-lab && ./coverage.sh)
kubectl get validatingadmissionpolicy --no-headers | awk '{print $1}'
kubectl api-resources --api-group=platform.fastbite.io --no-headers | awk '{print $1}'
kubectl get ns --no-headers -l team | awk '{print $1}' | tr '\\n' ' '; echo""", {"from_parent": True, "max_lines": 10}),
        ("Create this module's lab folder", 'mkdir -p capstone-lab && cd capstone-lab && date +%s > .t0 && echo "now in: $(basename "$PWD")"', {"from_parent": True})],
       why=["Fourteen modules of parts: a cluster, tenancy, an infrastructure API, a portal, golden paths, a pipeline, GitOps, environments, a CLI, monitoring, security, a product view and an assistant. The capstone asks <b>one question: do they work together, for someone who was not there when you built them?</b>",
            "The new team is <b>Loyalty</b>: four developers building a points service. Nobody on Loyalty has read this course. They have a goal (<i>ship the points API with its database</i>) and one rule from the platform team: <b>every team passes the same readiness review before it goes live</b>.",
            "The clock starts now. The last step prints how long the whole journey took."],
       check="Coverage shows every plane built (messaging is marked <code>later</code>), the policy and Database API are listed, and three teams exist.",
       story="<b>Monday 09:00.</b> A new team, Loyalty, starts. Marco's pitch to the CTO: <i>\"They will be live by lunch, and I can prove they are safe.\"</i> The proof is a review that anyone can run.",
       folder="folder that holds arch-lab/")

# ------------------------------------------------------------------ 2
L.step("Write the readiness review, and run it on a team that does not exist yet",
       "Turn \"is this team ready?\" into fourteen checks that anyone can run, and watch it fail first.",
       ["Slides 5–6", "~6 min"],
       [("Write the review", heredoc("readiness.sh", "readiness.sh", mode=True), {"max_lines": 3}),
        ("Run it before anything exists", "./readiness.sh loyalty", {"max_lines": 20, "allow_fail": True})],
       why=["A <b>readiness review</b> is a test suite for a team's setup. Each check is one sentence with a yes or no answer. Fourteen checks cover the platform's promises: <b>tenancy</b> (Module 3), <b>security</b> (Module 12), <b>defaults</b> (Modules 6 and 13), <b>data</b> (Modules 4 and 12).",
            "It fails first, on purpose. <b>A test that has never failed has not been shown to test anything.</b> Look at the three checks about what developers <i>cannot</i> do: they would pass trivially for a team that does not exist, because \"cannot\" is true of nothing. The script first checks that the namespace exists, so they fail too. <b>Negative checks need a positive precondition.</b>",
            "The script uses only <code>kubectl</code> and a little Python. It could run in a pipeline, in a portal, or on a schedule. A portal scorecard (Module 5) is this same idea with a better face.",
            "Notice the checks <b>use a developer's identity</b> where the question is about a developer: <code>dev-loyalty</code> in group <code>team-loyalty</code>. The review tests the platform <b>from the user's side</b>, as Module 12 taught."],
       check="All fourteen checks print <code>FAIL</code>, and the last line says <code>0 of 14 checks pass</code>.",
       story="<b>Monday 09:20.</b> Before anyone touches a cluster, Marco writes down what \"ready\" means. If it is not testable, it is an opinion.")

# ------------------------------------------------------------------ 3
L.step("Onboard the team",
       "Run the onboarding script from Module 3 for Loyalty, and run the review again.",
       ["Slides 7–8", "~4 min"],
       [("Onboard", "(cd ../arch-lab && ./onboard-team.sh loyalty) | sed 's/ serverside-applied//'", {"max_lines": 10}),
        ("Review again", "./readiness.sh loyalty", {"max_lines": 20, "allow_fail": True}),
        ("Note the time", 'echo "onboarded after $(( $(date +%s) - $(cat .t0) )) s" | tee -a timeline.txt', {"max_lines": 2})],
       why=["One command creates the namespace, the Pod Security level, the quota, the defaults, the network rule and the role binding. This is <b>Module 3's work paying off</b>: onboarding is <b>code</b>, so it takes seconds and is the same for every team.",
            "The review now shows <b>ten checks passing</b>: everything about the team's <b>space</b>, including the image rule, which is a platform policy. The four that still fail are about <b>what the team has built in it</b>: a workload, its defaults, a database and its password. Those need the team to do something.",
            "That split is useful for a platform team: <b>the platform owns the first half, the team owns the second</b>, and the review shows exactly where the line is."],
       check="Ten checks pass. The four failing ones are the workload, the defaults, the database and the password.",
       story="<b>Monday 09:30.</b> Marco runs one command. Loyalty has a home before they have written a line of code, and the review shows him what is left.")

# ------------------------------------------------------------------ 4
SLOPPY = f'''kubectl create deployment points-api --image=nginx:latest -n loyalty {DEV} 2>&1 | sed -E 's/.*denied request: /REFUSED: /' | cut -c1-120'''
GOOD = r'''cat > points-api.yaml <<'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: points-api
  labels: {app: points-api, team: loyalty}
spec:
  replicas: 2
  selector: {matchLabels: {app: points-api}}
  template:
    metadata:
      labels: {app: points-api, team: loyalty}
    spec:
      securityContext: {runAsNonRoot: true, seccompProfile: {type: RuntimeDefault}}
      containers:
        - name: app
          image: quay.io/nginx/nginx-unprivileged:1.31.10-alpine
          ports: [{containerPort: 8080}]
          readinessProbe: {httpGet: {path: /, port: 8080}, periodSeconds: 2}
          resources: {requests: {cpu: 25m, memory: 32Mi}, limits: {cpu: 50m, memory: 64Mi}}
          securityContext: {allowPrivilegeEscalation: false, capabilities: {drop: [ALL]}}
---
apiVersion: v1
kind: Service
metadata: {name: points-api}
spec:
  selector: {app: points-api}
  ports: [{port: 80, targetPort: 8080}]
EOF'''
L.step("Ship the first service",
       "Sam, a Loyalty developer, tries a quick deploy, is refused, then ships the service the way the golden path says. Check it end to end.",
       ["Slides 9–10", "~7 min"],
       [("A quick first try", SLOPPY, {"max_lines": 3, "allow_fail": True}),
        ("The golden-path version", GOOD + f"\nkubectl apply -n loyalty -f points-api.yaml {DEV}\nkubectl -n loyalty rollout status deploy/points-api --timeout=120s", {"max_lines": 8, "timeout": 200}),
        ("Does it answer?", """kubectl get --raw /api/v1/namespaces/loyalty/services/points-api:80/proxy/ | grep -o '<title>.*</title>'""", {"max_lines": 2}),
        ("Review again, and note the time", """./readiness.sh loyalty | grep -E "FAIL|checks pass"
echo "first service ready after $(( $(date +%s) - $(cat .t0) )) s" | tee -a timeline.txt""", {"max_lines": 8, "allow_fail": True})],
       why=["Sam's first instinct is the one every developer has: <code>nginx:latest</code>. <b>The platform refuses it with a reason</b> (Module 12's policy), at the moment of the mistake. Nobody had to be told in advance.",
            "The second manifest is what the <b>golden path</b> (Module 6) would generate: non-root, limits, a readiness probe, a pinned image, two replicas. It is applied <b>as Sam</b>, with Sam's permissions, so everything the platform enforces is really enforced.",
            "<b>Proving it works</b> means asking it a question. The request goes through the Kubernetes API's service proxy and the page title comes back. A deployment that is <i>Ready</i> is not necessarily <i>answering</i>.",
            "The review now has <b>two more checks green</b>: the workload exists and follows the defaults. Only the database is left."],
       check="The first try is refused with a reason, the rollout completes, the page title is printed, and only the two database checks still fail.",
       story="<b>Monday 10:30.</b> Sam deploys. The first attempt is wrong and the platform says so in one line. The second is right, and a real web page comes back.")

# ------------------------------------------------------------------ 5
L.step("Ask for the database",
       "Request a database through the platform's API, wait for it, and run the review one last time.",
       ["Slides 11–12", "~5 min"],
       [("Ask", f"""cat > points-db.yaml <<'EOF'
apiVersion: platform.fastbite.io/v1alpha1
kind: Database
metadata:
  name: points-db
  namespace: loyalty
spec:
  size: small
EOF
kubectl apply -f points-db.yaml {DEV}
kubectl -n loyalty wait database/points-db --for=condition=Ready --timeout=180s""", {"max_lines": 4, "timeout": 300}),
        ("The full review", "./readiness.sh loyalty", {"max_lines": 20, "allow_fail": True}),
        ("Note the time", 'echo "all 14 checks green after $(( $(date +%s) - $(cat .t0) )) s" | tee -a timeline.txt', {"max_lines": 2})],
       why=["Seven lines of YAML, as in Module 4. The platform makes the database, the service and the credentials, and <b>the password is random</b> because Module 12 changed the recipe. The last check proves it: it recomputes what the old method would have produced and confirms it does <b>not</b> match.",
            "<b>All fourteen checks pass.</b> Loyalty has gone from nothing to a reviewed, running service with a database, using only <b>four commands</b> and the platform's own APIs.",
            "The platform team ran one onboarding command. After that, nobody on it did anything for Loyalty. That is what <b>self-service</b> means: not that it is easy, but that <b>nobody has to be asked</b>."],
       check="The database becomes Ready and the review ends with <code>14 of 14 checks pass</code>.",
       story="<b>Monday 11:30.</b> Sam asks for a database. Seconds later it is ready, and the review that failed at 09:20 now passes in full.")

# ------------------------------------------------------------------ 6
L.step("Does the review catch regressions?",
       "Break something as the platform's administrator, see the review notice, and repair it with the same onboarding command.",
       ["Slides 13–14", "~6 min"],
       [("Sabotage the quota", """kubectl -n loyalty delete resourcequota loyalty-quota | sed 's/ "/ /; s/" deleted.*/ deleted/'
./readiness.sh loyalty | grep -E "FAIL|checks pass" """, {"max_lines": 4, "allow_fail": True}),
        ("A developer tries the same", f"""kubectl -n loyalty delete networkpolicy default-deny-ingress {DEV} 2>&1 | sed 's/^Error from server (Forbidden): //' | cut -c1-130""", {"max_lines": 3, "allow_fail": True}),
        ("Repair with the same command", """(cd ../arch-lab && ./onboard-team.sh loyalty > /dev/null)
./readiness.sh loyalty | tail -1""", {"max_lines": 3})],
       why=["A readiness review is only worth having if it <b>fails when something is wrong</b>. Deleting the quota is a realistic mistake: a tidy-up that goes too far. The review names the exact check, <b>\"team has a resource quota\"</b>, and nothing else changes.",
            "A <b>developer</b> cannot do the same to the network rule: the role from Module 3 does not allow it, and the review's check for that passes. <b>The people who could weaken the guardrails are the platform team</b>, not the users.",
            "Repair is the <b>same command as onboarding</b>. Because onboarding describes the <i>desired state</i> and applies it, running it again <b>puts back what is missing</b> and changes nothing else. This is the idea behind GitOps (Module 8), here at its simplest.",
            "Run the review <b>on a schedule</b>, and you find drift before an auditor, or an outage, does."],
       check="With the quota deleted, one check fails. The developer's attempt is forbidden. After the repair, <code>14 of 14</code> checks pass again.",
       story="<b>Tuesday 09:00.</b> Someone on the platform team tidies up and deletes the wrong quota. Marco finds out from the review, not from an outage.")

# ------------------------------------------------------------------ 7
L.step("Write up the journey, and clean up",
       "Print the timeline, record the result with the platform's architecture, list what is still open, and remove the demo team.",
       ["Slides 15–16", "~6 min"],
       [("The timeline", "cat timeline.txt", {"max_lines": 6}),
        ("Record it", """kubectl -n platform-system create configmap platform-capstone --from-file=timeline=timeline.txt --dry-run=client -o yaml | kubectl apply -f - | sed 's/ configured/ updated/'
(cd ../arch-lab && ./coverage.sh)""", {"max_lines": 10}),
        ("What is still open", """cat > open-items.md <<'EOF'
Open items found across the course
- Network policy was accepted but not enforced in the build cluster (Modules 3, 12)
- Existing databases keep their old derived passwords (Module 12)
- No secret manager, no single sign-on, no image signature checks (Modules 5, 12)
- Traffic and survey data were synthetic (Modules 11, 13)
- Messaging is marked later in the inventory (Module 3)
EOF
cat open-items.md""", {"max_lines": 8}),
        ("Remove the demo team", """kubectl delete namespace loyalty --wait=false | sed 's/ "/ /; s/" deleted.*/ deleted/'""", {"max_lines": 2})],
       why=["The timeline is the headline: <b>how long from nothing to a reviewed, running service with a database</b>. It is measured, not estimated, on this machine, and it counts <b>machine time only</b>: a person writing the YAML takes longer. In a real company the first number to improve is usually the one <b>before</b> any of this: waiting for a person.",
            "The record goes beside the architecture ConfigMap from Module 3, so the result can be read by a portal or compared next time.",
            "<b>The open list matters as much as the green checks.</b> It collects what earlier modules said they could not do. A platform that hides its gaps cannot plan to close them. A good capstone ends with a <b>roadmap</b> (Module 13 showed how to score one)."],
       check="The timeline shows three milestones, the coverage shows every plane built, the open items are listed, and the <code>loyalty</code> namespace is being deleted.")

meta = ["Level: advanced", "~90 min", "Needs: Modules 1–14, kubectl, Python 3", "Uses: everything the course built"]
mod = dict(
    title="Module 15 Lab — Capstone: onboard a team, end to end",
    eyebrow="Platform Engineering & DevEx · Module 15",
    intro="Bring a brand-new team onto the whole platform and prove it works: a readiness review that fails first, an onboarding command, a first service, a database, and a test that catches regressions.",
    meta=meta,
    story="<p>A new team, <b>Loyalty</b>, starts on Monday. Marco's promise: <i>they will be live by lunch, and I can prove they are safe.</i> The proof is a <b>fourteen-check readiness review</b> anyone can run. It fails at 09:20 and passes by lunch.</p>",
    outro="<p><b>What is real:</b> the review, the onboarding, the refused quick deploy, the service answering through the API proxy, the database, the sabotage and the repair, and the timeline all ran for real. <b>What is not:</b> the platform here is a <b>teaching platform</b>: a network plugin that does not enforce policy, no secret manager, and synthetic monitoring and survey data in earlier modules. The open list in the last step names them.</p>",
    steps=L.steps,
    cleanup="<p>The demo team's namespace was deleted in the last step. Keep <code>platform-capstone</code> and the architecture record. To remove the whole course platform: <code>kind delete cluster --name fastbite-platform</code>.</p>",
    summary="<ul class=\"rules\"><li><b>Make \"ready\" testable.</b> Fourteen yes-or-no checks beat an opinion.</li><li>A review should <b>fail first</b>. Negative checks need a positive precondition.</li><li>Test from <b>the user's side</b>, with the user's identity.</li><li>The platform owns the <b>space</b>; the team owns <b>what it builds</b>; the review shows the line.</li><li>Run it on a schedule: <b>drift is found by the review, not by an outage</b>.</li><li>List <b>what is still open</b>.</li></ul>",
)
(MOD / "demo.html").write_text(lab_page(mod))
dest = MOD / "capstone-lab"
if dest.exists(): shutil.rmtree(dest)
dest.mkdir()
for f in ("readiness.sh", "points-api.yaml", "points-db.yaml", "timeline.txt", "open-items.md"):
    if (WORK / "capstone-lab" / f).exists(): shutil.copy(WORK / "capstone-lab" / f, dest / f)
print("lab built:", len(L.steps), "steps")
