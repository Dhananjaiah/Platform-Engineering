# Module 2 narration: plain language for someone who knows basic DevOps but is new to platform engineering.
# ("slide", n, [paragraphs]) or ("lab", step, [intro paragraphs], [comment per command block])
SEQ = [
("slide", 1, [
 "Welcome back. In Module one you met Priya. You saw seven tickets and seventy three lines of YAML standing between her and her first deploy, and we built a first golden path that made it feel much faster.",
 "But here's an uncomfortable question. How do you know it's faster? Feelings don't survive a budget meeting. So this module is about measurement. What should a platform team measure, and just as important, what should it refuse to measure?",
 "We'll learn three frameworks, called D O R A, DevEx and SPACE. I'll explain each one from scratch. Then we'll do it for real, on our cluster. We'll measure some deployments, and run a friction survey of Fastbite developers."]),
("slide", 2, [
 "It's Wednesday morning. The engineering director stops Marco in the corridor. Remember Marco, he's our platform engineer. And the director asks a fair question. Are developers actually faster since the golden path launched?",
 "Marco has a feeling. Yes. But he has no evidence. And you know how that goes in a budget meeting. So he asks Priya, who still has fresh eyes, to help him build the simplest honest measurement system they can.",
 "Keep that phrase in mind. Simplest, and honest. We're not building a giant dashboard. We're building something small that you can fully understand."]),
("slide", 3, [
 "Here's the plan, in plain steps. First we learn the five D O R A metrics, as they're defined today. The older material you'll find online is out of date, and I'll show you how. Then we learn two more frameworks, DevEx and SPACE, that cover the human side.",
 "Then we measure real deployments on your cluster. A normal deploy, a failed deploy, and a rollback. Next we run a developer survey about friction, and rank what we find. And we save a scorecard right next to the baseline from Module one.",
 "Friction, by the way, just means anything that slows a developer down or breaks their focus. Waiting for a pipeline is friction. Hunting for documentation is friction.",
 "The only prerequisite is the Fastbite platform cluster from last time."]),
("slide", 4, [
 "Before any metric, a principle. Measure the system, not the people.",
 "Good questions sound like this. How long does a change wait before it reaches users? What breaks when we ship, and how fast do we recover? Where do developers lose time and focus?",
 "Bad questions sound like this. Who writes the most code? Who has the most commits? Who's the slowest developer?",
 "I'll be blunt about why. Platform teams improve systems. The moment you rank individuals, people stop telling you the truth, and honest data is the only thing that makes any of this work."]),
("slide", 5, [
 "Now D O R A. First, what is it? D O R A stands for DevOps Research and Assessment. It's a long running research programme, run by Google Cloud. For years it has studied how software teams deliver, and which habits go along with good results. When people talk about the key metrics of software delivery, this is usually where they come from.",
 "If you learned this a few years ago, you learned four key metrics. That's out of date. The current model has five, in two groups.",
 "The first group is throughput. That means, how fast and how often do changes reach users? It has three metrics. Change lead time, deployment frequency, and failed deployment recovery time. The second group is instability. That means, how often do changes go wrong? It has two. Change fail rate, and a newer one, deployment rework rate.",
 "I'm taking this from the D O R A site itself, page updated in January twenty twenty six. If you see four keys in a blog post, that blog post is old."]),
("slide", 6, [
 "Let me say what each one actually measures, because people are loose with these. I'll use a tiny example for each.",
 "Change lead time. From the change being committed to version control, to it running in production. If you commit at nine, and it's live at nine fifteen, your lead time is fifteen minutes. Deployment frequency. How many deployments over a period, or the time between them. Failed deployment recovery time. If a deployment breaks things and needs fixing straight away, how long until it's recovered?",
 "Change fail rate. What fraction of deployments needed immediate intervention, like a rollback or a hotfix. If one deployment in ten needed a rollback, your fail rate is ten percent. And deployment rework rate. What fraction of deployments were unplanned, made only because something went wrong.",
 "That last one is the subtle one. A rollback is a deployment, but it's an unplanned one. It exists only because of a failure. So it counts as rework. We'll see that in the lab."]),
("slide", 7, [
 "So how do you measure this without buying a product? You need two timestamps and two flags.",
 "When was the change committed? When did it go live? Was it planned, and did it succeed? Keep those in a simple log file, one line per deployment. People call that a ledger. You can see the shape on screen, and notice the failed deploy and the rollback in the last two rows.",
 "Now, an honest note. In a real company, these timestamps come from your Git and C I C D systems, or from an analytics tool. We're writing the ledger ourselves so you can see exactly where every number comes from. The calculations are the same either way.",
 "And my honest opinion is that a ledger you understand beats a dashboard nobody trusts."]),
("lab", 1, [
 "Let's start by checking what Module one left behind. I want to be sure the cluster is there, the menu A P I from Module one is running, and the baseline is still saved. If any of those is missing, go back and repeat Module one before continuing."],
 ["Good. Right context. The menu A P I has both copies ready, two of two. And the baseline from Module one is sitting in the cluster. Seventy three lines of YAML, five objects, four inputs. That's our before picture, and we're about to add an after."]),
("lab", 2, [
 "Now we set up the ledger. First a small source code repository. It's a real git repo, because lead time needs real commit timestamps, and git records those for us. Then two files, in a format called C S V, comma separated values. That's just a plain text table. One file for deployments with five columns, and one for recoveries."],
 ["That's our empty ledger, and the second file for recoveries.",
  "Next, a small helper file with three functions. Read the comments with me. Commit makes a real git commit and prints its short code. Commit time reads that commit's real timestamp. And ship does the important work. It deploys a commit, waits for the rollout to finish, and then adds a row to the ledger. Everything we measure comes from these three small functions."]),
("lab", 3, [
 "Time to ship four normal changes. Each one is a real commit. Between the commit and the deploy there's a short sleep, which stands in for code review and C I wait. Each wait is a little longer than the last. Then ship deploys it, and the ledger records it. In this lab, ship works by changing a setting on the menu A P I deployment, which makes Kubernetes roll out a new version. It stands in for a real release."],
 ["Four deploys, four rows. Each row has the time of the commit and the time of the deploy. Notice the gap between the two is only a few seconds, because this is a laptop. I'll come back to that caveat in a minute.",
  "And now the Kubernetes view. Every deploy created a new revision. Revision one through five, and only the newest has desired two, meaning two running copies. The old ones are scaled to zero but kept. Hold that thought, because that's exactly what makes a rollback possible."]),
("lab", 4, [
 "Now the part I like. I'm going to break a deploy on purpose. I'll make a commit, and then deploy it with a typo in the container image name. That means Kubernetes will try to download an image that doesn't exist. Let's see what happens."],
 ["The rollout times out. Exactly what you'd expect. The new pod can't download an image that doesn't exist, so it never becomes ready. The command gives up after twenty seconds, with exit code one, which means failure. And I've written that failed deploy into the ledger.",
  "But look at what users see. Two old pods, still running and ready. One new pod, stuck in image pull back off, which is Kubernetes's name for, I can't download this image and I'll keep retrying. And the service still answers with H T T P two hundred. Nobody noticed anything.",
  "Now we recover. I roll back, which tells Kubernetes to return to the previous revision, and wait for it to finish. Kubernetes prints a warning there about the apply annotation. That's only because we mixed two ways of changing the deployment. It's harmless for this lab. Then I write down two things. When the failure started and when it recovered, for the recovery time. And a ledger row for the rollback, marked unplanned, because it's rework.",
  "Now read the ledger. The failed deploy has succeeded set to zero. The rollback has planned set to zero and succeeded set to one. And the recovery file says it took twenty four seconds from failure to recovery."]),
("slide", 8, [
 "This slide is why I like this lab. A bad deploy that did not hurt users.",
 "Typo in the image tag. A new pod fails. The two old pods keep serving. We rolled back, and the whole thing recovered in twenty four seconds, with the service answering the entire time.",
 "Why? Because the standard settings in Module one tell Kubernetes, max unavailable zero. That means it won't take an old pod away until a new one is ready. A safety default turned a failed change into a non event. Safety defaults are part of the product a platform team builds."]),
("lab", 5, [
 "Now we compute the five metrics. This script reads the two files and prints the D O R A numbers. It's about twenty lines of awk, which is a little text processing tool, and you can read every line. No magic. One word first. Median means the middle value when you sort them. It's less distorted by one odd run than an average."],
 ["Here they are. Change lead time, median seven seconds, from the four planned, successful deploys. Deployment frequency, six deploys in forty eight seconds. Change fail rate, one of six, sixteen point seven percent. Rework rate, the same, one of six, because the rollback was unplanned. And failed deployment recovery time, twenty four seconds, from one incident.",
  "Now, please read these with the right level of skepticism. These are laptop seconds, on a throwaway cluster, from a lab I scripted. The numbers are real, but they only mean something compared with your own history, not with anyone else's. In your company, lead time might be days, and the method is exactly the same."]),
("slide", 9, [
 "D O R A tells you how the delivery system performs. It doesn't tell you what it feels like to be a developer inside it. For that, there's the DevEx framework, by Noda, Storey, Forsgren and Greiler.",
 "It has three dimensions. Feedback loops. How fast and clear are the responses to what a developer does? C I wait, test speed, review turnaround. Cognitive load. How much must a developer hold in their head? Docs, config, tooling, unclear ownership. And flow state. How often can a developer work uninterrupted? Meetings, interruptions, on call toil.",
 "Notice cognitive load. That's exactly what Module one was about, all those decisions in Priya's seventy three lines."]),
("slide", 10, [
 "And then SPACE. Five dimensions. Satisfaction and well being. Performance. Activity. Communication and collaboration. And efficiency and flow.",
 "The key message of SPACE is that productivity can't be captured by one number. Use several metrics, in tension with each other, across at least three dimensions."]),
("slide", 11, [
 "So which one do you use? They answer different questions.",
 "D O R A asks how well the delivery system performs, and the data comes from git, C I and the cluster. DevEx asks where it feels hard and why, and the data is a survey plus telemetry. Telemetry just means data your systems record automatically. SPACE is a checklist. Am I looking at enough dimensions?",
 "They're complementary, not rivals."]),
("slide", 12, [
 "Here's the principle that ties it together. Numbers say what. Developers say why.",
 "Our system data says lead time seven seconds, fail rate sixteen point seven percent, recovery twenty four seconds. Precise, but it's silent on why a team is slow. A survey answer like, writing deploy YAML is the worst part of my week, is subjective, but it points straight at the cause.",
 "Use both. And D O R A's own guidance is that a baseline from conversations and a quick check is a perfectly fine start. A precise pipeline may not be worth it yet."]),
("slide", 13, [
 "A word on survey design, because most surveys are bad. Ask about friction, not satisfaction.",
 "What works. Rate friction areas from one to five, grouped by dimension. Ask about specific parts of the week. Ask the same questions every quarter. And share the results and the actions back.",
 "What fails. Are you happy? That's vague. Long annoying forms. Never acting on the results. And tying answers to performance reviews.",
 "And a note on honesty. The thirty developer survey in the lab is sample data. I generate it with a script. The method is real. Swap in your own export."]),
("lab", 6, [
 "Let's collect friction data. I'm generating a file of thirty fictional developers, each rating ten friction areas from one, no pain, to five, severe. It's seeded, so everyone gets the identical file. I'm saying it plainly, this is sample data, made up for the lab."],
 ["Thirty one lines, one header and thirty developers. Here are the first few. Real surveys replace this file.",
  "Now rank the areas. The first column is the average pain. The second is the percentage of developers who rated it four or five, so, the share who are really hurting. Deploy YAML is on top, three point nine seven, seventy three percent of developers in pain. Then C I wait, environment setup, finding docs.",
  "And now grouped by the three DevEx dimensions. Cognitive load is highest, three point five nine. Feedback loops next, then flow state. Which matches the story we've been telling."]),
("slide", 14, [
 "But a list of pains isn't a backlog. A backlog is a ranked to do list. And to rank it, you also need effort, because something painful but cheap to fix should come first. So we use a simple score. Mean pain, times breadth, times ten, divided by effort.",
 "Pain is the average rating. Breadth is the share of developers rating it four or five. Effort is the platform team's own one to five estimate. For deploy YAML, that's roughly three point nine seven, times point seven three, times ten, divided by one. About twenty nine. It's a heuristic, not a law. But it forces the conversation."]),
("lab", 7, [
 "Marco adds his effort estimates for each area, one cheap to five very expensive, and we compute the score."],
 ["Deploy YAML scores twenty nine point one, nearly three times the next item. It's painful, it's widespread, and it's cheap to fix. Effort one. That's why it goes first, and it's exactly what the golden path from Module one already attacked. The data agrees with the intuition, and now you can show it. Next comes finding docs, then C I wait."]),
("slide", 15, [
 "Before we save anything, let me list what to refuse to measure.",
 "Lines of code, commits per person, velocity leaderboards. They measure activity, not outcomes. Metrics as targets. Once a measure becomes a goal, people optimise the number. That's called Goodhart's law, and D O R A warns against it too. Comparing unrelated teams. Contexts differ, so compare a service with its own history. And one metric on its own. Speed without stability, or the reverse, hides the real story."]),
("lab", 8, [
 "Finally, we save the scorecard in the cluster, right next to the Module one baseline. A config map is just a small named note that lives in the cluster, so any later module can read it."],
 ["There they are, side by side. The baseline from Module one, and the scorecard from Module two. Lead time, number of deploys, fail rate, recovery time, and the top friction, deploy YAML. And the data note says the D O R A values were measured on the lab cluster, while the survey is sample data. I wanted the cluster itself to carry that caveat."]),
("slide", 16, [
 "So that's the scorecard next to the baseline. And again, these are lab scale numbers, seconds on a laptop. They only mean something against your own history. In Module eleven we'll chart them."]),
("slide", 17, [
 "Quick quiz. Pause the video if you like.",
 "Which of these is not one of the five D O R A metrics? Lines of code per developer. Answer c.",
 "Which DevEx dimension covers how much a developer must hold in their head? Cognitive load. Answer b.",
 "And why is a rollback counted as an unplanned deployment? Because it exists only because of a failure. It's rework. Answer b."]),
("slide", 18, [
 "Let's recap, because we covered a lot. We started with a question, are developers actually faster? We learned the five D O R A metrics, and two frameworks that cover the human side, DevEx and SPACE. We measured real deployments, including a failed one that did no harm, because of a safe default. We ranked real friction from a survey, and turned it into a prioritised backlog. And we saved a scorecard next to the Module one baseline.",
 "The most important idea is the pairing. Numbers say what is happening. Developers say why. You need both, and you should never use either to rank people.",
 "In Module three we take the top ranked friction, deploy YAML, and use it to decide the first capability to design. We'll draw the reference architecture, the five planes of a platform. See you there."]),
]
