"""Module 1 as four 15-minute lessons. Every terminal output is sliced verbatim from the captured lab
(Module01-Platform-Mindset/demo.html), so what the learner sees is what the lab really printed."""
import os
from bs4 import BeautifulSoup
from svgkit import row, stack, grid

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MOD = "Module01-Platform-Mindset"
_s = BeautifulSoup(open(os.path.join(ROOT, MOD, "demo.html"), encoding="utf-8").read(), "html.parser")
_out = {}
for st in _s.select("section.step"):
    n = int(st["id"].split("-")[1]); bi = -1
    for pre in st.select("pre"):
        if pre.find_parent(class_="output"):
            _out[(n, bi)] = pre.get_text().rstrip("\n")
        else:
            bi += 1

_cmd = {}
for st in _s.select("section.step"):
    n = int(st["id"].split("-")[1]); bi = -1
    for pre in st.select("pre"):
        if not pre.find_parent(class_="output"):
            bi += 1; _cmd[(n, bi)] = pre.get_text().rstrip("\n")

def heredocs(step, block):
    """[(path, text)] for every `cat > path <<'EOF' ... EOF` in a lab command block."""
    out, cur = [], None
    for line in _cmd[(step, block)].split("\n"):
        if cur is None:
            if line.startswith("cat > ") and "<<'EOF'" in line:
                cur = (line.split("cat > ")[1].split(" ")[0], [])
            elif "&& cat > " in line and "<<'EOF'" in line:
                cur = (line.split("&& cat > ")[1].split(" ")[0], [])
        elif line == "EOF":
            out.append((cur[0], "\n".join(cur[1]))); cur = None
        else:
            cur[1].append(line)
    return out

def hd(step, block, i=0):
    p, t = heredocs(step, block)[i]; return dict(name=p, text=t)

def cm(step, block, a=None, b=None):
    """Verbatim command lines from the lab; optional 1-based inclusive line range."""
    lines = _cmd[(step, block)].split("\n")
    return "\n".join(lines[(a or 1) - 1:(b or len(lines))])

def o(step, block, a=None, b=None):
    """Verbatim output of a lab block; optional 1-based inclusive line range."""
    lines = _out[(step, block)].split("\n")
    return "\n".join(lines[(a or 1) - 1:(b or len(lines))])

LINKS = {"slides": f"../{MOD}/Slides.html", "lab": f"../{MOD}/demo.html", "transcript": f"../{MOD}/Transcript.html"}

def lesson(**k):
    k.setdefault("minutes", 15); k["links"] = LINKS; return k

# ---------------------------------------------------------------- lesson 1
L1 = lesson(
    id="m01-l1-what-we-build-on", n=3, title="What a platform sits on", file="toolbelt, cluster",
    q="What is a platform built on top of, and what does a fresh cluster already contain?",
    situation="You start at Fastbite, a food-delivery company. Your first job is to build a platform, but you have not yet looked at what it will run on.",
    task="Check your tools, create the course cluster, and list what is already inside it.",
    action="Run version checks, create a two-node Kubernetes cluster with kind, then list its nodes and system pods.",
    result="You know the four tools you will use all course, you have a working cluster, and you can name the parts that were there before you added anything.",
    faq=dict(pitfalls=["Creating the cluster can take a minute or two the first time, because kind downloads the node image. Do not interrupt it.", "If a cluster named fastbite-platform already exists, delete it first (Lesson 1, step 3), then create it again."],
             qa=[["Why kind and not a cloud cluster?", "Everything is repeatable and free, and the output on the page is real output from the same commands."],
                 ["Is the cluster the platform?", "No. A fresh cluster has no team namespaces, no policies and no pipelines. Everything above the API is what a platform team builds."]]),
    sessionLabel="Lesson 3",
    flow=dict(
        nodes=[["You", "type kubectl"], ["API server", "the front door"], ["etcd", "stores the state"], ["Scheduler", "picks a node"], ["Worker node", "runs your pods"]],
        steps=[[0, "You talk to Kubernetes with kubectl. It sends your request over HTTPS."],
               [1, "The API server is the only front door. Every tool, including a platform, goes through it."],
               [2, "etcd is the database. The API server writes what you asked for, as a record."],
               [3, "The scheduler sees a pod with no home and chooses a worker node for it."],
               [4, "The worker node starts the container. Your platform is just more requests to this same loop."]]),
    steps=[
        dict(tab="Your toolbelt", h="Four tools you will use every day", core=True,
             p="Docker runs the node containers. kind builds a cluster out of them. kubectl talks to it. Helm installs packaged software later in the course.",
             cmds=[dict(c="mkdir -p pe-lab && cd pe-lab", noout=True), dict(c="docker --version", out=o(1, 0, 1, 1)), dict(c="kind version", out=o(1, 0, 2, 2)),
                   dict(c="kubectl version --client", out=o(1, 0, 3, 4)), dict(c="helm version --short", out=o(1, 0, 5, 5))],
             note="Versions are pinned in VERSIONS.md. If yours differ a little, the lab still works; if kubectl is more than one minor version away from the cluster, upgrade it."),
        dict(tab="Create the cluster", h="One control-plane node and one worker", core=True,
             p="A platform needs a place to run. kind starts Kubernetes inside Docker containers, so this is a real cluster on your laptop.",
             files=[hd(2, 0)],
             cmds=[dict(c="cat kind-cluster.yaml", out=o(2, 0)),
                   dict(c="kind create cluster --config kind-cluster.yaml --wait 180s", out=o(2, 1))],
             note="Eight seconds on the capture machine. Notice the label fastbite.io/pool: apps on the worker. Later modules use it to place workloads."),
        dict(tab="Look inside", h="What was already there?", core=False,
             p="Before you add anything, see what a fresh cluster ships with. Everything in kube-system was there on day zero.",
             cmds=[dict(c=cm(3, 0, 1, 2), out=o(3, 0, 1, 3)), dict(c=cm(3, 0, 3, 3), out=o(3, 0, 4, 6)),
                   dict(c=cm(3, 0, 4, 4), out=o(3, 0, 7))],
             note="coredns gives names to services. etcd, the API server, the scheduler and the controller manager are the control plane. kube-proxy and kindnet handle networking."),
    ],
    diagrams=[
        dict(svg=stack([("Developers: Priya, Sam, Lee", "They want to ship a feature, not learn Kubernetes", "ac"),
                        ("The platform: golden paths, guardrails, self-service", "What this course builds, in modules 2 to 16", "hl"),
                        ("Kubernetes: API server, scheduler, nodes", "The cluster you create in this lesson", ""),
                        ("Docker and a laptop or a cloud", "Where the nodes physically run", "")], "Four layers: developers, the platform, Kubernetes, and Docker."),
             caption="A platform is a layer you build between developers and Kubernetes. Kubernetes alone is not the platform."),
        dict(svg=grid([("API server", "front door", "dk"), ("etcd", "state database", "dk"), ("Scheduler", "chooses nodes", "dk"), ("Controller manager", "keeps it true", "dk"),
                       ("kubelet + containers", "runs your pods", ""), ("kube-proxy", "service networking", ""), ("kindnet", "pod networking", ""), ("CoreDNS", "names for services", "")],
                      4, "Parts of a fresh cluster: four control-plane pieces and four node or add-on pieces."),
             caption="Everything you see in kube-system, grouped. The top row decides; the bottom row does."),
    ],
    talk=[
        (0, "Open", "The question and the STAR card", [
            ("say", "Welcome. Before we build a platform, one plain question: what is a platform built on? Because if you do not know what is underneath, you cannot tell where a platform helps and where it just adds noise."),
            ("say", "Here is the situation. You have joined Fastbite, a food-delivery company. Your manager says, we need a platform so our developers can ship faster. Great. But you have not even looked at the cluster yet."),
            ("say", "So today, in fifteen minutes, we do three things. We check four tools. We create a real Kubernetes cluster on your laptop. And we list what is already inside it. That is the ground floor for the whole course.")]),
        (2, "Walkthrough", "Press Play walkthrough", [
            ("do", "Press Play walkthrough and let it run. Pause on API server and on etcd."),
            ("say", "A cluster is simpler than it looks. You, with kubectl, send a request. It goes to the API server. That is the only front door, and that matters for platforms, because a platform is just another visitor at that door."),
            ("say", "The API server writes your request into etcd. Think of etcd as the notebook where the cluster writes down what should be true. Then the scheduler picks a machine for each new pod, and that machine's kubelet starts the container."),
            ("say", "Keep that loop in your head: ask, record, schedule, run. Every platform feature we add later is a smarter way of asking.")]),
        (4, "Step 1", "Your toolbelt", [
            ("do", "Open step 1 and press Run all. Ask first: which of these four tools talks to the cluster?"),
            ("say", "Four tools. Docker runs the machines, because kind makes each Kubernetes node a Docker container. kind builds the cluster. kubectl is how you talk to it. And Helm installs packaged software, which we use from module four on."),
            ("say", "If a version is slightly different on your laptop, do not panic. What you do need is Docker running, otherwise kind will fail on the next step with a confusing error.")]),
        (7, "Step 2", "Create the cluster", [
            ("do", "Open step 2. Run cat first, then the kind create command. Let the output scroll; it takes about eight seconds."),
            ("say", "This small file says: one control-plane node, one worker, and a label on the worker called pool equals apps. Notice we describe the cluster in a file, not by clicking. That habit, describe it in a file, is the whole idea behind platform engineering."),
            ("say", "Then kind create cluster reads the file. Watch the lines: preparing nodes, starting the control plane, installing networking, joining the worker. And ready after eight seconds. A real cluster, on your laptop, in eight seconds.")]),
        (10, "Step 3", "Look inside · optional, cut for a 10-minute lesson", [
            ("do", "Open step 3 and run both. Point at kube-system."),
            ("say", "Now look inside, before we add a single thing. Two nodes, both Ready. And in kube-system, the parts we just talked about: etcd, the API server, the scheduler, the controller manager. Plus coredns for names and kube-proxy and kindnet for networking."),
            ("say", "All of this was here on day zero. When someone says, the platform team runs Kubernetes, this is the part they mean. Our job in this course is what we build on top.")]),
        (12.5, "Diagrams", "Diagrams tab · optional", [
            ("do", "Open the Diagrams tab. Show the four layers first."),
            ("say", "Four layers. Developers on top, then the platform we will build, then Kubernetes, then Docker and the machine. If you only remember one picture from today, remember that Kubernetes is not the platform. Kubernetes is what the platform sits on.")]),
        (13.5, "Check", "Ask, wait, then answer", [
            ("ask", "A developer asks, where do I run my code, and someone answers, on the Kubernetes cluster. Is that a platform?"),
            ("ans", "Not by itself. A cluster is the foundation. A platform adds the safe, easy way to use it. That is what the next lessons show.")]),
        (14.5, "Wrap", "Result and the next lesson", [
            ("say", "To recap. Four tools: Docker, kind, kubectl, Helm. One cluster, described in a file and created in eight seconds. And a control plane you did not build and a platform you will."),
            ("say", "Next lesson, the pain. We will see why a developer called Priya needs eleven days to ship one small service, and why that is the real reason platforms exist.")]),
    ])

# ---------------------------------------------------------------- lesson 2
L2 = lesson(
    id="m01-l2-the-pain", n=4, title="Why one service takes eleven days", file="tickets, YAML",
    q="What does a new developer have to do before one small service is running?",
    situation="Priya is a developer. Her first task is to ship payments-api, one small service. The cluster is ready and the code is written.",
    task="See what stops her, count the tickets, then count the YAML she must write by hand.",
    action="Check what Priya may do, tally seven tickets, write a 73-line manifest and deploy it.",
    result="You can name the two costs a platform removes: waiting on other teams, and writing safe YAML from memory.",
    faq=dict(pitfalls=["The ticket days are example data, not measurements. Use your own team's numbers when you can.", "Do not let the tool be the point. The point is the gap: two seconds for the machine, days for the people."],
             qa=[["Why impersonate Priya with --as?", "It lets one admin session show what a brand-new developer would see, without creating a second user."],
                 ["Is seven tickets realistic?", "The shape is realistic, the numbers are illustrative. Count your own: repository, namespace, deploy rights, pipeline, registry, secrets, DNS."]]),
    sessionLabel="Lesson 4",
    flow=dict(
        nodes=[["Priya", "has code, wants to ship"], ["7 tickets", "to 5 different teams"], ["73 lines", "of YAML by hand"], ["kubectl apply", "to the cluster"], ["Running", "payments-api, 2 pods"]],
        steps=[[0, "Priya has working code. She needs it running in Kubernetes. That should take minutes."],
               [1, "But she cannot create a namespace or deploy. She files seven tickets to five teams, about eleven days of waiting. The days are illustrative; the pattern is real."],
               [2, "Then she writes the YAML: a namespace, a service account, a deployment, a service and a disruption budget. 73 lines, five objects."],
               [3, "She applies it. The cluster takes two seconds. All the slowness was people and paperwork."],
               [4, "The service runs. It works, but only because Priya remembered every safety setting herself."]]),
    steps=[
        dict(tab="Blocked on day one", h="Priya has no permissions yet", core=True,
             p="We impersonate Priya with --as=priya. Kubernetes answers the way it would for a brand-new developer.",
             cmds=[dict(c="kubectl auth can-i create namespaces --all-namespaces --as=priya", out=o(4, 0, 2, 2)),
                   dict(c="kubectl auth can-i create deployments --namespace payments --as=priya", out=o(4, 0, 3, 3)),
                   dict(c="kubectl create namespace payments --as=priya", out=o(4, 0, 5, 5))],
             note="Forbidden is not a bug. It is the cluster working as designed. The problem is that nothing tells Priya who to ask next."),
        dict(tab="The ticket trail", h="Seven tickets, five teams", core=True,
             p="Each row is a request Priya must raise before she can deploy. The waiting days are illustrative sample data, not a measurement.",
             files=[hd(4, 1)],
             cmds=[dict(c=cm(4, 1, 11, 11), out=o(4, 1, 1, 8)),
                   dict(c=cm(4, 1, 13, 13), out=o(4, 1, 10, 10))],
             note="Count the teams. Every handoff is a queue. A platform exists to turn several queues into one self-service step."),
        dict(tab="73 lines by hand", h="Write it, deploy it, time it", core=False,
             p="Even with access, Priya must write five Kubernetes objects and remember what each safety setting does.",
             body=["What <code>maxSurge</code> and <code>maxUnavailable</code> do to a rollout", "Why <code>runAsNonRoot</code> and <code>drop: [ALL]</code> matter",
                   "Readiness versus liveness probes, and which one restarts pods", "Requests versus limits, and what happens when you get them wrong",
                   "What a PodDisruptionBudget protects during node upgrades",
                   "That is extraneous cognitive load: knowledge needed to operate the platform, not to build payments. Her business logic is the intrinsic load."],
             files=[hd(5, 0)],
             cmds=[dict(c="wc -l manual/payments-api.yaml\ngrep -c '^kind:' manual/payments-api.yaml", out=o(5, 0)),
                   dict(c="start=$(date +%s)\nkubectl apply -f manual/payments-api.yaml", out=o(6, 0, 1, 5)),
                   dict(c="kubectl -n payments rollout status deploy/payments-api --timeout=120s\necho \"cluster time: $(( $(date +%s) - start ))s\"", out=o(6, 0, 6, 9)),
                   dict(c="kubectl -n payments get deploy,svc,pdb,pods", out=o(6, 0, 10))],
             note="The cluster needed about two seconds. The eleven days were all people. That gap is what a platform team shrinks."),
    ],
    diagrams=[
        dict(svg=row([("Priya", ["needs a namespace"], "ac"), ("Platform", ["namespace, deploy rights"], ""), ("DevOps", ["pipeline, registry"], ""), ("Security", ["a secret store"], ""), ("Network", ["a DNS name"], "")],
                     "Priya on the left, and four teams she has to ask in turn: Platform, DevOps, Security, Network."),
             caption="Seven tickets across five teams. Each arrow is a wait. Nobody did anything wrong; the system has no single front door."),
        dict(svg=grid([("Namespace", "where it lives", ""), ("ServiceAccount", "its identity", ""), ("Deployment", "2 replicas, probes, limits", "ac"), ("Service", "how others reach it", ""), ("PodDisruptionBudget", "stay up during upgrades", "")],
                      3, "Five Kubernetes objects Priya must write: namespace, service account, deployment, service, disruption budget."),
             caption="Five objects, 73 lines. The Deployment alone carries most of the safety settings."),
    ],
    talk=[
        (0, "Open", "The question and the STAR card", [
            ("say", "Last lesson we built the ground floor. Now the reason any of this exists. Meet Priya. She is a developer at Fastbite. Her code works on her laptop. She has one job this week: get payments-api running in Kubernetes."),
            ("say", "That should take an afternoon. Today we find out why it does not, and we count the cost in tickets and in lines of YAML.")]),
        (2, "Walkthrough", "Press Play walkthrough", [
            ("do", "Press Play walkthrough. Pause on 7 tickets and on 73 lines."),
            ("say", "Follow the five boxes. Priya has code. She hits a wall of tickets, seven of them, to five different teams. Then she writes seventy-three lines of YAML. Then, finally, she applies it. And look at that last step: the cluster takes about two seconds."),
            ("say", "Hold on to that contrast. Two seconds for the computer. Days for the people. The slow part is not Kubernetes. It is everything around it.")]),
        (4, "Step 1", "Blocked on day one", [
            ("do", "Open step 1. Ask first: can a brand-new developer create a namespace? Then run all three."),
            ("say", "We pretend to be Priya with dash dash as equals priya. Can she create namespaces? No. Can she create deployments in payments? No. And if she tries anyway, forbidden, in plain words."),
            ("say", "Notice this is correct behaviour. We do not want every new developer to have cluster-wide power. The problem is not the no. The problem is that the no does not tell her what to do next.")]),
        (7, "Step 2", "The ticket trail", [
            ("do", "Open step 2 and run both. Read the tally line aloud."),
            ("say", "So she asks. A ticket for Git access. A ticket for a namespace. A ticket for deploy rights. One for a pipeline, one for the registry, one for a place to keep the database password, one for a DNS name."),
            ("say", "Seven tickets, five teams, about eleven days. One honest note: these wait times are example numbers I chose to show the pattern, they are not a measurement from a real company. The pattern is real though, and many of you have lived it.")]),
        (10, "Step 3", "73 lines by hand · optional, cut for a 10-minute lesson", [
            ("do", "Open step 3 and run all three."),
            ("say", "Then she writes the YAML. A namespace, a service account, a deployment with probes, limits and security settings, a service, and a disruption budget. Seventy-three lines, five objects."),
            ("say", "And she deploys it. Two seconds. It works. But it only works safely because she remembered every setting. Forget one, and nobody notices until something breaks.")]),
        (12.5, "Diagrams", "Diagrams tab · optional", [
            ("do", "Open the Diagrams tab. Show the ticket trail, then the five objects."),
            ("say", "Same story in pictures. On the left, Priya. Then four teams, each with its own queue. And the five objects she has to get right. Nobody here is lazy. The system simply has no single front door.")]),
        (13.5, "Check", "Ask, wait, then answer", [
            ("ask", "The cluster deployed Priya's service in two seconds. So where did the eleven days go?"),
            ("ans", "Into people and queues: waiting for access, and writing safe configuration by hand. That is the cost a platform removes.")]),
        (14.5, "Wrap", "Result and the next lesson", [
            ("say", "To recap. Priya was blocked on day one. She needed seven tickets across five teams. She wrote seventy-three lines of YAML. Deploying took two seconds. The slow part is people and paperwork."),
            ("say", "Next lesson, Marco, our platform engineer, fixes this once for everyone, and we see seventy-three lines become four values.")]),
    ])

# ---------------------------------------------------------------- lesson 3
L3 = lesson(
    id="m01-l3-golden-path", n=5, title="The golden path: 73 lines become 4 values", file="template, deploy.sh",
    q="How can a team write the safe way once, so nobody writes it again?",
    situation="Marco is a platform engineer. He has watched three developers write nearly the same 73 lines and make nearly the same mistakes.",
    task="Capture the safe settings once, in a template and a small script, so a developer supplies only four values.",
    action="Look at the 48-line template and 6-line script, deploy menu-api with four values, then compare it to payments-api.",
    result="You have a first golden path, and proof that it produces the same safe defaults as the hand-written version.",
    faq=dict(pitfalls=["Do not let this become a tools tour. The lesson is the time difference and the idea of deciding once, not the envsubst command."],
             qa=[["Is a template and a script how real platforms do it?", "Real platforms package it in different ways: charts, portal forms, platform APIs. Here it is plain on purpose, so you can see inside it. The idea is the platform engineer's job: decide once, review once, fix once, and own it like a product."],
                 ["Does GitOps replace all this?", "GitOps changes who applies the YAML, a controller instead of a person. It does not change who has to write it, so the golden path is still needed. Module 8 adds GitOps."],
                 ["Does the golden path take Priya's job?", "No. It takes away the part of the job that was never hers. She still owns payments."]]),
    sessionLabel="Lesson 5",
    flow=dict(
        nodes=[["4 values", "name, team, image, port"], ["deploy.sh", "6 lines"], ["Template", "48 lines, written once"], ["kubectl apply", "to the cluster"], ["Safe service", "same defaults every time"]],
        steps=[[0, "The developer supplies four values: a name, a team, a container image and a port. Nothing else."],
               [1, "deploy.sh is a six-line script. It puts those values where the template expects them."],
               [2, "The template holds everything Marco decided once: replicas, probes, limits, non-root, dropped capabilities."],
               [3, "The filled-in YAML is applied with kubectl. The developer never sees the 73 lines."],
               [4, "The service starts with the same safe defaults every time. That repeatable path is the golden path."]]),
    steps=[
        dict(tab="Write it once", h="One template, one tiny script", core=True,
             p="A golden path is the supported, easy way to do a common job. Here it is a plain text template plus a script. No new tool is needed to understand it.",
             files=[hd(7, 0, 0), hd(7, 0, 1)],
             cmds=[dict(c="chmod +x golden/deploy.sh", noout=True), dict(c="wc -l golden/app.tmpl.yaml golden/deploy.sh", out=o(7, 0)),
                   dict(c="cat golden/deploy.sh", out=heredocs(7, 0)[1][1])],
             note="The template is the same five objects as before, with ${NAME}, ${TEAM}, ${IMAGE} and ${PORT} in the gaps. Later modules replace this script with a portal and real templates; the idea stays."),
        dict(tab="Four values", h="Deploy menu-api", core=True,
             p="A new service for a different team, in one line.",
             cmds=[dict(c="./golden/deploy.sh menu-api catalog quay.io/nginx/nginx-unprivileged:1.31.10-alpine 8080", out=o(7, 1, 1, 8)),
                   dict(c="kubectl -n catalog get deploy,svc,pdb,pods", out=o(7, 1, 9))],
             note="Same five objects, same two replicas, same budget as Priya's. She wrote 73 lines; this took one command."),
        dict(tab="Same behaviour", h="Both services answer, both are locked down", core=False,
             p="Call each service and compare the security settings side by side.",
             cmds=[dict(c=cm(8, 0, 1, 7), out=o(8, 0, 1, 2)),
                   dict(c=cm(8, 0, 8, 14), out=o(8, 0, 3, 5))],
             note="Both return HTTP 200 and both run as non-root with all capabilities dropped. The difference is that one needed 73 lines and the other needed four values."),
    ],
    diagrams=[
        dict(svg=row([("Hand-written", ["73 lines", "5 objects", "every team, every time"], "ac"), ("Golden path", ["4 values", "1 template", "written once by the platform"], "hl")],
                     "Compare hand-written YAML at 73 lines with the golden path at four values."),
             caption="The same result, a safe service. The developer-facing surface drops from 73 lines to 4 values."),
        dict(svg=row([("Values", ["name, team, image, port"], "ac"), ("deploy.sh", ["fills the gaps"], ""), ("Template", ["48 lines, safe defaults"], "dk"), ("kubectl apply", ["cluster creates it"], ""), ("Service", ["2 pods, probes, limits"], "")],
                     "Four values flow through deploy.sh and the template into kubectl apply and a running service."),
             caption="Everything in the middle is invisible to the developer. That is the point."),
    ],
    talk=[
        (0, "Open", "The question and the STAR card", [
            ("say", "Last lesson Priya needed seven tickets and seventy-three lines. Meet Marco, a platform engineer at Fastbite. Marco's job is not to deploy for people. His job is to make the right way the easy way."),
            ("say", "He has noticed something. Three developers wrote almost the same YAML and made almost the same mistakes. So he asks: what if we write the safe version once, and everybody uses it?")]),
        (2, "Walkthrough", "Press Play walkthrough", [
            ("do", "Press Play walkthrough. Pause on Template."),
            ("say", "Look at the flow from left to right. A developer gives four values. A tiny script fills them into a template. The template, which Marco wrote once, holds every decision: two replicas, health checks, memory limits, run as non-root. Then the normal kubectl apply."),
            ("say", "This is a golden path. A golden path is simply the supported, easy way to do a common job. It is not a new product. Here it is one template and one script.")]),
        (4, "Step 1", "Write it once", [
            ("do", "Open step 1 and run both. Ask first: how many lines will the script be?"),
            ("say", "The template is forty-eight lines. The script is six. Compare that with the seventy-three lines Priya wrote, every time. Marco writes the forty-eight once."),
            ("say", "I know what you might be thinking: this is just a script, nobody does that in real life. In real life it becomes a portal template, or a GitOps repository, and we build those in later modules. We start with a script because you can read all of it. The idea is the same.")]),
        (7, "Step 2", "Four values", [
            ("do", "Open step 2 and run both."),
            ("say", "Now a different team, catalog, wants to ship menu-api. One command, four values: the name, the team, the image and the port. Namespace created, service account, deployment, service, disruption budget, two pods running."),
            ("say", "Five objects, the same safe defaults, one line typed. And one more point for those of you who say, we already use GitOps. Good. GitOps changes who applies the YAML, a controller instead of a person. It does not change who writes the YAML. You still need a template that gives teams safe defaults. A golden path works with GitOps.")]),
        (10, "Step 3", "Same behaviour · optional, cut for a 10-minute lesson", [
            ("do", "Open step 3 and run both."),
            ("say", "Does the golden-path service behave like the hand-written one? We call both. HTTP 200 from each. We read their security settings. Both run as non-root, both drop all capabilities."),
            ("say", "Same safety, a fraction of the effort. That is the whole trade a platform offers.")]),
        (12.5, "Diagrams", "Diagrams tab · optional", [
            ("do", "Open the Diagrams tab. Show the 73-versus-4 comparison."),
            ("say", "One picture to keep. On the left, seventy-three lines for each team. On the right, four values and a template written once. The result is the same safe service.")]),
        (13.5, "Check", "Ask, wait, then answer", [
            ("ask", "Marco changes the template to add one more safety setting. Who has to change their service?"),
            ("ans", "Nobody has to hand-edit anything. Teams pick up the change the next time they deploy with the golden path. That is the leverage of writing it once.")]),
        (14.5, "Wrap", "Result and the next lesson", [
            ("say", "To recap. A golden path is the supported, easy way to do a common job. Marco wrote forty-eight lines once. A developer now types four values. Same safe defaults, no tickets for the YAML."),
            ("say", "Next lesson, the part people forget: what happens when someone tries to do it unsafely, and how do we measure that we actually helped.")]),
    ])

# ---------------------------------------------------------------- lesson 4
L4 = lesson(
    id="m01-l4-guardrails-and-baseline", n=6, title="Guardrails and a baseline", file="PodSecurity, ConfigMap",
    q="How does a platform stop unsafe changes automatically, and how do we know it helped?",
    situation="The golden path makes the safe way easy. But someone, one day, will try the unsafe way. And your manager will ask, did the platform help?",
    task="Show the namespace rejecting an unsafe pod, then record the numbers that prove the improvement.",
    action="Try to run a pod that breaks the rules, then save the manual-versus-golden-path numbers in a ConfigMap.",
    result="You have a guardrail that works without a human reviewer, and a baseline that Module 2 will measure against.",
    faq=dict(pitfalls=["If you skip the baseline step, Module 2 has nothing to measure against.", "Run the lesson's commands in order: the baseline step needs the manual file from Lesson 4."],
             qa=[["Is a guardrail the same as a gate?", "No. A gate blocks everything until someone approves. A guardrail lets the safe path through and refuses only what breaks the rule."]],
             limits=["The ticket days are illustrative example data. The line counts, object counts and the 2-second rollout were measured in one run.", "The 30 decisions on the slide is an estimate, not a count.",
                     "This is one local cluster on one machine, not production. A real platform adds access control, a registry, pipelines and monitoring, which later modules build.",
                     "The template and script are a teaching device, not a recommendation to run platforms from a shell script."]),
    sessionLabel="Lesson 6",
    flow=dict(
        nodes=[["Request", "run an unsafe pod"], ["API server", "receives it"], ["Admission", "PodSecurity checks it"], ["Rejected", "403 Forbidden"], ["Baseline", "numbers saved"]],
        steps=[[0, "Someone tries to run a pod that can escalate privileges, which the namespace forbids."],
               [1, "The request goes to the API server like any other."],
               [2, "Before storing anything, the API server runs admission checks. The namespace was labelled restricted, so PodSecurity applies."],
               [3, "The pod fails the check and is rejected. Nothing is created, and no human reviewed it."],
               [4, "Finally the lesson records the before-and-after numbers in the cluster so the next module can measure change."]]),
    steps=[
        dict(tab="Unsafe pod", h="The platform says no", core=True,
             p="The namespace the golden path created has the label pod-security.kubernetes.io/enforce: restricted. Try to break it.",
             cmds=[dict(c="kubectl -n catalog run root-test --image=quay.io/nginx/nginx-unprivileged:1.31.10-alpine --restart=Never", out=o(9, 0, 1, 1)),
                   dict(c="echo \"exit code: $?\"", out=o(9, 0, 2, 2)),
                   dict(c=cm(9, 0, 3, 3), out=o(9, 0, 3, 4))],
             note="The pod was rejected before it existed. A guardrail is a rule the platform enforces so nobody has to remember it."),
        dict(tab="Record a baseline", h="Save the numbers in the cluster", core=True,
             p="A baseline is the starting measurement. Without it you cannot say the platform improved anything.",
             cmds=[dict(c="kubectl create namespace platform-system", out=o(10, 0, 1, 1)),
                   dict(c=cm(10, 0, 1, 3) + "\n" + cm(10, 0, 5, 9), out=o(10, 0, 2, 2))],
             note="Four values are stored: lines of manual YAML, number of objects, number of golden-path inputs, and the date."),
        dict(tab="Read it back", h="73 lines to 4 values", core=False,
             p="Read the baseline and compute the difference.",
             cmds=[dict(c=cm(10, 0, 10, 10), out=o(10, 0, 3, 3)),
                   dict(c=cm(10, 0, 12, 12), out=o(10, 0, 5, 5)),
                   dict(c=cm(10, 0, 13, 13), out=o(10, 0, 6, 6))],
             note="Ninety-five percent less to write. The seven tickets and eleven days are illustrative, so treat them as a story, not a result. Module 2 teaches how to measure real ones."),
        dict(tab="Quiz", h="Check yourself", p="Three questions on the whole module. Pick an answer to see why.", core=True,
             quiz=[dict(q="What is extraneous cognitive load for a developer?", o=["Business logic", "Knowledge needed only to operate the platform", "Long meetings"], a=1,
                        why="Business logic is intrinsic load. Extraneous load is everything she must know just to operate the platform, and a platform cuts that part."),
                   dict(q="A golden path becomes a golden cage when...", o=["It is automated", "It is the only allowed route", "It uses templates"], a=1,
                        why="A path people choose because it is the easiest safe route stays a path. Once it is the only allowed route, every edge case becomes a ticket and teams route around it."),
                   dict(q="In the lab, which was slower: the cluster rollout or the human preparation?", o=["The rollout", "The preparation"], a=1,
                        why="Two seconds for the cluster against days of tickets and a morning of YAML. The gap is knowledge, copy-paste and waiting, not compute.")]),
    ],
    diagrams=[
        dict(svg=row([("kubectl run", ["unsafe pod"], "ac"), ("API server", ["receives request"], ""), ("Admission", ["PodSecurity: restricted"], "dk"), ("Rejected", ["403 Forbidden", "nothing created"], "hl")],
                     "An unsafe pod request passes through the API server and PodSecurity admission, and is rejected."),
             caption="The check happens before anything is stored. No ticket, no reviewer."),
        dict(svg=grid([("73 lines", "manual YAML", "ac"), ("4 values", "golden path inputs", "hl"), ("5 objects", "made for you", ""), ("95% less", "to write by hand", "dk")], 4,
                      "Baseline numbers: 73 manual lines, 4 golden path values, 5 objects, 95 percent less to write."),
             caption="Module 1's baseline. These four numbers are stored in the cluster and reused in Module 2."),
    ],
    talk=[
        (0, "Open", "The question and the STAR card", [
            ("say", "So far Marco made the safe way easy. But easy is not enough. Someday a tired developer will try to run something unsafe. And someday your manager will ask, did all of this actually help? Today we answer both."),
            ("say", "The unsafe pod gets stopped by a guardrail, with no human in the loop. And the help gets measured with a baseline you can point at.")]),
        (2, "Walkthrough", "Press Play walkthrough", [
            ("do", "Press Play walkthrough. Pause on Admission."),
            ("say", "A request comes in. Like every request, it goes to the API server. But before anything is stored, there is a checkpoint called admission. The namespace Marco's template created has a label saying restricted. So PodSecurity applies the rule: no running as root, no privilege escalation."),
            ("say", "If the pod breaks the rule, it never exists. That is a guardrail. A guardrail is a rule the platform enforces automatically, so people cannot forget it.")]),
        (4, "Step 1", "Unsafe pod", [
            ("do", "Open step 1 and run all three. Ask first: will this pod start?"),
            ("say", "We try to run a pod without the safe settings. Forbidden. It violates the restricted policy, because privilege escalation is not turned off. Exit code one. And the last line shows zero such pods exist."),
            ("say", "Nobody reviewed it. No ticket. The namespace itself said no. Compare that with a wiki page that says please do not run root containers.")]),
        (7, "Step 2", "Record a baseline", [
            ("do", "Open step 2 and run both."),
            ("say", "Now, did we help? We need numbers from before. A baseline is just the starting measurement. We make a namespace called platform-system and save four numbers in a ConfigMap: seventy-three lines of manual YAML, five objects, four golden-path inputs, and today's date."),
            ("say", "Why in the cluster? Because Module 2 will read these numbers back and measure against them. A claim you cannot check is only an opinion.")]),
        (10, "Step 3", "Read it back · optional, cut for a 10-minute lesson", [
            ("do", "Open step 3 and run both."),
            ("say", "Read it back. Seventy-three lines down to four values, ninety-five percent less to write. And the ticket trail, seven tickets, about eleven days. I repeat the honest note: those ticket days are example data. The line counts are measured."),
            ("say", "That distinction, measured versus illustrative, is something we will keep doing all course.")]),
        (12.5, "Diagrams", "Diagrams tab · optional", [
            ("do", "Open the Diagrams tab. Show both."),
            ("say", "First, the rejection path: the request, the API server, admission, rejected. Then the four baseline numbers. If your manager asks what did the platform change, this is the one slide.")]),
        (13.5, "Check", "Ask, wait, then answer", [
            ("ask", "Why save the baseline in the cluster instead of in a slide?"),
            ("ans", "So later steps can read it and compare automatically. A number that lives in code can be re-measured. A number on a slide drifts."),
            ("do", "Open the Quiz tab and let the class answer all three before you click. Then open Pitfalls and FAQ and read the Honest limits aloud."),
            ("say", "Three questions on the whole module. What is extraneous load? A golden path turns into a golden cage when? And in the lab, which was slower, the cluster or the human? Take your time, pick, and read why."),
            ("say", "And before we finish, the honest limits. The ticket days are example data. The thirty decisions on the slide is an estimate. And this is one local cluster, not production. Saying that out loud is part of the habit.")]),
        (14.5, "Wrap", "Result and the next lesson", [
            ("say", "To recap the whole module. Priya was slowed by tickets and YAML. Marco, a platform engineer, wrote the safe way once as a golden path. A guardrail stops the unsafe way. And a baseline records what changed."),
            ("say", "That is platform engineering in four lessons: remove the waiting, make the safe way easy, enforce the rest, and measure. Module 2 starts with the measuring part, developer experience.")]),
    ])

# ---------------------------------------------------------------- lesson 1 (setup)
SETUP = lesson(
    id="m01-l0-set-up-your-lab", n=1, title="Set up your lab", file="Codespaces or local",
    q="Where will you run the labs, and how do you know it is ready?",
    situation="Every lab in this course runs real commands against a real Kubernetes cluster. The replays on this page show what to expect, but you learn by running them.",
    task="Choose where to run the labs, check that Docker is ready, and learn how to clean up so you can start again.",
    action="Open a Codespace or prepare your own machine, check Docker, then practise deleting and recreating the cluster.",
    result="You have a working lab, you know how to check it, and you can reset it in one command.",
    minutes=15, sessionLabel="Lesson 1",
    flow=dict(
        nodes=[["Choose", "Codespaces or your machine"], ["Tools", "Docker, kind, kubectl, Helm"], ["Check", "docker info"], ["Cluster", "created in Lesson 3"], ["Clean up", "kind delete cluster"]],
        steps=[[0, "Pick one place to run everything. A Codespace needs only a browser. Your own machine needs Docker and three small tools."],
               [1, "The same four tools are used all course: Docker, kind, kubectl and Helm, at the versions pinned in VERSIONS.md."],
               [2, "Before creating anything, check that Docker answers and has enough CPU and memory."],
               [3, "In Lesson 3 you create the fastbite-platform cluster. Every later module adds to it."],
               [4, "When you finish, or when you want a clean start, one command deletes the whole cluster."]]),
    steps=[
        dict(tab="Choose where", h="Two ways to get a lab", core=True,
             p="Both give you the same tools at the same versions. Pick one.",
             body=["<b>Option A, GitHub Codespaces (easiest).</b> On the course repository choose Code, then Codespaces, then Create codespace. The first start builds the environment from <code>.devcontainer/</code> and installs Docker, kind, kubectl and Helm for you. You only need a browser and a GitHub account.",
                   "<b>Option B, your own machine.</b> Install Docker (Docker Desktop, or Docker Engine on Linux; on Windows use WSL2), then kind, kubectl and Helm at the versions in <code>VERSIONS.md</code>. The file <code>.devcontainer/post-create.sh</code> shows the exact installs for Linux.",
                   "<b>What you need free:</b> about 2 CPUs and 4 GB of memory for Module 1. Later modules add more software and say so at the start.",
                   "You do not need a cloud account. Nothing here creates cloud resources."],
             note="If you use Codespaces, stop the codespace when you finish. It then stops using your monthly allowance."),
        dict(tab="Check Docker", h="Is the machine ready?", core=True,
             p="kind runs each Kubernetes node as a Docker container, so Docker must be running first.",
             cmds=[dict(c="docker info --format 'Docker server {{.ServerVersion}}, {{.NCPU}} CPUs, {{.MemTotal}} bytes of memory'", out="Docker server 29.9.3, 4 CPUs, 16868507648 bytes of memory"),
                   dict(c="kind get clusters", out="No kind clusters found.")],
             note="Your numbers will differ. You want a server version printed, at least 2 CPUs, and about 4 GB (4294967296 bytes) or more. 'No kind clusters found' is correct on a clean machine; Lesson 3 creates one."),
        dict(tab="Clean up", h="Start again in one command", core=False,
             p="You will use this at the end of each session, and whenever the cluster gets into a state you do not understand.",
             cmds=[dict(c="docker ps --format 'table {{.Names}}\\t{{.Status}}'", out="NAMES                             STATUS\nfastbite-platform-control-plane   Up 25 seconds\nfastbite-platform-worker          Up 25 seconds"),
                   dict(c="kind delete cluster --name fastbite-platform", out="Deleting cluster \"fastbite-platform\" ...\nDeleted nodes: [\"fastbite-platform-control-plane\" \"fastbite-platform-worker\"]"),
                   dict(c="kind get clusters", out="No kind clusters found.")],
             note="The two node containers disappear and the cluster is gone, along with everything you deployed. The lab files you wrote stay on disk, so recreating takes seconds."),
    ],
    diagrams=[
        dict(svg=row([("Codespaces", ["browser only", "tools pre-installed", "stop it when done"], "hl"), ("Your machine", ["Docker, kind, kubectl, Helm", "you manage updates", "works offline after setup"], "")],
                     "Two ways to run the labs: GitHub Codespaces or your own machine."),
             caption="Same tools, same versions, same commands. Choose the one with less friction for you."),
        dict(svg=row([("Browser or laptop", ["you type commands"], "ac"), ("Docker", ["runs containers"], ""), ("kind nodes", ["two containers"], "dk"), ("Kubernetes", ["the fastbite-platform cluster"], "")],
                     "Your terminal talks to Docker, which runs two kind node containers, which form the Kubernetes cluster."),
             caption="Everything lives inside Docker, which is why deleting the cluster leaves nothing behind."),
    ],
    faq=dict(pitfalls=["'Cannot connect to the Docker daemon' means Docker is not running. Start Docker Desktop, or on Linux start the Docker service, then try again.",
                       "kind will not create a cluster if one with the same name already exists. Delete it first with the command in step 3.",
                       "On Windows, run the commands inside WSL2, not in PowerShell. The lab uses bash."],
             qa=[["Does a Codespace cost money?", "Free personal GitHub accounts include a monthly allowance of Codespaces core-hours; a 2-core codespace uses 2 core-hours per hour. Check your billing page for the current numbers, and stop the codespace when you finish."],
                 ["Can I use minikube or Docker Desktop's built-in Kubernetes?", "The commands in this course use kind, and the captured outputs come from it. Other clusters may work, but names, node counts and some outputs will differ."],
                 ["Do I need a cloud account?", "No. Everything runs locally or in the Codespace."]]),
    talk=[
        (0, "Open", "The question and the STAR card", [
            ("say", "Before any concept, a practical question: where will you run the labs? Every lab in this course runs real commands against a real Kubernetes cluster. The replays on this page show what to expect, but you only learn this by running it yourself."),
            ("say", "So in this lesson we choose a place, check it is ready, and learn how to wipe it clean and start again. That last part matters more than it sounds, because a lab you can reset is a lab you are not afraid to break.")]),
        (1.5, "Walkthrough", "Press Play walkthrough", [
            ("do", "Press Play walkthrough and let it run."),
            ("say", "Five boxes. Choose where. Get the tools. Check Docker. Create the cluster, which we do in Lesson 3. And clean up. Notice that nothing here touches the cloud. It is all inside Docker on one machine.")]),
        (3, "Step 1", "Choose where", [
            ("do", "Open step 1. Read the two options and ask the class which one they will use."),
            ("say", "Two options. Option A is GitHub Codespaces. You click create, wait while it builds, and you get a terminal in your browser with Docker, kind, kubectl and Helm already installed. You need only a GitHub account."),
            ("say", "Option B is your own machine. Install Docker, then the three small tools at the versions in the pinned versions file. On Windows, use WSL2, because every command here is bash. Either way you need about two CPUs and four gigabytes of free memory for this module."),
            ("say", "One thing to say about Codespaces: it is free up to a monthly allowance, and a two-core machine uses two core hours for every hour it runs. So stop it when you finish. We cover that in the FAQ.")]),
        (6, "Step 2", "Check Docker", [
            ("do", "Open step 2 and press Run all."),
            ("say", "The first command asks Docker for its version, how many CPUs it can see and how much memory. If this prints, Docker is running. If you see, cannot connect to the Docker daemon, Docker is not started. Start it and try again."),
            ("say", "The second command lists kind clusters. No kind clusters found is exactly what a clean machine should say. You will create the first one in Lesson 3.")]),
        (8.5, "Step 3", "Clean up · optional, cut for a 10-minute lesson", [
            ("do", "Open step 3 and press Run all."),
            ("say", "Last, how to reset. docker ps shows the two containers that are the cluster. kind delete cluster removes both. And now kind says no clusters. Everything you deployed is gone, but the files you wrote stay on disk, so rebuilding is quick."),
            ("say", "If a lab ever behaves strangely, do not debug for an hour. Delete the cluster and rebuild it. That is not giving up. That is what platform engineers do, because the cluster is described in a file.")]),
        (11.5, "Diagrams", "Diagrams tab · optional", [
            ("do", "Open the Diagrams tab and show both pictures."),
            ("say", "Codespaces on one side, your machine on the other, same tools either way. And the layers: your terminal, Docker, two node containers, the Kubernetes cluster. All inside Docker, which is why deleting the cluster leaves nothing behind.")]),
        (13, "Check", "Ask, wait, then answer", [
            ("ask", "kind create cluster fails and says a cluster with that name already exists. What do you do?"),
            ("ans", "Delete it with kind delete cluster, name fastbite-platform, then create it again. Nothing is lost, because the cluster is described in a file.")]),
        (14, "Wrap", "Result and the next lesson", [
            ("say", "To recap. Pick Codespaces or your own machine. Check Docker with docker info. And reset with kind delete cluster."),
            ("say", "Next lesson, before we type anything into the cluster, a few plain definitions: what platform engineering is, what an internal developer platform is and is not, and why a golden path is not a golden cage.")]),
    ])

# ---------------------------------------------------------------- lesson 2 (concepts)
CONCEPT = lesson(
    id="m01-l1-what-is-platform-engineering", n=2, title="What platform engineering is", file="concepts",
    q="Where does platform engineering come from, and what is an internal developer platform?",
    situation="You hear platform engineering, DevOps, SRE and IDP used as if they meant the same thing. Priya's manager uses all four in one sentence.",
    task="Place platform engineering between DevOps and SRE, define an internal developer platform and what it is not, and learn the one design rule that matters most.",
    action="Follow the path from silos to platform, read the definition, then test a platform against the golden path versus golden cage rule.",
    result="You can explain in one minute what a platform team does, what it is not, and how to tell a good platform from a bad one.",
    minutes=15, sessionLabel="Lesson 2",
    flow=dict(
        nodes=[["Silos", "dev | ops"], ["DevOps", "you build it, you run it"], ["SRE", "reliability as engineering"], ["Platform", "build it once for everyone"], ["Developers", "choose to use it"]],
        steps=[[0, "At first, developers wrote code and operations ran it. Each side had its own tools and its own queue."],
               [1, "DevOps removed the wall: you build it, you run it. But it gave every team the whole stack to learn."],
               [2, "SRE made reliability measurable and treated it as engineering. It did not shrink what developers must know."],
               [3, "Platform engineering builds the common parts once, as a product, for every team."],
               [4, "Success means developers choose it because it is the easiest safe route, not because they are told to."]]),
    steps=[
        dict(tab="DevOps to platform", h="Where it came from", core=True,
             p="Each step fixed a real problem and left a new one.",
             body=["<b>Silos:</b> developers throw code over the wall, operations runs it. Slow, and nobody owns the whole result.",
                   "<b>DevOps:</b> \"you build it, you run it\". It removed the wall, but it gave every team the whole stack to learn.",
                   "<b>SRE:</b> reliability as engineering, with measurable targets. It made reliability visible, but did not shrink what developers must know.",
                   "<b>Platform engineering:</b> package the stack as a product that developers choose to use. Build it once, for everyone."],
             note="These are not rivals. A platform team uses DevOps habits and SRE measurements. What is new is the product mindset: developers are customers who can ignore you."),
        dict(tab="What an IDP is", h="An internal developer platform", core=True,
             p="The self-service layer a platform team builds so developers can build, ship and run software without being experts in the infrastructure underneath.",
             body=["<b>An IDP is:</b> golden paths for common work; self-service, so no tickets for routine tasks; built from existing tools such as Git, Kubernetes and CI; treated as a product.",
                   "<b>An IDP is not:</b> a new name for the ops team; one big tool you buy; a mandate that blocks the raw Kubernetes API; a ticket queue with a nicer form."],
             note="A quick test: if a developer still files a ticket for a routine task, that task is not self-service yet."),
        dict(tab="Cognitive load", h="Why developers are slow", core=False,
             p="Not because they are lazy. Because of what they must know.",
             body=["<b>Intrinsic load:</b> the knowledge needed to build the feature. For Priya, that is payments logic.",
                   "<b>Extraneous load:</b> knowledge needed only to operate the platform, such as rollout settings, probes, limits and security contexts.",
                   "A platform cuts the extraneous part. It does not touch the intrinsic part, which is the developer's actual job."],
             note="You will count this load in the lab: Priya needs 73 lines and about 30 decisions to ship one service."),
        dict(tab="Path, not cage", h="The design rule", core=True,
             p="Golden path is not the same as golden cage. This rule decides whether a platform is loved or avoided.",
             body=["<b>Golden path:</b> the easiest route is the safe route. Developers choose it because it is faster. An escape hatch exists: raw YAML still works. The platform team owns and improves it.",
                   "<b>Golden cage:</b> the only allowed route. Mandated, not earned. Every edge case becomes a ticket, and teams route around it.",
                   "<b>The test:</b> if you removed the mandate, would developers still use it? If yes, it is a path. If no, it is a cage.",
                   "And treat the platform as a product: interview users, prioritise by pain, measure adoption, ship small, deprecate deliberately."],
             note="Success is not features shipped. It is the time for Priya to reach her first deploy, which you will baseline in Lesson 6."),
    ],
    diagrams=[
        dict(svg=row([("Silos", ["dev | ops"], ""), ("DevOps", ["you build it,", "you run it"], ""), ("SRE", ["reliability as", "engineering"], ""), ("Platform", ["build it once,", "for everyone"], "ac")],
                     "From silos to DevOps to SRE to platform engineering."),
             caption="Each step solved a problem and left one. Platform engineering targets what is left: every team learning the whole stack."),
        dict(svg=grid([("An IDP is", "golden paths, self-service, built from existing tools, a product", "hl"), ("An IDP is not", "a renamed ops team, one tool to buy, a mandate, a ticket form", "ac")], 2,
                      "An internal developer platform is golden paths and self-service; it is not a renamed ops team or a mandate.", bh=92),
             caption="The definition in one picture."),
        dict(svg=grid([("Golden path", "easiest route is the safe route, chosen not forced, escape hatch exists", "hl"), ("Golden cage", "only allowed route, mandated, every edge case is a ticket", "ac")], 2,
                      "Golden path versus golden cage.", bh=92),
             caption="If you removed the mandate, would developers still use it?"),
    ],
    faq=dict(pitfalls=["Do not let this lesson become a vocabulary quiz. The point is the problem each step solved and the one it left behind."],
             qa=[["Is a platform team just DevOps renamed?", "No. DevOps is a way of working. A platform team ships a product, with users, to other engineers. Each term answers a different question."],
                 ["Is this only for big companies?", "The cost of friction grows with headcount, but so does the cost of a platform team. At about 40 developers the first slice is small, which is why Module 3 teaches the thinnest viable platform."],
                 ["Does a platform mean developers can never use raw Kubernetes?", "No. The escape hatch is part of the design. A platform that forbids it has become a cage."]]),
    talk=[
        (0, "Open", "The question and the STAR card", [
            ("say", "You will hear four words used almost interchangeably: DevOps, SRE, platform engineering, and IDP. If you start a platform job without separating them, you will be lost in the first meeting. So this lesson is just definitions, with no commands, but the right definitions."),
            ("say", "Here is the situation. Priya's manager says, we need a platform, not more DevOps. And Priya nods, because she does not want to ask in front of everyone. By the end of this lesson you can answer that question for her.")]),
        (2, "Walkthrough", "Press Play walkthrough", [
            ("do", "Press Play walkthrough. Pause on DevOps and on Platform."),
            ("say", "Read it left to right. First, silos. Developers wrote the code, operations ran it, and the two sides did not talk. Then DevOps removed the wall. You build it, you run it. Good. But notice the cost: every team now had to learn the whole stack."),
            ("say", "SRE came next and made reliability measurable. Also good. But it did not shrink what a developer has to know. And then platform engineering says: the common parts should be built once, as a product, for everybody. And success is that developers choose it.")]),
        (4, "Step 1", "DevOps to platform", [
            ("do", "Open step 1. Read the four bullets aloud."),
            ("say", "Each of these fixed a real problem and left a new one. Silos meant slow handoffs. DevOps removed the wall but gave everyone everything to learn. SRE gave us numbers for reliability. Platform engineering packages the stack as a product."),
            ("say", "These are not rivals. A platform team uses DevOps habits and SRE measurements. What is new is the product mindset. The developers are your customers, and they can ignore you.")]),
        (7, "Step 2", "What an IDP is", [
            ("do", "Open step 2. Ask first: is a ticket queue with a nicer form self-service?"),
            ("say", "An internal developer platform, or IDP, is the self-service layer that lets developers build, ship and run software without being experts in the infrastructure underneath. It has golden paths for common work, and no tickets for routine tasks. It is built from tools you already have, such as Git, Kubernetes and CI. And it is treated as a product."),
            ("say", "And what it is not. It is not the ops team with a new name. It is not one big tool you buy. It is not a rule that blocks the raw Kubernetes API. And a ticket queue with a nicer form is not self-service. A ticket is still a ticket.")]),
        (10, "Step 3", "Cognitive load · optional, cut for a 10-minute lesson", [
            ("do", "Open step 3."),
            ("say", "One more idea, because it explains why this matters. Cognitive load is how much a developer has to hold in their head. Intrinsic load is the knowledge needed to build the feature. For Priya, that is payments logic. Extraneous load is knowledge needed only to operate the platform: rollout settings, probes, limits, security contexts."),
            ("say", "A platform cuts the extraneous part. It never touches the intrinsic part, because that is the developer's actual job. In the lab you will count it: seventy-three lines and about thirty decisions, to ship one small service.")]),
        (11.5, "Step 4", "Path, not cage", [
            ("do", "Open step 4. Ask the class to name a tool they were forced to use and avoided."),
            ("say", "Now the most important design rule in the module. A golden path is the easiest route, and it is the safe one. Developers choose it because it is faster, and an escape hatch exists, raw YAML still works. A golden cage is the only allowed route. Mandated, not earned. Every edge case becomes a ticket, and teams quietly route around it."),
            ("say", "Here is the test. If you removed the mandate, would developers still use it? If yes, you built a path. If no, you built a cage.")]),
        (13.5, "Check", "Ask, wait, then answer", [
            ("ask", "A platform team announces: from Monday, the portal is the only way to deploy, and the raw API is blocked. Path or cage?"),
            ("ans", "A cage. It is mandated, there is no escape hatch, and it has not yet earned adoption. A path would be faster and safer on its own, and developers would still choose it without the mandate.")]),
        (14.5, "Wrap", "Result and the next lesson", [
            ("say", "To recap. Platform engineering packages the stack as a product. An IDP is self-service golden paths built from existing tools, not a renamed ops team or a ticket form. A platform cuts extraneous load. And a golden path is chosen, while a golden cage is forced."),
            ("say", "Next lesson we build the cluster all of this will sit on, and look at what a fresh one already contains.")]),
    ])

LESSONS = [SETUP, CONCEPT, L1, L2, L3, L4]
MODULES = [
    (1, "Platform mindset", True), (2, "DevEx fundamentals", False), (3, "Platform architecture", False), (4, "Infrastructure foundations", False),
    (5, "Backstage portal", False), (6, "Templates and golden paths", False), (7, "CI/CD pipelines", False), (8, "GitOps and progressive delivery", False),
    (9, "Developer environments", False), (10, "Platform APIs and CLIs", False), (11, "Observability", False), (12, "Security and policy", False),
    (13, "Platform as a product", False), (14, "AI in platform engineering", False), (15, "Capstone", False), (16, "Career and next steps", False),
]
