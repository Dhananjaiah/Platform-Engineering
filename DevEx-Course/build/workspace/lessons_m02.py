"""Module 2 (DevEx Fundamentals) as six 15-minute lessons, numbered 7-12 across the course.
Terminal output is sliced verbatim from Module02-DevEx-Fundamentals/demo.html."""
from wslib import Lab, lesson as _lesson
from svgkit import row, stack, grid

FOLDER = "Module02-DevEx-Fundamentals"
LAB = Lab(FOLDER)
o, cm, hd = LAB.o, LAB.cm, LAB.hd
lesson = lambda **k: _lesson(LAB.links, **k)

# ------------------------------------------------------------------ lesson 7
A = lesson(
    id="m02-l1-measure-the-system", n=7, title="Measure the system, not the people", file="DORA, principles",
    q="How do you prove a platform made developers faster without measuring the developers?",
    situation="After the golden-path launch, Fastbite's engineering director asks Marco: are developers actually faster? Marco feels yes, but he has no evidence.",
    task="Check that your Module 1 lab is still there, then learn what to measure and what to refuse to measure.",
    action="Verify the cluster and baseline, read the five DORA metrics and their definitions, and list the anti-patterns.",
    result="You can name the five DORA metrics, say what each one measures, and explain why you never rank individuals.",
    sessionLabel="Lesson 7",
    flow=dict(
        nodes=[["The question", "are developers faster?"], ["The principle", "measure the system"], ["Five metrics", "DORA, current model"], ["Two stamps", "and two flags"], ["The ledger", "built in Lesson 8"]],
        steps=[[0, "The director asks a fair question. A feeling will not survive a budget meeting, so Marco needs evidence."],
               [1, "First rule: measure the system, not the people. Ranking individuals destroys the trust that honest data depends on."],
               [2, "DORA defines five software delivery metrics today: three about throughput, two about instability."],
               [3, "All five come from two timestamps and two flags on every deployment."],
               [4, "A small ledger of deployments is enough to compute them. You build it in the next lesson."]]),
    steps=[
        dict(tab="Check Module 1", h="Is your lab still there?", core=True,
             p="This module builds on the cluster, the menu-api service and the baseline from Module 1. Confirm all three.",
             cmds=[dict(c=cm(1, 0, 1, 1), out=o(1, 0, 1, 1)), dict(c=cm(1, 0, 2, 2), out=o(1, 0, 2, 3)), dict(c=cm(1, 0, 3, 3), out=o(1, 0, 4, 4))],
             note="If a command says the cluster or namespace does not exist, you deleted the cluster. Redo Lessons 3 to 6 of Module 1 (they take a few minutes) and come back."),
        dict(tab="Systems, not people", h="The principle", core=True,
             p="Platform teams improve systems. The questions you ask decide whether people trust your data.",
             body=["<b>Good questions:</b> How long does a change wait before it reaches users? What breaks when we ship, and how fast do we recover? Where do developers lose time and focus?",
                   "<b>Bad questions:</b> Who writes the most code? Who has the most commits? Who is the slowest developer?",
                   "Ranking individuals destroys the trust that honest data depends on. If developers think the numbers will be used against them, they stop giving you honest numbers."],
             note="You will be asked to rank people by commits. Have this answer ready."),
        dict(tab="Five DORA metrics", h="What DORA measures today", core=True,
             p="DORA is the DevOps Research and Assessment research programme. Its current model has five software delivery metrics.",
             body=["<b>Throughput.</b> <i>Change lead time:</i> time for a change to go from committed to deployed in production. <i>Deployment frequency:</i> how many deployments over a period. <i>Failed deployment recovery time:</i> time to recover from a deployment that fails and needs immediate intervention.",
                   "<b>Instability.</b> <i>Change fail rate:</i> the ratio of deployments that need immediate intervention, such as a rollback or hotfix. <i>Deployment rework rate:</i> the ratio of deployments that are unplanned but happen because of a production incident.",
                   "History: in 2023 MTTR was renamed and narrowed to failed deployment recovery time. In 2024 rework rate was added as the fifth metric. Older material that lists four keys is out of date.",
                   "Source: dora.dev, page updated January 2026."],
             note="The DORA guide publishes no performance tiers, so this course quotes none. Compare a service with its own history."),
        dict(tab="Refuse to measure", h="Anti-patterns", core=False,
             p="Four things to say no to, with the reason.",
             body=["<b>Lines of code, commits per person, velocity leaderboards.</b> They measure activity, not outcomes.",
                   "<b>Metrics as targets.</b> Once a measure becomes a goal, people optimise the number (Goodhart's law, and DORA warns against it).",
                   "<b>Comparing unrelated teams or apps.</b> Contexts differ. DORA suggests comparing a service to its own history.",
                   "<b>One metric on its own.</b> Speed without stability, or the reverse."],
             note="Every one of these is a request you will actually receive."),
    ],
    diagrams=[
        dict(svg=grid([("Change lead time", "commit to production", "hl"), ("Deployment frequency", "how often you ship", "hl"), ("Recovery time", "failed deploy to fixed", "hl"),
                       ("Change fail rate", "deploys needing a fix", "ac"), ("Rework rate", "unplanned, from incidents", "ac")], 3,
                      "The five DORA metrics: three for throughput and two for instability."),
             caption="Throughput (green outline) and instability (red). You need both: speed without stability, or the reverse, tells you little."),
        dict(svg=grid([("Good questions", "how long do changes wait, what breaks when we ship, where is time lost", "hl"), ("Bad questions", "who commits most, who is slowest", "ac")], 2,
                      "Good questions are about the system; bad questions rank individuals.", bh=92),
             caption="Platform teams improve systems."),
    ],
    faq=dict(pitfalls=["Someone will ask to rank developers by commit count. Say no and use the anti-patterns step.", "Do not quote performance tiers from blog posts as DORA's. The current DORA guide publishes none."],
             qa=[["Which framework should we use, DORA, SPACE or DevEx?", "They ask different questions. Start with delivery metrics, then add developer-reported friction. Lesson 11 shows how they fit."],
                 ["Can we use these numbers in performance reviews?", "No. Metrics that become targets get gamed. They describe the system, not the people."]]),
    talk=[
        (0, "Open", "The question and the STAR card", [
            ("say", "Welcome to Module two. Last module Marco built a golden path. Now, a Wednesday morning, Fastbite's engineering director asks him a fair question: are developers actually faster? Marco feels yes. But he has no evidence, and a feeling does not survive a budget meeting."),
            ("say", "So in this module we learn to measure, honestly. And the first lesson is about what to measure, and what to refuse to measure.")]),
        (2, "Walkthrough", "Press Play walkthrough", [
            ("do", "Press Play walkthrough. Pause on The principle and on Two stamps."),
            ("say", "Follow the five boxes. The question. Then the principle: measure the system, not the people. Then five metrics. Then the surprise: all five come from two timestamps and two flags on every deployment. And a small ledger that holds them, which we build next lesson.")]),
        (4, "Step 1", "Check Module 1", [
            ("do", "Open step 1 and press Run all. Ask first: what three things do we need from Module one?"),
            ("say", "This module builds on the last one, so a quick check. The cluster is there. The menu-api service has two replicas. And the baseline we saved in Module one is still in the cluster: seventy-three manual lines, four golden-path values."),
            ("say", "If any of these fail, you probably deleted the cluster after Module one. Not a problem. Rebuild it from Lessons three to six, then come back.")]),
        (7, "Step 2", "Systems, not people", [
            ("do", "Open step 2. Ask: which of these would you be uncomfortable being asked about yourself?"),
            ("say", "The principle first. Measure the system, not the people. Good questions: how long does a change wait before reaching users? What breaks when we ship and how fast do we recover? Where do developers lose time?"),
            ("say", "Bad questions: who writes the most code, who has the most commits, who is the slowest. Why? Because the moment developers think the numbers will be used against them, they stop giving you honest numbers. You destroy the thing you wanted to measure.")]),
        (10, "Step 3", "Five DORA metrics", [
            ("do", "Open step 3 and read the two groups."),
            ("say", "DORA stands for DevOps Research and Assessment. It is a long-running research programme, and its current model has five software delivery metrics. Three are about throughput. Change lead time: how long from a commit to running in production. Deployment frequency: how often you deploy. Failed deployment recovery time: how long to recover when a deployment fails."),
            ("say", "Two are about instability. Change fail rate: what share of deployments need immediate intervention, like a rollback. And deployment rework rate: what share of deployments were unplanned, because of an incident. One note: if you read older material listing four keys, it is out of date. Rework rate was added as the fifth in 2024.")]),
        (12, "Step 4", "Refuse to measure · optional, cut for a 10-minute lesson", [
            ("do", "Open step 4."),
            ("say", "And four things to refuse to measure. Lines of code and commit counts, because that is activity, not outcome. Metrics as targets, because once a number becomes a goal, people optimise the number, that is Goodhart's law. Comparing unrelated teams, because contexts differ. And one metric on its own, because speed without stability is not progress.")]),
        (13, "Diagrams", "Diagrams tab · optional", [
            ("do", "Open the Diagrams tab. Show the five boxes, then good versus bad questions."),
            ("say", "Same content in pictures. Three throughput metrics, two instability metrics, and good questions on one side, bad on the other.")]),
        (13.7, "Check", "Ask, wait, then answer", [
            ("ask", "A manager asks for a leaderboard of developers by commits per week. What do you say?"),
            ("ans", "No. That measures activity, not outcomes, and it destroys trust. Offer team-level delivery metrics instead.")]),
        (14.5, "Wrap", "Result and the next lesson", [
            ("say", "To recap. Measure the system, not the people. DORA has five metrics: lead time, frequency, recovery time, fail rate and rework rate. And they all come from two timestamps and two flags. Next lesson we build the ledger that holds them.")]),
    ])

# ------------------------------------------------------------------ lesson 8
B = lesson(
    id="m02-l2-deploy-ledger", n=8, title="Build the deploy ledger", file="repo, ledger, ship",
    q="What is the smallest record that gives you all five DORA metrics?",
    situation="Marco has the five metrics but no data. The cluster knows when pods start; git knows when code was written. Nobody has joined them.",
    task="Create a tiny git repo and a ledger file, then ship four real changes and record each one.",
    action="Make a repo, define commit and ship helper functions, deploy four commits and read the ledger and the revision history.",
    result="A deploys.csv with four real rows: when each change was committed, when it reached the cluster, and whether it worked.",
    sessionLabel="Lesson 8",
    flow=dict(
        nodes=[["Commit", "a real git commit"], ["Wait", "review and CI stand-in"], ["Ship", "set env, roll out"], ["Rollout", "pods replaced"], ["Ledger row", "one line in deploys.csv"]],
        steps=[[0, "Each change starts as a real commit, which gives us commit_at from git."],
               [1, "Real changes wait for review and CI. The lab uses a sleep as a stand-in, longer each time."],
               [2, "ship sets an environment variable on the deployment, which makes Kubernetes roll out new pods."],
               [3, "The script waits for the rollout to finish and notes whether it succeeded."],
               [4, "It appends one row: deployed_at, commit_at, sha, planned, succeeded."]]),
    steps=[
        dict(tab="Repo and ledger", h="Two files and a helper", core=True,
             p="A ledger you keep beats a dashboard nobody trusts. It is two CSV files and a few shell functions.",
             body=["<code>deploys.csv</code>: deployed_at, commit_at, sha, planned, succeeded. Lead time needs git and the cluster. Fail rate and rework need only the two flags.",
                   "<code>recoveries.csv</code>: failed_at, recovered_at. One row per incident.",
                   "<code>lib.sh</code> defines three functions: commit makes a real commit, commit_time reads its real timestamp, ship deploys it and appends the ledger row."],
             files=[hd(2, 1)], files_after=True,
             cmds=[dict(c=cm(2, 0), out=o(2, 0))],
             note="Open the file below and read lib.sh before using it. Every row of data in this module comes from these functions."),
        dict(tab="Ship four changes", h="Four real deploys", core=True,
             p="Each commit waits a little longer before shipping, like code waiting for review. The lab uses sleep for the wait, so the lead times are small.",
             cmds=[dict(c=cm(3, 0), out=o(3, 0))],
             note="Your commit hashes and timestamps will differ; the pattern is the same. Look at the rows: commit_at is always earlier than deployed_at, and the gap is the lead time."),
        dict(tab="Revision history", h="Kubernetes kept its own record", core=False,
             p="Every rollout creates a new ReplicaSet. They give you a second, independent view of the same deploys.",
             cmds=[dict(c=cm(3, 1), out=o(3, 1))],
             note="Five revisions: the original from Module 1, then your four. Only the newest has desired replicas set to 2."),
    ],
    diagrams=[
        dict(svg=row([("Commit", ["git timestamp"], "ac"), ("Review + CI", ["wait"], ""), ("Rollout complete", ["cluster timestamp"], "dk"), ("Ledger row", ["one CSV line"], "")],
                     "A change flows from commit through review and CI to a completed rollout, then into a ledger row."),
             caption="Two timestamps give lead time: when the change was committed and when it reached users."),
        dict(svg=grid([("deployed_at", "when it finished", ""), ("commit_at", "when it was written", ""), ("sha", "which change", ""), ("planned", "1 normal, 0 unplanned", "ac"), ("succeeded", "1 worked, 0 failed", "ac")], 5,
                      "The five columns of deploys.csv.", bh=76),
             caption="Two timestamps and two flags, plus an id. That is the whole data model."),
    ],
    faq=dict(pitfalls=["Run each lesson's commands in the same terminal session. The helper functions only exist after source lib.sh.", "Do not change the sleeps to zero. A zero wait gives a lead time that tells you nothing."],
             qa=[["Why a CSV instead of a database?", "Anyone can read it, diff it and fix it. Start with something people trust and grow from there."],
                 ["Where would this data come from in a real company?", "Lead time from git and your CI system, deployment events from the deploy tool or GitOps controller, incidents from your incident tracker. The two-timestamps-and-two-flags model stays the same."]]),
    talk=[
        (0, "Open", "The question and the STAR card", [
            ("say", "Last lesson we named the five metrics. Now we need data. Here is the awkward truth: the information exists, but in different places. Git knows when code was written. The cluster knows when pods started. Nobody has joined the two."),
            ("say", "So today we build the smallest possible record that joins them. A ledger. A plain text file, one line per deployment.")]),
        (2, "Walkthrough", "Press Play walkthrough", [
            ("do", "Press Play walkthrough."),
            ("say", "Follow a change. It starts as a commit, so git gives us the first timestamp. It waits for review and CI. Then ship rolls it out. When the rollout finishes we have the second timestamp, and one line gets added to the ledger.")]),
        (4, "Step 1", "Repo and ledger", [
            ("do", "Open step 1. Press Run all, then open Show file and read lib.sh."),
            ("say", "We make a small git repo called menu-api-src, and two files. deploys.csv has one row per deployment: when it deployed, when it was committed, the commit id, was it planned, did it succeed. recoveries.csv has one row per incident."),
            ("say", "And lib.sh, which you can open below, has three small functions. commit makes a real git commit. ship deploys it and appends the row. Read it. Everything in this module comes from these few lines.")]),
        (7, "Step 2", "Ship four changes", [
            ("do", "Open step 2 and press Run. It takes about twenty seconds. Fill the silence by reading lib.sh."),
            ("say", "Now four real changes. Each one is a real commit, then a wait, a stand-in for review and CI, longer each time, then ship. And look at the ledger: four rows. commit_at is always earlier than deployed_at. The gap between them is the lead time."),
            ("say", "A note on honesty: in a real company the wait is days. Here it is seconds, because we use sleep. So the numbers will be small. They teach the calculation, not what your lead time is.")]),
        (10, "Step 3", "Revision history · optional, cut for a 10-minute lesson", [
            ("do", "Open step 3 and press Run."),
            ("say", "Kubernetes kept its own record. Every rollout creates a new ReplicaSet, a numbered revision. Five revisions: the original from Module one, then our four. Only the newest has two replicas desired, the older ones are scaled to zero but kept for rollback. Which is exactly what we use in the next lesson.")]),
        (12.5, "Diagrams", "Diagrams tab · optional", [
            ("do", "Open the Diagrams tab."),
            ("say", "The flow in one line, then the five columns of the ledger. Two timestamps, two flags, one id. That is the whole data model.")]),
        (13.5, "Check", "Ask, wait, then answer", [
            ("ask", "Which two columns give you change lead time?"),
            ("ans", "commit_at and deployed_at. Lead time is deployed_at minus commit_at.")]),
        (14.5, "Wrap", "Result and the next lesson", [
            ("say", "To recap. A ledger is two CSV files. Each deploy adds a row with two timestamps and two flags. We shipped four changes and have four real rows. Next lesson we break a deploy on purpose, and see what the ledger does with a failure.")]),
    ])

# ------------------------------------------------------------------ lesson 9
C = lesson(
    id="m02-l3-break-and-recover", n=9, title="Break a deploy and recover", file="bad tag, rollback",
    q="What happens to users when a bad change ships, and how do you measure the recovery?",
    situation="Everything so far shipped cleanly. Real life does not. Someone mistypes an image tag, and nobody notices until the rollout stalls.",
    task="Ship a change with a typo in the image tag, check what users see, roll back, and record both events.",
    action="Set a bad image, watch the rollout time out, test the service, run rollout undo and write the ledger and incident rows.",
    result="A failed deploy and a rollback in the ledger, a measured recovery time, and proof that the service kept answering.",
    sessionLabel="Lesson 9",
    flow=dict(
        nodes=[["Typo in tag", "bad image name"], ["New pod fails", "ImagePullBackOff"], ["Old pods serve", "users unaffected"], ["rollout undo", "back to last good"], ["Recovered", "24 s, measured"]],
        steps=[[0, "A change ships with a mistyped image tag. The cluster accepts it, because it cannot know the tag is wrong until it tries to pull."],
               [1, "The new pod cannot pull the image and sits in ImagePullBackOff. The rollout never completes."],
               [2, "The two old pods keep serving, because the template's maxUnavailable is 0. Users see nothing."],
               [3, "Rollout undo returns the deployment to the previous good revision."],
               [4, "From the failure to the recovery was 24 seconds. That is the failed deployment recovery time."]]),
    steps=[
        dict(tab="Ship a typo", h="A bad change", core=True,
             p="We commit, note the failure time, and set an image tag that does not exist.",
             cmds=[dict(c=cm(4, 0), out=o(4, 0))],
             note="Exit code 1: the rollout timed out. We still wrote a ledger row with planned=1 and succeeded=0, because the team did try to ship it."),
        dict(tab="What users saw", h="Check the pods and the service", core=True,
             p="One pod is stuck. Is the service down?",
             cmds=[dict(c=cm(4, 1), out=o(4, 1))],
             note="Two old pods are still Running and the service answered HTTP 200. The golden path's maxUnavailable: 0 turned a failed change into a non-event. Safety defaults are part of the product."),
        dict(tab="Roll back and record", h="Recover, then write it down", core=True,
             p="Undo the change, then record two rows: the incident, and the rollback as an unplanned deploy.",
             cmds=[dict(c=cm(4, 2), out=o(4, 2))],
             note="The warning says the deployment was created with kubectl apply, so rolling back does not update the last-applied annotation. It is harmless here. The rollback is planned=0: it exists only because of a failure, so it counts as rework."),
    ],
    diagrams=[
        dict(svg=row([("Typo in tag", ["bad image name"], "ac"), ("New pod", ["ImagePullBackOff"], "ac"), ("Old pods", ["2 keep serving"], "hl"), ("rollout undo", ["previous revision"], ""), ("Recovered", ["24 s"], "dk")],
                     "A typo in the image tag causes ImagePullBackOff on the new pod, the two old pods keep serving, rollout undo recovers in 24 seconds."),
             caption="The failure was contained because the old pods never stopped serving."),
        dict(svg=grid([("Failed deploy", "planned 1, succeeded 0", "ac"), ("Rollback", "planned 0, succeeded 1", "hl"), ("Incident", "failed_at to recovered_at = 24 s", "dk")], 3,
                      "Three ledger entries from the incident: the failed deploy, the rollback, and the incident row.", bh=80),
             caption="One incident writes three facts. The rollback counts as unplanned work."),
    ],
    faq=dict(pitfalls=["The exact times will differ on your machine. The shape will not: a timeout, ImagePullBackOff, HTTP 200, a rollback.", "If you re-run this step, the ledger gets a second failure. Delete devex-lab and redo Lesson 8 for a clean ledger."],
             qa=[["Why is the rollback an unplanned deployment?", "It exists only because of the failure, so it is rework. That is exactly what the rework rate counts."],
                 ["Why did users not notice?", "The deployment template sets maxUnavailable to 0, so Kubernetes never removed a working pod before the new one was ready. Recovery time, not failure alone, is what matters."]]),
    talk=[
        (0, "Open", "The question and the STAR card", [
            ("say", "Everything so far shipped cleanly. Real life does not. Someone mistypes an image tag, and you find out when the rollout stalls. The interesting question is not whether this will happen. It is what users see when it does, and how long you take to recover."),
            ("say", "So today we break a deploy on purpose, and we measure the recovery.")]),
        (2, "Walkthrough", "Press Play walkthrough", [
            ("do", "Press Play walkthrough. Pause on Old pods serve."),
            ("say", "Read it left to right. A typo in the tag. The new pod cannot pull the image, so it sits in a state called ImagePullBackOff. But look at the third box. The old pods keep serving. Users see nothing. Then we run rollout undo, and the recovery takes twenty-four seconds.")]),
        (4, "Step 1", "Ship a typo", [
            ("do", "Open step 1 and press Run. It waits twenty seconds for the timeout."),
            ("say", "We make a commit, write down the time, and set an image tag with a typo on the end. The rollout waits, then gives up: timed out waiting for the condition, exit code one."),
            ("say", "And we still record a ledger row, planned equals one, succeeded equals zero. The team did plan to ship it. It just failed.")]),
        (7, "Step 2", "What users saw", [
            ("do", "Open step 2 and press Run. Ask first: is the service down?"),
            ("say", "Look at the pods. Two are Running. One, the new one, is in ImagePullBackOff. And we call the service: HTTP 200. Still answering. Why? Because the template from Module one sets max unavailable to zero. Kubernetes never removes a working pod until the new one is ready."),
            ("say", "That is the point of safe defaults. A failed change turned into a non-event, and nobody had to remember to configure that.")]),
        (10, "Step 3", "Roll back and record", [
            ("do", "Open step 3 and press Run."),
            ("say", "Now recover. Rollout undo returns to the last good revision. We note the time, and write two rows. One in recoveries, failed at and recovered at. And one in deploys, for the rollback itself, marked planned equals zero, because it exists only because of the failure."),
            ("say", "You will see a warning about last-applied configuration. It appears because the deployment was created with kubectl apply, and a rollback does not update that note. It is harmless here, and we come back to the idea in Module three.")]),
        (12.5, "Diagrams", "Diagrams tab · optional", [
            ("do", "Open the Diagrams tab."),
            ("say", "The incident in five boxes, then the three facts it writes: the failed deploy, the rollback, and the incident row.")]),
        (13.5, "Check", "Ask, wait, then answer", [
            ("ask", "Why is the rollback counted as an unplanned deployment?"),
            ("ans", "Because it exists only because of a failure. It is rework, which is exactly what the rework rate measures.")]),
        (14.5, "Wrap", "Result and the next lesson", [
            ("say", "To recap. A typo in the tag failed the rollout. The old pods kept serving. Rollout undo recovered in twenty-four seconds. And the ledger now holds a failed deploy, a rollback and an incident. Next lesson we turn the ledger into the five numbers.")]),
    ])

# ------------------------------------------------------------------ lesson 10
D = lesson(
    id="m02-l4-compute-dora", n=10, title="Compute the five DORA metrics", file="dora.sh",
    q="How do you turn a ledger of deployments into the five DORA numbers?",
    situation="The ledger has six rows: four clean deploys, one failure and one rollback. Marco needs numbers the director can read.",
    task="Write a short script that reads the two CSV files and prints the five metrics.",
    action="Create dora.sh, run it, and read what each number means and how it was computed.",
    result="Five measured numbers from your own ledger, and a clear sense of what they can and cannot tell you.",
    sessionLabel="Lesson 10",
    flow=dict(
        nodes=[["deploys.csv", "6 rows"], ["dora.sh", "awk, about 20 lines"], ["Throughput", "lead time, frequency"], ["Instability", "fail rate, rework"], ["Recovery", "from recoveries.csv"]],
        steps=[[0, "The ledger is the only input: six deployments and one incident."],
               [1, "dora.sh is a short awk script. No dashboard, no service."],
               [2, "Lead time is the median of deployed_at minus commit_at over planned, successful deploys. Frequency is deploys over the time span."],
               [3, "Fail rate is failed over total. Rework rate is unplanned over total."],
               [4, "Recovery time is the average of recovered_at minus failed_at over incidents."]]),
    steps=[
        dict(tab="Run dora.sh", h="Ledger in, five numbers out", core=True,
             p="Open the file below, copy the command that creates it, then run it.",
             files=[hd(5, 0)],
             cmds=[dict(c="chmod +x dora.sh && ./dora.sh", out=o(5, 0))],
             note="Seven seconds median lead time, one failure in six deploys, 24 seconds to recover. Your timings will differ a little; the structure will not."),
        dict(tab="Read each number", h="What the output means", core=True,
             p="Each line is one definition applied to your six rows.",
             body=["<b>Change lead time, median 7 s:</b> deployed_at minus commit_at, over the four planned, successful deploys. The failed deploy and the rollback are left out. Median, not mean, so one slow change cannot distort it.",
                   "<b>Deployment frequency, 6 deploys in 48 s:</b> every row counts, including the failure and the rollback, over the time from first to last deploy.",
                   "<b>Change fail rate, 1 of 6 = 16.7%:</b> rows where succeeded is 0.",
                   "<b>Deployment rework rate, 1 of 6 = 16.7%:</b> rows where planned is 0, which is the rollback.",
                   "<b>Failed deployment recovery time, 24 s:</b> recovered_at minus failed_at from recoveries.csv, averaged over the one incident."],
             note="Notice the same row counts in two metrics for two different reasons. That is why you track both flags."),
        dict(tab="Lab-scale, not a benchmark", h="Use it the right way", core=False,
             p="Six deploys in under a minute is a teaching dataset.",
             body=["These numbers are in seconds on a laptop. They are meaningful only against your own history.",
                   "Compare a service to its own past, not to another team. Contexts differ.",
                   "Do not turn them into targets. Once a measure becomes a goal, people optimise the number.",
                   "DORA's own guidance: a baseline from conversations and a quick check is a fine start. Precise pipelines may not be worth it yet."],
             note="Module 11 charts these numbers over time. A trend is worth more than any single value."),
    ],
    diagrams=[
        dict(svg=row([("deploys.csv", ["6 rows"], ""), ("dora.sh", ["awk"], "dk"), ("Throughput", ["lead time 7 s", "6 deploys in 48 s"], "hl"), ("Instability", ["fail 16.7%", "rework 16.7%"], "ac"), ("Recovery", ["24 s"], "")],
                     "The ledger goes through dora.sh and produces throughput, instability and recovery numbers."),
             caption="Five numbers from one small script."),
        dict(svg=grid([("Lead time", "median of deployed minus commit", ""), ("Frequency", "deploys over the time span", ""), ("Fail rate", "succeeded = 0, over all", ""), ("Rework rate", "planned = 0, over all", ""), ("Recovery", "mean of recovered minus failed", "")], 3,
                      "How each metric is computed from the ledger.", bh=84),
             caption="Every formula uses only the columns you already have."),
    ],
    faq=dict(pitfalls=["Your commit hashes and exact timings will differ. Check that the structure matches, not the digits.", "If dora.sh prints zeros, you probably skipped Lesson 9, so there is no failure or rollback in the ledger yet."],
             qa=[["Why the median for lead time?", "One slow change would drag a mean upward. The median tells you what a typical change experiences."],
                 ["Why does the failed deploy count in frequency?", "Frequency counts every deployment, successful or not. Stability is measured separately."]]),
    talk=[
        (0, "Open", "The question and the STAR card", [
            ("say", "We have a ledger with six rows: four clean deploys, one failure, one rollback. Now Marco needs numbers a director can read. And the numbers come from a tiny script, no dashboard, no new tool.")]),
        (2, "Walkthrough", "Press Play walkthrough", [
            ("do", "Press Play walkthrough."),
            ("say", "The ledger goes into a short awk script. Out come throughput numbers, lead time and frequency. Instability numbers, fail rate and rework. And recovery time, from the incident file.")]),
        (4, "Step 1", "Run dora.sh", [
            ("do", "Open step 1. Show the file, copy its create command, run it. Ask first: what will the fail rate be?"),
            ("say", "Here is the script, about twenty lines of awk. Run it. Lead time median seven seconds. Six deploys in forty-eight seconds. One of six failed, sixteen point seven percent. One of six was unplanned, the same sixteen point seven. And recovery time twenty-four seconds."),
            ("say", "Your timings will differ slightly. The structure will not.")]),
        (7, "Step 2", "Read each number", [
            ("do", "Open step 2 and read each bullet against the output."),
            ("say", "Lead time is deployed minus committed, for the four planned, successful deploys. We use the median, so one slow change cannot distort it. Frequency counts every row. Fail rate counts rows where succeeded is zero. Rework rate counts rows where planned is zero, which is the rollback. Recovery time comes from the other file."),
            ("say", "Notice the one bad deploy shows up in two metrics for two different reasons. That is why we keep both flags.")]),
        (10, "Step 3", "Lab-scale, not a benchmark · optional, cut for a 10-minute lesson", [
            ("do", "Open step 3."),
            ("say", "A warning before you show these to anyone. These are lab-scale numbers: seconds, on a laptop, from six deploys. They are meaningful only against your own history. Never against another team, and never as targets. And DORA's own advice is that a baseline from conversations and a quick check is a fine start, you do not need a perfect pipeline first.")]),
        (12.5, "Diagrams", "Diagrams tab · optional", [
            ("do", "Open the Diagrams tab."),
            ("say", "The script in one line, then each formula in one box.")]),
        (13.5, "Check", "Ask, wait, then answer", [
            ("ask", "Why does the lead time ignore the failed deploy and the rollback?"),
            ("ans", "Lead time measures how long a normal change takes. A failed deploy and a rollback are not normal changes, so we only use planned, successful deploys.")]),
        (14.5, "Wrap", "Result and the next lesson", [
            ("say", "To recap. A ledger, a short script, five numbers. Median lead time, frequency, fail rate, rework rate, recovery time. They say what happened. Next lesson we ask developers why it feels slow, which the numbers cannot tell us.")]),
    ])

# ------------------------------------------------------------------ lesson 11
E_ = lesson(
    id="m02-l5-friction-survey", n=11, title="The DevEx framework and the friction survey", file="DevEx, SPACE, survey",
    q="The numbers say what happened. How do you find out why development feels slow?",
    situation="Lead time is seven seconds in the lab, but developers still say deploying is painful. Metrics are silent on why.",
    task="Learn the DevEx framework and SPACE, then collect and rank friction data from a sample survey.",
    action="Read the three DevEx dimensions and five SPACE dimensions, generate a 30-developer sample survey, and rank ten friction areas.",
    result="A ranked list of friction areas and a view by DevEx dimension, clearly labelled as sample data.",
    sessionLabel="Lesson 11",
    flow=dict(
        nodes=[["DORA", "what happened"], ["Survey", "why it hurts"], ["DevEx", "3 dimensions"], ["SPACE", "5 dimensions"], ["Ranked list", "where it hurts most"]],
        steps=[[0, "DORA numbers are precise about what happened, but silent on why a team is slow."],
               [1, "A survey asks developers which parts of the week hurt. It is subjective, but it points at causes."],
               [2, "DevEx groups friction into three dimensions: feedback loops, cognitive load and flow state."],
               [3, "SPACE reminds you to look across five dimensions and never rely on one metric."],
               [4, "Rank the answers by average pain and by how many people rate it 4 or 5."]]),
    steps=[
        dict(tab="Three lenses", h="DevEx, SPACE and DORA", core=True,
             p="They are complementary, not rivals. Each answers a different question.",
             body=["<b>DevEx framework, three dimensions.</b> <i>Feedback loops:</i> how fast and clear responses are, such as CI wait and review turnaround. <i>Cognitive load:</i> how much a developer must hold in their head, such as docs, config and unclear ownership. <i>Flow state:</i> how often they can work uninterrupted. Authors: Noda, Storey, Forsgren, Greiler, in ACM Queue.",
                   "<b>SPACE, five dimensions.</b> Satisfaction and well-being, Performance, Activity, Communication and collaboration, Efficiency and flow. Its message: productivity cannot be captured by one number. Use several metrics across at least three dimensions. Source: Forsgren, Storey et al., ACM Queue, 2021.",
                   "<b>Which answers what:</b> DORA, how well the delivery system performs (system data). DevEx, where it feels hard and why (survey plus telemetry). SPACE, am I looking at enough dimensions (a checklist for your metric set)."],
             note="Use both numbers and developer voice. Numbers say what; developers say why."),
        dict(tab="Collect friction data", h="A sample survey of 30 developers", core=True,
             p="Thirty fictional developers rate ten friction areas from 1 (no pain) to 5 (severe). Seeded, so everyone gets the same file.",
             files=[hd(6, 0)],
             cmds=[dict(c="python3 make_survey.py\nhead -4 survey.csv; wc -l survey.csv", out=o(6, 0))],
             note="This is sample data. The method is real; replace make_survey.py with your own survey export."),
        dict(tab="Rank the pain", h="Average pain and breadth", core=True,
             p="Two views of the same data: how bad (mean) and how many people (share rating 4 or 5).",
             cmds=[dict(c=cm(6, 1), out=o(6, 1))],
             note="deploy_yaml is highest on both. Developers said writing deploy YAML is the worst part of their week, which is exactly what Module 1's golden path attacked."),
        dict(tab="By dimension", h="Group by DevEx dimension", core=False,
             p="Which of the three dimensions hurts most overall?",
             body=["<b>Good survey design:</b> rate friction areas 1 to 5 grouped by dimension; ask about specific parts of the week; keep the questions the same every quarter; share results and actions back.",
                   "<b>What fails:</b> \"Are you happy?\" (vague), long forms, never acting on results, and tying answers to performance reviews."],
             cmds=[dict(c=cm(6, 2), out=o(6, 2))],
             note="Cognitive load comes out highest. The data is sample data, so the finding is an example, not a result about real developers."),
    ],
    diagrams=[
        dict(svg=grid([("Feedback loops", "CI wait, test speed, review turnaround", "hl"), ("Cognitive load", "docs, config, tooling, ownership", "hl"), ("Flow state", "meetings, interruptions, on-call toil", "hl")], 3,
                      "The three DevEx dimensions: feedback loops, cognitive load and flow state.", bh=92),
             caption="The DevEx framework: where developers lose time and focus."),
        dict(svg=row([("Satisfaction", ["& well-being"], ""), ("Performance", [""], ""), ("Activity", [""], ""), ("Communication", ["& collaboration"], ""), ("Efficiency", ["& flow"], "")],
                     "The five SPACE dimensions."),
             caption="SPACE is a checklist: never rely on one metric, and cover at least three dimensions."),
    ],
    faq=dict(pitfalls=["Keep 'what' (metrics) and 'why' (developer voice) separate. Do not average them into one score.", "The survey here is fictional. Do not quote its findings about 'developers' as if they were real."],
             qa=[["Which framework should we use?", "They ask different questions. DORA for delivery performance, DevEx for where it hurts, SPACE as a completeness check."],
                 ["Is thirty responses enough?", "For a 40-developer company it is most of the company. The point of the lab is the method; real surveys need your own numbers and context."],
                 ["Can survey answers go into performance reviews?", "No. Tying answers to reviews kills honesty. Report themes, never names."]]),
    talk=[
        (0, "Open", "The question and the STAR card", [
            ("say", "The numbers from last lesson say what happened. They are precise, but silent on why. Lead time was seven seconds in our lab, yet developers still say deploying is painful. To find out why, you have to ask them. That is today."),
            ("say", "Two frameworks help structure the questions. The DevEx framework, and SPACE. Then we run a sample survey and rank the answers.")]),
        (2, "Walkthrough", "Press Play walkthrough", [
            ("do", "Press Play walkthrough."),
            ("say", "DORA says what happened. A survey says why it hurts. DevEx gives you three dimensions to group the answers. SPACE reminds you to look wider than one number. And the end product is a ranked list of where it hurts most.")]),
        (4, "Step 1", "Three lenses", [
            ("do", "Open step 1 and read the three bullets."),
            ("say", "The DevEx framework has three dimensions. Feedback loops, how fast you get a response: CI wait, tests, review. Cognitive load, how much you must hold in your head: docs, config, who owns what. And flow state, how often you can work without interruption."),
            ("say", "SPACE has five: satisfaction and well-being, performance, activity, communication and collaboration, efficiency and flow. Its message is simple: never one metric alone. And these frameworks are complementary. DORA tells you how well the delivery system performs. DevEx tells you where it feels hard. SPACE checks you are looking at enough dimensions.")]),
        (7, "Step 2", "Collect friction data", [
            ("do", "Open step 2. Show the file, run the command. Say out loud: this is sample data."),
            ("say", "Now data. This script generates thirty fictional developers who each rate ten friction areas from one to five. It is seeded, so everyone gets the same file. And I want to be very clear: this is sample data. The method is real. In real life you replace this file with your own survey."),
            ("say", "You can see the first rows. Each developer, ten scores.")]),
        (10, "Step 3", "Rank the pain", [
            ("do", "Open step 3 and press Run. Ask first: which area do you think is on top?"),
            ("say", "Two numbers per area. The mean pain, how bad. And the percent rating four or five, how many people. Deploy YAML is at the top on both: three point nine seven, seventy-three percent. CI wait second."),
            ("say", "And this is a number that points straight at a cause. Writing deploy YAML is the worst part of the week. That is what the golden path in Module one attacked.")]),
        (12, "Step 4", "By dimension · optional, cut for a 10-minute lesson", [
            ("do", "Open step 4. Read the survey-design bullets, then run the command."),
            ("say", "Group by DevEx dimension and cognitive load comes out highest in this sample. A few survey-design rules while we are here. Ask about specific parts of the week, not are you happy. Keep the questions the same every quarter so you can see trends. Share results and actions back. And never tie answers to performance reviews, or people stop being honest.")]),
        (13, "Diagrams", "Diagrams tab · optional", [
            ("do", "Open the Diagrams tab."),
            ("say", "The three DevEx dimensions, then the five SPACE dimensions.")]),
        (13.7, "Check", "Ask, wait, then answer", [
            ("ask", "A manager wants the survey scores per developer. What do you answer?"),
            ("ans", "No. Report themes, not names. Tying answers to people or reviews makes them stop being honest.")]),
        (14.5, "Wrap", "Result and the next lesson", [
            ("say", "To recap. DORA says what, a survey says why. DevEx has three dimensions, SPACE has five. We ranked ten friction areas from sample data, and deploy YAML came out on top. Next lesson we combine pain with effort to decide what the platform team fixes first.")]),
    ])

# ------------------------------------------------------------------ lesson 12
F = lesson(
    id="m02-l6-prioritise-scorecard", n=12, title="Prioritise and save the scorecard", file="backlog, scorecard",
    q="Given a list of pain, what should the platform team fix first, and where do you keep the evidence?",
    situation="Ten friction areas, all painful. The platform team can fix only a few. And the director still wants one page of evidence.",
    task="Rank friction by pain, breadth and effort, then save the DORA numbers and top friction next to the Module 1 baseline.",
    action="Score each area, list the top five, build the scorecard ConfigMap and read it back beside the baseline.",
    result="A prioritised backlog with deploy_yaml first, and a scorecard stored in the cluster for Module 11 to chart.",
    sessionLabel="Lesson 12",
    flow=dict(
        nodes=[["Pain", "mean score 1 to 5"], ["Breadth", "share rating 4 or 5"], ["Effort", "platform team's estimate"], ["Score", "pain x breadth x 10 / effort"], ["Scorecard", "saved in the cluster"]],
        steps=[[0, "Depth: how bad is it on average, from 1 to 5."],
               [1, "Breadth: what share of developers rate it 4 or 5."],
               [2, "Effort: the platform team's own estimate of how hard it is to fix, from 1 to 5."],
               [3, "Combine them: pain times breadth times ten, divided by effort. Painful, widespread and cheap rises to the top."],
               [4, "Save the result and the DORA numbers in a ConfigMap, next to the Module 1 baseline."]]),
    steps=[
        dict(tab="Score the backlog", h="Breadth times depth, divided by effort", core=True,
             p="score = mean_pain x breadth x 10 / effort. The effort numbers are the platform team's own rough estimates. Create the file below, then run the ranking.",
             files=[hd(7, 0)],
             cmds=[dict(c=LAB.after_heredoc(7, 0), out=o(7, 0))],
             note="deploy_yaml scores 29.1, nearly three times the next item. It is painful, widespread and cheap to fix. That is the first capability to design in Module 3."),
        dict(tab="Save the scorecard", h="Evidence in the cluster", core=True,
             p="Store the DORA numbers and the top friction in a ConfigMap, next to the Module 1 baseline, so later modules can read and chart them.",
             cmds=[dict(c=cm(8, 0), out=o(8, 0))],
             note="Lab-scale numbers: seconds on a laptop, meaningful only against your own history. The survey is sample data, and the scorecard says so in its data_note."),
        dict(tab="Quiz", h="Check yourself", p="Three questions on the whole module. Pick an answer to see why.", core=True,
             quiz=[dict(q="Which of these is not one of the five DORA metrics?", o=["Change lead time", "Deployment rework rate", "Lines of code per developer"], a=2,
                        why="Lines of code per developer measures activity, not delivery outcomes. The five metrics are change lead time, deployment frequency, failed deployment recovery time, change fail rate and deployment rework rate."),
                   dict(q="Which DevEx dimension covers how much a developer must hold in their head?", o=["Feedback loops", "Cognitive load", "Flow state"], a=1,
                        why="Cognitive load: docs, configuration, tooling and unclear ownership. Feedback loops is about speed of responses, and flow state is about uninterrupted work."),
                   dict(q="Why is a rollback counted as an unplanned deployment?", o=["It has no commit", "It exists only because of a failure, so it is rework", "It is always slow"], a=1,
                        why="It would not have happened without the failed change. That is exactly what the deployment rework rate counts.")]),
    ],
    diagrams=[
        dict(svg=row([("Pain", ["3.97 mean"], ""), ("Breadth", ["73% rate 4 or 5"], ""), ("Effort", ["1 of 5"], ""), ("Score", ["29.1"], "ac")],
                     "deploy_yaml has pain 3.97, breadth 73 percent and effort 1, giving a score of 29.1."),
             caption="The winner: painful, widespread and cheap to fix."),
        dict(svg=grid([("Module 1 baseline", "73 lines, 5 objects, 4 values", "hl"), ("Module 2 scorecard", "lead time 7 s, 6 deploys, fail 16.7%, recovery 24 s, top friction deploy_yaml", "ac")], 2,
                      "The Module 1 baseline and the Module 2 scorecard, stored side by side in the cluster.", bh=96),
             caption="Module 11 will chart these. Every module from here has to move them."),
    ],
    faq=dict(pitfalls=["The effort estimates are guesses by the platform team. Revisit them with the people who would do the work.", "Do not skip the scorecard step. Module 3 reads the numbers from the cluster."],
             qa=[["Why multiply by breadth and not just use the average?", "An average hides how many people feel it. A pain that 73% rate 4 or 5 is a different priority from one that three people feel strongly."],
                 ["Why does the failed deploy count so little against users?", "Because the platform caught it. The recovery time is what is measured, and users kept getting answers."]],
             limits=["The survey is sample data, 30 fictional developers with a fixed seed. The method is real; the findings are not about real people.",
                     "The DORA numbers come from six deploys in under a minute on one laptop. They teach the calculation. They are not a benchmark.",
                     "Lead time includes a sleep standing in for review and CI. Real lead times include real waiting.",
                     "Effort scores are the platform team's own rough estimates.",
                     "The DevEx framework was confirmed from the ACM Queue listing and secondary summaries; the full paper was not read, so no publication year is claimed."]),
    talk=[
        (0, "Open", "The question and the STAR card", [
            ("say", "Last lesson we had ten friction areas, all painful. The platform team can fix only a few. And the director still wants one page of evidence. So two jobs today: decide what to fix first, and save the numbers where later modules can find them.")]),
        (2, "Walkthrough", "Press Play walkthrough", [
            ("do", "Press Play walkthrough. Pause on Score."),
            ("say", "Three inputs. Pain: how bad on average. Breadth: how many developers rate it four or five. And effort: the platform team's own estimate of how hard it is to fix. Multiply pain by breadth by ten, divide by effort. Painful, widespread and cheap rises to the top.")]),
        (4, "Step 1", "Score the backlog", [
            ("do", "Open step 1. Show the effort file, create it, run the command."),
            ("say", "Here are the effort guesses. Deploy YAML is a one, the easiest to fix. Meeting load is a five, the hardest for a platform team to change. And the result: deploy YAML scores twenty-nine point one. The next item, finding docs, is ten point two. Nearly three times."),
            ("say", "Be honest about the effort column. Those are the platform team's own rough estimates, so revisit them with the people who would do the work.")]),
        (7, "Step 2", "Save the scorecard", [
            ("do", "Open step 2 and press Run."),
            ("say", "Now the evidence. We save the DORA numbers and the top friction in a ConfigMap called devex-scorecard, right next to the baseline from Module one. And read both back. Seventy-three lines to four values on one side. Lead time seven seconds, fail rate sixteen point seven, recovery twenty-four seconds on the other."),
            ("say", "Why in the cluster? Because Module eleven will chart these numbers, and every module in between has to move them. And look at the data note: it says the survey is sample data. We label our own limits.")]),
        (10, "Step 3", "Quiz", [
            ("do", "Open the Quiz tab. Let the class answer before you click. Then open Pitfalls and FAQ and read the Honest limits."),
            ("say", "Three questions. Which is not a DORA metric? Which DevEx dimension is about what you hold in your head? And why is a rollback counted as unplanned?"),
            ("say", "And the honest limits, out loud. The survey is sample data. The DORA numbers come from six deploys on a laptop. The lead time includes a sleep. The effort scores are estimates. That is part of the skill: say what your numbers cannot tell you.")]),
        (12.5, "Diagrams", "Diagrams tab · optional", [
            ("do", "Open the Diagrams tab."),
            ("say", "The scoring in one line, then the baseline and the scorecard side by side.")]),
        (13.5, "Check", "Ask, wait, then answer", [
            ("ask", "Why save the scorecard in the cluster instead of a slide?"),
            ("ans", "So later modules can read and chart it automatically. A number in code can be re-measured; a number on a slide drifts.")]),
        (14.5, "Wrap", "Result and the next lesson", [
            ("say", "To recap the module. Measure the system, not the people. Five DORA metrics from two timestamps and two flags. A survey for the why. A score to pick the first fix. And a scorecard saved next to the baseline."),
            ("say", "Module three designs the platform architecture, and the first capability it designs is the top-ranked friction: deploy YAML.")]),
    ])

LESSONS = [A, B, C, D, E_, F]
