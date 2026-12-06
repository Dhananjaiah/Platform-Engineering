import sys, pathlib, shutil, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from common import *

VERS = check_versions()
MOD = ROOT / "Module05-Backstage-Portal"
(MOD / "img").mkdir(parents=True, exist_ok=True)
WORK = pathlib.Path(tempfile.mkdtemp(prefix="m05-"))
shutil.copytree(ROOT / "Module03-Platform-Architecture" / "arch-lab", WORK / "arch-lab")
# Module 4 marked the data capability built; recreate that state for this folder layout
run("sed -i 's/^data,\\(.*\\),planned$/data,\\1,built/' arch-lab/capabilities.csv", WORK)
L = Lab(WORK / "portal-lab")

pre = run("kubectl -n checkout get database cart-db -o name; kubectl -n platform-system get cm platform-architecture -o name; node --version", WORK, allow_fail=True)
if "cart-db" not in pre or not pre.strip().splitlines()[-1].startswith("v" + VERS["node"].split(".")[0]):
    raise SystemExit("Module 4 state or Node 24 missing:\n" + pre)

SECRET = pathlib.Path(__file__).parent  # unused marker

# ------------------------------------------------------------------ 1
L.step("Check the tools and the cluster",
       "Confirm Node.js 24, Yarn, and the Fastbite services from Modules 1 to 4. The portal will read them.",
       ["Slide 3", "~3 min"],
       [("Terminal", """node --version
yarn --version
kubectl get deploy -A -l team
kubectl -n checkout get databases""", {"from_parent": True}),
        ("Create this module's lab folder", 'mkdir -p portal-lab && cd portal-lab && echo "now in: $(basename "$PWD")"', {"from_parent": True})],
       why=["<b>Backstage needs a current Node.js LTS.</b> The 0.9.4 scaffolding tool refuses to run on Node 22 and asks for 24.15 or newer; this lab uses Node 24.23.0. If your <code>node --version</code> is older, install Node 24 first (for example with <code>nvm install 24</code>).",
            "<b>Yarn 1.22 (classic)</b> is the package manager the generated app expects.",
            "The services listed come from Modules 1–4. They carry a <code>team</code> label. That label is how the portal will learn who owns what."],
       check="Node prints <code>v24.x</code>, Yarn prints <code>1.22.x</code>, and the Deployment list shows <code>cart-api</code>, <code>menu-api</code>, <code>payments-api</code> and the <code>cart-db</code> Database.",
       story="<b>Monday 09:00.</b> Priya has been at Fastbite for three weeks. Today's question in Slack: “Who owns payments-api, and what does cart-api talk to?” Nobody knows without asking around. Marco opens a terminal.",
       folder="folder that holds arch-lab/")

# ------------------------------------------------------------------ 2
L.step("Create the Backstage app",
       "Generate a complete Backstage portal and install its dependencies.",
       ["Slide 5", "~5 min"],
       [("Scaffold the app", """echo fastbite-portal | npx --yes @backstage/create-app@0.9.4 --path fastbite-portal 2>&1 | tail -12""", {"max_lines": 16, "timeout": 590})],
       why=["<code>create-app</code> asks for an app name. We pass it on the command line so the lab is repeatable; on your machine you can run the command without the <code>echo</code> and type the name.",
            "The version is <b>pinned</b> (<code>0.9.4</code>) so your result matches this page. It then runs <code>yarn install</code> and a TypeScript check, which is why it takes a few minutes.",
            "You now own a normal Node project: a React front end, a Node back end and an in-memory database for local use."],
       check="The output ends with <b>Successfully created fastbite-portal</b>.")

# ------------------------------------------------------------------ 3
L.step("Look inside the app",
       "Find out what the scaffolding gave you before you change anything.",
       ["Slide 6", "~4 min"],
       [("Terminal", """cat fastbite-portal/backstage.json
ls fastbite-portal fastbite-portal/packages
echo "--- plugins wired into the back end:"
grep -o "backend-plugin-[a-z-]*\\|plugin-[a-z-]*-backend" fastbite-portal/packages/backend/package.json | sort -u""", {"max_lines": 40}),
        ("Where the catalog reads its data", "grep -n 'locations:' -A12 fastbite-portal/app-config.yaml | head -16")],
       why=["<code>packages/app</code> is the web front end; <code>packages/backend</code> is the server with <b>plugins</b> for the catalog, scaffolder (Module 6), search, TechDocs and more.",
            "<code>app-config.yaml</code> is the single configuration file. Under <code>catalog.locations</code> the example app reads sample files from disk. We will point it at <b>Fastbite's real services</b> instead.",
            "<b>Rule:</b> never edit <code>app-config.yaml</code> for your own settings. Put them in <code>app-config.local.yaml</code>, which overrides it and stays out of Git."],
       check="You can name the two packages (<code>app</code>, <code>backend</code>) and see <code>type: file</code> locations in the config.")

# ------------------------------------------------------------------ 4
GEN = r'''cat > gen-catalog.py <<'EOF'
#!/usr/bin/env python3
"""Turn what is running in the cluster into Backstage catalog entities."""
import json, subprocess

def kube(*args):
    return json.loads(subprocess.check_output(["kubectl", *args, "-o", "json"], text=True))["items"]

teams = sorted({ns["metadata"]["labels"]["team"]
                for ns in kube("get", "ns", "-l", "platform.fastbite.io/managed-by=onboard-team")})
deploys = [d for d in kube("get", "deploy", "-A", "-l", "team")
           if d["metadata"]["labels"].get("platform.fastbite.io/managed-by") != "crossplane"]
dbs = kube("get", "databases.platform.fastbite.io", "-A")

docs = ["""apiVersion: backstage.io/v1alpha1
kind: System
metadata:
  name: fastbite-ordering
  description: Everything a hungry customer touches between the menu and the doorbell.
spec:
  owner: group:default/platform-team"""]
for t in teams:
    docs.append(f"""apiVersion: backstage.io/v1alpha1
kind: Group
metadata:
  name: team-{t}
  description: The {t} team.
spec:
  type: team
  parent: engineering
  children: []""")
for d in deploys:
    m = d["metadata"]
    needs = ", ".join("resource:default/" + b["metadata"]["name"] for b in dbs
                      if b["metadata"]["namespace"] == m["namespace"])
    docs.append(f"""apiVersion: backstage.io/v1alpha1
kind: Component
metadata:
  name: {m['name']}
  description: {m['name']} (namespace {m['namespace']}, {d['spec']['replicas']} replicas).
  annotations:
    fastbite.io/namespace: {m['namespace']}
spec:
  type: service
  lifecycle: production
  owner: group:default/team-{m['labels']['team']}
  system: fastbite-ordering
  dependsOn: [{needs}]""")
for b in dbs:
    m = b["metadata"]
    docs.append(f"""apiVersion: backstage.io/v1alpha1
kind: Resource
metadata:
  name: {m['name']}
  description: PostgreSQL database ({b['spec']['size']}) requested through the platform Database API.
  annotations:
    fastbite.io/namespace: {m['namespace']}
spec:
  type: database
  owner: group:default/team-{m['namespace']}
  system: fastbite-ordering""")
print("\n---\n".join(docs))
EOF
mkdir -p catalog
python3 gen-catalog.py > catalog/cluster.yaml
echo "entities generated:"; grep '^kind:' catalog/cluster.yaml | sort | uniq -c'''
ORG = r'''cat > catalog/org.yaml <<'EOF'
apiVersion: backstage.io/v1alpha1
kind: Group
metadata:
  name: engineering
  description: All of Fastbite engineering.
spec:
  type: organization
  children: [platform-team]
---
apiVersion: backstage.io/v1alpha1
kind: Group
metadata:
  name: platform-team
  description: Builds and runs the internal developer platform.
spec:
  type: team
  parent: engineering
  children: []
---
apiVersion: backstage.io/v1alpha1
kind: User
metadata:
  name: marco
spec:
  profile:
    displayName: Marco Rossi
  memberOf: [platform-team]
---
apiVersion: backstage.io/v1alpha1
kind: User
metadata:
  name: priya
spec:
  profile:
    displayName: Priya Nair
  memberOf: [team-checkout]
EOF
cat > catalog/draft.yaml <<'EOF'
apiVersion: backstage.io/v1alpha1
kind: Component
metadata:
  name: loyalty-api
  description: Draft service for a loyalty programme. Not deployed yet.
spec:
  type: service
  lifecycle: experimental
  owner: group:default/team-loyalty
  system: fastbite-ordering
EOF
grep -c '^kind:' catalog/org.yaml catalog/draft.yaml'''
L.step("Build the catalog from what is really running",
       "Generate catalog entities from the cluster, and add the people and the teams.",
       ["Slides 7–9", "~8 min"],
       [("Write the generator and run it", GEN, {"max_lines": 12}),
        ("Describe the organisation, and one draft service", ORG, {"max_lines": 8})],
       why=["The Backstage catalog is a set of small YAML files called <b>entities</b>: <code>Component</code> (a service), <code>Resource</code> (a database), <code>System</code> (a group of them), <code>Group</code> and <code>User</code>. Each declares an <b>owner</b> and, for a component, what it <code>dependsOn</code>.",
            "Writing these by hand rots. So the generator <b>reads the truth from the cluster</b>: the <code>team</code> label becomes the owner, and the Crossplane <code>Database</code> from Module 4 becomes a <code>Resource</code> that <code>cart-api</code> depends on.",
            "Notice what is <b>not</b> invented: no entity exists for the Crossplane-managed <code>cart-db</code> Deployment. The platform created it, so the catalog lists the <i>Database</i>, the thing a human asked for.",
            "<code>draft.yaml</code> describes <code>loyalty-api</code>, a service someone is planning, owned by a team (<code>team-loyalty</code>) that does <b>not exist yet</b>. Keep that in mind; we will check for it later."],
       check="The generator reports <b>3 Component</b> (one per team-labelled Deployment), <b>1 Resource</b> (the Database), <b>3 Group</b> (one per onboarded team) and <b>1 System</b>.",
       story="<b>Monday 09:20.</b> Instead of asking around, Marco decides the answer should live in one place that never goes stale: a catalog built from the cluster itself.")

# ------------------------------------------------------------------ 5
CONF = r'''cat > fastbite-portal/app-config.local.yaml <<EOF
backend:
  auth:
    externalAccess:          # lets scripts (and this lab's curl) call the API
      - type: static
        options:
          token: \${PORTAL_TOKEN}
          subject: lab-curl
catalog:
  rules:
    - allow: [Component, System, API, Resource, Location, Group, User]
  locations:
    - type: file
      target: $PWD/catalog/cluster.yaml
    - type: file
      target: $PWD/catalog/org.yaml
    - type: file
      target: $PWD/catalog/draft.yaml
EOF
echo "export PORTAL_TOKEN=$(openssl rand -hex 16)" > .portal-env
wc -l fastbite-portal/app-config.local.yaml'''
START = r'''source .portal-env
cd fastbite-portal
setsid nohup yarn start > ../portal.log 2>&1 < /dev/null &
cd ..
for i in $(seq 1 60); do
  sleep 4
  curl -s -H "Authorization: Bearer $PORTAL_TOKEN" localhost:7007/api/catalog/entities 2>/dev/null | grep -q apiVersion && { echo "portal ready after about $((i*4)) seconds"; break; }
done
sed -E 's/\x1b\[[0-9;]*m//g; s/^[0-9T:.Z-]+ //' portal.log | grep -E "Plugin initialization complete|Listening on" | cut -c1-170'''
L.step("Point the portal at your catalog, and start it",
       "Add your own settings, then run the portal on your machine.",
       ["Slide 10", "~6 min"],
       [("Write app-config.local.yaml", CONF),
        ("Start the portal", START, {"max_lines": 10, "timeout": 400})],
       why=["<code>catalog.locations</code> now lists three files. The catalog reads them on start and then on a schedule, so edits show up without a restart.",
            "<code>externalAccess</code> gives scripts a <b>static token</b>. The API rejects anonymous calls by default, which is the safe choice. The token is random and kept in <code>.portal-env</code>; never commit it.",
            "<code>yarn start</code> runs the web app on <b>port 3000</b> and the back end on <b>7007</b>. The first start compiles everything, which is why we wait.",
            "The database is <b>in memory</b>: stop the portal and the catalog is rebuilt from the YAML on next start. That is fine here because Git and the cluster are the real source."],
       check="The log shows <code>Plugin initialization complete</code> naming the catalog, and a line about listening on port 7007.",
       story="<b>Monday 09:40.</b> Marco opens localhost:3000. Backstage is running — with Fastbite's own data in it.")

# ------------------------------------------------------------------ 6
QUERY = r'''source .portal-env
api() { curl -s -H "Authorization: Bearer $PORTAL_TOKEN" "localhost:7007/api/catalog/$1"; }
echo "--- how many of each kind?"
api "entity-facets?facet=kind" | python3 -c "
import json,sys
for f in json.load(sys.stdin)['facets']['kind']: print(f\"{f['count']:>3}  {f['value']}\")"
echo "--- every component: owner and dependencies"
api "entities?filter=kind=component" | python3 -c "
import json,sys
for e in sorted(json.load(sys.stdin), key=lambda e: e['metadata']['name']):
    rel = {}
    for r in e.get('relations', []): rel.setdefault(r['type'], []).append(r['targetRef'].split('/')[-1])
    print(f\"{e['metadata']['name']:<13} owner={','.join(rel.get('ownedBy', ['-'])):<14} dependsOn={','.join(rel.get('dependsOn', ['-']))}\")"'''
L.step("Ask the catalog the question from Slack",
       "Answer “who owns it and what does it depend on?” with one API call.",
       ["Slide 11", "~4 min"],
       [("Query the catalog API", QUERY, {"max_lines": 20})],
       why=["Everything the web page shows comes from this same <b>HTTP API</b>. That matters: scripts, CI pipelines and AI assistants (Module 14) can ask the same questions a person asks.",
            "The catalog <b>computed relations</b> from the files: <code>ownedBy</code>, <code>partOf</code> and <code>dependsOn</code>. A <code>dependsOn: [resource:default/cart-db]</code> in one file and a <code>Resource</code> in another became a link between them.",
            "This is the answer to Monday's Slack thread, in under a second, and it can never be older than the last generation of the file."],
       check="<code>cart-api</code> shows <code>owner=team-checkout</code> and <code>dependsOn=cart-db</code>, and each service has the owning team you expect.")

# ------------------------------------------------------------------ 7
ORPH = r'''source .portal-env
api() { curl -s -H "Authorization: Bearer $PORTAL_TOKEN" "localhost:7007/api/catalog/$1"; }
cat > check-orphans.py <<'EOF'
#!/usr/bin/env python3
"""List relations that point at an entity the catalog does not have."""
import json, os, sys, urllib.request, urllib.parse

H = {"Authorization": "Bearer " + os.environ["PORTAL_TOKEN"]}
def get(path):
    req = urllib.request.Request("http://localhost:7007/api/catalog/" + path, headers=H)
    try:
        return json.load(urllib.request.urlopen(req))
    except urllib.error.HTTPError as e:
        return None if e.code == 404 else sys.exit(e)

def by_name(ref):                       # "group:default/team-x" -> "group/default/team-x"
    kind, rest = ref.split(":", 1)
    return kind + "/" + rest

bad = 0
for e in get("entities"):
    me = f"{e['kind'].lower()}:{e['metadata'].get('namespace','default')}/{e['metadata']['name']}"
    for r in e.get("relations", []):
        if r["type"] in ("ownedBy", "dependsOn", "partOf") and get("entities/by-name/" + by_name(r["targetRef"])) is None:
            print(f"MISSING  {me}  --{r['type']}-->  {r['targetRef']}")
            bad += 1
print(f"{bad} dangling relation(s)")
sys.exit(1 if bad else 0)
EOF
python3 check-orphans.py'''
L.step("Find the catalog's blind spot",
       "The catalog accepts links to things that do not exist. Write a check that finds them.",
       ["Slide 12", "~5 min"],
       [("Look for dangling relations", ORPH, {"allow_fail": True, "max_lines": 8})],
       why=["Remember <code>loyalty-api</code>, owned by <code>team-loyalty</code>? That team has no entity. The catalog <b>accepted the file anyway</b> and recorded an <code>ownedBy</code> link to nothing.",
            "Same lesson as Module 3's network policy: <b>accepted is not the same as correct</b>. A catalog full of ownerless services is the exact problem it was built to remove.",
            "<code>check-orphans.py</code> exits with <b>1</b> when it finds one, so a pipeline can fail on it (Module 7). In Module 6, creating a service from a template will also create its team entity, so this cannot happen."],
       check="The script reports <b>1 dangling relation(s)</b> and names <code>loyalty-api</code> and <code>group:default/team-loyalty</code>.")

# ------------------------------------------------------------------ 8
VAL = r'''source .portal-env
cat > bad-entity.json <<'EOF'
{"entity":{"apiVersion":"backstage.io/v1alpha1","kind":"Component","metadata":{"name":"Order API!"},
 "spec":{"type":"service","lifecycle":"production"}},"location":"url:http://localhost/bad"}
EOF
curl -s -X POST -H "Authorization: Bearer $PORTAL_TOKEN" -H 'Content-Type: application/json' \
  -d @bad-entity.json localhost:7007/api/catalog/validate-entity | python3 -c "
import json,sys
for e in json.load(sys.stdin)['errors']: print(e['message'].split(' To learn more')[0])"'''
VAL2 = r'''source .portal-env
python3 - <<'EOF' > good-entity.json
import json
print(json.dumps({"entity": {"apiVersion": "backstage.io/v1alpha1", "kind": "Component",
  "metadata": {"name": "order-api"}, "spec": {"type": "service", "lifecycle": "production", "owner": "group:default/team-checkout"}},
  "location": "url:http://localhost/good"}))
EOF
curl -s -o /dev/null -w "valid entity -> HTTP %{http_code}\n" -X POST -H "Authorization: Bearer $PORTAL_TOKEN" -H 'Content-Type: application/json' -d @good-entity.json localhost:7007/api/catalog/validate-entity'''
L.step("Validate an entity before it reaches the catalog",
       "Ask the catalog to check a file without registering it.",
       ["Slide 13", "~4 min"],
       [("Send a bad entity", VAL, {"max_lines": 6}),
        ("Send a good one", VAL2)],
       why=["The catalog has a <b>validation endpoint</b>. It runs the same rules as real registration but stores nothing. The name <code>Order API!</code> breaks the naming rule (letters, digits and <code>- _ .</code> only), and the message says exactly why.",
            "A bad file that lands in Git otherwise fails <b>silently</b>: the entity simply never appears. Calling this endpoint from CI turns that into a failed check on the pull request.",
            "Note what validation does <b>not</b> catch: the dangling owner from step 7 is a valid file. Two different checks, two different mistakes."],
       check="The bad entity prints the naming-rule message; the good one prints <code>HTTP 200</code>.")

# ------------------------------------------------------------------ 9  screenshots
SHOT_JS = r'''const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1280,height:900}});
await pg.goto('http://localhost:3000');await pg.waitForTimeout(4000);
const g=pg.getByRole('button',{name:/enter/i});if(await g.count())await g.first().click();
await pg.waitForTimeout(3000);
await pg.goto('http://localhost:3000/catalog?filters%5Bkind%5D=component&filters%5Buser%5D=all');await pg.waitForTimeout(5000);
await pg.screenshot({path:process.argv[2]+'/catalog.png'});
await pg.setViewportSize({width:1280,height:1500});
await pg.goto('http://localhost:3000/catalog/default/component/cart-api');await pg.waitForTimeout(6000);
await pg.screenshot({path:process.argv[2]+'/cart-api.png'});await b.close()})();'''
(WORK / "shot.js").write_text(SHOT_JS)
run(f"node {WORK}/shot.js {MOD}/img", WORK, timeout=180)
L.step("See it in the browser",
       "Open the portal as a developer would.",
       ["Slide 14", "~4 min"],
       [("Terminal", """echo "Open http://localhost:3000 in your browser, then click: Enter  (guest sign-in)."
echo "Catalog -> Kind: Component -> cart-api"
curl -s -o /dev/null -w "front end: HTTP %{http_code}\\n" localhost:3000""")],
       why=["The first page asks you to sign in. <b>Guest</b> sign-in is for local use only; A real setup uses single sign-on, which this course does not build.",
            "The <b>Catalog</b> page lists every component with its owner and lifecycle. The entity page for <code>cart-api</code> shows the owner, the system, and the <b>Depends on resources</b> card that links to <code>cart-db</code>.",
            "Click the owner. You land on the team and see everything it owns. That click replaces the Slack thread."],
       check="You can open <code>cart-api</code>, click <code>team-checkout</code>, and see it owns <code>cart-api</code> and <code>cart-db</code>.")
L.steps[-1]["blocks"].append(dict(type="html", html='<figure class="shot"><img src="img/catalog.png" alt="Backstage catalog listing the Fastbite services" style="max-width:100%;border:1px solid #d5dde4;border-radius:8px"><figcaption>The catalog page, captured from this run.</figcaption></figure>'
                                  '<figure class="shot"><img src="img/cart-api.png" alt="The cart-api entity page" style="max-width:100%;border:1px solid #d5dde4;border-radius:8px"><figcaption>The cart-api entity page, captured from this run.</figcaption></figure>'))

# ------------------------------------------------------------------ 10
L.step("Record the capability and stop the portal",
       "Update the inventory and the cluster snapshot, then shut the portal down cleanly.",
       ["Slide 15", "~4 min"],
       [("Update the inventory and snapshot", """sed -i 's/^portal,\\(.*\\),planned$/portal,\\1,built/' ../arch-lab/capabilities.csv
(cd ../arch-lab && ./coverage.sh)
source .portal-env
n=$(curl -s -H "Authorization: Bearer $PORTAL_TOKEN" localhost:7007/api/catalog/entities | python3 -c "import json,sys; print(len(json.load(sys.stdin)))")
built=$(awk -F, 'NR>1 && $5=="built"' ../arch-lab/capabilities.csv | wc -l); total=$(($(wc -l < ../arch-lab/capabilities.csv)-1))
kubectl -n platform-system patch configmap platform-architecture --type merge \\
  -p "{\\"data\\":{\\"capabilities_built\\":\\"$built/$total\\",\\"portal\\":\\"Backstage (create-app 0.9.4), $n catalog entities\\"}}"
kubectl -n platform-system get cm platform-architecture -o jsonpath='{.data}'; echo""", {"max_lines": 14}),
        ("Stop the portal", """pkill -f "[y]arn start"; pkill -f "[b]ackstage-cli"; sleep 3
pgrep -f "[b]ackstage-cli" > /dev/null && echo "portal still running" || echo "portal stopped\"""", {"allow_fail": True})],
       why=["The <code>developer-control</code> plane moved from 1/4 to <b>2/4</b>: the portal is built. The snapshot now says how many entities the catalog holds.",
            "Stopping the portal discards its in-memory database. Start it again any time with <code>cd fastbite-portal && source ../.portal-env && yarn start</code>; the catalog rebuilds from the files in seconds."],
       check="Coverage shows <code>developer-control 2/4</code> and the snapshot mentions Backstage; the last line reads <code>portal stopped</code>.")

meta = ["Level: intermediate", "~90 min", "Needs: Modules 1–4, Node.js 24", "Uses: Backstage (create-app 0.9.4)"]
mod = dict(
    title="Module 5 Lab — Backstage: Your Developer Portal",
    eyebrow="Platform Engineering & DevEx · Module 5",
    intro="Create a real Backstage portal, fill its catalog from the Fastbite cluster, and answer “who owns this and what does it depend on?” with one click.",
    meta=meta,
    story="<p>Three weeks in, Priya still cannot tell who owns which service. Marco builds the <b>front door</b> of the platform: a catalog fed by what is really running. Services, databases, teams and people, all linked.</p>"
          "<p><b>What is real:</b> the Backstage app, its install, the catalog and every API answer in this lab ran for real. The screenshots come from the same run. The people (Priya, Marco) and the draft service are fictional sample data.</p>",
    steps=L.steps,
    cleanup="<p>The portal is stopped. The folder <code>portal-lab/fastbite-portal</code> is a normal project: keep it, Module 6 adds software templates to it. The cluster objects from earlier modules stay.</p>",
    summary="<ul class=\"rules\"><li>A real <b>Backstage</b> app, scaffolded and run locally on Node 24.</li><li>A catalog <b>generated from the cluster</b>: services, a database, teams, people, one system.</li><li>The catalog <b>API</b>, with a token, answering ownership and dependency questions.</li><li>A <b>validation</b> check and a <b>dangling-relation</b> check that catch two different kinds of mistake.</li><li>The <code>developer-control</code> plane at 2/4, recorded in the cluster.</li></ul>",
)
(MOD / "demo.html").write_text(lab_page(mod))
dest = MOD / "portal-lab"
if dest.exists(): shutil.rmtree(dest)
dest.mkdir()
for f in ("gen-catalog.py", "check-orphans.py"):
    shutil.copy(WORK / "portal-lab" / f, dest / f)
shutil.copytree(WORK / "portal-lab" / "catalog", dest / "catalog")
shutil.copy(WORK / "portal-lab" / "fastbite-portal" / "app-config.local.yaml", dest / "app-config.local.yaml.example")
print("lab built:", len(L.steps), "steps")
