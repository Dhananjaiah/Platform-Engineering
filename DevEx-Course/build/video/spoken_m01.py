# Conversational script for the Module 1 video. Order follows teaching flow, not slide numbers.
# ("slide", n, [paragraphs]) or ("lab", step, [intro paragraphs], [comment after each command block])
SEQ = [
("slide", 1, [
 "Hi, and welcome. This is the first module of the platform engineering course.",
 "I want to start with a question I hear in almost every company. We already run Kubernetes. So why do we need a platform on top of it?",
 "By the end of this module you'll have a real answer. And more than that, you'll have felt it. Because we're going to deploy a service by hand, count what it costs, and then fix it ourselves. Let's get started."]),
("slide", 2, [
 "Let me tell you about Priya.",
 "Priya has just joined Fastbite. It's a food delivery startup, about forty developers, a hundred and twenty services. It's Monday morning, and her manager says, ship the new payments API this week.",
 "Sounds simple. But nobody tells her how. So she does what we all do. She searches. She finds a wiki page from twenty twenty two. She asks in Slack and gets three different answers. And she finds a Jenkins job that, as far as anyone can tell, nobody owns.",
 "Hold on to that picture, because the whole course is built on one question. Why is shipping one small service so hard, and whose job is it to make it easier?"]),
("slide", 3, [
 "Here's what we'll do. First, we'll place platform engineering on the map, between DevOps and S R E, and define what an internal developer platform actually is. And what it isn't.",
 "Then comes the fun part. We'll feel the problem. We'll deploy a service by hand and count what it costs. Then we'll build our first golden path, and we'll talk about why a platform is a product, with customers.",
 "And in the lab, you'll build the Fastbite platform cluster. We'll keep adding to that same cluster in every module, all the way to the end of the course."]),
("slide", 4, [
 "A little history first, because platform engineering didn't appear out of nowhere.",
 "It used to be silos. Developers wrote code, and threw it over the wall to operations. Then DevOps came along and said, you build it, you run it. That removed the wall. But look at what it did. It handed every team the whole stack to learn. Containers, networking, security, pipelines. Everything.",
 "Then S R E made reliability something you can measure, with error budgets and S L Os. That was a huge step. But it didn't shrink what developers have to know.",
 "Platform engineering is the next move. Build the paved road once, for everyone, and package the stack as a product that developers choose to use. Not a rulebook. A product."]),
("slide", 5, [
 "So what's an internal developer platform? I'll give you a definition, and then a list of what it is not, because the list matters just as much.",
 "It's the self-service layer a platform team builds, so developers can build, ship and run software without being experts in the infrastructure underneath.",
 "It has golden paths for the common jobs. It's self service, so no tickets for routine work. It's built from tools you already have, Git, Kubernetes, your C I system. And it's treated as a product.",
 "What is it not? It's not a new name for the ops team. It's not one big tool you buy. It's not a mandate that blocks people from the raw Kubernetes A P I. And it's definitely not a ticket queue with a nicer form on the front. I've seen that last one a lot."]),
("slide", 12, [
 "Okay. Enough talking. Let's build something. We'll start with the toolbelt."]),
("lab", 1, [
 "Four tools. Docker runs the containers. kind turns Docker containers into Kubernetes nodes, so you get a throwaway cluster on your laptop. kubectl talks to the Kubernetes A P I. And Helm installs packaged software.",
 "I'll make a folder for the lab, and ask each tool for its version."],
 ["There we go. Docker twenty nine, kind zero point thirty three, kubectl one point thirty seven, Helm four. These are the exact versions I'm using, and they're pinned in the course so your output will match mine. If a version is a bit different on your machine, that's usually fine. But if something behaves strangely later, check this first."]),
("slide", 13, [
 "Next, the cluster. And notice how I'm going to create it. Not with a bunch of clicking. One small config file, and one command.",
 "That's platform as code, from minute one. Anyone on the team can recreate this cluster exactly, any time. And every module in this course will add to it. GitOps, a portal, policy, observability. It all lands on this cluster."]),
("lab", 2, [
 "Here's the config. Two nodes. A control plane, and a worker, and I'm labelling the worker as the pool for apps."],
 ["That's the whole definition. Now I'll create the cluster.",
  "And this takes a few seconds. Watch what kind is doing. It pulls the node image, starts two containers that act as nodes, writes the Kubernetes configuration, installs a network plugin and a storage class, joins the worker, and waits for the control plane to be ready. And look at the end. Ready after eight seconds. A whole Kubernetes cluster, in eight seconds. Keep that number in your head, because it's going to matter in a minute."]),
("slide", 14, [
 "So what did we just get? Let me show you what's in a fresh cluster.",
 "On the control plane, four components. The A P I server, which is the front door. etcd, where the state lives. The scheduler, which decides where pods go. And the controller manager, which keeps reality matching what you asked for. These run as pods in the kube-system namespace.",
 "The worker is where your applications will run. And notice what's missing. No team namespaces. No policies. No pipelines. Everything above the A P I is what a platform team builds. That's our job in this course."]),
("lab", 3, [
 "Let's meet the cluster. I'll wait until the nodes are ready, check which context I'm talking to, and list the nodes and every pod."],
 ["Two nodes, both ready, and the context is kind fastbite platform, so I know I'm not accidentally pointed at some production cluster. That check is a habit worth building. Scroll down and you'll see the system pods, the A P I server, etcd and so on, exactly like the slide. There are no pods from any team, because nobody's deployed anything yet."]),
("slide", 6, [
 "Now we get to Priya's problem. Her task is to deploy one service.",
 "She writes a correct, production minded manifest. And this is the real file from our lab. Five Kubernetes objects. Seventy three lines of YAML. And somewhere around thirty decisions to get right. That thirty is my own estimate, so treat it as a ballpark, not a measurement."]),
("slide", 7, [
 "Now ask yourself, what does Priya need to know to write that file?",
 "She has to know what max surge and max unavailable do to a rollout. Why run as non root and dropping all capabilities matter. The difference between a readiness probe and a liveness probe, and which one restarts your pods. Requests versus limits, and what happens when you get them wrong. And what a pod disruption budget protects during a node upgrade.",
 "None of that is about payments. There's a name for this in psychology, cognitive load. Her business logic is the intrinsic load. That's the job. Everything on this list is extraneous load. Knowledge she needs only to operate the platform. And platforms exist to cut that extraneous part."]),
("lab", 4, [
 "So let me do it the way Priya would. I'm going to write the manifest by hand. I won't read the whole thing, you can see it on screen and it's in the lab page. Just watch the shape of it."],
 ["And there it is. Seventy three lines, and five objects. A namespace, a service account, a deployment, a service, and a pod disruption budget. Every one of those lines is a decision, and a wrong decision means an outage or a security hole."]),
("lab", 5, [
 "Now let's deploy it and time it. I'll note the start time, apply the file, wait for the rollout to finish, and print how long it took."],
 ["Look at that. Five objects created. The rollout waits while the first pod comes up, then the second. And the cluster time is six seconds. Six seconds for the machine.",
  "Now compare that with the story. In our Fastbite story, Priya needed eleven days. That number is illustrative, I'm not claiming it's a measurement. But it makes the point. The machine took six seconds. The human took days. Not because the cluster is slow, but because of knowledge, copy and paste, and waiting for someone. That gap is exactly what a platform removes."]),
("slide", 8, [
 "That's what this slide is saying. The machine is fast. The human is slow.",
 "Priya's path was, find the right YAML, fix the security gaps, ask for a namespace, wait for review, and then finally deploy. And the deploy is the part that takes seconds. All of the waiting is everything before it."]),
("slide", 9, [
 "So what's the fix? A golden path.",
 "The idea is simple. Capture the right answers once. The developer only supplies what's unique to their service. Four inputs, name, team, image and port. Those go into a reviewed template, which produces five hardened objects, and you get a running service.",
 "And here's the big benefit. When there's a security fix, it happens in one place, and it reaches every service. Not a hundred and twenty pull requests."]),
("slide", 11, [
 "Here's how it plays out. Marco is on the platform team, and he sees Priya struggling. He says, give me an hour.",
 "He takes her finished YAML, turns it into a template, and wraps it in a script with four arguments. The next day, Sam, on the catalog team, uses it to launch a brand new service, menu API, in under a minute. Same security settings. And Sam didn't write any of them.",
 "Now notice something. Marco did not take Priya's job. He took away the part of it that was never her job."]),
("lab", 6, [
 "Let's do what Marco did. I'll turn the manifest into a template. Same objects, but the team, name, image and port are placeholders, and I'll wrap it in a tiny deploy script."],
 ["Forty eight lines for the template, six for the script. The security settings are baked in, and nobody has to remember them. Now I'm Sam. I run the script with four things. A name, menu API. A team, catalog. An image. And a port. And that's it.",
  "Look at that output. It's the same five objects, and the same rollout. Sam typed one line, and got a namespace, a service account, a deployment with two replicas, a service, and a disruption budget. I want you to notice what Sam did not do. He didn't write any YAML. And he didn't need to know what max surge means."]),
("slide", 10, [
 "But I need to warn you about something. A golden path is not a golden cage.",
 "A golden path means the easiest route is the safe route. Developers choose it because it's faster. There's an escape hatch, raw YAML still works. And the platform team owns it and keeps improving it.",
 "A golden cage is the only allowed route. It's mandated, not earned. Every edge case becomes a ticket, and teams route around it. That's shadow I T.",
 "So here's the test I'd like you to remember. If you removed the mandate tomorrow, would developers still use it? If the answer is no, you built a cage. And one more thing. The platform still has guardrails. We'll see one in a moment."]),
("lab", 7, [
 "Let's prove both services actually work. I'll forward a local port to each service, call it with curl, and print the status. Then I'll compare the security settings side by side."],
 ["Both come back with H T T P two hundred. Priya's hand written service and Sam's golden path one both answer. And the security settings are identical. Run as non root is true, and all capabilities are dropped. One was written by hand over a morning. The other was generated in a second."]),
("lab", 8, [
 "Now the guardrail. This is the part that shows a golden path isn't a cage, it's a road with guardrails. I'll try to run a pod that breaks the rules. A plain pod, with none of the security settings."],
 ["Rejected. Forbidden. And read the message, because it's doing a lot of work. Violates pod security, restricted. It tells you exactly what's wrong. Allow privilege escalation must be false. Capabilities must be dropped. Run as non root must be true. And the seccomp profile must be set. It's a clear, fixable message, not a mystery.",
  "And the exit code is one, and zero pods were created. That's the namespace itself enforcing the rule. The platform isn't asking nicely. But also, it's not a person in a review meeting. It's automatic, instant, and the same for everyone."]),
("slide", 15, [
 "One last thing before we finish, and it might be the most important. You cannot improve what you do not measure.",
 "So the lab records a baseline, right in the cluster. How much does a developer have to deal with, by hand, versus with the golden path. Seventy three lines against four values."]),
("lab", 9, [
 "I'll count the lines and the objects in the manual file, and compare them with the four inputs the golden path needs. Then I'll save those numbers in a config map, in a new namespace called platform system, so the next module can read them."],
 ["Seventy three lines down to four values. That's ninety five percent less for a developer to deal with. And look where it's stored. In the cluster, with the date I measured it. This is our baseline. In Module two we'll use it to turn the feeling that it's slow into numbers.",
  "One honest caveat. This measures the surface a developer touches, not their productivity. It's a start, not the whole picture."]),
("slide", 16, [
 "So let me pull it together. The platform is a product.",
 "Its customers are developers. It needs product thinking, which means listening to them, and measuring whether it helps. And the success metric isn't how many features we shipped. It's how long it takes Priya to reach her first deploy. Which, as of this lab, we've baselined."]),
("slide", 17, [
 "A quick check before you go. Three questions. Pause the video if you like.",
 "One. What is extraneous cognitive load for a developer? The answer is b. Knowledge you only need to operate the platform, not to write your business logic.",
 "Two. A golden path becomes a golden cage when what? The answer is b again. When it's the only allowed route.",
 "Three. In the lab, which was slower, the cluster rollout or the human preparation? The human preparation. Six seconds for the cluster, against a morning of work."]),
("slide", 18, [
 "That's Module one. You built the Fastbite platform cluster, you felt the problem, and you built your first golden path.",
 "In Module two we turn it feels slow into numbers. D O R A, SPACE, and a friction audit of Fastbite, using the baseline you just recorded. See you there."]),
]
