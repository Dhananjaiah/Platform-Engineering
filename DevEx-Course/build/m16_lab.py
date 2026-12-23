import sys, os, pathlib, shutil, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from common import *

VERS = check_versions()
MOD = ROOT / "Module16-Career-Next-Steps"
MOD.mkdir(parents=True, exist_ok=True)
FILES = pathlib.Path(__file__).parent / "m16_files"
WORK = pathlib.Path(tempfile.mkdtemp(prefix="m16-"))

def heredoc(path, src, mode=None):
    body = f"cat > {path} <<'EOF'\n{(FILES / src).read_text().rstrip()}\nEOF"
    return body + (f"\nchmod +x {path}" if mode else "")

# ---- hidden setup: the student's course folder is the parent of the lab folder.
# Here it is a tree of links to the built modules, so nothing in the repo is written to.
COURSE = WORK / "course"
COURSE.mkdir()
for d in sorted(ROOT.glob("Module[01][0-9]-*")):
    if d.name != MOD.name and (d / "demo.html").exists():
        (COURSE / d.name).symlink_to(d)
L = Lab(COURSE / "career-lab")
# the cluster records Modules 3 and 15 leave behind (a rebuilt cluster starts without the second)
run("kubectl -n platform-system get configmap platform-architecture -o name", WORK)
run("kubectl -n platform-system create configmap platform-capstone --from-file=timeline=" + str(ROOT / "Module15-Capstone" / "capstone-lab" / "timeline.txt") + " --dry-run=client -o yaml | kubectl apply -f - > /dev/null", WORK)

# ------------------------------------------------------------------ 1
L.step("Look back at what you built",
       "List the records the platform kept about itself, and create this module's folder.",
       ["Slide 3", "~3 min"],
       [("Terminal", """kubectl -n platform-system get configmap --no-headers | awk '$1 ~ /^platform-/ {print $1}'
kubectl -n platform-system get configmap platform-capstone -o jsonpath='{.data.timeline}'
ls -d Module*/ | wc -l | sed 's/$/ module folders in this course folder/'""", {"from_parent": True, "max_lines": 12}),
        ("Create this module's lab folder", 'mkdir -p career-lab && cd career-lab && echo "now in: $(basename "$PWD")"', {"from_parent": True})],
       why=["Fifteen modules is a lot to carry in your head. This module turns it into things you can <b>show</b>: a list of skills, each tied to a <b>file you wrote</b>, a plan for the gaps, and a one-page portfolio of <b>measured numbers</b>, each marked as yours or as a course example.",
            "Nothing here is a new tool. Every step reads what the earlier modules left behind: the cluster's records and the lab pages. That is the point. <b>Evidence beats adjectives</b>: \"I built a readiness review that took a new team from 0 to 14 passing checks in 15 seconds of machine time\" is a sentence you can defend. \"Experienced with platforms\" is not.",
            "The <code>platform-capstone</code> record in this lab was recreated from the Module 15 run. A rebuilt cluster starts without it. <code>platform-course</code> is left from an earlier run of this lab: you create it in the last step, so your first list will not show it."],
       check="You see the platform records, the capstone timeline, and fifteen module folders. In the course repository you see sixteen, because Module 16 is there too.",
       story="<b>Friday, a month later.</b> Priya is asked for her goals for the next quarter. Instead of a list of tools, she wants a list of things she has <b>done</b>.",
       folder="the course folder, the one that holds Module01-… to Module15-…")

# ------------------------------------------------------------------ 2
L.step("Map every skill to a file you wrote",
       "Write a skills table and check that each row points at real work in your course folder.",
       ["Slides 5–6", "~5 min"],
       [("Write the table and the checker", heredoc("skills.csv", "skills.csv") + "\n" + heredoc("check_skills.py", "check_skills.py"), {"max_lines": 3}),
        ("Check the evidence", "python3 check_skills.py ..", {"max_lines": 20})],
       why=["A skill with no artifact is a claim. This table has one row per skill, the module that taught it, and <b>the file that proves it</b>: an onboarding script, a Crossplane composition, a pipeline, a rollout script, a CLI, an SLO, a policy, a scoring script, a tool server, a readiness review.",
            "The checker only tests that the files <b>exist</b>. It does not test that they are good. There is a bigger limit: <b>the course repository already contains these files</b>, so a pass there says nothing about you. Run the checker on the folder where <i>you</i> did the labs, for example <code>python3 check_skills.py ~/my-labs</code>. A missing row is a lab you have not done.",
            "Notice what the list <b>is not</b>: a list of products. Most rows name a practice (<i>golden paths, readiness reviews, product thinking, onboarding as code</i>). <b>Tools change. Practices last much longer.</b>"],
       check="Fourteen rows print <code>found</code> and the last line says <code>14 of 14 pieces of evidence are in this folder</code>.",
       story="Priya opens the table and finds fourteen rows, each with a file name she recognises. It feels different from a CV.")

# ------------------------------------------------------------------ 3
L.step("Rate yourself honestly, and rank the gaps",
       "Score each skill 0 to 3, then compare against three different kinds of platform role.",
       ["Slides 7–8", "~6 min"],
       [("Your levels and the role targets", heredoc("assess.csv", "assess.csv") + "\n" + heredoc("roles.csv", "roles.csv") + "\n" + heredoc("gaps.py", "gaps.py"), {"max_lines": 3}),
        ("Rank the gaps", "python3 gaps.py", {"max_lines": 12})],
       why=["<b>The levels are mine, as sample data: replace them with yours.</b> 0 means never done, 1 means followed a lab, 2 means done alone, 3 means could teach it. Be harsh. A 3 means someone could ask you a follow-up question and you would not need the page.",
            "The three role columns are <b>my own framework, not an industry standard</b>: a <b>platform engineer</b> builds the paved road, an <b>SRE-leaning</b> role cares most about reliability and policy, a <b>product-minded</b> role cares most about adoption and the experience. Real job descriptions differ, so <b>edit the target numbers to match a job you actually want</b>.",
            "The result is not one answer. The <b>same person has a different biggest gap for each role</b>. That is useful: you choose a direction first, then spend your hours on the gaps that matter for it."],
       check="Three lines print, one per role, each with a total gap and its three biggest gaps. The biggest gaps differ between roles.",
       story="Priya wonders which role she is aiming at. The table shows her something unexpected: product thinking is her biggest gap for two of the three.")

# ------------------------------------------------------------------ 4
L.step("Turn the gaps into a 90-day plan",
       "Generate a plan from your top three gaps, using the practice that worked in this course.",
       ["Slide 9", "~4 min"],
       [("Write the planner", heredoc("plan.py", "plan.py"), {"max_lines": 3}),
        ("Plan for the platform engineer role", "python3 plan.py platform_engineer | tee plan.md", {"max_lines": 16})],
       why=["Ninety days is long enough to change a level and short enough to stay honest. One gap per month, three practices per gap. The practices are the ones that worked in every lab: <b>redo it from an empty folder</b>, <b>change one thing and predict the result</b>, <b>explain it to someone who will find the gap</b>.",
            "The plan comes from your numbers, so editing <code>assess.csv</code> changes it. Try <code>python3 plan.py sre</code> and <code>python3 plan.py product_minded</code> to see the other two.",
            "A plan like this is deliberately <b>boring</b>. There is no new tool in it. Most people who stall after a course stall because the next step was \"learn something new\" instead of \"do the thing again, alone\"."],
       check="Three 30-day blocks print, each with three weekly practices, and the same text is saved in <code>plan.md</code>.",
       story="Priya prints the plan and pins it above her desk. Month one is <b>product thinking</b>, the one she was avoiding.")

# ------------------------------------------------------------------ 5
L.step("Build a portfolio of measured results",
       "Start from the numbers on the course's lab pages, then replace them with your own.",
       ["Slides 10–11", "~6 min"],
       [("Write the extractor", heredoc("portfolio.py", "portfolio.py"), {"max_lines": 3}),
        ("Generate the page", "python3 portfolio.py .. | tee portfolio.md", {"max_lines": 12}),
        ("Replace an example with your own number", """cat > my-results.csv <<'EOF'
name,value
ready_time,15 s
EOF
python3 portfolio.py .. | tee portfolio.md | tail -1""", {"max_lines": 3})],
       why=["The first page is built from the <b>recorded outputs on the course's lab pages</b>. They are real, but they are <b>not yours</b>, so each line says <code>course example</code>. Put your own number in <code>my-results.csv</code> and the line changes to <code>my own run</code>. The names to use are <code>lead_time</code>, <code>alert_time</code>, <code>adoption</code>, <code>unseen</code>, <code>checks</code> and <code>ready_time</code>. Your time for the last one is in the timeline from step 1: use that number instead of our 15.",
            "<b>Read the numbers with their limits.</b> The 7 second lead time is the sandbox's own, not a company's. The alert time was produced by a synthetic traffic generator. The adoption figure covers only four workloads. The search score is on eight unseen questions, which is small. All of this is in the modules that produced them. <b>Put the limit next to the number</b> when you show it to anyone.",
            "A portfolio of this kind lets you answer \"what did you measure?\" with the thing itself. The honest label is part of its value: <b>interviewers believe numbers that arrive with their own caveats</b>."],
       check="Six lines print, each marked <code>course example</code>. After you add your own time, the last line says <code>my own run</code>.",
       story="Priya reads the page and finds she can say how long onboarding took, how fast an alert fired, and how well the assistant did on questions it had not seen.")

# ------------------------------------------------------------------ 6
L.step("Prepare for interviews with evidence",
       "Pair common questions with the lab output that backs your answer, and check that the output exists.",
       ["Slides 12–13", "~5 min"],
       [("Write the questions and the checker", heredoc("interview.csv", "interview.csv") + "\n" + heredoc("check_interview.py", "check_interview.py"), {"max_lines": 3}),
        ("Check each question has evidence", "python3 check_interview.py ..", {"max_lines": 26})],
       why=["Each question is a <b>real kind of question</b> a platform team asks: how do you know the platform is working, how do you detect a bad release, how do you protect secrets, how do you evaluate an assistant. For each one the table names the <b>pattern to find in a lab output</b>.",
            "The checker searches the course's lab pages. A match means <b>there is a real output that backs the answer</b>. It does not mean you ran it. Before an interview, run that lab yourself and quote your own result.",
            "The quoted text is only a pointer. The <b>answer is the story around it</b>: what you saw, what surprised you, what you would do differently. Practice saying it out loud in two minutes."],
       check="Nine questions print <code>evidence</code> with a short quote, and the last line says <code>9 of 9 questions have a real lab output to point at</code>.",
       story="Priya practises the secrets question with a friend. The line from Module 12 is a good one: the secret was <i>worked out by Priya</i>, from information she was allowed to see.")

# ------------------------------------------------------------------ 7
L.step("Name what is still open, and record the finish",
       "Write the honest next-steps list for the platform, record that the course is complete, and clean up.",
       ["Slides 14–16", "~6 min"],
       [("What a real platform needs next", """cat > next-steps.md <<'EOF'
Next steps for the Fastbite platform (what this course did not do)
1. A real secret manager, so no password is derived or stored in the cluster (Module 12)
2. Single sign-on for the portal and the CLI (Modules 5, 10)
3. A network plugin that enforces policy, then re-run the Module 12 attacker tests (Modules 3, 12)
4. Image signature checks in admission, not only an allowed-registry rule (Module 12)
5. Real traffic and a real survey, to replace the synthetic data (Modules 11, 13)
6. Messaging as the one capability still marked later (Module 3)
7. Run the readiness review on a schedule, and alert on a team that drifts (Module 15)
EOF
cat next-steps.md""", {"max_lines": 10}),
        ("Record the finish", """SK=$(python3 check_skills.py .. | tail -1 | grep -o '^[0-9]* of [0-9]*')
IQ=$(python3 check_interview.py .. | tail -1 | grep -o '^[0-9]* of [0-9]*')
kubectl -n platform-system create configmap platform-course --from-literal=skills_with_evidence="$SK" --from-literal=interview_questions_with_evidence="$IQ" --from-literal=status=complete --dry-run=client -o yaml | kubectl apply -f - | sed 's/ configured/ updated/'
kubectl -n platform-system get configmap platform-course -o jsonpath='{.data}'; echo""", {"max_lines": 6}),
        ("The files you made", "ls", {"max_lines": 14})],
       why=["A finished course should end with <b>an honest list of what is not done</b>, the same rule as Module 15. Every item names the module that showed the limit. This is the platform's roadmap: score it with Module 13's RICE script and you have a quarter's plan.",
            "The last record is small on purpose: <b>two numbers and a status</b>, kept next to the architecture records. A portal could show it. For you, the course is complete when every line in your portfolio says <code>my own run</code>.",
            "<b>You now know how to build a platform, and how to tell whether it is working.</b> The second skill is the rarer one. Keep the habit: make it testable, let it fail first, test from the user's side, and write down what is still open."],
       check="Seven next steps print, the record shows both counts and <code>status complete</code>, and the folder lists the files you wrote.",
       story="<b>Friday, 17:00.</b> Priya closes the laptop. Tomorrow she starts month one. Marco's message: <i>\"The platform is a product. So is your career. Both need a roadmap.\"</i>")

meta = ["Level: all", "~60 min", "Needs: Modules 1–15 built, Python 3, kubectl", "Uses: the course's lab pages and your own results"]
mod = dict(
    title="Module 16 Lab — Career & Next Steps: turn the course into evidence",
    eyebrow="Platform Engineering & DevEx · Module 16",
    intro="Map every skill to a file you wrote, rank your gaps for three kinds of platform role, plan 90 days, build a portfolio of measured results, and prepare for interviews with real evidence.",
    meta=meta,
    story="<p>A month after the course, <b>Priya</b> is asked for her goals. Instead of a list of tools she builds a list of things she has <b>done</b>, each with a file and a number behind it.</p>",
    outro="<p><b>What is real:</b> the evidence checks, the numbers pulled from the course's lab pages, and the record in the cluster all ran for real. <b>What is sample data:</b> the self-assessment levels, which are the author's, and the role targets, which are a teaching framework and not an industry standard. <b>What this module does not claim:</b> anything about salaries, hiring demand or job titles. Check those yourself, for your market, from current sources.</p>",
    steps=L.steps,
    cleanup="<p>Nothing to remove. The <code>platform-course</code> record is tiny; delete it with <code>kubectl -n platform-system delete configmap platform-course</code>. To remove the whole course platform: <code>kind delete cluster --name fastbite-platform</code>.</p>",
    summary="<ul class=\"rules\"><li><b>Evidence beats adjectives.</b> Every skill gets a file; every claim gets a number.</li><li>Tools change; <b>the habits</b> (make it testable, fail first, test from the user's side) do not.</li><li>The same person has <b>a different gap for each role</b>: pick the role first.</li><li>Plans should be <b>boring</b>: redo it alone, change one thing, explain it.</li><li>Put the <b>limit next to every number</b>.</li><li>End with <b>what is still open</b>.</li></ul>",
)
(MOD / "demo.html").write_text(lab_page(mod))
dest = MOD / "career-lab"
if dest.exists(): shutil.rmtree(dest)
dest.mkdir()
for f in ("skills.csv", "check_skills.py", "assess.csv", "roles.csv", "gaps.py", "plan.py", "portfolio.py", "interview.csv", "check_interview.py", "my-results.csv", "plan.md", "portfolio.md", "next-steps.md"):
    if (L.dir / f).exists(): shutil.copy(L.dir / f, dest / f)
print("lab built:", len(L.steps), "steps")
