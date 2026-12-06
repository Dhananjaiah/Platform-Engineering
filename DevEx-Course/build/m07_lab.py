import sys, os, pathlib, shutil, tempfile, re
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from common import *

VERS = check_versions()
MOD = ROOT / "Module07-CICD-Pipelines"
MOD.mkdir(exist_ok=True)
FILES = pathlib.Path(__file__).parent / "m07_files"
M5, M6 = ROOT / "Module05-Backstage-Portal" / "portal-lab", ROOT / "Module06-Templates-Golden-Paths" / "portal-lab"
WORK = pathlib.Path(tempfile.mkdtemp(prefix="m07-"))
# sandbox only: Docker Hub is rate-limited here, so the registry image is fetched from a mirror (see SANDBOX-NOTES.md)
os.environ["PE_REWRITE"] = "5001:5000 registry:3=5001:5000 mirror.gcr.io/library/registry:3"

def heredoc(path, src, mode=None):
    body = f"mkdir -p {pathlib.Path(path).parent}\ncat > {path} <<'EOF'\n{(FILES / src).read_text().rstrip()}\nEOF"
    return body + (f"\nchmod +x {path}" if mode else "")

# ---- recreate what Modules 3-6 left on a student's machine (not shown on the page)
shutil.copytree(ROOT / "Module03-Platform-Architecture" / "arch-lab", WORK / "arch-lab")
run("""sed -i 's/^data,\\(.*\\),planned$/data,\\1,built/; s/^portal,\\(.*\\),planned$/portal,\\1,built/' arch-lab/capabilities.csv""", WORK)
PL = WORK / "portal-lab"; PL.mkdir()
shutil.copytree(M5 / "catalog", PL / "catalog")
shutil.copytree(M6 / "templates", PL / "templates")
for f in ("gen-catalog.py",): shutil.copy(M5 / f, PL / f)
for f in ("api.sh", "register.sh", "scaffold.py"): shutil.copy(M6 / f, PL / f)
run("""echo fastbite-portal | npx --yes @backstage/create-app@0.9.4 --path fastbite-portal > /dev/null 2>&1
cp """ + str(M6 / "fastbite.ts") + """ fastbite-portal/packages/backend/src/fastbite.ts
cd fastbite-portal
yarn --cwd packages/backend add @backstage/plugin-scaffolder-node @backstage/backend-plugin-api > /dev/null 2>&1
sed -i "s#^backend.add(import('@backstage/plugin-scaffolder-backend-module-github'));#&\\nbackend.add(import('./fastbite'));#" packages/backend/src/index.ts
cd ..
echo "export PORTAL_TOKEN=$(openssl rand -hex 16)" > .portal-env
python3 gen-catalog.py > catalog/cluster.yaml
chmod +x api.sh register.sh scaffold.py""", PL, timeout=590)
CONF = f"""backend:
  reading:
    allow:
      - host: localhost:8099
  auth:
    externalAccess:
      - type: static
        options:
          token: ${{PORTAL_TOKEN}}
          subject: lab-curl
catalog:
  rules:
    - allow: [Component, System, API, Resource, Location, Group, User, Template]
  locations:
    - type: file
      target: {PL}/catalog/cluster.yaml
    - type: file
      target: {PL}/catalog/org.yaml
    - type: file
      target: {PL}/templates/fastbite-service/template.yaml
"""
(PL / "fastbite-portal" / "app-config.local.yaml").write_text(CONF)

L = Lab(PL)
pre = run("kubectl -n checkout get database cart-db -o name; kubectl auth can-i create serviceaccounts -n checkout --as=priya --as-group=team-checkout; docker version --format '{{.Server.Version}}'; node --version", PL, allow_fail=True)
if "cart-db" not in pre or "yes" not in pre or "v24" not in pre:
    raise SystemExit("Earlier-module state missing:\n" + pre)

# ------------------------------------------------------------------ 1
L.step("Check what Module 6 left behind",
       "Confirm the template, the cluster and a working Docker.",
       ["Slide 3", "~3 min"],
       [("Terminal", """ls
ls templates/fastbite-service
docker version --format 'docker engine {{.Server.Version}}'
kubectl auth can-i create serviceaccounts -n checkout --as=priya --as-group=team-checkout""")],
       why=["You need <code>portal-lab/</code> with the <code>fastbite-service</code> template from Module 6, and <b>Docker</b>: a pipeline builds container images, so it needs an engine to build them.",
            "The last command confirms the role fix from Module 6 is still in place. The service we create today relies on it."],
       check="You see <code>templates</code> and <code>fastbite-portal</code>, a Docker engine version, and <code>yes</code>.",
       story="<b>Wednesday 09:00.</b> Priya's service from last week is just files. Nothing builds it, tests it, or puts it in front of the cluster. Today she wants her change live without asking anyone. Marco's answer is a pipeline, and the first thing it needs is a place to run.",
       folder="portal-lab/")

# ------------------------------------------------------------------ 2
L.step("Get a pipeline runner",
       "Install <code>act</code>, a tool that runs a GitHub Actions workflow on your own machine.",
       ["Slide 5", "~6 min"],
       [("Install act", "go install github.com/nektos/act@v0.2.99 2>&1 | tail -2; act --version"),
        ("Pull the images the pipeline will use", """for img in ghcr.io/catthehacker/ubuntu:act-latest ghcr.io/hadolint/hadolint:v2.15.1 ghcr.io/anchore/syft:v1.57.2; do
  docker pull -q $img
done""", {"max_lines": 6, "timeout": 500})],
       why=["A <b>pipeline</b> is a workflow file in the repository. On GitHub it runs on GitHub's machines; with <code>act</code> the <b>same file</b> runs on yours, in a container. That makes it testable before you push.",
            "<code>act</code> v0.2.99 is installed with Go here. This version asks for a newer Go and your Go will download it on its own, as the first line shows. If you have no Go, <code>brew install act</code> or the project's release page work too.",
            "Three images: a <b>runner</b> image to run steps in, <code>hadolint</code> to lint Dockerfiles, and <code>syft</code> to list what is inside an image. All three versions are pinned, because a pipeline that changes under you is not a pipeline you can trust."],
       check="<code>act version 0.2.99</code> prints, and three image names are listed.")

# ------------------------------------------------------------------ 3
L.step("Run a registry next to the cluster",
       "Give the pipeline somewhere to push images that the cluster can pull from.",
       ["Slide 6", "~5 min"],
       [("Start the registry", """docker rm -f kind-registry > /dev/null 2>&1 || true
docker run -d --restart=always --name kind-registry --network kind -p 127.0.0.1:5001:5000 registry:3 | cut -c1-12
sleep 2
curl -s localhost:5001/v2/ && echo " <- registry answers"
curl -s localhost:5001/v2/_catalog; echo"""),
        ("Tell the cluster nodes where localhost:5001 is", """for node in $(kind get nodes --name fastbite-platform); do
  docker exec $node mkdir -p /etc/containerd/certs.d/localhost:5001
  printf '[host."http://kind-registry:5000"]\\n' | docker exec -i $node tee /etc/containerd/certs.d/localhost:5001/hosts.toml > /dev/null
  echo "$node: configured"
done""")],
       why=["An image registry stores the images a pipeline builds. This is <b>Distribution 3</b> running as a container on the same Docker network as the cluster.",
            "On your machine the registry is <code>localhost:5001</code>. Inside the cluster, <code>localhost</code> means the node itself, so each node is told: “when you see <code>localhost:5001</code>, fetch from <code>kind-registry:5000</code>”. This is the standard kind local-registry pattern.",
            "It uses plain HTTP, which is fine for a lab on one machine and wrong for anything shared. A real registry uses TLS and logins."],
       check="The registry answers with <code>{}</code>, the catalog is empty, and both nodes say <b>configured</b>.")

# ------------------------------------------------------------------ 4
SKEL = "\n".join([
    heredoc("templates/fastbite-service/skeleton/Dockerfile", "Dockerfile"),
    heredoc("templates/fastbite-service/skeleton/site/index.html", "site-index.html"),
    heredoc("templates/fastbite-service/skeleton/tests/smoke.sh", "smoke.sh", mode=True),
    heredoc("templates/fastbite-service/skeleton/.github/workflows/ci.yaml", "ci.yaml"),
    heredoc("templates/fastbite-service/skeleton/deploy.sh", "deploy.sh", mode=True),
    heredoc("templates/fastbite-service/skeleton/.gitignore", "gitignore"),
    heredoc("templates/fastbite-service/skeleton/k8s/app.yaml", "k8s-app.yaml"),
    "cd templates/fastbite-service/skeleton && find . -type f | sort"])
L.step("Teach the template about pipelines",
       "Add a Dockerfile, a test, a workflow and a deploy script to the golden path, so every new service gets them.",
       ["Slides 7–9", "~10 min"],
       [("Write the pipeline files into the skeleton", SKEL, {"max_lines": 14})],
       why=["<b>Dockerfile</b>: two lines. A pinned, non-root nginx image plus the site. The web page is baked into the image, so the same image runs everywhere.",
            "<b>tests/smoke.sh</b>: starts the built image and checks what a customer would see: the service's name and its owner. It prints <code>FAIL</code> and stops on the first thing that is wrong.",
            "<b>.github/workflows/ci.yaml</b>: the pipeline, five steps in order: <b>lint, build, smoke test, software bill of materials, push</b>. Each tool's version is pinned. Note what is not in it: <b>no cluster credentials</b>. The pipeline can build and publish, but it cannot touch the cluster.",
            "<b>deploy.sh</b> is run by a person (or, from Module 8, by GitOps). It takes the <b>image digest</b> the pipeline recorded and applies the manifest. A digest identifies exact bytes; a tag like <code>latest</code> can be moved.",
            "<b>k8s/app.yaml</b> loses its ConfigMap, since the content is now in the image, and gains an <code>__IMAGE__</code> placeholder."],
       check="<code>find</code> lists nine files including <code>.github/workflows/ci.yaml</code>, <code>Dockerfile</code> and <code>tests/smoke.sh</code>.",
       story="<b>Wednesday 09:40.</b> Marco does not write a pipeline for Priya's service. He writes it <b>once, into the template</b>, so Priya's service and every future one get it.")

# ------------------------------------------------------------------ 5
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
MAKE = r'''source .portal-env
cat > eta.json <<'EOF'
{"name":"eta-api","description":"Tells a customer when their food arrives.","team":"checkout","database":false,"newTeam":false}
EOF
./scaffold.py fastbite-service eta.json | grep -v "Writing file"
find repos/eta-api -type f | sort'''
GIT = r'''pkill -f "[y]arn start"; pkill -f "[b]ackstage-cli"; pkill -f "[h]ttp.server 8099"
cd repos/eta-api
git init -q -b main .
git add -A
git -c user.name=priya -c user.email=priya@fastbite.example commit -qm "Create eta-api from the golden path"
git log --oneline'''
L.step("Create a service and put it in Git",
       "Run the updated template and turn the result into a Git repository.",
       ["Slide 10", "~7 min"],
       [("Start the portal (same as Module 6)", START, {"max_lines": 3, "timeout": 420}),
        ("Create eta-api", MAKE, {"max_lines": 20}),
        ("Stop the portal and make the first commit", GIT, {"allow_fail": True, "max_lines": 4})],
       why=["The template's skeleton changed, so the next service gets the pipeline. <code>eta-api</code> now has the Dockerfile, the workflow, the smoke test and the deploy script, with its name and team filled in.",
            "The pipeline names the image after the <b>Git commit</b> (<code>git rev-parse --short HEAD</code>). That is why Git comes first: every image can be traced back to exactly the code that made it.",
            "The portal is only needed to create the service, so it is stopped again."],
       check="<code>find</code> lists the pipeline files for <code>eta-api</code> and <code>git log</code> shows one commit.",
       story="<b>Wednesday 10:30.</b> Priya fills in the form for <code>eta-api</code>, the service that tells a customer when their food will arrive.")

# ------------------------------------------------------------------ 6
ACT = "act push --bind -W .github/workflows/ci.yaml -P ubuntu-latest=ghcr.io/catthehacker/ubuntu:act-latest --pull=false"
FILTER = r' 2>&1 | grep -E "Run Main|Success - Main|Failure - Main|PASS|FAIL|built |pushed |components|Job (succeeded|failed)" | sed -E "s/^\[ci\/pipeline\] +//; s/ \[[0-9.]+(ms|s)\]$//"'
L.step("Run the pipeline",
       "Push a commit's worth of work through lint, build, test, SBOM and publish.",
       ["Slide 11", "~6 min"],
       [("Run it", f"cd repos/eta-api\nstart=$SECONDS\n{ACT}{FILTER}\necho \"pipeline took $((SECONDS-start)) s\"", {"max_lines": 30, "timeout": 400})],
       why=["Each <b>Run Main</b> line is one step of the workflow, and each must succeed before the next starts. A failure stops the pipeline right there.",
            "<b>Lint</b> found nothing to complain about. <b>Build</b> made an image named after the commit. <b>Smoke test</b> started it and checked two facts a customer would see. The <b>SBOM</b> step listed every package inside the image (more on that next). <b>Push</b> published it and recorded the digest.",
            "Total time: a few seconds, because Docker's cache already holds the base image. A first run on a fresh machine is slower."],
       check="Every step shows a green success mark, the smoke test prints two <b>PASS</b> lines, and the last line says <b>Job succeeded</b>.",
       story="<b>Wednesday 10:45.</b> Priya pushes. For the first time, nothing is left to remember.")

# ------------------------------------------------------------------ 7
L.step("Look at what the pipeline left behind",
       "Inspect the image record, the SBOM and the registry.",
       ["Slide 12", "~5 min"],
       [("Terminal", """cd repos/eta-api
echo "image the pipeline recorded:"; cat image.txt
echo "--- tags in the registry:"
curl -s localhost:5001/v2/eta-api/tags/list; echo
echo "--- the SBOM, first packages:"
python3 -c "
import json
d = json.load(open('sbom.json'))
print(d['bomFormat'], d['specVersion'], '|', len(d['components']), 'components')
for c in d['components'][:6]: print(' ', c['name'], c['version'])"
echo "--- is the page in the image?"
. ./build.env; docker run --rm --entrypoint cat "$IMAGE" /usr/share/nginx/html/index.html""", {"max_lines": 24})],
       why=["<b>image.txt</b> holds a reference with a <b>digest</b> (<code>sha256:…</code>). That is the identity of these exact bytes. Deploying the digest instead of a tag means what you tested is what runs.",
            "The <b>SBOM</b> (software bill of materials) lists what the image contains, in the <b>CycloneDX</b> format. You cannot answer “are we affected by this new vulnerability?” unless you know what you shipped. A scanner can match it against known vulnerabilities.",
            "The registry now has one tag, the commit hash. The page's text really is inside the image."],
       check="<code>image.txt</code> shows a <code>@sha256:</code> reference, the registry lists one tag for <code>eta-api</code>, and the SBOM prints a component count.")

# ------------------------------------------------------------------ 8
BREAK1 = f"""cd repos/eta-api
sed -i '/Owned by/d' site/index.html
git -c user.name=priya -c user.email=priya@fastbite.example commit -qam "Tidy the home page"
{ACT}{FILTER}
echo "exit code: ${{PIPESTATUS[0]}}"
echo "--- tags in the registry:"
curl -s localhost:5001/v2/eta-api/tags/list; echo"""
L.step("Break it on purpose: a failing test",
       "Commit a change that removes the owner from the home page, and watch the pipeline refuse it.",
       ["Slide 13", "~5 min"],
       [("A careless commit", BREAK1, {"allow_fail": True, "max_lines": 24, "timeout": 400}),
        ("Undo it", "cd repos/eta-api && git reset -q --hard HEAD~1 && git log --oneline | head -3")],
       why=["The smoke test printed <b>FAIL</b> for the owner line, the step failed, and the pipeline <b>stopped</b>. The SBOM and push steps never ran. The registry has no new tag: <b>a change that breaks the page can never reach the cluster</b>.",
            "This is what a <b>pipeline</b> is for. A human reviewer might skim past a deleted line; the test does not.",
            "The last command removes the bad commit so the next step starts clean."],
       check="The smoke test shows <b>FAIL</b>, the job failed, and the registry still lists exactly one tag.",
       story="<b>Wednesday 11:30.</b> Priya tidies the home page and, without noticing, deletes the owner line.")

# ------------------------------------------------------------------ 9
BREAK2 = f"""cd repos/eta-api
printf 'USER root\\n' >> Dockerfile
git -c user.name=priya -c user.email=priya@fastbite.example commit -qam "Run as root, it is simpler"
{ACT}{FILTER}
echo "exit code: ${{PIPESTATUS[0]}}"
echo "--- what hadolint said:"
docker run --rm -i ghcr.io/hadolint/hadolint:v2.15.1 < Dockerfile | sed -E 's/\\x1b\\[[0-9;]*m//g'"""
L.step("Break it again: a policy violation",
       "Commit a Dockerfile that runs as root, and see the lint step stop it.",
       ["Slide 14", "~4 min"],
       [("A risky commit", BREAK2, {"allow_fail": True, "max_lines": 20, "timeout": 400}),
        ("Undo it", "cd repos/eta-api && git reset -q --hard HEAD~1 && git log --oneline | head -3 && tail -2 Dockerfile")],
       why=["The <b>very first step</b> failed: <code>hadolint</code> reported rule <b>DL3002</b>, “Last USER should not be root”. Nothing was built, tested or pushed. Failing early is cheaper than failing late.",
            "Module 1 made the cluster refuse a root pod. This catches it <b>one stage earlier</b>, in the developer's own pull request, with a message that says what to change. The cluster check remains as the last line of defence.",
            "Policy in a pipeline and policy in the cluster are <b>two layers</b>, not duplicates. Module 12 adds a third at admission."],
       check="The pipeline fails in the <b>Lint</b> step, hadolint lists <b>DL3002</b>, and after the undo the Dockerfile ends with the <code>COPY</code> line.",
       story="<b>Wednesday 13:00.</b> A teammate adds <code>USER root</code> because a permission error was annoying.")

# ------------------------------------------------------------------ 10
L.step("Deploy the tested image, as Priya",
       "Run the pipeline on the clean commit again, then deploy exactly the image it recorded.",
       ["Slide 15", "~7 min"],
       [("Pipeline, then deploy by digest", f"""cd repos/eta-api
start=$SECONDS
{ACT}{FILTER}
mid=$SECONDS
./deploy.sh --as=priya --as-group=team-checkout 2>&1 | grep -v "Waiting for"
end=$SECONDS
echo "pipeline $((mid-start)) s + deploy $((end-mid)) s = $((end-start)) s from commit to running"
echo "image running in the cluster:"
kubectl -n checkout get deploy eta-api -o jsonpath='{{.spec.template.spec.containers[0].image}}'; echo""", {"max_lines": 24, "timeout": 500}),
        ("Open the service", """(kubectl -n checkout port-forward svc/eta-api 18081:80 > /dev/null 2>&1 &)
sleep 3
curl -s localhost:18081
pkill -f "[p]ort-forward svc/eta-api" || true""", {"allow_fail": True})],
       why=["<b>A finding from this run:</b> the pipeline ran twice on the <b>same commit</b> and published two <b>different digests</b>. Builds are not bit-for-bit repeatable (the build records timestamps), and the <b>tag</b> now points at the newer one. That is exactly why we deploy the digest in <code>image.txt</code>: a tag can be moved, a digest cannot.",
            "<code>deploy.sh</code> ran as <b>Priya</b>, with her own namespace-only permissions. The Deployment is accepted by the cluster's restricted pod rules because the template made it that way.",
            "<b>Look at who needed cluster access:</b> only the deploy step. The pipeline itself never held a kubeconfig. That is deliberate, and a problem too: <b>somebody still has to run <code>deploy.sh</code></b>. Module 8 replaces that person with GitOps."],
       check="The pipeline succeeds again, the deployment rolls out, the image shown is a <code>@sha256:</code> reference <b>different from step 7's</b>, and the page shows the service's heading and owner.",
       story="<b>Wednesday 14:00.</b> The pipeline built and published; now someone has to put the tested image in front of customers. Priya does it herself.")

# ------------------------------------------------------------------ 11
L.step("Measure it, record it, clean up",
       "Update the inventory and snapshot, and remove the demo service.",
       ["Slide 16", "~5 min"],
       [("Is it running?", """kubectl -n checkout get pods -l app=eta-api --no-headers | awk '{print "pod:", $1, $2, $3}'""", {"max_lines": 4}),
        ("Update the inventory and snapshot", """sed -i 's/^build_test,\\(.*\\),planned$/build_test,\\1,built/; s/^artifact_storage,\\(.*\\),planned$/artifact_storage,\\1,built/' ../arch-lab/capabilities.csv
(cd ../arch-lab && ./coverage.sh)
built=$(awk -F, 'NR>1 && $5=="built"' ../arch-lab/capabilities.csv | wc -l); total=$(($(wc -l < ../arch-lab/capabilities.csv)-1))
kubectl -n platform-system patch configmap platform-architecture --type merge \\
  -p "{\\"data\\":{\\"capabilities_built\\":\\"$built/$total\\",\\"ci_pipeline\\":\\"workflow in golden path: lint, build, smoke test, SBOM, push by digest\\",\\"next_slice\\":\\"deliver_verify\\"}}"
kubectl -n platform-system get cm platform-architecture -o jsonpath='{.data}'; echo""", {"max_lines": 14}),
        ("Remove the demo service", """kubectl delete -n checkout deploy/eta-api svc/eta-api serviceaccount/eta-api | cut -c1-80
kubectl -n checkout get deploy""", {"allow_fail": True})],
       why=["<b>Lead time for changes</b> is one of the five DORA numbers from Module 2. With a pipeline you can measure it from the commit itself. Step 10 printed it: <b>seconds</b> from commit to running, and nobody had to ask for anything. Compare that with the days of waiting Module 2's survey found.",
            "The inventory moves again: <code>build_test</code> and <code>artifact_storage</code> are built, so <code>integration-delivery</code> goes from 0/3 to 2/3.",
            "The registry keeps running for Module 8, which deploys from it."],
       check="Coverage shows <code>integration-delivery</code> at <b>2/3</b>, the snapshot names the pipeline, and only <code>cart-api</code> and <code>cart-db</code> remain in <code>checkout</code>.")

meta = ["Level: intermediate", "~100 min", "Needs: Modules 1–6, Docker, Go (for act)", "Uses: GitHub Actions workflow (via act), hadolint, syft, Distribution registry"]
mod = dict(
    title="Module 7 Lab — CI/CD: A Pipeline in Every Golden Path",
    eyebrow="Platform Engineering & DevEx · Module 7",
    intro="Give every generated service a pipeline that lints, builds, tests, inventories and publishes its image, then deploy the tested image by digest, as a developer.",
    meta=meta,
    story="<p>Last week Priya's service was only files. Marco adds the missing machinery <b>once, to the template</b>: a workflow, a test, a Dockerfile and a deploy script. A service created from it gets a pipeline for free.</p>"
          "<p><b>What is real:</b> the workflow ran in a real runner, the images were really built, tested, scanned for contents and pushed to a real registry, and the cluster pulled the result by digest. Every pass and every failure on this page happened. The only simplification: the pipeline is run locally with <code>act</code> instead of on GitHub's machines.</p>",
    steps=L.steps,
    cleanup="<p>The demo service is deleted. <b>Keep the registry</b> (<code>kind-registry</code>) and <code>portal-lab/</code>: Module 8 deploys from them. To remove the registry: <code>docker rm -f kind-registry</code>.</p>",
    summary="<ul class=\"rules\"><li>A <b>pipeline in the golden path</b>: lint, build, smoke test, SBOM, push by digest.</li><li>A local <b>registry</b> the cluster pulls from.</li><li>Two <b>failures that stopped bad changes</b>: a broken page and a root container.</li><li>A deploy of an exact <b>digest</b> by a developer, not an admin.</li><li><b>Integration-delivery</b> at 2/3 in the inventory.</li></ul>",
)
(MOD / "demo.html").write_text(lab_page(mod))
dest = MOD / "pipeline-lab"
if dest.exists(): shutil.rmtree(dest)
dest.mkdir()
shutil.copytree(PL / "templates", dest / "templates")
g = dest / "eta-api-example"; g.mkdir()
for p in (PL / "repos" / "eta-api").rglob("*"):
    if p.is_file() and ".git/" not in str(p) and p.name not in ("build.env", "image.txt", "sbom.json", "page.html"):
        t = g / p.relative_to(PL / "repos" / "eta-api"); t.parent.mkdir(parents=True, exist_ok=True); shutil.copy(p, t)
print("lab built:", len(L.steps), "steps")
