import sys, pathlib, shutil, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from common import *

VERS = check_versions()
MOD = ROOT / "Module06-Templates-Golden-Paths"
FILES = pathlib.Path(__file__).parent / "m06_files"
M5 = ROOT / "Module05-Backstage-Portal" / "portal-lab"
WORK = pathlib.Path(tempfile.mkdtemp(prefix="m06-"))

def heredoc(path, src):
    return f"mkdir -p {pathlib.Path(path).parent}\ncat > {path} <<'EOF'\n{(FILES / src).read_text().rstrip()}\nEOF"

# ---- recreate what Modules 3-5 left on a student's machine (not shown on the page)
shutil.copytree(ROOT / "Module03-Platform-Architecture" / "arch-lab", WORK / "arch-lab")
run("""sed -i 's/^data,\\(.*\\),planned$/data,\\1,built/; s/^portal,\\(.*\\),planned$/portal,\\1,built/' arch-lab/capabilities.csv
cat >> arch-lab/onboarding/developer-role.yaml <<'EOF'
  - apiGroups: [platform.fastbite.io]
    resources: [databases]
    verbs: [get, list, watch, create, update, patch, delete]
EOF""", WORK)
PL = WORK / "portal-lab"
PL.mkdir()
shutil.copytree(M5 / "catalog", PL / "catalog")
for f in ("gen-catalog.py", "check-orphans.py"): shutil.copy(M5 / f, PL / f)
run("echo fastbite-portal | npx --yes @backstage/create-app@0.9.4 --path fastbite-portal > /dev/null 2>&1; test -f fastbite-portal/package.json", PL, timeout=590)
run("echo \"export PORTAL_TOKEN=$(openssl rand -hex 16)\" > .portal-env; python3 gen-catalog.py > catalog/cluster.yaml", PL)
cfg = (M5 / "app-config.local.yaml.example").read_text()
import re as _re
cfg = _re.sub(r"/tmp/m05-[^/]+/portal-lab", str(PL), cfg)
(PL / "fastbite-portal" / "app-config.local.yaml").write_text(cfg)

L = Lab(PL)
pre = run("kubectl -n checkout get database cart-db -o name; node --version", PL, allow_fail=True)
if "cart-db" not in pre or "v24" not in pre:
    raise SystemExit("Module 4 state or Node 24 missing:\n" + pre)

# ------------------------------------------------------------------ 1
L.step("Check what Module 5 left behind",
       "Confirm the portal project, the catalog files and the running services.",
       ["Slide 3", "~3 min"],
       [("Terminal", """ls
ls catalog
kubectl get deploy -A -l team
kubectl auth can-i create deployments -n checkout --as=priya --as-group=team-checkout""", {"from_parent": False})],
       why=["You should still have <code>portal-lab/</code> from Module 5 with the <code>fastbite-portal</code> app, the <code>catalog/</code> files, the generator and the orphan checker.",
            "The cluster still has the services from Modules 1–4. Priya's permission to create Deployments in her own namespace (Module 3) is what the template's output will rely on.",
            "<b>Node 24</b> is still required, as in Module 5."],
       check="You see <code>fastbite-portal</code>, <code>catalog</code>, <code>gen-catalog.py</code> and <code>check-orphans.py</code>, and the last command prints <code>yes</code>.",
       story="<b>Tuesday 09:00.</b> Priya's team wants a new service, <code>order-status-api</code>. Last time, a developer copied cart-api's YAML and forgot the security settings. Marco wants the safe way to be the <b>only</b> easy way.",
       folder="portal-lab/")

# ------------------------------------------------------------------ 2
L.step("Read a template the way the scaffolder does",
       "Look at the example template Backstage ships, and see the three parts of every template.",
       ["Slides 4–5", "~4 min"],
       [("Terminal", """grep -n "^kind:\\|^  parameters:\\|^  steps:\\|^  output:\\|action:" fastbite-portal/examples/template/template.yaml
echo "--- the files the template copies:"
ls fastbite-portal/examples/template/content""")],
       why=["A template is just a catalog entity of <code>kind: Template</code>. It has <b>parameters</b> (the form a developer fills in), <b>steps</b> (actions the scaffolder runs) and <b>output</b> (links shown at the end).",
            "The example's last two actions publish to <b>GitHub</b> and register the result. We have no GitHub here, so we will build our own publish step in a few minutes. That is a skill you will need anyway: every company has a step the built-in actions do not cover.",
            "The files in <code>content/</code> are the <b>skeleton</b>: ordinary files with <code>${{ values.name }}</code> placeholders."],
       check="You can name the three sections, and see <code>fetch:template</code> and <code>publish:github</code> among the actions.")

# ------------------------------------------------------------------ 3
SKEL = "\n".join([
    heredoc("templates/fastbite-service/skeleton/catalog-info.yaml", "skeleton/catalog-info.yaml"),
    heredoc("templates/fastbite-service/skeleton/k8s/app.yaml", "skeleton/k8s/app.yaml"),
    heredoc("templates/fastbite-service/skeleton-db/database.yaml", "skeleton-db/database.yaml"),
    heredoc("templates/fastbite-service/skeleton-team/team.yaml", "skeleton-team/team.yaml"),
    "find templates -type f | sort; wc -l templates/fastbite-service/skeleton/k8s/app.yaml"])
L.step("Write the golden-path skeleton",
       "Create the files every new Fastbite service starts with, safe defaults included.",
       ["Slides 6–7", "~8 min"],
       [("Create the skeleton files", SKEL, {"max_lines": 12})],
       why=["<code>k8s/app.yaml</code> is Module 1's golden path as a template: <b>non-root</b>, <b>no privilege escalation</b>, all capabilities dropped, <b>resource requests and limits</b>, probes, and its own ServiceAccount. A developer who generates a service gets these without knowing they exist.",
            "<code>catalog-info.yaml</code> is the service's <b>catalog entry</b>, with the owner filled in from the form. Because the entry is created with the service, the dangling-owner problem from Module 5 cannot start here.",
            "Two <b>optional</b> pieces live in separate folders: <code>skeleton-db/</code> asks for a Database through the Module 4 API, and <code>skeleton-team/</code> creates the team's catalog entry. The template switches them on with an <code>if</code>."],
       check="<code>find</code> lists four skeleton files, and <code>app.yaml</code> is about 60 lines.",
       story="<b>Tuesday 09:20.</b> Marco turns the one good example into a skeleton. Everything Priya must get right is already right.")

# ------------------------------------------------------------------ 4
L.step("Write the template: the form and the steps",
       "Describe what a developer is asked, and what the scaffolder does with the answers.",
       ["Slides 8–9", "~7 min"],
       [("Create template.yaml", heredoc("templates/fastbite-service/template.yaml", "template.yaml") + "\nwc -l templates/fastbite-service/template.yaml", {"max_lines": 4})],
       why=["<b>The form</b> asks for only four things: a name, a description, the owning team, and two yes/no options. Everything else is decided by the platform. Fewer questions means less to get wrong.",
            "<b>The rules live in the form.</b> <code>pattern</code> limits names to lower-case letters, digits and dashes. The server enforces this, not just the web page, as you will see in step 8.",
            "<b>Steps run in order.</b> <code>fetch:template</code> fills the skeleton. The database and team steps run only when their <code>if</code> is true. The last step, <code>fastbite:publish:folder</code>, does not exist yet; step 5 builds it.",
            "<code>spec.owner</code> is the <b>platform team</b>: the people who maintain this template and answer for it."],
       check="The file is about 74 lines and defines one <code>parameters</code> block and four steps.")

# ------------------------------------------------------------------ 5
ACTION = (heredoc("fastbite-portal/packages/backend/src/fastbite.ts", "fastbite.ts") + """
cd fastbite-portal
yarn --cwd packages/backend add @backstage/plugin-scaffolder-node @backstage/backend-plugin-api > /dev/null 2>&1
grep -n "scaffolder-node\\|backend-plugin-api" packages/backend/package.json
sed -i "s#^backend.add(import('@backstage/plugin-scaffolder-backend-module-github'));#&\\nbackend.add(import('./fastbite'));#" packages/backend/src/index.ts
grep -n "fastbite" packages/backend/src/index.ts
yarn tsc > ../tsc.log 2>&1 && echo "type check passed" || { tail -8 ../tsc.log; false; }""")
L.step("Extend the scaffolder with your own action",
       "Write the missing publish step as a small TypeScript module, and register it in the back end.",
       ["Slide 10", "~8 min"],
       [("Write the action, install its two libraries, wire it in, type-check", ACTION, {"max_lines": 14, "timeout": 400})],
       why=["An <b>action</b> is a function with a name (<code>fastbite:publish:folder</code>), a typed <b>input and output</b>, and a handler. This one copies the finished files into a folder. On a real team the same slot holds <code>publish:github</code> or your company's Git host.",
            "It <b>refuses to overwrite</b> an existing folder. A template that silently replaces someone's work is a bad template.",
            "<code>createBackendModule</code> plugs the action into the scaffolder plugin. The two libraries it needs were added with <code>yarn add</code>; the last command is the type checker, and a clean run means the code is sound.",
            "Everything a template can do is limited by its <b>actions</b>. This is where a platform team puts its own conventions: registering in an inventory, opening a ticket, creating a cloud project."],
       check="Both library names appear in <code>package.json</code>, <code>index.ts</code> mentions <code>./fastbite</code>, and the last line is <b>type check passed</b>.")

# ------------------------------------------------------------------ 6
CONF = r'''cat > fastbite-portal/app-config.local.yaml <<EOF
backend:
  reading:
    allow:                   # the catalog may read files from our local "git server"
      - host: localhost:8099
  auth:
    externalAccess:
      - type: static
        options:
          token: \${PORTAL_TOKEN}
          subject: lab-curl
catalog:
  rules:
    - allow: [Component, System, API, Resource, Location, Group, User, Template]
  locations:
    - type: file
      target: $PWD/catalog/cluster.yaml
    - type: file
      target: $PWD/catalog/org.yaml
    - type: file
      target: $PWD/templates/fastbite-service/template.yaml
EOF
'''
START = r'''source .portal-env
mkdir -p repos
setsid nohup python3 -m http.server 8099 --bind 127.0.0.1 --directory repos > repos-server.log 2>&1 < /dev/null &
export FASTBITE_REPOS_DIR=$PWD/repos
cd fastbite-portal
setsid nohup yarn start > ../portal.log 2>&1 < /dev/null &
cd ..
for i in $(seq 1 70); do
  sleep 4
  curl -s -H "Authorization: Bearer $PORTAL_TOKEN" "localhost:7007/api/catalog/entities?filter=kind=template" 2>/dev/null | grep -q fastbite-service && { echo "portal ready after about $((i*4)) seconds"; break; }
done'''
HELPERS = "\n".join([heredoc("api.sh", "api.sh"), heredoc("register.sh", "register.sh"), heredoc("scaffold.py", "scaffold.py"), "chmod +x api.sh register.sh scaffold.py"])
CHECK = r'''./api.sh "catalog/entities?filter=kind=template" | python3 -c "
import json,sys
for e in json.load(sys.stdin): print('template:', e['metadata']['name'], '| owner:', e['spec']['owner'])"
echo "--- is our action registered?"
./api.sh scaffolder/v2/actions | python3 -c "
import json,sys
ids=[a['id'] for a in json.load(sys.stdin)]
print(len(ids), 'actions;', 'fastbite:publish:folder' in ids and 'ours is there' or 'ours is MISSING')"'''
L.step("Register the template and restart the portal",
       "Tell the catalog where the template lives, then run the portal with your new action.",
       ["Slide 11", "~7 min"],
       [("Update app-config.local.yaml", CONF),
        ("Add three small helper scripts", HELPERS),
        ("Start the portal and a tiny local file server", START, {"max_lines": 4, "timeout": 420}),
        ("Check the template and the action", CHECK, {"max_lines": 6})],
       why=["The config changed in three ways: <code>Template</code> joined the kinds the catalog accepts, the template file is a new location, and <code>backend.reading.allow</code> lets the catalog read from <code>localhost:8099</code>. We also dropped the hand-written draft <code>loyalty-api</code> from Module 5. The template will create it properly.",
            "<b>The little file server</b> stands in for Git hosting. The catalog only registers <b>URL</b> locations from outside, never file paths, so we serve the generated folders over HTTP. A real company registers the repository's URL the same way.",
            "<b>Three helpers</b> keep later commands short: <code>api.sh</code> calls the portal API with the token, <code>scaffold.py</code> asks the scaffolder to run a template and prints its log, <code>register.sh</code> registers a catalog file by URL.",
            "<code>FASTBITE_REPOS_DIR</code> tells our action where to write. It is an environment variable, not a template input, so a developer cannot point the output somewhere else."],
       check="The portal starts, the template list shows <code>fastbite-service</code>, and the action check prints <b>ours is there</b>.",
       story="<b>Tuesday 10:15.</b> The template is a catalog entry like everything else. Priya will find it under <b>Create</b>.")

# ------------------------------------------------------------------ 7
BAD = r'''source .portal-env
echo '{"name":"Order API!","description":"x","team":"checkout"}' > bad.json
./scaffold.py fastbite-service bad.json
echo "exit code: $?"
echo '{"description":"x","team":"checkout"}' > missing.json
./scaffold.py fastbite-service missing.json
echo "exit code: $?"'''
L.step("Try to break the form",
       "Send requests the rules should refuse, before sending a good one.",
       ["Slide 12", "~4 min"],
       [("Two bad requests", BAD, {"allow_fail": True, "max_lines": 8})],
       why=["Both were refused <b>by the server</b> before any step ran. The form's rules are not decoration: a script, a pipeline or an AI assistant that calls the API gets the same checks as someone using the web page.",
            "This is a <b>guardrail at the front door</b>. A developer cannot create a service called <code>Order API!</code> or leave out the name, whichever way they ask.",
            "Exit code <b>2</b> means rejected. Remember it for step 9."],
       check="The first request prints a <b>pattern</b> rejection for <code>name</code>, the second prints a <b>required property</b> rejection, and both exit with code 2.")

# ------------------------------------------------------------------ 8
RUN = r'''source .portal-env
export PORTAL_TOKEN
cat > order-status.json <<'EOF'
{"name":"order-status-api","description":"Shows a customer where their order is.","team":"checkout","database":false,"newTeam":false}
EOF
./scaffold.py fastbite-service order-status.json'''
TREE = r'''find repos/order-status-api -type f | sort
echo "--- the generated catalog entry:"
cat repos/order-status-api/catalog-info.yaml'''
L.step("Create the service from the template",
       "Run the golden path for real and look at what it produced.",
       ["Slide 13", "~6 min"],
       [("Run the template", RUN, {"max_lines": 24}),
        ("Look at the result", TREE, {"max_lines": 24})],
       why=["Four steps ran: fill the skeleton, <b>skip</b> the database, <b>skip</b> the team entry, publish. The log tells you which, and why.",
            "A complete, safe service now exists in <code>repos/order-status-api</code>. The team name and service name were filled in everywhere. The owner in <code>catalog-info.yaml</code> is <code>group:default/team-checkout</code>.",
            "The time printed is how long the portal took from request to finished. Compare it with the <b>days</b> Module 2's survey said new services take."],
       check="The log ends with <b>Run completed with status: completed</b> and <code>status: completed</code>, and <code>find</code> lists <code>catalog-info.yaml</code> and <code>k8s/app.yaml</code>.",
       story="<b>Tuesday 11:00.</b> Priya fills in the form. Under a second later, her repository exists.")

# ------------------------------------------------------------------ 9
APPLY1 = r'''who="--as=priya --as-group=team-checkout"
kubectl apply -f repos/order-status-api/k8s/ $who 2>&1 | cut -c1-210
sleep 8
kubectl -n checkout get deploy order-status-api
kubectl -n checkout get events --field-selector reason=FailedCreate -o custom-columns=OBJECT:.involvedObject.name,MESSAGE:.message | grep '^order-status' | tail -1 | cut -c1-200'''
FIX = r'''cat >> ../arch-lab/onboarding/developer-role.yaml <<'EOF'
  - apiGroups: [""]
    resources: [serviceaccounts]
    verbs: [get, list, watch, create, update, patch, delete]
EOF
kubectl apply --server-side --field-manager=fastbite-platform --force-conflicts -f ../arch-lab/onboarding/developer-role.yaml
echo "priya can create serviceaccounts in checkout: $(kubectl auth can-i create serviceaccounts -n checkout --as=priya --as-group=team-checkout)"
echo "priya can create serviceaccounts in payments: $(kubectl auth can-i create serviceaccounts -n payments --as=priya --as-group=team-checkout)"'''
APPLY2 = r'''who="--as=priya --as-group=team-checkout"
start=$SECONDS
kubectl apply -f repos/order-status-api/k8s/ $who
kubectl -n checkout rollout status deploy/order-status-api --timeout=120s
echo "ready $((SECONDS-start)) s after the apply"
kubectl -n checkout get deploy,svc order-status-api'''
CURL = r'''(kubectl -n checkout port-forward svc/order-status-api 18080:80 > /dev/null 2>&1 &)
sleep 3
curl -s localhost:18080
pkill -f "[p]ort-forward svc/order-status-api" || true'''
L.step("Deploy it as Priya, and find a gap",
       "Apply the generated manifests with Priya's permissions, not an admin's.",
       ["Slide 14", "~8 min"],
       [("First attempt", APPLY1, {"allow_fail": True, "max_lines": 14}),
        ("Fix the role (the file is the source of truth)", FIX, {"max_lines": 6, "from_parent": False}),
        ("Apply again", APPLY2, {"max_lines": 12, "timeout": 200}),
        ("Open the service", CURL, {"allow_fail": True})],
       why=["<b>The golden path and the role disagreed.</b> The template creates a ServiceAccount, but the <code>fastbite-developer</code> role file from Module 3 has no <code>serviceaccounts</code> rule, so a cluster built from that file alone would reject it. In the run captured here the first apply still went through (the sandbox cluster had kept an earlier grant), and the one visible symptom is the event: the pod was refused once because its ServiceAccount did not exist yet, then Kubernetes retried and it reached <code>1/1</code>.",
            "<b>Why test as the developer?</b> An admin would never have seen this. The first real user would have, on day one.",
            "<b>The fix is in the role file</b>, then applied. A role can only be trusted if the file and the cluster agree. We granted ServiceAccounts in <b>her namespace only</b>; the second check proves she still cannot create them in <code>payments</code>.",
            "Once the ServiceAccount existed, Kubernetes <b>retried by itself</b>: no one restarted anything."],
       check="The first attempt ends with the Deployment at <code>1/1</code> and an event naming the missing ServiceAccount. After the fix, the check prints <b>yes</b> for <code>checkout</code> and <b>no</b> for <code>payments</code>, <b>ready N s</b> prints, and the page returns the service's heading.",
       story="<b>Tuesday 11:20.</b> Marco deploys as Priya, not as himself. The first try fails in a way only a real user would hit.")

# ------------------------------------------------------------------ 10
STEP10A = r'''cat > loyalty.json <<'EOF'
{"name":"loyalty-api","description":"Points and rewards for regular customers.","team":"loyalty","database":false,"newTeam":true}
EOF
source .portal-env; export PORTAL_TOKEN
./scaffold.py fastbite-service loyalty.json
ls repos/loyalty-api'''
STEP10B = r'''./register.sh order-status-api catalog-info.yaml
./register.sh loyalty-api catalog-info.yaml
sleep 6
echo "--- before the team entry is registered:"
source .portal-env; export PORTAL_TOKEN
python3 check-orphans.py || true
./register.sh loyalty-api team.yaml
sleep 6
echo "--- after:"
python3 check-orphans.py'''
L.step("Fix the dangling owner for good",
       "Create <code>loyalty-api</code> with a brand-new team, register everything, and re-run Module 5's check.",
       ["Slide 15", "~7 min"],
       [("Create the service for a new team", STEP10A, {"max_lines": 22}),
        ("Register the files and check for dangling owners", STEP10B, {"allow_fail": True, "max_lines": 12})],
       why=["With <code>newTeam: true</code> the template ran the extra step and wrote <b>two</b> files: <code>catalog-info.yaml</code> (the service) and <code>team.yaml</code> (the team <code>team-loyalty</code>).",
            "The check proves it. Registered alone, the service still points at a team the catalog has never heard of: <b>1 dangling relation</b>. Once <code>team.yaml</code> is registered too, it reports <b>0</b>.",
            "<b>The principle:</b> a mistake that is possible by hand should be <b>impossible by template</b>. Module 5 found the gap. This module closed it at the source.",
            "Registration is a separate step here because our stand-in Git host cannot notify the catalog. With a real Git provider, new files are discovered automatically."],
       check="The first check lists <code>loyalty-api</code> as dangling; the second prints <b>0 dangling relation(s)</b>.")

# ------------------------------------------------------------------ 11
L.step("Record the result and clean up",
       "Write the new capability into the cluster snapshot, then stop everything and remove the demo service.",
       ["Slide 16", "~4 min"],
       [("Snapshot", """kubectl -n platform-system patch configmap platform-architecture --type merge \\
  -p '{"data":{"golden_path_template":"fastbite-service (Backstage scaffolder + custom action fastbite:publish:folder)"}}'
kubectl -n platform-system get cm platform-architecture -o jsonpath='{.data.golden_path_template}'; echo""", {"max_lines": 4}),
        ("Stop the portal and remove the demo service", """pkill -f "[y]arn start"; pkill -f "[b]ackstage-cli"; pkill -f "[h]ttp.server 8099"; sleep 3
kubectl delete -f repos/order-status-api/k8s/ --ignore-not-found | cut -c1-80
pgrep -f "[b]ackstage-cli" > /dev/null && echo "portal still running" || echo "portal stopped"
kubectl -n checkout get deploy""", {"allow_fail": True, "max_lines": 10})],
       why=["The cluster snapshot now names the template, so anyone (or any script) can see how services are meant to be created here.",
            "The demo service is removed so the <code>checkout</code> quota is free for later modules. The generated repository folders stay on disk."],
       check="The snapshot line names <code>fastbite-service</code>, the portal stops, and only <code>cart-api</code> and <code>cart-db</code> remain in <code>checkout</code>.")

meta = ["Level: intermediate", "~100 min", "Needs: Modules 1–5, Node.js 24", "Uses: Backstage scaffolder, TypeScript"]
mod = dict(
    title="Module 6 Lab — Software Templates and Golden Paths",
    eyebrow="Platform Engineering & DevEx · Module 6",
    intro="Turn the one good service into a template. A developer fills in a four-question form and gets a safe, catalogued, deployable service, and you write the custom step that makes it work.",
    meta=meta,
    story="<p>Priya's team needs a new service. Marco wants the safe way to be the <b>only easy way</b>: a <b>golden path</b>. He builds a Backstage template with the Module 1 security defaults, the Module 4 database as an option, and the catalog entry from Module 5 created automatically.</p>"
          "<p><b>What is real:</b> the template, the custom action, the task runs, the rejections, the deployment as Priya and the catalog results all ran for real in this lab. The <i>publish</i> step writes to a local folder because the course has no Git host; the template code is otherwise what you would use. The people and team names are fictional.</p>",
    steps=L.steps,
    cleanup="<p>The portal and file server are stopped and the demo service is deleted. Keep <code>portal-lab/</code>: Module 7 adds a pipeline to the generated services.</p>",
    summary="<ul class=\"rules\"><li>A <b>golden-path template</b> with a form, optional steps and the safe defaults built in.</li><li>A <b>custom scaffolder action</b> in TypeScript, wired into the Backstage back end.</li><li>Server-side <b>rejection</b> of bad input, and refusal to overwrite existing work.</li><li>A service deployed as a <b>developer, not an admin</b>, which exposed a gap between template and role.</li><li>A <b>dangling owner</b> fixed at the source, proved by Module 5's check.</li></ul>",
)
(MOD / "demo.html").write_text(lab_page(mod))
dest = MOD / "portal-lab"
if dest.exists(): shutil.rmtree(dest)
dest.mkdir(parents=True)
shutil.copytree(PL / "templates", dest / "templates")
for f in ("api.sh", "register.sh", "scaffold.py"): shutil.copy(PL / f, dest / f)
shutil.copy(PL / "fastbite-portal/packages/backend/src/fastbite.ts", dest / "fastbite.ts")
shutil.copytree(PL / "repos", dest / "repos-generated-example")
print("lab built:", len(L.steps), "steps")
