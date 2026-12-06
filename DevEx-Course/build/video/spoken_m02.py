SEQ = [
("slide", 1, [
 "Welcome back. In Module one we built a platform, and we saw that it felt faster. Priya went from seventy three lines of YAML to four values.",
 "But here's the uncomfortable question. How do you know? Feelings don't survive a budget meeting. So this module is about measurement. What should a platform team measure, and just as important, what should it refuse to measure?",
 "We'll cover D O R A, the DevEx framework, and SPACE. And then we'll do it for real, on our cluster, with a friction audit of Fastbite."]),
("slide", 2, [
 "It's Wednesday morning. The engineering director stops Marco in the corridor and asks a fair question. Are developers actually faster since the golden path launched?",
 "Marco has a feeling. Yes. He has no evidence. And you know how that goes in a budget meeting. So he asks Priya, who still has fresh eyes, to help build the simplest honest measurement system they can.",
 "Keep that phrase in mind. Simplest, and honest. We're not building a giant dashboard."]),
("slide", 3, [
 "Here's the plan. We'll learn the five D O R A metrics as they're defined today, because the older material you'll find online is out of date. We'll learn the DevEx framework, with three dimensions, and SPACE, with five.",
 "Then we measure real deployments on your cluster. A normal deploy, a failed deploy, and a rollback. We run a developer friction survey and rank what we find. And we save a scorecard right next to the Module one baseline.",
 "The only prerequisite is the Fastbite platform cluster from last time."]),
("slide", 4, [
 "Before any metric, a principle. Measure the system, not the people.",
 "Good questions sound like this. How long does a change wait before it reaches users? What breaks when we ship, and how fast do we recover? Where do developers lose time and focus?",
 "Bad questions sound like this. Who writes the most code? Who has the most commits? Who's the slowest developer?",
 "I'll be blunt about why. Platform teams improve systems. The moment you rank individuals, people stop telling you the truth, and honest data is the only thing that makes any of this work."]),
("slide", 5, [
 "Now D O R A. If you learned it a few years ago, you learned four key metrics. That's out of date. The current model has five, in two groups.",
 "Throughput has three. Change lead time, deployment frequency, and failed deployment recovery time. Instability has two. Change fail rate, and a newer one, deployment rework rate.",
 "I'm taking this from the D O R A site itself, page updated in January twenty twenty six. If you see four keys in a blog post, that blog post is old."]),
("slide", 6, [
 "Let me say what each one actually measures, because people are loose with these.",
 "Change lead time. From the change being committed to version control, to it running in production. Deployment frequency. How many deployments over a period, or the time between them. Failed deployment recovery time. How long to recover from a deployment that failed and needed immediate intervention.",
 "Change fail rate. What fraction of deployments needed immediate intervention, like a rollback or a hotfix. And deployment rework rate. What fraction of deployments were unplanned, made only because something went wrong.",
 "That last one is the subtle one. A rollback is a deployment, but it's an unplanned one. It exists only because of a failure. So it counts as rework. We'll see that in the lab."]),
("slide", 7, [
 "How do you measure this without buying a product? Two timestamps and two flags.",
 "When was the change committed? When did it go live? Was it planned, and did it succeed? That's a five column file. You can see the shape on screen, and notice the failed deploy and the rollback in the last two rows.",
 "Lead time needs git and the cluster. Fail rate and rework only need the two flags. And my honest opinion is that a ledger you keep beats a dashboard nobody trusts."]),
("lab", 1, [
 "Let's check what Module one left behind. I want to be sure the cluster is there, the menu API is running, and the baseline is saved."],
 ["Good. Right context, the menu API has both replicas ready, and the baseline from Module one is sitting in the cluster, seventy three lines, five objects, four inputs. We build on that."]),
("lab", 2, [
 "Now I set up the ledger and a small source repo. A real git repo, because lead time needs real commit timestamps. And a CSV with the five columns we just saw."],
 ["That's our empty ledger, and a second file for recoveries.",
  "Next, a small helper library. Three functions. One makes a real commit and prints its hash. One reads the commit's real timestamp. And one, called ship, deploys that commit, waits for the rollout, and appends a row to the ledger. Everything measured comes from these."]),
("lab", 3, [
 "Time to ship four normal changes. Each one is a real commit, with a short sleep standing in for review and C I wait. Then ship it, and the ledger records it."],
 ["Four deploys, four rows, each with the commit time and the deploy time. Notice the gap between them is only a few seconds, because it's a laptop. I'll come back to that caveat at the end.",
  "And the replica sets tell the same story. Revision one through five, and only the newest has desired two. The old ones are scaled to zero but kept, and that's exactly what lets us roll back."]),
("lab", 4, [
 "Now the fun part. I'm going to break a deploy on purpose. I'll make a commit, and then deploy it with a typo in the image tag."],
 ["The rollout times out. Exactly what you'd expect. The new pod can't pull an image that doesn't exist.",
  "But look at what users see. Two old pods, still running and ready. One new pod, stuck in image pull back off. And the service still answers with H T T P two hundred. Nobody noticed."],
 ["Now we recover. I roll back, wait for it to finish, and write down two things. When the failure started and when it recovered, for the recovery time. And a ledger row for the rollback, marked unplanned, because it's rework.",
  "You can see the rollback in the ledger now. That's our failed deployment, and an unplanned one that fixed it."]),
("slide", 8, [
 "This slide is why I like this lab. A bad deploy that did not hurt users.",
 "Typo in the image tag. A new pod fails. The two old pods keep serving. We rolled back, and the whole thing recovered in twenty four seconds, with the service answering the entire time.",
 "Why? Because the template from Module one sets max unavailable to zero. Kubernetes won't take an old pod away until a new one is ready. A safety default turned a failed change into a non event. Safety defaults are part of the product."]),
("lab", 5, [
 "Now we compute the five metrics. This script reads the two files and prints the D O R A numbers. It's about twenty lines of awk, and you can read every one of them. No magic."],
 ["Here they are. Change lead time, median seven seconds. Deployment frequency, six deploys in forty eight seconds. Change fail rate, one of six, sixteen point seven percent. Rework rate, the same, one of six. And failed deployment recovery time, twenty four seconds, from one incident.",
  "Now, please read these with the right level of skepticism. These are laptop seconds, on a throwaway cluster, from a lab I scripted. The numbers are real but they only mean something compared with your own history, not with anyone else's."]),
("slide", 9, [
 "D O R A tells you how the delivery system performs. It doesn't tell you what it feels like to be a developer inside it. For that, there's the DevEx framework, by Noda, Storey, Forsgren and Greiler.",
 "Three dimensions. Feedback loops. How fast and clear are the responses to what a developer does? C I wait, test speed, review turnaround. Cognitive load. How much must a developer hold in their head? Docs, config, tooling, unclear ownership. And flow state. How often can a developer work uninterrupted? Meetings, interruptions, on call toil.",
 "Notice cognitive load. That's exactly what Module one was about."]),
("slide", 10, [
 "And then SPACE. Five dimensions. Satisfaction and well being. Performance. Activity. Communication and collaboration. And efficiency and flow.",
 "The key message of SPACE is that productivity can't be captured by one number. Use several metrics, in tension with each other, across at least three dimensions."]),
("slide", 11, [
 "So which one do you use? They answer different questions.",
 "D O R A asks how well the delivery system performs, and the data comes from git, C I and the cluster. DevEx asks where it feels hard and why, and the data is survey plus telemetry. SPACE is a checklist. Am I looking at enough dimensions?",
 "They're complementary, not rivals."]),
("slide", 12, [
 "Here's the principle that ties it together. Numbers say what. Developers say why.",
 "Our system data says lead time seven seconds, fail rate sixteen point seven percent, recovery twenty four seconds. Precise, but it's silent on why a team is slow. A survey answer like writing deploy YAML is the worst part of my week is subjective, but it points straight at the cause.",
 "Use both. And D O R A's own guidance is that a baseline from conversations and a quick check is a perfectly fine start. A precise pipeline may not be worth it yet."]),
("slide", 13, [
 "A word on survey design, because most surveys are bad. Ask about friction, not satisfaction.",
 "What works. Rate friction areas from one to five, grouped by dimension. Ask about specific parts of the week. Ask the same questions every quarter. And share the results and the actions back.",
 "What fails. Are you happy? That's vague. Long annoying forms. Never acting on the results. And tying answers to performance reviews.",
 "And a note on honesty. The thirty developer survey in the lab is sample data. The method is real. Swap in your own export."]),
("lab", 6, [
 "Let's collect friction data. I'm generating a file of thirty fictional developers, each rating ten friction areas from one to five. It's seeded, so everyone gets the identical file. I'm saying it plainly, this is sample data."],
 ["Thirty one lines, one header and thirty developers. Real surveys replace this file.",
  "Now rank the areas by average pain, and by how many people rated it four or five. Deploy YAML is on top, three point nine seven, seventy three percent of developers in pain. Then C I wait, environment setup, finding docs.",
  "And grouped by the three DevEx dimensions. Cognitive load is highest, three point five nine. Feedback loops next, then flow state. Which matches the story we've been telling."]),
("slide", 14, [
 "But a list of pains isn't a backlog. You also need effort. So we prioritise with a simple score. Mean pain, times breadth, times ten, divided by effort.",
 "Depth is mean pain. Breadth is the share of developers rating it four or five. Effort is the platform team's own one to five estimate. It's a heuristic, not a law. But it forces the conversation."]),
("lab", 7, [
 "Marco adds his effort estimates, and we compute the score."],
 ["Deploy YAML scores twenty nine point one, nearly three times the next item. It's painful, it's widespread, and it's cheap to fix. Effort one. That's why it goes first, and it's exactly what the golden path from Module one already attacked. The data agrees with the intuition, and now you can show it."]),
("slide", 15, [
 "Before we save anything, let me list what to refuse to measure.",
 "Lines of code, commits per person, velocity leaderboards. They measure activity, not outcomes. Metrics as targets. Once a measure becomes a goal, people optimise the number. That's Goodhart's law, and D O R A warns against it too. Comparing unrelated teams. Contexts differ, so compare a service with its own history. And one metric on its own. Speed without stability, or the reverse, hides the real story."]),
("lab", 8, [
 "Finally, we save the scorecard in the cluster, right next to the Module one baseline."],
 ["There they are, side by side. The baseline from Module one, and the scorecard from Module two. Lead time, deploys, fail rate, recovery time, and the top friction, deploy YAML. And the data note says the D O R A values are measured on the lab cluster while the survey is sample data. I wanted the cluster itself to carry that caveat."]),
("slide", 16, [
 "So that's the scorecard next to the baseline. And again, these are lab scale numbers, seconds on a laptop. They're meaningful only against your own history. In Module eleven we'll chart them."]),
("slide", 17, [
 "Quick quiz. Which of these is not one of the five D O R A metrics? Lines of code per developer. Answer c.",
 "Which DevEx dimension covers how much a developer must hold in their head? Cognitive load. Answer b.",
 "And why is a rollback counted as an unplanned deployment? Because it exists only because of a failure. It's rework. Answer b."]),
("slide", 18, [
 "That's Module two. You measured real deployments, ranked real friction, and you have a scorecard next to a baseline.",
 "In Module three we use the top ranked friction, deploy YAML, as the first capability to design. We'll draw the reference architecture, the five planes of a platform. See you there."]),
]
