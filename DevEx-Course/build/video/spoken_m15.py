SEQ = [
("slide", 1, [
 "Welcome to Module fifteen. The capstone. We've built fourteen modules of parts. Today we ask the only question that really matters. Do they work together, for someone who wasn't there when we built them?",
 "A capstone is just the final project that ties everything together. Here, a brand new team asks for what they need, and we check, with a repeatable review, that it all works and is safe. Nothing new to learn, only to prove."]),
("slide", 2, [
 "Monday morning, nine o'clock. A new team starts. Loyalty. Four developers, one goal. Ship the points A P I, with its database.",
 "They haven't read this course. Marco told the C T O, they'll be live by lunch, and I can prove they're safe. And the proof is a review anyone can run."]),
("slide", 3, [
 "The plan. Write a readiness review, and watch it fail. Onboard the team with one command. Ship a first service, as a developer. Ask for a database through the platform's A P I. And break something, and see the review catch it. Nothing new is built. This asks whether the parts work together."]),
("slide", 4, [
 "The test is a stranger. Someone who wasn't there. Tenancy, golden path, policy, data A P I, and a review that ties them together. If it only works for the people who built it, it's not a platform. It's a collection of scripts."]),
("lab", 1, [
 "First, meet the team and check the platform. Coverage, the policies, the A P Is, and the team namespaces."],
 ["Every plane built, except messaging, which I marked later. The approved images policy. The databases A P I. And three teams exist.",
  "I make the lab folder, and start a clock. Everything from here is timed."]),
("slide", 5, [
 "Ready has to be testable. Fourteen yes or no checks. About the team's space. Namespace, pod security, quota, limits, network rule, role binding. About what it can't do. Read secrets, reach neighbours, weaken its own guardrails. About what the platform refuses. An unapproved image. And about what the team built. A workload, defaults, a database, a random password.",
 "One sentence each. A person or a pipeline can run it. And developer questions are asked as a developer."]),
("lab", 2, [
 "Write the review. A shell script, using only kubectl and a little Python. I'll let it type, and then run it on a team that doesn't exist yet."],
 ["Written. Now, before anything exists.",
  "Fail. Fail. All fourteen. Zero of fourteen checks pass, for team loyalty. And that matters. A test that has never failed has not been shown to test anything. There's a subtle thing here. The checks about what a developer cannot do would pass trivially for a team that doesn't exist, because cannot is true of nothing. So the script first checks the namespace exists. Negative checks need a positive precondition."]),
("slide", 6, [
 "It must fail first. Zero of fourteen. A test that's never failed has not been shown to test anything. And cannot checks would pass trivially without a precondition."]),
("slide", 7, [
 "Onboarding. One command, because it's code. A namespace, a quota, defaults, a network policy, a role binding. Module three's work paying off. About two seconds on this machine. The same for every team."]),
("lab", 3, [
 "Onboard the team. The script from Module three."],
 ["Five objects. A namespace, quota, limit range, network policy, role binding.",
  "Now the review again. Everything about the team's space passes.",
  "And note the time. Onboarded after two seconds."]),
("slide", 8, [
 "Ten of fourteen after onboarding. The platform has done its half. The platform owns the space. The team owns what it builds in it, and the review shows exactly where that line is."]),
("slide", 9, [
 "Now the first service. Sam, on the loyalty team, does what every developer does first. Kubectl create deployment, nginx latest. Refused. Not from an approved source. The platform says no, with a reason. This is Module twelve, paying off."]),
("lab", 4, [
 "Let's do that. Create a deployment with nginx latest, as the Loyalty developer."],
 ["A warning from pod security, and then refused. The image isn't from an approved source. And it names the approved ones.",
  "Now the golden path version. A deployment and a service, non root, limits, probe, a pinned image, two replicas. About thirty lines, which I'll type quickly.",
  "Rolled out. And now call it through the A P I server's proxy.",
  "Welcome to nginx. A real answer from a real service. Now the review.",
  "Twelve of fourteen. The two that fail are about the database. And the first service was ready after seven seconds."]),
("slide", 10, [
 "The golden path version, and a real answer. Non root, limits, probe, pinned image, two replicas. Twelve of fourteen now pass. And ready is not the same as answering. So we asked it for a page, and got one."]),
("slide", 11, [
 "Data. Seven lines of YAML. The platform makes the database, the service and the credentials. And the password is random. That's the last check. This is the Module twelve fix, in use."]),
("lab", 5, [
 "Ask for the database. Seven lines. Name, namespace, size."],
 ["Created, and it's ready. The A P I did the work.",
  "Now the review. Every check, one by one. Namespace, pod security, quota, limits, network, role binding, and on down to the database and the random password.",
  "And the final number. All fourteen checks green after fifteen seconds."]),
("slide", 12, [
 "Fourteen of fourteen, after one onboarding command. Onboarded after two seconds. First service ready after seven. All fourteen checks green after fifteen. Machine time only. A person writing the YAML takes longer. But after that one command, the team asked nobody for anything."]),
("slide", 13, [
 "But does the review notice when something breaks? An administrator deletes the wrong quota. A developer tries to delete the network rule. And the repair is the same onboarding command."]),
("lab", 6, [
 "Let's break something. An admin deletes the team's quota, by mistake."],
 ["Deleted, and the review caught it, by name. Team has a resource quota. Thirteen of fourteen.",
  "Now Sam, the developer, tries to delete the network policy. Forbidden. The purpose built role from Module three holds.",
  "Repair. The same onboarding command. And fourteen of fourteen. The review names the exact check, and the repair is one command, the same one as on day one."]),
("slide", 14, [
 "Caught, refused, repaired. The review names the exact check. The developer can't weaken a guardrail. And only the platform team could have deleted the quota, not the team."]),
("lab", 7, [
 "Last, write up the journey. First, the timeline."],
 ["Three milestones, in seconds.",
  "Now record it in the cluster, next to the architecture record, and print the coverage.",
  "And the open list, what is still open. The network policy accepted but not enforced. Old databases keep derived passwords. No secret manager, single sign on, or image signature checks. Synthetic traffic and survey data. And messaging, still marked later.",
  "Finally, remove the demo team."]),
("slide", 15, [
 "A good capstone lists its gaps. Network policy accepted but not enforced. Old databases with derived passwords. No secret manager, no single sign on, no image signature checks. Synthetic data. Messaging later. These are what earlier modules said they could not do. A platform that hides its gaps can't plan to close them."]),
("slide", 16, [
 "The whole platform. Developer control, four of four. Integration and delivery, three of three. Monitoring, one of one. Security, two of two. Resource, three of four. Every plane is built, and the last module tested them together."]),
("slide", 17, [
 "Honest limits. A teaching platform. The network plugin didn't enforce policy, there's no secret manager, no single sign on. Machine time, not human time. And a review of fourteen checks is a start, not a certification."]),
("slide", 18, [
 "Quiz. Why must a readiness review fail before it passes? Because a test never seen to fail has not been shown to test anything. Answer b."]),
("slide", 19, [
 "That's the capstone. A new team, onboarded and reviewed, in fifteen seconds of machine time, after one command from the platform team.",
 "In Module sixteen, the last one, we turn all of this into evidence you can show. Career and next steps. See you there."]),
]
MAP = {4:[[0,1],[2],[3],[4]]}
