SEQ = [
("slide", 1, [
 "Welcome to Module three. So far we've built a cluster, deployed on it, and measured it. Now we step back and ask, what is this thing we're building? What's its architecture?",
 "First, two plain words. Architecture just means how the pieces fit together and who is responsible for each one. And multi team tenancy means several teams share one cluster without getting in each other's way. Think of an apartment building. Shared plumbing, separate locked doors.",
 "We'll cover the five planes of a platform, the thinnest viable platform, and then the part I love, multi team tenancy that you can actually test. And I'll warn you now, we'll find real flaws in our own work. That's on purpose."]),
("slide", 2, [
 "Thursday morning. A new team, checkout, joins Fastbite. Their lead files a ticket. They need a namespace, a quota, access, network rules.",
 "The old process takes three days and four people. Marco opens a terminal instead. By lunch, checkout has a safe environment, and so do the two teams that already existed. And by three in the afternoon, Marco has found two flaws in his own work.",
 "Hold on to that. The interesting part of this module isn't the success. It's the two flaws."]),
("slide", 3, [
 "Here's the plan. We'll define a platform and map its capabilities onto five planes. We'll choose the thinnest viable platform, using the evidence from Module two. We'll build team onboarding as code, with pod security, quota, defaults, role based access and network policy.",
 "Then we test every guardrail, and fix what fails. And we finish with a self assessment against the C N C F maturity model."]),
("slide", 4, [
 "What is a platform? I like the C N C F definition. An integrated collection of capabilities, defined and presented according to the needs of the platform's users.",
 "Notice the words. Capabilities, and needs of the users. It's a cross cutting layer that gives a consistent way to get typical capabilities, through portals, templates, self service A P Is.",
 "And it's not always built by you. The guidance says the thinnest reasonable layer that provides consistency. Remember that phrase, thinnest reasonable layer. We'll come back to it."]),
("slide", 5, [
 "To draw the map, people use five planes. Developer control. Integration and delivery. Resource. Monitoring and logging. And security.",
 "A plane is a way of drawing the map. Where does each capability live, and what has to be wired to what?",
 "One honest note. This five plane model comes from platform vendors and community groups, like Humanitec and platformengineering dot org. It's widely used, but it's a convention, not a standard. Don't let anyone tell you it's an official specification."]),
("slide", 6, [
 "Here's what lives where. Developer control has the portal, the C L I and A P I, templates and dev environments. That's modules one, five, six, nine and ten.",
 "Integration and delivery has C I, the registry, and C D or GitOps. Modules seven and eight. Resource has clusters, tenancy, databases and networking. Modules one, three and four. Monitoring is module eleven. And security, identity, secrets and policy, is modules three and twelve.",
 "So this table is also a map of the course."]),
("slide", 7, [
 "If you want a more detailed list, the C N C F platforms white paper names thirteen capability domains. Web portals, A P Is and C L Is, golden path templates, build and test automation, delivery automation, development environments, observability, infrastructure services, data services, messaging, identity and secrets, security services, artifact storage.",
 "And a note to check the date on that paper before you quote it. These documents get revised."]),
("lab", 1, [
 "Let's start. First I check what the earlier modules left behind, and I make a folder for this module."],
 ["Good. The baseline from Module one is there, and the scorecard from Module two. Two lab folders. And now I'm in the new architecture lab folder.",
  "That's the new folder."]),
("lab", 2, [
 "Now I write the capability inventory. A simple CSV. Every capability a platform might offer, which C N C F domain it belongs to, which plane, which module builds it, and its status."],
 ["Fifteen lines, one header and fourteen capabilities. Each one is built, planned, or later.",
  "And a tiny script that counts coverage per plane. Let's see it."]),
("slide", 8, [
 "That's the inventory. Look at it honestly. Three of fourteen capabilities are built on day one.",
 "Developer control, one of four. Resource, one of four. Security, one of two. Everything else is zero. Only golden paths, compute and policy exist, from Module one.",
 "And look at messaging. I marked it later, deliberately. A platform that offers everything is a platform nobody can run."]),
("slide", 9, [
 "This is the principle that matters most in this module. The thinnest viable platform. The phrase is from Team Topologies, by Skelton and Pais. Provide just enough capability, without unnecessary complexity.",
 "You're still on a platform. You just don't make it thicker than necessary. And the authors say a thinnest viable platform could be just a wiki page, if that's all you need.",
 "So how do you decide what to build next? You let the evidence choose."]),
("lab", 3, [
 "Remember the survey from Module two? I'm going to map each friction area to the capability that would fix it."],
 ["A simple lookup. Deploy YAML maps to golden paths. Finding docs maps to the portal. C I wait maps to build and test.",
  "Now a script joins the two. Highest pain first, and whether the capability is built."]),
("slide", 10, [
 "And there's the answer. Deploy YAML, the top pain, is already built. That's the golden path from Module one. The next by data is build automation, then dev environments, then the portal.",
 "Now the course order is portal first. Why? Because later modules attach to the portal. A real team makes that trade off, and writes it down. Which is exactly what we do next."]),
("lab", 4, [
 "We record the decision as an A D R. An architecture decision record. Short, dated, with context, decision and consequences."],
 ["I've pulled the top friction straight from the cluster, so the record cites the evidence. Status accepted, today's date, and the reasoning. Six months from now, when someone asks why we built the portal before build automation, the answer is in the repo."]),
("slide", 11, [
 "Now tenancy. Many teams, one cluster. Five guardrails, in two groups.",
 "Preventing harm. Pod security at restricted. Network policy with default deny. And role based access, each team gets its own namespace only. Preventing waste. A resource quota, a hard ceiling per team. And a limit range, which gives defaults to careless manifests.",
 "And here's the definition I want you to keep. A guardrail is automatic and preventive. It acts at admission, before anything runs. An incident report is not a guardrail."]),
("slide", 12, [
 "And we make it one command. Onboard team, checkout. One template, five objects, labelled by plane, and the team is ready in seconds.",
 "The same command retrofits teams that already exist. Platforms improve what exists, not only greenfield. And it uses server side apply with a named field manager."]),
("lab", 5, [
 "Let's build it. The template is about fifty lines, with the team name as a variable. I won't read it, but watch the five kinds of object. Namespace, quota, limit range, network policy, role binding."],
 ["Fifty three lines for the template, and a six line script around it.",
  "Now I run it for three teams, checkout, payments, catalog. Look at each. The namespace, the quota, the defaults, the network policy, and the role binding. Five objects each, applied in seconds. That's the ticket that used to take three days."]),
("lab", 6, [
 "Now the checkout team deploys its first service, using the golden path from Module one."],
 ["It works. The golden path script landed inside the new namespace, and the quota shows what the team has used so far. There's a warning about a missing annotation, because the namespace was created earlier with a different tool, and the server side apply adopted it. It's harmless, but I left it in so you see what real output looks like."]),
("lab", 7, [
 "Now we test the guardrails, because a guardrail you haven't tested is a hope. First, the quota. I'll ask for eight replicas, and the team's C P U limit is only enough for about five."],
 ["Five of eight ready. And the events tell us exactly why. Exceeded quota, checkout quota, requested limits C P U two hundred m, used the whole limit. The quota says no, and it says it precisely.",
  "Second test. A sloppy pod, with no resource settings at all. And look, it was created, and the limit range gave it defaults. Fifty millicores and sixty four megabytes requested, two hundred and one twenty eight limits. A careless manifest still behaves."]),
("slide", 13, [
 "So on the slide, the quota says no, precisely. Eight replicas asked, five created, and the C P U limit quota is the tight one.",
 "And a surprise that caught me. Terminating pods still count against the quota until they're gone. So if you scale down and immediately scale up, you may hit the ceiling while the old ones are shutting down."]),
("lab", 8, [
 "Now access control. I act as Priya, in the checkout team's group, and ask the A P I server what she may do."],
 ["Read it top to bottom. Create deployments in checkout, yes. In payments, no. List nodes, no. Create role bindings, no. All good so far. Delete resource quotas, no. Good. But look at the line above it. Delete network policies in checkout. Yes.",
  "Priya can delete her own team's network policy. That's the thing that bothered Marco at three in the afternoon, and I'll explain why it matters on the next slide."]),
("slide", 14, [
 "Here's the first flaw. Built in roles are not a security design.",
 "I gave developers the built in edit role. It lets them create deployments in their own namespace, good. Not in others, good. Can't create role bindings, good. But look at the last line. Delete network policies, yes. That's a gap.",
 "The team could remove its own guardrail. Role based access says what you may do, not what you should be able to undo. The fix is a role that lists exactly what developers need, and nothing else."]),
("lab", 9, [
 "So I write a purpose built cluster role, called fastbite developer, listing exactly the verbs developers need."],
 ["And the test again. Create deployments in checkout, yes. Delete network policies, now no. Create deployments in payments, no. The gap is closed. Notice how I tested it. Not by reading the role, by asking the A P I with can I, as the user."]),
("lab", 10, [
 "Second flaw. Is the network policy actually enforced? I applied default deny. So traffic from another namespace into checkout should be blocked. Let me test it, with a probe pod in the default namespace."],
 ["First, a script that tries it and returns a verdict.",
  "Same namespace, allowed, as expected. Now the other namespace. Allowed. The policy exists, but this cluster does not enforce it. Exit code one."]),
("slide", 15, [
 "That's the second flaw, and it's the most important lesson in the module. An accepted policy is not an enforced policy.",
 "The A P I server accepts a network policy whatever network plugin you run. Enforcement is the plugin's job. On the cluster where this was captured, the request went straight through. Sources disagree on kind's default plugin, so we test, we don't trust.",
 "Your result may differ, and that's fine. Not checking is the unsafe outcome. We'll come back and test this properly in Module twelve."]),
("lab", 11, [
 "Last step. Ask the cluster what the platform is. Because every object we created carries a plane label, the architecture diagram is queryable, not just a picture."],
 ["Resource plane objects, and security plane objects, found by label. Namespaces, quotas, limit ranges, network policies, role bindings.",
  "Then I flip tenancy to built, run the coverage again, and the resource plane goes from one of four to two of four. And I record all of it in a config map, including the measured fact that network policy is not enforced here. The architecture lives in the cluster."]),
("slide", 16, [
 "So that's queryable architecture. Tenancy flips to built. Capabilities built goes from three to four of fourteen. And net pol enforced false is recorded as measured, in the platform architecture config map."]),
("slide", 17, [
 "One more tool. The C N C F platform engineering maturity model. Four levels, provisional, operational, scalable, optimizing. And five aspects, investment, adoption, interfaces, operations and measurement, each scored independently.",
 "Use it to be honest about where you are. An honest level one is worth more than a made up level three."]),
("slide", 18, [
 "Quiz. The five plane model is a community and vendor convention for drawing the map. Answer b.",
 "A deny all network policy was applied, yet traffic still flowed. Most likely reason? The network plugin doesn't enforce policies. Answer b."]),
("slide", 19, [
 "That's Module three. We designed the architecture, built team onboarding as code, and found two real flaws in our own work, and fixed one of them.",
 "In Module four we add the data capability. Databases and cloud resources as self service, with Terraform and Crossplane. See you there."]),
]
