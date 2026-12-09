SEQ = [
("slide", 1, [
 "Welcome to the last module. Career and next steps. And I want to do something different from the other fifteen. Instead of teaching you something new, we'll turn everything you've done into evidence you can show.",
 "In plain words, a portfolio is a small set of real outputs you can point to, and a skills gap is the distance between where you are now and a role you want. We will measure both honestly, from the work you actually did."]),
("slide", 2, [
 "Friday, a month later. Priya's manager asks for her goals for the next quarter. A list of tools would be easy to write. Kubernetes, Argo, Prometheus. But a list of tools doesn't say much.",
 "She wants a list of things she's done. And Marco says something that I like. The platform is a product. So is your career. Both need a roadmap."]),
("slide", 3, [
 "Here's what we'll do. Tie every skill to a file you wrote. Rate yourself, and rank your gaps for three different kinds of role. Turn the gaps into a ninety day plan. Build a portfolio from your own measurements. And prepare interview answers with real evidence. Nothing new gets installed. Every step reads what the earlier modules left behind."]),
("slide", 4, [
 "The idea in one line. Evidence beats adjectives. Experienced with platforms can't be checked. I built a review that took a new team from zero to fourteen passing checks, can.",
 "And a quiet point. Tools change every couple of years. The habits don't. Make it testable. Let it fail first. Test from the user's side. Write down what's still open."]),
("lab", 1, [
 "First, look back. The platform's own records, the capstone timeline, and how many module folders you have."],
 ["Three records. Platform architecture, platform baseline, platform capstone. And the capstone timeline. Onboarded after two seconds. First service ready after seven. All fourteen checks green after fifteen. And fifteen module folders. Module sixteen is the one we're in.",
  "A new folder for this module."]),
("slide", 5, [
 "Skills. One row per skill, one file per row. Team onboarding as code, Module three, the onboard team script. Infrastructure as code, Module four, the main dot t f file. Pipelines, Module seven, the Dockerfile. Observability, Module eleven, the S L O file. And readiness reviews, Module fifteen.",
 "Fourteen skills. And notice they're practices, not products."]),
("lab", 2, [
 "I write the skills table and a small checker. The table has the skill, the module, and the file that proves it. The checker looks for each file in your course folder."],
 ["Written. Now run it.",
  "Fourteen rows, each saying found. And the summary. Fourteen of fourteen pieces of evidence are in your course folder. A caveat that matters. The checker only proves that the files exist. It doesn't prove they're good. It stops you listing a skill you never practised. Nothing more."]),
("slide", 6, [
 "Every skill has a file behind it. Fourteen of fourteen. And again, existence is not quality. A file in the table shows you did the work, not that it was good."]),
("slide", 7, [
 "Now rate yourself. Four levels, and be harsh. Zero, never done. One, followed a lab. Two, done alone. Three, could teach it, no page needed.",
 "And I'll say this plainly. The levels in the lab are sample data. They're my numbers. Replace them with yours. And the role targets are my teaching framework, not an industry standard."]),
("lab", 3, [
 "I write the self assessment, and the target level for three kinds of role. A platform engineer, an S R E leaning role, and a product minded role. Then I compare."],
 ["Files written.",
  "Three lines. For a platform engineer, a total gap of fourteen, with the biggest gaps in product thinking, platform A P Is, and GitOps. For the S R E leaning role, twelve, with security and policy, readiness reviews, and observability. For the product minded role, ten, with product thinking, safe A I assistants, and readiness reviews. The same person has a different biggest gap for each role. So pick the direction first, then spend your hours on that role's gaps."]),
("slide", 8, [
 "The same person has a different gap for each role. Fourteen, twelve, ten. Pick the direction first, then spend your hours on that role's gaps."]),
("lab", 4, [
 "Now a plan. A tiny script that takes your top three gaps, and gives each of them a month."],
 ["Written.",
  "Days one to thirty, product thinking and metrics. Days thirty one to sixty, platform A P Is. Days sixty one to ninety, GitOps and progressive delivery. And each month has the same three practices. Week one, redo the module's lab from an empty folder, without the page open. Week two, change one thing in it and predict the result before you run it. Week three, write a one page explanation for a colleague, and ask them to find the gap."]),
("slide", 9, [
 "Ninety days, and deliberately boring. One gap a month, three practices each. Redo it alone, change one thing and predict, explain it to someone. There's no new tool anywhere in the plan. Most plans fail because the next step was learn something new, instead of do the thing again, alone."]),
("slide", 10, [
 "Now the portfolio. Numbers read from your own runs. Each figure is extracted from a lab output, not typed. A lab you didn't run says not run yet. Nothing is invented. And put the limit next to the number. Sandbox timing, synthetic traffic, sample survey, a small test set."]),
("lab", 5, [
 "I write an extractor, and generate the page."],
 ["Written.",
  "Six lines. Median lead time measured before the platform, seven seconds. Alert fired after a bad release, a hundred and four seconds. Paved road adoption, ninety five percent. Retrieval score on unseen questions, ten of fourteen. Readiness checks passing for a new team, fourteen of fourteen. And seconds from nothing to all checks green, fifteen. Every number came out of a real lab output. And every number has a caveat. Seven seconds is laptop time. The alert was a synthetic load. The survey was sample data."]),
("slide", 11, [
 "One page, six measured results. Interviewers believe numbers that arrive with their caveats."]),
("slide", 12, [
 "Interviews. Pair every question with something you can point at. How do you know a platform is working? Module thirteen. How do you detect a bad release? Module eleven. How do you protect secrets? Module twelve. How do you evaluate an A I assistant? Module fourteen. The quote is a pointer. The answer is the story around it."]),
("lab", 6, [
 "I write nine questions, with the pattern to look for in a lab output. And a checker that searches the pages your runs produced."],
 ["Written.",
  "Nine questions, each with evidence. For how do you know a platform is working, paved road adoption ninety five percent. For detecting a bad release, the alert is firing in Prometheus. For protecting secrets, worked out by Priya, which is the derived password finding. For evaluating an assistant, right answer first, ten of fourteen. For onboarding a team safely, all fourteen checks green after fifteen seconds. Nine of nine questions have a real number from your own runs to point at. If one said none, the answer would be theory only, so you'd go and run that lab."]),
("slide", 13, [
 "Every question has real evidence behind it. Nine of nine. No match would mean the answer is theory only. Go and run that lab."]),
("lab", 7, [
 "Last step. What's still open, and recording the finish. First, what a real platform needs next."],
 ["Seven items. A real secret manager. Single sign on. A network plugin that enforces policy, then re run the Module twelve attacker tests. Image signature checks. Real traffic and a real survey, to replace the synthetic data. Messaging, the one capability still marked later. And run the readiness review on a schedule. Every item names the module that showed the limit. Score them with Module thirteen's R I C E script, and you have a quarter's plan.",
  "Now record the finish. Fourteen of fourteen skills, nine of nine questions, status complete. Two numbers and a status, kept next to the architecture records.",
  "And the files you made. Skills, assessment, roles, the gap ranking, the plan, the portfolio, the interview questions, and the next steps."]),
("slide", 14, [
 "What's still open, in seven lines. A secret manager, single sign on, an enforcing network plugin, image signatures, real data, messaging, and a scheduled review. Score these with the R I C E script, and you have a quarter's plan."]),
("slide", 15, [
 "Honest limits. A sample self assessment. The levels and the role targets are mine. Replace them. No market claims. Nothing here says what jobs pay, who's hiring, or what titles are called. Check current sources for your market. And existence is not quality."]),
("slide", 16, [
 "Quiz. Why does the portfolio say not run yet instead of a number? Because it never invents a value. Every figure comes from a real output. Why rank gaps for three roles? Because the same person has a different biggest gap for each role. And what does the skills checker prove? That the files exist, so you didn't claim a skill you never practised."]),
("slide", 17, [
 "That's the end of the course. You can build a platform, and tell whether it works. The second skill is the rarer one.",
 "Make it testable. Let it fail first. Test from the user's side. And write down what's still open. Thank you for building this with me."]),
]
