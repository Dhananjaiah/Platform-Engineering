# Conversational script for the Module 1 video (plain-language version for people who know basic DevOps).
# ("slide", n, [paragraphs]) or ("lab", step, [intro paragraphs], [comment after each command block])
# Slide numbers follow the 20-slide deck. Keep comments <= number of command blocks.
SEQ = [
("slide", 1, [
 "Hi, and welcome. This is the first module of the platform engineering course.",
 "Let me say who this course is for. You know some DevOps. You've used Docker, you've seen Kubernetes, maybe you've written a pipeline. But you've never worked on a platform team, and you're not sure what that job actually is. That's exactly where we start. I'll explain every new word the first time it appears.",
 "And I want to start with a question you'll hear in almost every company. We already run Kubernetes. So why do we need a platform on top of it? By the end of this module you'll have a real answer, and you'll have felt it yourself."]),
("slide", 2, [
 "Let me tell you a short story, because we'll use it all course long.",
 "Priya has just joined a company called Fastbite. It's a food delivery startup, about forty developers and a hundred and twenty services. On Monday morning her manager says, please ship the new payments service this week.",
 "That sounds simple. But nobody tells her how. So she does what we all do. She searches. She finds a wiki page from twenty twenty two. She asks in Slack and gets three different answers. And she finds a Jenkins job that nobody seems to own.",
 "Then she learns something worse. Before anything can run, she needs seven separate approvals. We'll count them in a moment.",
 "Notice that Priya is a good developer. Writing the payments code is not the problem. The problem is everything around the code. Hold on to that, because the whole course is built on one question. Why is shipping one small service so hard, and whose job is it to make it easier?"]),
("slide", 3, [
 "So here's what we'll do in this module, in plain steps.",
 "Step one. We'll place platform engineering on the map, next to DevOps and S R E, and say what an internal developer platform is. Step two. We'll build a small Kubernetes cluster on your laptop. That's our practice playground. Step three. We'll play Priya. We'll see the approvals she has to chase, and then deploy the payments service the hard way, by hand, and count how much she has to know. Step four. We'll play Marco, who works on the platform team, and turn her work into something every developer can reuse. That reusable thing is called a golden path. Step five. We'll measure the difference, so it's a number and not just a feeling.",
 "And that same cluster stays with us for the whole course. Every module adds one more layer on top of it."]),
("slide", 5, [
 "A little history first, because platform engineering didn't appear out of nowhere. I'll go slowly here.",
 "A long time ago it was silos. Developers wrote code and threw it over the wall to an operations team, who ran it. Then DevOps said, tear the wall down. You build it, you run it. That was a big improvement. But look at what it also did. It handed every developer the whole stack to learn. Containers, networking, security, pipelines, monitoring. Everything.",
 "Then S R E, site reliability engineering, made reliability something you can measure, with targets and error budgets. Also a big improvement. But it still didn't shrink what a developer has to know.",
 "Platform engineering is the next step. A small team builds the paved road once, for everybody, and packages the hard parts as a product that developers choose to use. Not a rulebook. A product, with developers as its customers."]),
("slide", 6, [
 "So what exactly is an internal developer platform? First a definition, then a list of what it is not, because that list matters just as much.",
 "It's the self-service layer that a platform team builds, so developers can build, ship and run software without being experts in the infrastructure underneath. Self-service means a developer can do the routine thing themselves, without filing a ticket and waiting.",
 "It's built mostly from tools you already have. Git, Kubernetes, your C I system. And it's treated as a product.",
 "What is it not? It's not a new name for the operations team. It's not one giant tool you buy. It's not a rule that forbids people from using Kubernetes directly. And it's definitely not a ticket queue with a nicer form on the front. I've seen that last one a lot."]),
("slide", 14, [
 "Okay. That's enough talking. Let's get our hands dirty. We'll start with the toolbelt, the four tools we use in every lab."]),
("lab", 1, [
 "Four tools. Docker runs containers. kind, spelled k i n d, means Kubernetes in Docker. It turns Docker containers into the machines of a small Kubernetes cluster, so you get a throwaway cluster on your laptop. kubectl is the command line for talking to Kubernetes. And Helm installs packaged software onto Kubernetes. We'll use Helm in later modules.",
 "I'll make a folder for the lab, and ask each tool which version it is."],
 ["There we go. Docker twenty nine, kind zero point thirty three, kubectl one point thirty seven, Helm four. These are the exact versions I'm using, and the course pins them so your output matches mine. If yours is a little different, that's usually fine. But if something behaves strangely later, check this first."]),
("slide", 15, [
 "Next, the cluster. A Kubernetes cluster is a group of machines that run your applications. Here those machines will be Docker containers on your laptop.",
 "And notice how we create it. Not by clicking around. We write one small config file, and run one command. That's the first idea of platform engineering, and it's worth saying out loud. Everything is written down as code, so anyone on the team can recreate the same thing, exactly, at any time.",
 "Every later module in this course adds something to this cluster. GitOps, a developer portal, policy, monitoring. It all lands here."]),
("lab", 2, [
 "Here's the config file. Read it with me. The name is fastbite platform. Then two nodes. A node is just one machine in the cluster. One is the control plane, which is the brain that makes decisions. The other is a worker, which is where applications actually run. I'm putting a label on the worker that says it's the pool for apps. That's all the file says."],
 ["That's the whole definition. Now I'll ask kind to create the cluster from it.",
  "This takes a few seconds, and the output is worth reading. Kind pulls the node image, starts two containers that act as nodes, writes the Kubernetes configuration, installs networking and storage, joins the worker to the control plane, and waits until the control plane is ready. And look at the last line. Ready after eight seconds. A whole Kubernetes cluster in eight seconds. Keep that number in your head, because it matters soon."]),
("slide", 16, [
 "So what did we just get? Let me show you what's inside a brand new cluster.",
 "On the control plane there are four main parts. The A P I server, which is the front door, every command you type goes through it. etcd, a small database where the cluster keeps its state. The scheduler, which decides which machine each application runs on. And the controller manager, which keeps looking at what you asked for and what actually exists, and fixes any difference. They run as pods, in a namespace called kube system. A namespace is just a named folder inside the cluster.",
 "The worker is where your applications will run. Now notice what is missing. There are no team folders, no safety rules, no pipelines, no monitoring. Everything above the A P I is what a platform team builds. That's our job in this course."]),
("lab", 3, [
 "Let's look around the new cluster. I'll wait until both nodes are ready. Then I'll check which cluster my commands are pointed at, then list the nodes and every pod."],
 ["Two nodes, both ready. And the context says kind fastbite platform, so I know I'm talking to my practice cluster and not by accident to a real production cluster. That check is a habit worth building. Scroll down and you'll see the system pods, the A P I server, etcd and the others, exactly like the slide. And there are no pods from any team, because nobody has deployed anything yet."]),
("slide", 4, [
 "Now, the cluster is ready. Let's play Priya, on her first day. And I want to show you the real pain of being a developer before we even look at any YAML.",
 "Remember, she's been asked to ship the payments service. To do that, she needs seven things from seven places. Access to the Git repository, from the developer tooling team. A Kubernetes namespace, from the platform team. Permission to deploy into it, also platform. A C I pipeline, from the DevOps team. Permission to push to the container registry, DevOps again. A safe place for the database password, from security. And a D N S name, from the network team.",
 "Each one is a ticket. Seven tickets, five different teams. And every team is doing its job properly. But she waits for them one after another. In our Fastbite story that adds up to about eleven days. Please note, those day counts are an illustrative example, not a measurement. Your company's numbers will be different, and in Module two I'll show you how to collect them. This waiting is the real cost, and for most companies it is bigger than the YAML."]),
("lab", 4, [
 "Let me show you what that looks like for real. In this practice cluster I'm the administrator. But I can ask Kubernetes to answer the way it would for Priya, using the dash dash as flag. She's a developer, so she has no special permissions. I'll ask whether she can create a namespace, whether she can create a deployment in the payments namespace, and then I'll let her try."],
 ["Both answers are no. And when she tries to create the namespace, Kubernetes replies, Forbidden. User Priya cannot create resource namespaces at the cluster scope. That is a perfectly reasonable security answer. A new developer shouldn't have the keys to everything. But it means she has to ask someone.",
  "So she raises tickets. Here are the seven, written down in a simple file. And the last line adds them up. Seven tickets to five different teams, about eleven days of waiting. Again, the days are sample data. But look at the shape of the problem. Nothing here is hard. Nobody is slow or unhelpful. The process is the problem. And the cure for that part is self-service, which later modules build. In this module we start with the other half of the problem. Even with every approval in hand, what does she have to know to deploy safely?"]),
("slide", 7, [
 "So now she has her access. Her task is to deploy one service onto this cluster.",
 "To do that in Kubernetes, you describe what you want in a file. People call it a manifest. It's a YAML file, and it says things like, run this container, two copies of it, give it this much memory, and expose it on this port. She writes a correct, production minded manifest. This is the real file from our lab. Five Kubernetes objects, seventy three lines of YAML, and somewhere around thirty decisions to get right. That thirty is my own rough estimate, so treat it as a ballpark, not a measurement."]),
("slide", 8, [
 "Now ask yourself, what does Priya need to know to write that file?",
 "She has to know what max surge and max unavailable do during a rolling update. Why running as a non root user matters, and what it means to drop all capabilities. The difference between a readiness probe and a liveness probe, and which one restarts your container. What requests and limits are for, and what happens when you get them wrong. And what a pod disruption budget protects while a node is being upgraded.",
 "Now look at that list carefully. None of it is about payments. Psychologists have a name for this, cognitive load. Her business logic, the payments code, is the useful load, that's her job. Everything on this list is extra load. Knowledge she needs only to operate the platform. And a platform exists to cut that extra part."]),
("lab", 5, [
 "So let me do it the way Priya would. I'm going to write the whole manifest by hand. I won't read every line, you can see it on screen and it's in the lab page. Just watch the shape of it. A namespace, a service account, a deployment, a service, and a pod disruption budget."],
 ["And there it is. Seventy three lines, five objects. Every one of those lines is a decision, and a wrong decision can mean an outage or a security hole. Remember, Priya is a good developer, and she still needed a whole morning for this."]),
("lab", 6, [
 "Now let's deploy it, and time it. One honest note first. I'm using kubectl apply, typed by hand, so you can see every step. In many real companies the same file would be delivered with GitOps. That means the file is committed to a Git repository, and a tool such as Argo C D notices the change and applies it for you. We build exactly that in Module eight. But notice, GitOps changes who runs the apply. It does not change who has to write the file. Priya would still have to know all of this. So the problem we're studying is the same either way.",
 "I'll note the start time, apply the file, wait for the rollout to finish, and print how long it took."],
 ["Look at that. Five objects created. The rollout waits while the first copy comes up, then the second. And the cluster time is six seconds. Six seconds for the machine.",
  "Now compare that with the story. In our Fastbite story, Priya needed eleven days. That number is illustrative, I'm not claiming it's a measurement. But it makes the point. The machine took six seconds. The human took days. Not because the cluster is slow, but because of approvals, knowledge, copy and paste, and waiting for someone. That gap is exactly what a platform removes."]),
("slide", 9, [
 "That's what this slide is saying. The machine is fast. The human is slow.",
 "Priya's path was, find the right YAML, fix the security gaps, raise seven tickets, wait for each team, and only then deploy. The deploy is the part that takes seconds. The waiting is everything before it."]),
("slide", 10, [
 "So what's the fix? A golden path. Let me explain that slowly, because the name is not obvious.",
 "Think of a meal kit. The chef has already chosen the ingredients, the amounts, and the recipe. You only decide what you're cooking tonight. A golden path is the same idea for software. The platform team captures the right answers once, in a reviewed template. The developer only supplies what is unique to their service. Four things. Name, team, container image and port. The template turns those four values into five properly secured objects, and you get a running service.",
 "So what is the template here? Nothing fancy. It's Priya's own YAML file, with the four things that change left as blanks. And a small script that fills in the blanks and applies the result. I'm keeping it plain on purpose, so you can see exactly what's inside. How a platform packages this idea can change. Later it can be a form in a portal, and it can be delivered through GitOps. The packaging changes. The idea doesn't. Decide once, review once, fix once.",
 "And here's the big benefit. When a security fix is needed, it happens in one place, and it reaches every service. Not a hundred and twenty pull requests."]),
("slide", 11, [
 "Now there's something important I want to be very clear about. We have two different problems, and they have two different solutions.",
 "The first problem is the YAML. All those decisions. A golden path solves that. That's what we build in this module, one template, four values, security fixed once.",
 "The second problem is the tickets. Seven approvals from five teams. A golden path alone does not solve that. That's solved by self-service, and we build it in later modules. Namespace and access, as code, in Module three. Repository, pipeline and registry, in Modules six and seven. Secrets, in Module twelve. And one front door for all of it, a developer portal, in Module five.",
 "And what about GitOps? It's how the finished result reaches the cluster, in Module eight. It changes who applies the YAML. It doesn't remove the need to write it, or the need for self-service. So all of these pieces fit together, and none replaces another."]),
("slide", 13, [
 "Here's how it plays out in our story. And this is where I want to introduce Marco, because Marco is what a platform engineer looks like.",
 "Marco is on the platform team. His job is not to deploy Priya's service for her. His job is to notice pain that many developers share, and to remove it once, for everyone. He sees Priya struggling, and he knows she won't be the last. He says, give me an hour.",
 "So what does he actually do? Three small things. One. He takes her finished, working YAML. Two. He picks out the parts that change from service to service, the name, the team, the image and the port, and leaves them as blanks. Everything else, all the security settings and the limits, stays fixed, because those are the right answers. Three. He wraps it in a tiny script that takes four arguments, fills in the blanks, and applies it. That's all. There's no magic.",
 "The next day, Sam, on the catalog team, uses it to launch a brand new service called menu A P I, in under a minute. Same security settings, and Sam didn't write any of them.",
 "Notice what Marco did and didn't do. He didn't take Priya's job. He took away the part of it that was never her job. And he doesn't stop here. He owns this template now. He keeps it up to date, he fixes it in one place, and he checks whether developers actually use it. That's a platform engineer. Not a gatekeeper. Someone who builds a product for developers."]),
("lab", 7, [
 "Let's do what Marco did. First, the template. It's the same five objects as Priya's file. Look for the dollar and curly brackets. Name, team, image, port. Those are the four blanks. Everything else is copied from her file. Then the script. Read it, it's only six lines. It takes four arguments, uses a standard tool called envsubst to fill in the blanks, and pipes the result to kubectl apply. That's the entire golden path."],
 ["Forty eight lines for the template, six for the script. The security settings are baked in, and nobody has to remember them. And a quick reminder. Because it ends in a normal YAML file, the same output could just as well be committed to Git and delivered by GitOps. The template doesn't care how it's applied.",
  "Now I'm Sam. I run the script with four things. A name, menu A P I. A team, catalog. An image. And a port. That's all. Look at the output. It's the same five objects, and the same rollout. Sam typed one line and got a namespace, a service account, a deployment with two copies, a service, and a disruption budget. I want you to notice what Sam did not do. He didn't write any YAML, and he didn't need to know what max surge means."]),
("slide", 12, [
 "I need to warn you about something. A golden path is not a golden cage.",
 "A golden path means the easiest route is also the safe route. Developers choose it because it's faster. There's an escape hatch, raw YAML still works. And the platform team owns it and keeps improving it.",
 "A golden cage is the only allowed route. It's mandated, not earned. Every edge case becomes a ticket, and teams find ways around it. That's called shadow I T.",
 "So here's the test I'd like you to remember. If you removed the mandate tomorrow, would developers still use it? If the answer is no, you built a cage. And one more thing. The platform still has guardrails. We'll see one in a moment."]),
("lab", 8, [
 "Let's prove both services actually work. I'll forward a local port to each service, call it with curl, and print the status code. Then I'll compare the security settings of the two deployments side by side."],
 ["Both come back with H T T P two hundred, which means success. Priya's hand written service and Sam's golden path one both answer. And the security settings are identical. Run as non root is true, and all capabilities are dropped. One was written by hand over a morning. The other was generated in a second."]),
("lab", 9, [
 "Now the guardrail. This shows why a golden path is a road with guardrails and not a cage. I'll try to run a pod that breaks the rules, a plain pod with none of the security settings, inside the catalog namespace that the template created."],
 ["Rejected. Forbidden. And read the message, because it explains itself. It violates the pod security standard called restricted. It names each problem. Privilege escalation must be false. Capabilities must be dropped. Run as non root must be true. And a seccomp profile must be set. It's a clear, fixable message, not a mystery.",
  "The exit code is one, and zero pods were created. That's the namespace enforcing the rule. The template switched this on with a single label. And notice, it's not a person in a review meeting. It's automatic, instant, and the same for everyone."]),
("slide", 17, [
 "One last thing before we wrap up, and it might be the most important. You cannot improve what you do not measure.",
 "So the lab records a baseline, right inside the cluster. How much does a developer have to deal with by hand, compared with the golden path. Seventy three lines against four values."]),
("lab", 10, [
 "I'll count the lines and the objects in the manual file, and compare them with the four inputs the golden path needs. Then I'll save those numbers in a config map, in a new namespace called platform system, so the next module can read them. I'll also print the ticket total from before."],
 ["Seventy three lines down to four values. That's ninety five percent less for a developer to deal with. And look where it's stored. In the cluster, with the date I measured it. That's our baseline. The last line repeats the ticket trail, seven tickets and about eleven days. That one is example data, so I haven't stored it. In Module two we'll use it to turn the feeling that it's slow into numbers, from your own team.",
  "One honest caveat. This measures the surface a developer touches, not their productivity. It's a start, not the whole picture."]),
("slide", 18, [
 "So let me pull it together. The platform is a product.",
 "Its customers are developers. It needs product thinking, which means listening to them, and measuring whether it helps. And the success metric isn't how many features we shipped. It's how long it takes Priya to reach her first deploy. And as of this lab, we've baselined it."]),
("slide", 19, [
 "A quick check before you go. Three questions. Pause the video if you like.",
 "One. What is extraneous cognitive load for a developer? The answer is b. Knowledge you only need to operate the platform, not to write your business logic.",
 "Two. A golden path becomes a golden cage when what? The answer is b again. When it's the only allowed route.",
 "Three. In the lab, which was slower, the cluster rollout or the human preparation? The human preparation. Six seconds for the cluster, against a morning of work."]),
("slide", 20, [
 "Let's recap what we did, in order, because we covered a lot.",
 "We built a Kubernetes practice cluster from one config file. We played Priya. We saw that on day one she can't even create a namespace, and that she needs seven approvals from five teams, about eleven days in our example. Then we deployed by hand. Seventy three lines, five objects, about thirty decisions, six seconds for the machine and days for the human. Then we met Marco, the platform engineer. He turned her working YAML into a reviewed template with four blanks. Sam used it and got the same secure result with one command. We saw a guardrail reject an unsafe pod. And we saved a baseline in the cluster.",
 "Where do the other pieces fit? The template removes the YAML burden. The tickets are removed by self-service, which starts in Module three with onboarding as code. In Module five and six we put a Backstage portal in front of it, so a developer fills in a form instead of running a script. In Module eight we deliver it with GitOps. In Module two, next, we turn it feels slow into real numbers, using the baseline you just recorded. See you there."]),
]
