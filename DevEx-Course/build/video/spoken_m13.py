SEQ = [
("slide", 1, [
 "Welcome to Module thirteen. Operating the platform as a product. And the question for today is one a lot of platform teams are afraid of. Is it working? We answer with numbers.",
 "A quick plain definition first. Treating the platform as a product just means your developers are your customers. You measure whether they use it, whether they like it, and what it costs, the same way any product team would. Adoption simply means, of the things running, how many follow the recommended defaults."]),
("slide", 2, [
 "Monday morning. The C T O asks a question. Is the platform working?",
 "We built a lot answers a question about effort. She wants to know about outcomes. Is it used? Do people like it? What should we do next? And what does it cost?"]),
("slide", 3, [
 "The plan. Measure adoption from the cluster. Run a satisfaction survey and read the worst score first. Choose what to build next with a scoring model. Retire something without breaking anyone. Show what the platform costs. And put it all on one page a non engineer can read."]),
("slide", 4, [
 "A project ends. A product has customers. Project thinking says, built when planned, done when delivered, judged on whether we did what we said. Product thinking says, never done, judged on whether people use it and it helps them.",
 "That one change of mind is most of this module."]),
("lab", 1, [
 "Start by looking at what the platform looks like today. The coverage, and what's running in team namespaces."],
 ["Every plane built, except messaging, which I marked later. And the services running across the three team namespaces.",
  "New folder."]),
("slide", 5, [
 "Adoption. And here's what I mean, because it's easy to get wrong. Not sign ups. What's true of what runs. For every deployment in a team namespace, ask. Does it run as non root? Does it have resource limits? A readiness probe? Is the image pinned? Does it run two or more replicas?",
 "The platform recommends defaults. Are they followed? And we read it from the cluster with a short script, so the answer isn't an opinion."]),
("lab", 2, [
 "The scorecard. A short Python script that asks the cluster for every deployment, and checks the five things."],
 ["Script written.",
  "A table. Each workload, and yes or no for each of the five. Menu A P I, all yes. Cart A P I, all yes. Payments A P I, all yes. Cart D B, yes to four, and no on replicas, because a single replica database isn't running two or more. And the summary rows, with each check as a percentage. Ninety five percent of checks pass, across four workloads."]),
("slide", 6, [
 "Adoption, ninety five percent of checks pass. And look at the one no. The cart database runs one replica. That's not a failure of the platform, it's a design choice for a database, and it's a good example of why you read the table, not just the number."]),
("slide", 7, [
 "Numbers say what is. A survey says how it feels. A perfect scorecard with unhappy users means the platform is following its own rules, not helping anyone. You need both."]),
("lab", 3, [
 "The survey. I'm generating thirty fictional responses, seeded so everyone gets the same file. And I'll say it plainly again. This is sample data. Real surveys replace this file."],
 ["Thirty responses.",
  "And a report. Average score by area, and how many people rated it low, one or two. Docs, two point five three, with fifteen people rating it low. Support speed, three point one seven. Reliability, three point seven three. Environments, the portal, golden paths, all above three point seven. And the would recommend question. Five promoters, sixteen passives, nine detractors. A net promoter score of minus thirteen. More critics than fans."]),
("slide", 8, [
 "Read the worst score first. Docs is the weakest area, with fifteen people rating it low. And a net promoter score of minus thirteen means more critics than fans. These numbers are sample data, so don't treat them as findings about real developers. But the habit of reading the worst score first is real."]),
("slide", 9, [
 "Now, what to build next. A scoring model called R I C E. Reach times impact times confidence, divided by effort. Reach is how many people, out of forty. Impact, one to three. Confidence, zero to one, how sure you are. Effort, person weeks.",
 "R I C E doesn't give you the right answer. It lets people disagree about a number, not a person. And that makes the argument visible."]),
("lab", 4, [
 "I write a small roadmap, with candidate items, and the reasons, taken from the survey and from the gaps earlier modules found."],
 ["Items written.",
  "Now score them. Rank one, better docs and search, sixteen. Rank two, faster support replies, twelve. Then a network plugin that enforces policy, seven. Moving old databases to random passwords, six point five. And a secret manager, five point five."]),
("slide", 10, [
 "Cheap and wide beats big and impressive. Better docs and search comes first. Everyone's affected, and the effort is small. The secret manager scores lower, because it's a lot of effort, even though it's important. That doesn't mean you never do it. It means you can explain why not first."]),
("slide", 11, [
 "How do you take something away? In two stages. Announce. Then stage one, warn. Time passes. Then stage two, refuse. Never go straight to refusing, because that breaks people at two in the morning."]),
("lab", 5, [
 "Let's retire an old image. I write a policy that deprecates nginx one point thirty, starting in warn mode."],
 ["The policy is created, in warn mode.",
  "Stage one. Priya creates a deployment with the old image, using a dry run. Warning, nginx unprivileged one point thirty is deprecated, use one point thirty one, see the release notes. And the request succeeds.",
  "Meanwhile, cart A P I is untouched, still two of two ready.",
  "Now stage two. I switch the policy to deny.",
  "The same request is now refused, with the same message. Refused, with a reason, and the way out."]),
("slide", 12, [
 "The same request, before and after. Stage one, the request succeeds and prints a warning. Stage two, refused, with the same message. People saw the warning for a while, and the refusal doesn't surprise anyone."]),
("slide", 13, [
 "Cost. Showback makes the cost visible. It shows each team what it uses. Chargeback bills for it. Teams that can't see what they use can't improve it. We start with showback, because it's easier and starts a conversation instead of a fight."]),
("lab", 6, [
 "A short script that adds up what each namespace requests, and prices it at assumed prices."],
 ["A table. Catalog, checkout, payments, and crossplane system, which is platform overhead. Teams, about twelve dollars and five cents a month. Platform, about seven dollars and sixty seven cents. Thirty nine percent of the total is platform overhead. And remember, the prices are assumed, not real cloud prices. The method is real. The dollars are illustrative."]),
("slide", 14, [
 "Team spend and platform overhead. Teams, about twelve dollars a month at the assumed prices. The platform, about seven sixty seven. Thirty nine percent of the total is platform overhead. Those prices are assumptions."]),
("slide", 15, [
 "And the report. Four numbers a non engineer can read. Adoption, ninety five percent. Satisfaction, a net promoter score of minus thirteen, sample. The next thing on the roadmap. And the cost."]),
("lab", 7, [
 "Last step. Put it on one page, and store it in the cluster."],
 ["The platform report. Adoption, ninety five percent of checks pass across four workloads. Satisfaction, minus thirteen, labelled as sample data. Next on the roadmap, better docs and search. And cost.",
  "Stored in the cluster, next to the architecture record.",
  "And I remove the deprecation policy, because it was only for the demonstration."]),
("slide", 16, [
 "One page, stored in the cluster. It sits next to the architecture record from Module three, so anyone, or any tool, can read it."]),
("slide", 17, [
 "Honest limits. The survey is sample data. The scores aren't findings about real developers. The roadmap numbers are my estimates, and the dollar prices are assumptions. Three teams look alike, so there's not much to compare. And adoption measures defaults, not whether the platform makes people faster."]),
("slide", 18, [
 "Quiz. What does platform adoption mean in this module? Whether the recommended defaults are followed by what's running. Answer b."]),
("slide", 19, [
 "That's Module thirteen. Adoption from the cluster, a survey you read from the worst score, a scored roadmap, a two stage deprecation, and a cost view.",
 "In Module fourteen we look at where an A I assistant helps a platform, and where it must not decide. See you there."]),
]
