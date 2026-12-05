import sys, pathlib, shutil
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from common import *

VERS = check_versions()
MOD = ROOT / "Module02-DevEx-Fundamentals"
LAB_DIR = MOD / "devex-lab"
if LAB_DIR.exists(): shutil.rmtree(LAB_DIR)
L = Lab(LAB_DIR)
GOOD_IMG = VERS["app_image"]

# Module 2 builds on Module 1's cluster and its recorded baseline
pre = L.run("kubectl -n platform-system get cm platform-baseline -o name && kubectl -n catalog get deploy menu-api -o name", allow_fail=True)
if "platform-baseline" not in pre or "menu-api" not in pre:
    raise SystemExit("Module 1 state missing (cluster, platform-baseline, catalog/menu-api). Run build/m01_lab.py first.")

L.step("Check what Module 1 left behind",
       "Confirm the cluster, the <code>menu-api</code> service and the baseline you recorded are still there.",
       ["Slide 3", "~2 min"],
       [("Terminal", """kubectl config current-context
kubectl -n catalog get deploy menu-api
kubectl -n platform-system get cm platform-baseline -o jsonpath='{.data}'; echo""")],
       why=["Everything in this module measures the <b>same cluster</b> from Module 1. If these commands fail, run the Module 1 lab first.",
            "<code>platform-baseline</code> is the 'before' number set. By the end you will add a <code>devex-scorecard</code> next to it."],
       check="You see <code>kind-fastbite-platform</code>, <code>menu-api 2/2</code>, and the baseline JSON with <code>manual_yaml_lines</code>.",
       story="<b>Wednesday 10:00.</b> Marco's manager asks a fair question: <i>“We built a golden path. Are developers actually faster?”</i> Marco has a feeling. He needs numbers. He asks Priya, who has a fresh pair of eyes, to help measure.",
       folder="anywhere")

L.step("Set up a deploy ledger and a source repo",
       "Create a small git repo for <code>menu-api</code> and a ledger file that records every deployment. These two things give you all five DORA metrics.",
       ["Slide 7", "~4 min"],
       [("Create the workspace", """mkdir -p devex-lab && cd devex-lab
git init -q menu-api-src
git -C menu-api-src config user.name "Priya"
git -C menu-api-src config user.email "priya@fastbite.example"
echo 'deployed_at,commit_at,sha,planned,succeeded' > deploys.csv
echo 'failed_at,recovered_at' > recoveries.csv
cat deploys.csv recoveries.csv""", {"from_parent": True}),
        ("Create helper functions", """cat > lib.sh <<'EOF'
# commit <message>   -> makes a real commit, prints its short sha
commit()      { ( cd menu-api-src && echo "$1" >> changes.txt && git add -A && git commit -qm "$1" && git rev-parse --short HEAD ); }
# commit_time <sha>  -> the commit's real timestamp (epoch seconds)
commit_time() { git -C menu-api-src show -s --format=%ct "$1"; }
# ship <sha>         -> deploy that commit, wait for the rollout, append a ledger row
ship() {
  local sha=$1 ok=0
  kubectl -n catalog set env deploy/menu-api APP_COMMIT="$sha" >/dev/null
  kubectl -n catalog rollout status deploy/menu-api --timeout=60s >/dev/null 2>&1 && ok=1
  echo "$(date +%s),$(commit_time "$sha"),$sha,1,$ok" >> deploys.csv
}
EOF
cat lib.sh""", {"max_lines": 20})],
       folder="devex-lab/ (created by the first command)",
       why=["<b>Change lead time</b> needs two timestamps: when the commit was made (from git) and when it was running in production (from the rollout). <code>ship</code> records both.",
            "The ledger has one row per deployment, with two flags: <code>planned</code> (a normal release or an incident response?) and <code>succeeded</code>. Those two flags are all that change fail rate and rework rate need.",
            "This is deliberately small. DORA's own guidance says building precise pipelines for these numbers may not be worth it at first — a ledger you actually keep beats a dashboard nobody trusts."],
       check="<code>deploys.csv</code> and <code>recoveries.csv</code> each show a header row, and <code>lib.sh</code> defines <code>commit</code>, <code>commit_time</code> and <code>ship</code>.")

L.step("Ship four normal changes",
       "Make four real commits and deploy each to the cluster. Each commit waits a little longer before shipping, like code waiting for review.",
       ["Slides 5–6", "~3 min"],
       [("Terminal", """source lib.sh
for n in 1 2 3 4; do
  sha=$(commit "feature change $n")
  sleep $((n * 2))            # stand-in for review and CI wait
  ship "$sha"
  echo "shipped $sha"
done
echo; cat deploys.csv""", {"max_lines": 20}),
        ("Cross-check against what Kubernetes itself recorded", """kubectl -n catalog get rs -l app=menu-api \\
  -o custom-columns=REVISION:.metadata.annotations.deployment\\\\.kubernetes\\\\.io/revision,CREATED:.metadata.creationTimestamp,DESIRED:.spec.replicas \\
  --sort-by=.metadata.creationTimestamp""")],
       why=["Every <code>ship</code> changes an environment variable, which changes the pod template, which makes the Deployment create a <b>new ReplicaSet</b> and roll over to it. Each ReplicaSet is a permanent record of a deployment.",
            "The ledger's <code>deployed_at</code> and the ReplicaSet <code>creationTimestamp</code> agree. Kubernetes gives you <b>deployment frequency for free</b>; it cannot give you lead time, because it has never seen your commit.",
            "The gap grows by two seconds per row because of the <code>sleep</code>. In a real team that gap is hours or days of review, CI and approval — usually the biggest part of lead time."],
       check="<code>deploys.csv</code> has 4 rows, each with <code>planned=1</code> and <code>succeeded=1</code>, and the ReplicaSet list shows the matching new revisions.")

L.step("Break a deploy on purpose, then recover",
       "Ship a change with a typo in the image tag. Watch the rollout fail safely, roll back, and record both events.",
       ["Slide 8", "~4 min"],
       [("Ship the bad change", f"""source lib.sh
sha=$(commit "bad change: typo in image tag")
failed_at=$(date +%s)
kubectl -n catalog set image deploy/menu-api app={GOOD_IMG}-typo >/dev/null
kubectl -n catalog rollout status deploy/menu-api --timeout=20s
echo "rollout exit code: $?"
echo "$(date +%s),$(commit_time $sha),$sha,1,0" >> deploys.csv     # planned deploy, FAILED
echo $failed_at > .failed_at""", {"allow_fail": True}),
        ("Is the service still up?", """kubectl -n catalog get pods -l app=menu-api
kubectl -n catalog port-forward svc/menu-api 8082:80 >/dev/null 2>&1 &
pf=$!; sleep 3; curl -s -o /dev/null -w 'menu-api answers: HTTP %{http_code}\\n' localhost:8082/; kill $pf""", {"max_lines": 12}),
        ("Roll back and record the recovery", """kubectl -n catalog rollout undo deploy/menu-api
kubectl -n catalog rollout status deploy/menu-api --timeout=60s
recovered_at=$(date +%s)
echo "$(cat .failed_at),$recovered_at" >> recoveries.csv
echo "$recovered_at,$(cat .failed_at),rollback,0,1" >> deploys.csv   # UNPLANNED deploy that succeeded
echo; cat deploys.csv; echo; cat recoveries.csv""", {"max_lines": 20})],
       why=["The new pod can never pull <code>…-typo</code>, so it sits in <code>ErrImagePull</code>/<code>ImagePullBackOff</code>. The rollout does not finish and <code>rollout status</code> exits non-zero after 20 seconds.",
            "Because the template sets <code>maxUnavailable: 0</code>, the <b>two old pods keep serving</b>. A failed deployment here is a failed <i>change</i>, not an outage. That is the golden path's safety net working.",
            "<code>rollout undo</code> is the recovery. We measure <b>failed deployment recovery time</b> from the moment the bad change started to the moment the good version was running again.",
            "<b>You will see a warning</b> that the Deployment was 'previously managed with kubectl apply'. It is real. Module 1 created it with <code>apply</code>; <code>set env</code>, <code>set image</code> and <code>rollout undo</code> change it behind <code>apply</code>'s back, so the saved 'last applied' copy drifts from reality. Module 8 (GitOps) removes this whole class of problem by making Git the only way a change reaches the cluster.",
            "The rollback is itself a deployment: <b>unplanned</b> (it exists only because of the failure) and <b>successful</b>. That row is what <b>deployment rework rate</b> counts."],
       check="The first status ends with a timeout error and <code>rollout exit code: 1</code>; <code>menu-api answers: HTTP 200</code>; and <code>deploys.csv</code> now has 6 data rows (4 normal, 1 failed, 1 rollback).",
       story="<b>Wednesday 14:30.</b> Priya ships a deliberate typo to see what happens. Nothing breaks for users. The dashboard Marco has never had finally has something to show — one failed deployment and one recovery.")

L.step("Compute the five DORA metrics",
       "Turn the ledger into the five metrics DORA defines today.",
       ["Slides 5–6", "~5 min"],
       [("Create the calculator", """cat > dora.sh <<'EOF'
#!/usr/bin/env bash
# Reads deploys.csv and recoveries.csv. Output: the five DORA software delivery metrics.
awk -F, 'NR>1 {
  n++; if ($1<first||first==0) first=$1; if ($1>last) last=$1
  if ($5==0) failed++
  if ($4==0) unplanned++
  if ($4==1 && $5==1) lt[++k]=$1-$2          # lead time: planned, successful deploys only
}
END {
  # median of lead times
  for (i=1;i<=k;i++) for (j=i+1;j<=k;j++) if (lt[j]<lt[i]) {t=lt[i];lt[i]=lt[j];lt[j]=t}
  med = (k%2) ? lt[(k+1)/2] : (lt[k/2]+lt[k/2+1])/2
  span = last-first; if (span<1) span=1
  printf "THROUGHPUT\\n"
  printf "  Change lead time (median)        : %d s   (%d planned, successful deploys)\\n", med, k
  printf "  Deployment frequency             : %d deploys in %d s  (%.1f per minute)\\n", n, span, n/(span/60)
  printf "INSTABILITY\\n"
  printf "  Change fail rate                 : %d of %d = %.1f%%\\n", failed, n, failed/n*100
  printf "  Deployment rework rate           : %d of %d = %.1f%%\\n", unplanned, n, unplanned/n*100
}' deploys.csv
awk -F, 'NR>1 {d=$2-$1; s+=d; c++} END {if (c) printf "  Failed deployment recovery time  : %.0f s   (%d incident)\\n", s/c, c; else print "  Failed deployment recovery time  : n/a (no incidents)"}' recoveries.csv
EOF
chmod +x dora.sh && ./dora.sh""")],
       why=["These are the <b>five metrics on dora.dev today</b>: change lead time, deployment frequency and failed deployment recovery time (throughput); change fail rate and deployment rework rate (instability). Older material lists four and calls recovery 'MTTR' — DORA renamed and narrowed it in 2023 and added rework rate in 2024.",
            "Lead time uses only <b>planned, successful</b> deploys, so a rollback does not make your lead time look better.",
            "Change fail rate and rework rate are both <code>1 of 6</code> here because one failure caused one rollback. In real life they diverge: a failed change fixed with a feature flag has no rework deploy, and a hotfix for a bug that slipped through unnoticed counts as rework without being a 'failed deployment'.",
            "<b>Do not compare these numbers to anyone else's.</b> The scale here is seconds on a laptop; the numbers are only useful against <i>your own</i> history. dora.dev also warns against turning the metrics into targets — people then optimise the number instead of the outcome."],
       check="Five metric lines print: lead time (a few seconds), frequency, change fail rate <b>16.7%</b>, rework rate <b>16.7%</b>, and a recovery time.")

L.step("Collect friction data from developers",
       "Generate a <b>sample</b> survey of 30 fictional Fastbite developers and rate ten friction areas, grouped by the three DevEx dimensions.",
       ["Slides 9, 12–13", "~5 min"],
       [("Create the sample survey generator", """cat > make_survey.py <<'EOF'
# SAMPLE DATA: 30 fictional developers rate each friction area 1 (no pain) to 5 (severe).
# Seeded, so every student gets the identical file. Real surveys replace this file.
import csv, random
random.seed(2026)
areas = {  # area: (DevEx dimension, typical pain 1-5)
    "ci_wait":           ("feedback_loops", 3.9),
    "local_test_speed":  ("feedback_loops", 3.0),
    "code_review_wait":  ("feedback_loops", 3.4),
    "env_setup":         ("cognitive_load", 3.8),
    "finding_docs":      ("cognitive_load", 3.5),
    "unclear_ownership": ("cognitive_load", 3.1),
    "deploy_yaml":       ("cognitive_load", 4.2),
    "interruptions":     ("flow_state", 3.3),
    "meeting_load":      ("flow_state", 2.8),
    "oncall_toil":       ("flow_state", 3.6),
}
with open("survey.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\\n"); w.writerow(["dev"] + list(areas))
    for i in range(1, 31):
        w.writerow([f"dev{i:02d}"] + [min(5, max(1, round(random.gauss(m, 1.0)))) for _, m in areas.values()])
with open("dimensions.csv", "w") as f:
    f.write("area,dimension\\n" + "\\n".join(f"{a},{d}" for a, (d, _) in areas.items()) + "\\n")
EOF
python3 make_survey.py
head -4 survey.csv; wc -l survey.csv"""),
        ("Score each area: depth and breadth", """echo "area               mean    %>=4"
awk -F, 'NR==1 {for(i=2;i<=NF;i++) name[i]=$i; next}
  {for(i=2;i<=NF;i++){ sum[i]+=$i; if($i>=4) hi[i]++ } n++}
  END {for(i=2;i<=NF;i++) printf "%-18s %6.2f %7.0f%%\\n", name[i], sum[i]/n, hi[i]/n*100}' survey.csv | sort -k2 -nr""", {"max_lines": 14}),
        ("Roll up to the three DevEx dimensions", """awk -F, 'NR==FNR { if (FNR>1) dim[$1]=$2; next }
  FNR==1 { for(i=2;i<=NF;i++) name[i]=$i; next }
  { for(i=2;i<=NF;i++){ s[dim[name[i]]]+=$i; c[dim[name[i]]]++ } }
  END { for (d in s) printf "%-16s mean pain %.2f / 5\\n", d, s[d]/c[d] }' dimensions.csv survey.csv | sort""")],
       why=["<b>This data is sample data</b> I generated with a fixed random seed — you cannot survey fictional developers. The <i>method</i> is real: replace <code>survey.csv</code> with an export from your own survey and everything below works unchanged.",
            "Each area belongs to one of the three <b>DevEx framework</b> dimensions: <b>feedback loops</b> (how fast you learn if a change works), <b>cognitive load</b> (how much you must hold in your head), and <b>flow state</b> (how often you can work uninterrupted).",
            "Two numbers per area: <b>depth</b> (mean pain) and <b>breadth</b> (share of developers rating it 4 or 5). A problem that is severe for three people differs from a mild problem for everyone.",
            "Perception data and system data answer different questions. DORA tells you <i>what</i> the delivery system does; the survey tells you <i>why it feels slow</i>. You need both."],
       check="<code>deploy_yaml</code> is at or near the top of the ranking, and you get one pain score for each of the three dimensions.",
       story="<b>Thursday 11:00.</b> Marco asks 30 developers a ten-question survey. The first surprise: the thing Priya complained about on Monday — writing deployment YAML — is the single worst friction in the company.")

L.step("Turn friction into a prioritised backlog",
       "Combine pain with a rough effort estimate to rank what the platform team should fix first.",
       ["Slide 14", "~4 min"],
       [("Terminal", """cat > effort.csv <<'EOF'
area,effort_1_to_5
ci_wait,3
local_test_speed,4
code_review_wait,2
env_setup,3
finding_docs,2
unclear_ownership,2
deploy_yaml,1
interruptions,4
meeting_load,5
oncall_toil,4
EOF
awk -F, 'NR==FNR { if (FNR>1) eff[$1]=$2; next }
  FNR==1 { for(i=2;i<=NF;i++) name[i]=$i; next }
  { for(i=2;i<=NF;i++){ sum[i]+=$i; if($i>=4) hi[i]++ } n++ }
  END { for(i=2;i<=NF;i++){ mean=sum[i]/n; breadth=hi[i]/n; score=mean*breadth*10/eff[name[i]]
        printf "%6.2f  %-18s pain %.2f  breadth %3.0f%%  effort %d\\n", score, name[i], mean, breadth*100, eff[name[i]] } }' effort.csv survey.csv | sort -nr | head -5""")],
       why=["<code>score = mean pain × breadth × 10 ÷ effort</code>. Pain and breadth say how much the problem hurts; effort says how cheaply you can fix it. The result favours <b>cheap fixes to widespread pain</b>.",
            "<code>deploy_yaml</code> wins because it is both painful and cheap to fix — which is exactly what Module 1's golden path already started. Module 6 turns it into a self-service template.",
            "The effort column is a <b>human estimate</b> from the platform team. The ranking is a conversation starter, not an answer: change the numbers and see whether the top three survive."],
       check="Five rows are printed in descending score order, and <code>deploy_yaml</code> is first.")

L.step("Save the scorecard in the cluster",
       "Store the DORA numbers and top friction next to the Module 1 baseline, so Module 11 can chart them.",
       ["Slide 16", "~3 min"],
       [("Terminal", r"""read -r lead freq <<<"$(./dora.sh | awk -F: '/lead time/ {gsub(/ s.*/,"",$2); l=$2+0} /frequency/ {split($2,a," "); f=a[1]} END {print l, f}')"
cfr=$(./dora.sh | awk '/Change fail rate/ {print $NF}')
rec=$(./dora.sh | awk '/recovery time/ {print $(NF-3)}')
top=$(awk -F, 'NR==1{for(i=2;i<=NF;i++)n[i]=$i;next}{for(i=2;i<=NF;i++)s[i]+=$i}END{m=0;for(i=2;i<=NF;i++)if(s[i]>m){m=s[i];t=n[i]}print t}' survey.csv)
kubectl -n platform-system create configmap devex-scorecard \
  --from-literal=lead_time_median_s="$lead" \
  --from-literal=deploys_in_window="$freq" \
  --from-literal=change_fail_rate="$cfr" \
  --from-literal=recovery_time_s="$rec" \
  --from-literal=top_friction="$top" \
  --from-literal=data_note="DORA values measured on the lab cluster; survey is sample data"
echo; echo "--- baseline (Module 1) ---"; kubectl -n platform-system get cm platform-baseline -o jsonpath='{.data}'; echo
echo "--- scorecard (Module 2) ---";  kubectl -n platform-system get cm devex-scorecard -o jsonpath='{.data}'; echo""")],
       why=["A ConfigMap is a convenient, version-able place to keep a few facts. In Module 11 a dashboard reads these; in Module 13 they feed the platform's roadmap.",
            "Two data sets now sit side by side: the <b>baseline</b> (how hard it is to <i>start</i>) and the <b>scorecard</b> (how well delivery <i>runs</i>). Neither is a target. Together they are your 'before' picture for everything the platform changes next."],
       check="<code>kubectl get cm -n platform-system</code> now lists both <code>platform-baseline</code> and <code>devex-scorecard</code>.")

meta = ["Level: beginner", "~50 min", "Needs: Module 1 cluster", "Uses: git, kubectl, awk, python3"]
mod = dict(
    title="Module 2 Lab — DevEx Fundamentals: Measure Before You Build",
    eyebrow="Platform Engineering & DevEx · Module 2",
    intro="Turn “it feels slow” into numbers. You deploy real changes, break one on purpose, compute all five DORA metrics from the evidence, then rank developer friction into a backlog.",
    meta=meta,
    story="<p>Module 1 ended with a golden path and a hunch. Now Fastbite's engineering director wants proof. In this lab Priya and Marco build the simplest honest measurement system they can: a git repo, a deploy ledger, a survey. It runs on the <code>fastbite-platform</code> cluster you built in Module 1.</p>"
          "<p><b>What is real and what is sample:</b> the deployments, rollouts, timings and DORA numbers are real, measured on your cluster. The 30-developer survey is <b>sample data</b>, because no real company exists. The scripts are real and work on your own data.</p>",
    steps=L.steps,
    cleanup="<p><b>Keep the cluster and the two ConfigMaps</b> — Module 3 and Module 11 read them. Nothing to delete. To start the lab over, remove the <code>devex-lab</code> folder and run <code>kubectl -n platform-system delete cm devex-scorecard</code>.</p>",
    summary="<ul class=\"rules\"><li>A <b>deploy ledger</b> and helper scripts that capture change lead time, frequency, fail rate, rework rate and recovery time.</li><li>Evidence that a failed rollout on the golden path is a <b>safe</b> failure (old pods keep serving).</li><li>A <b>friction survey</b> pipeline mapped to the three DevEx dimensions.</li><li>A <b>prioritised backlog</b> and a <code>devex-scorecard</code> stored in the cluster.</li></ul>",
)
(MOD / "demo.html").write_text(lab_page(mod))
shutil.rmtree(LAB_DIR / "menu-api-src" / ".git", ignore_errors=True)   # keep the repo tree clean of a nested .git
print("lab built:", len(L.steps), "steps")
