import sys, os, pathlib, shutil, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from common import *

VERS = check_versions()
MOD = ROOT / "Module13-Platform-As-A-Product"
MOD.mkdir(parents=True, exist_ok=True)
FILES = pathlib.Path(__file__).parent / "m13_files"
WORK = pathlib.Path(tempfile.mkdtemp(prefix="m13-"))
os.environ["PE_REWRITE"] = "5001:5000 registry:3=5001:5000 mirror.gcr.io/library/registry:3"
WHO = "--as=priya --as-group=team-checkout"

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
L = Lab(WORK / "product-lab")
pre = run("kubectl -n checkout get deploy cart-api -o name; kubectl -n payments get deploy payments-api -o name", WORK, allow_fail=True)
if "cart-api" not in pre or "payments-api" not in pre:
    raise SystemExit("Earlier-module state missing:\n" + pre)
# ------------------------------------------------------------------ 1
L.step("Check what the platform looks like today",
       "List what the platform has built so far and what teams are running on it.",
       ["Slide 3", "~3 min"],
       [("Terminal", """(cd arch-lab && ./coverage.sh)
kubectl get deploy -A --no-headers | grep -E '^(checkout|payments|catalog) ' | awk '{print $1"/"$2, $3, "ready"}'""", {"from_parent": True, "max_lines": 14}),
        ("Create this module's lab folder", 'mkdir -p product-lab && cd product-lab && echo "now in: $(basename "$PWD")"', {"from_parent": True})],
       why=["Twelve modules in, the platform has real parts in every plane. A <b>product</b> is more than its parts: it has <b>users</b>, a way to hear from them, a <b>roadmap</b> that is argued for, and <b>numbers</b> that say whether it works.",
            "This module does not install anything new. It <b>measures</b> what exists and decides what to do next."],
       check="Coverage shows every plane built except one capability marked <code>later</code>, and the team workloads are listed.",
       story="<b>Monday 09:00.</b> The CTO asks Marco one question: <i>\"Is the platform working?\"</i> \"We built a lot\" is an answer about <b>effort</b>. She wants one about <b>results</b>.",
       folder="folder that holds arch-lab/")

# ------------------------------------------------------------------ 2
L.step("Measure adoption: who is on the paved road?",
       "Check every team workload against the golden path's defaults and compute how much of the platform's advice is actually followed.",
       ["Slides 5–6", "~6 min"],
       [("Write the scorecard", heredoc("scorecard.py", "scorecard.py", mode=True) , {"max_lines": 4}),
        ("Run it", "./scorecard.py", {"max_lines": 24})],
       why=["Adoption is not <i>\"how many teams signed up\"</i>. It is <b>whether the things the platform recommends are really true of what runs</b>. The scorecard reads every Deployment in a team namespace and checks five defaults from earlier modules: non-root, limits, a readiness probe, a pinned image, and two or more replicas.",
            "The numbers are <b>real</b>, read from the cluster. They are also <b>uncomfortable</b>: not everything passes. That is the point. A platform that scores itself 100% is not measuring.",
            "Each <code>NO</code> is a <b>product question</b>, not a developer failing: if most workloads skip a default, perhaps the golden path makes it hard, or does not apply it automatically. The fix may be in the template (Module 6), not in a reminder.",
            "The script is under 40 lines and uses only <code>kubectl</code> and Python. A <b>portal scorecard</b> (Module 5) is this same idea with a nicer face."],
       check="A table lists each workload with <code>yes</code> or <code>NO</code> per default, followed by a percentage per check and an overall adoption figure.",
       story="<b>Monday 09:30.</b> Marco starts with the question that is cheapest to answer: of everything running on the platform, how much follows its advice?")

# ------------------------------------------------------------------ 3
L.step("Ask the users: a satisfaction survey",
       "Collect and summarise a sample survey of the platform's 30 developers: how good is each part, and would they recommend it?",
       ["Slides 7–8", "~6 min"],
       [("Create the sample data", heredoc("make_survey.py", "make_survey.py") + "\npython3 make_survey.py", {"max_lines": 6}),
        ("Write the report script and run it", heredoc("survey_report.py", "survey_report.py") + "\npython3 survey_report.py", {"max_lines": 24})],
       why=["Numbers from the cluster say what <b>is</b>. A survey says how it <b>feels</b>. You need both: a perfect scorecard with unhappy users means the platform is <b>obeyed, not liked</b>.",
            "<b>The data here is a seeded sample</b>, as in Module 2. Thirty fictional developers, the same file for every student. A real survey replaces the file and nothing else changes.",
            "The report sorts the areas <b>worst first</b>, because that is where the next effort should go. It also computes a <b>net promoter score</b>: the share of people who would enthusiastically recommend the platform, minus the share who would not. A positive score means more fans than critics; it is a trend to watch, not a grade.",
            "Note the split by team. An average can hide one team that is much less happy. Here the three teams look alike (7.3 each), which is itself information: the problem is <b>the platform</b>, not one team's experience of it. Where teams differ, <b>look at each</b>."],
       check="The areas are listed lowest first, a net promoter score is printed, and the three teams each show an average.",
       story="<b>Monday 11:00.</b> Marco sends a short survey and waits for answers. The first thing he notices is what people are <i>not</i> complaining about.")

# ------------------------------------------------------------------ 4
L.step("Decide what to build next: a scored roadmap",
       "Score eight candidate improvements with RICE and compare the ranking with what the survey and earlier modules found.",
       ["Slides 9–10", "~6 min"],
       [("Write the candidates", heredoc("roadmap.csv", "roadmap.csv"), {"max_lines": 12}),
        ("Score them", heredoc("rice.py", "rice.py") + "\npython3 rice.py", {"max_lines": 14})],
       why=["<b>RICE</b> scores an idea as <b>Reach</b> (how many people), times <b>Impact</b> (how much, 1 to 3), times <b>Confidence</b> (how sure you are), divided by <b>Effort</b> (how long). It does not give the right answer. It makes the <b>argument visible</b>, so people disagree about a number instead of about a person.",
            "<b>The inputs are judgements</b>, written by the team from what earlier modules found. The arithmetic is exact. The estimates are not. Say so when you present it.",
            "Look at what ranks first: the cheap, wide fixes beat the big, impressive ones. <b>Better docs</b> scores high because everyone is affected and the effort is small. A <b>secret manager</b> matters, but costs a lot and the team is not sure, so it ranks lower <i>today</i>.",
            "Tie the list to evidence: the lowest survey area, the gaps from Modules 3, 5, 9 and 12. <b>A roadmap built from user pain and measured gaps is a product roadmap.</b> One built from the team's favourite technology is a hobby."],
       check="Eight items are ranked with a score. Documentation and support, the two lowest survey areas, appear near the top.",
       story="<b>Monday 14:00.</b> Marco has a list of everything he could build. He needs to explain, in one slide, why this and not that.")

# ------------------------------------------------------------------ 5
DEPREC = r'''cat > deprecated-images.yaml <<'EOF'
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingAdmissionPolicy
metadata: {name: deprecated-images}
spec:
  failurePolicy: Fail
  matchConstraints:
    resourceRules:
      - apiGroups: ["apps"]
        apiVersions: ["v1"]
        operations: ["CREATE", "UPDATE"]
        resources: ["deployments"]
  variables:
    - name: images
      expression: "object.spec.template.spec.containers.map(c, c.image)"
  validations:
    - expression: "!variables.images.exists(i, i.contains('nginx-unprivileged:1.30'))"
      message: "nginx-unprivileged 1.30 is deprecated: use 1.31 (see the platform release notes)"
---
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingAdmissionPolicyBinding
metadata: {name: deprecated-images}
spec:
  policyName: deprecated-images
  validationActions: [Warn]
  matchResources:
    namespaceSelector:
      matchExpressions: [{key: team, operator: Exists}]
EOF
kubectl apply -f deprecated-images.yaml
sleep 6'''
TRYOLD = f'''kubectl create deployment old --image=quay.io/nginx/nginx-unprivileged:1.30.1-alpine -n checkout {WHO} --dry-run=server 2>&1 | grep -v "PodSecurity" | sed -E "s/^Warning: .*denied request: /WARNING: /; s/^error: .*denied request: /REFUSED: /" | cut -c1-170'''
L.step("Retire something without breaking anyone",
       "Deprecate an old image version in two stages: first warn, later refuse. Test both as Priya.",
       ["Slides 11–12", "~7 min"],
       [("Stage 1: write the rule so it only warns", DEPREC, {"max_lines": 4}),
        ("Priya uses the old version", TRYOLD, {"max_lines": 5, "allow_fail": True}),
        ("The running workloads were not touched", "kubectl -n checkout get deploy cart-api --no-headers | awk '{print $1, $2, \"ready\"}'", {"max_lines": 2}),
        ("Stage 2: switch from warn to refuse", """kubectl patch validatingadmissionpolicybinding deprecated-images --type merge -p '{"spec":{"validationActions":["Deny"]}}'
sleep 6""", {"max_lines": 3}),
        ("Priya tries again", TRYOLD, {"max_lines": 5, "allow_fail": True})],
       why=["Every platform has to <b>take things away</b>: old versions, old templates, old APIs. Done abruptly, it breaks people and costs trust. Done in <b>stages</b>, it is routine.",
            "Stage 1 sets the binding to <code>Warn</code>. The request <b>succeeds</b>, and <code>kubectl</code> prints a warning that names the problem and the fix. Nobody is stopped, everybody is told. Stage 2 changes <b>one word</b>, <code>Warn</code> to <code>Deny</code>, and the same request is refused.",
            "Between the two stages is a <b>period of time</b>, which is a product decision, announced in release notes and in the portal. The mechanism is only a switch. <b>The kindness is in the notice.</b>",
            "Running workloads are not touched: the rule applies when someone creates or updates a Deployment. Existing ones keep running on the old version until their owners next change them. This is why <b>policy-as-code is a better way to deprecate than an email</b>: it tells the person at the moment they are about to do the thing."],
       check="Stage 1 prints a <b>warning</b> and the dry-run Deployment is accepted. After the switch the same request is <b>refused</b>. <code>cart-api</code> is untouched.",
       story="<b>Tuesday 09:00.</b> An old image version has a known problem. Marco wants it gone in a month, without a single surprise for anyone.")

# ------------------------------------------------------------------ 6
L.step("Show what it costs: team and platform spend",
       "Add up what each namespace asks for, price it with stated assumptions, and see how much of the total is the platform itself.",
       ["Slides 13–14", "~5 min"],
       [("Write and run the showback script", heredoc("showback.py", "showback.py") + "\npython3 showback.py", {"max_lines": 16})],
       why=["<b>Showback</b> means showing each team what it uses, so the cost is <b>visible</b>. (<b>Chargeback</b> goes further and bills for it.) Teams that can see a number manage it.",
            "The script adds up the <b>requested</b> CPU and memory of running pods per namespace. Requests are what the cluster <b>reserves</b>, so they are what costs money, whether or not the pods use it.",
            "<b>The prices are assumed</b>, printed at the bottom, and are not any provider's real bill. The requests are real. Replace the two constants and the same script gives your numbers.",
            "The last line matters most to a platform team: <b>how much of the total is the platform itself</b>. Prometheus, Crossplane and the rest cost something. If overhead is large compared with what teams use, the platform has to justify it. If it is small, it is cheap to keep. <b>In this build only Crossplane was running as platform overhead</b>: Module 11's monitoring stack was not part of this cluster state, so on a cluster that has it the platform's share would be higher."],
       check="Each namespace is listed with CPU, memory and a monthly cost, labelled <code>team</code> or <code>platform</code>, and a final line gives the platform's share.",
       story="<b>Tuesday 11:30.</b> The finance lead asks what the platform costs. Marco answers with a number, and with the share of it that is not his team's.")

# ------------------------------------------------------------------ 7
L.step("Report back, and record it",
       "Put the four numbers on one page, store it in the cluster next to the architecture record, and answer the CTO's question.",
       ["Slide 16", "~5 min"],
       [("Write the report", """./scorecard.py | tail -1 > .adoption
python3 survey_report.py | grep "Net promoter" > .nps
python3 rice.py | sed -n 2p | cut -c6-47 | sed 's/ *$//' > .top
python3 showback.py | tail -2 | head -1 > .cost
cat > product-report.txt <<EOF
Platform report
  Adoption:   $(sed 's/^Paved-road adoption: //' .adoption)
  Satisfaction: $(cat .nps) (sample data)
  Next on the roadmap: $(cat .top)
  Cost:       $(cat .cost)
EOF
cat product-report.txt""", {"max_lines": 8}),
        ("Store it with the architecture record", """kubectl -n platform-system create configmap platform-product-report --from-file=report=product-report.txt --dry-run=client -o yaml | kubectl apply -f - | sed 's/ configured/ updated/'
kubectl -n platform-system patch configmap platform-architecture --type merge -p '{"data":{"next_slice":"ai-assist","product_report":"platform-product-report"}}'
kubectl -n platform-system get cm platform-architecture -o jsonpath='{.data.product_report}'; echo""", {"max_lines": 5}),
        ("Remove the demo rule", "kubectl delete validatingadmissionpolicybinding,validatingadmissionpolicy deprecated-images | sed 's/.*\\///; s/ \"/ /; s/\" deleted.*/ deleted/'", {"max_lines": 3})],
       why=["A <b>product report</b> is four numbers a non-engineer can read: <b>is it used</b> (adoption), <b>is it liked</b> (satisfaction), <b>what comes next</b> (roadmap), and <b>what does it cost</b>. It is short on purpose.",
            "It lives in the cluster next to the architecture record from Module 3, so it can be <b>read by a portal</b> or <b>updated by a pipeline</b>. A report in a slide deck goes stale; one that a script writes does not.",
            "The demo deprecation rule is removed so it does not affect later modules. A real one stays until its stage-2 date and beyond.",
            "<b>What is real and what is not:</b> adoption and resource requests come from the live cluster. The survey is sample data and the roadmap inputs are estimates. The report says so beside each number."],
       check="The report prints four lines, the ConfigMap is updated, and the demo rule is deleted.")

meta = ["Level: intermediate", "~90 min", "Needs: Modules 1–12, kubectl, Python 3", "Uses: kubectl, ValidatingAdmissionPolicy, Python 3 standard library"]
mod = dict(
    title="Module 13 Lab — Operating the Platform as a Product",
    eyebrow="Platform Engineering & DevEx · Module 13",
    intro="Measure what the platform has become: who follows it, who likes it, what to build next, how to retire things kindly, and what it costs. Four numbers, one report.",
    meta=meta,
    story="<p>The CTO asks Marco: <i>\"Is the platform working?\"</i> He cannot answer with a list of what he built. He needs <b>adoption, satisfaction, a defended roadmap and a cost</b>. The platform has to be run like a product, with a customer, a backlog and a number.</p>",
    outro="<p><b>What is real:</b> the adoption scorecard and the resource requests come from the live cluster, and the deprecation warning and refusal are real admission results. <b>What is not:</b> the survey is a <b>seeded sample</b>, the roadmap inputs are the team's <b>estimates</b>, and the prices are <b>assumed</b>. The page says which is which.</p>",
    steps=L.steps,
    cleanup="<p>Nothing needs removing. Keep <code>platform-product-report</code> in <code>platform-system</code>. The demo deprecation rule was deleted at the end of the last step. The cluster can stay up for Module 14.</p>",
    summary="<ul class=\"rules\"><li>Measure <b>adoption</b> by what is true of what runs, not by sign-ups.</li><li>Ask users, and <b>read the worst score first</b>.</li><li>Argue for the roadmap with a <b>visible score</b>, built from evidence.</li><li><b>Deprecate in stages</b>: warn, then refuse. The kindness is in the notice.</li><li>Show <b>cost</b>, and the platform's own share of it.</li></ul>",
)
(MOD / "demo.html").write_text(lab_page(mod))
dest = MOD / "product-lab"
if dest.exists(): shutil.rmtree(dest)
dest.mkdir()
for f in ("scorecard.py", "make_survey.py", "platform_survey.csv", "survey_report.py", "roadmap.csv", "rice.py", "showback.py", "deprecated-images.yaml", "product-report.txt"):
    if (WORK / "product-lab" / f).exists(): shutil.copy(WORK / "product-lab" / f, dest / f)
print("lab built:", len(L.steps), "steps")
