SEQ = [
("slide", 1, [
 "Welcome to Module nine. Developer environments. Somewhere to try a change before it reaches anyone else. An environment here just means a private copy of the service where a developer can try something safely, and throw it away afterwards.",
 "We'll build personal environments, and preview environments, and then we'll do the least glamorous and most important part. Making sure they die."]),
("slide", 2, [
 "Friday morning. Priya's service ships safely now, with a pipeline and GitOps. But she wants to check one wording change.",
 "Her only option is to push it through Git, wait for Argo CD, and look at staging. For one sentence. There has to be a better place for a change to live before it's ready."]),
("slide", 3, [
 "The plan. Measure the slow loop, change, Git, Argo CD, staging. Give Priya a personal environment in one command. Measure the fast loop. Build preview environments, one per pull request. And then handle the unglamorous parts. Boundaries, expiry, and capacity."]),
("slide", 4, [
 "Two loops. The inner loop is edit, run, look. Many times an hour. It answers one question. Does my code work? It's private, fast, and disposable.",
 "The outer loop is commit, review, merge, deploy. It answers a different question. Is it safe to ship? It's shared, and it's slower on purpose.",
 "The trouble starts when the only way to do the inner loop is through the outer loop."]),
("lab", 1, [
 "Let's check what Module eight left behind. Argo CD, the registry, the quota, and the git server."],
 ["Argo CD is running. The registry answers. Checkout's C P U limit is mostly spoken for.",
  "I restart the git server, because it dies between sessions, and check that Argo CD's repo server can read from it. It can.",
  "New folder."]),
("lab", 2, [
 "Build three versions of the service again, the same way as last module. A build script, and three builds, the third one broken on purpose."],
 ["Script written.",
  "Three versions, three digests, three tags in the registry. V one, two and three."]),
("lab", 3, [
 "Now a shared staging environment, defined in Git, and watched by Argo CD, the same pattern as last module."],
 ["Staging is synced and healthy, one pod. This is the only place Priya can try things today."]),
("lab", 4, [
 "Now let's measure the slow loop. A small script that releases a version to staging the slow way. Build, commit, push, wait for Argo CD, wait for the pod."],
 ["Script done. Now run it, version two, then version one."],
 ["Twenty five seconds, and sixteen seconds. Both include building the image. That's about twenty seconds, on this machine, to see one change. And it's a shared environment, so everyone's changes collide."]),
("slide", 5, [
 "On the slide, today's answer. The only place to try it is staging. Twenty five seconds, and sixteen. Build, commit, wait for Argo CD, wait for the pod. About twenty seconds on this machine. And the real cost is that staging is shared."]),
("lab", 5, [
 "Now Priya's own environment. A small script, the platform's self service. Up, down, and list. It creates a namespace with the rules attached."],
 ["Script written.",
  "Now Priya runs it. One command. A namespace, dev priya, with restricted pod security, a two hundred millicore C P U quota, and at most six pods. There's an owner label, so the platform can list and clean up. And the quota is empty, ready to use."]),
("slide", 6, [
 "That's a namespace with rules attached. Restricted pod security, a two hundred millicore quota, at most six pods, and an owner label that records who it belongs to. It's the guardrails from Module three, packaged as one command."]),
("lab", 6, [
 "Now the inner loop. A manifest for the dev environment, a tiny script that builds, pushes and applies, and a peek script that looks at the result."],
 ["Files written.",
  "Three iterations. Dev one is running after two seconds. Dev two, three seconds. Dev three, three seconds. And the page says version dev three, and the eta endpoint answers two hundred. No commit, no Argo CD, no shared environment to wait for.",
  "Now what happens if Priya goes too far? Scale to six replicas."],
 ["Only four of six start. And the reason is exact. Exceeded quota, personal quota, asked for fifty millicores more, two hundred of two hundred used. The quota protects the team. I scale it back down."]),
("slide", 7, [
 "That's the fast loop. About three seconds, and it includes building the image. No commit, no Argo CD, no shared environment to wait for."]),
("lab", 7, [
 "Let's compare the two loops, from the numbers we recorded."],
 ["Inner loop, three runs, three seconds on average. Staging, two runs, twenty seconds on average. Both include building the image. The difference is where the change goes. A private namespace, or through Git and a shared one."]),
("slide", 8, [
 "Side by side. Twenty seconds through Git and staging. Three seconds in a personal namespace. And the honest caveat. These are laptop numbers, and the gap is bigger on real pipelines."]),
("slide", 9, [
 "Now preview environments. One per pull request. Open a pull request, an environment appears. A reviewer clicks it. Merge or close, and it's gone.",
 "That's a very different review. Reviewers look at the running thing, not a diff."]),
("slide", 10, [
 "How it works. A folder in Git is an environment. A previews directory, with one folder per preview, each with a kustomization and an expiry. An application set, which is a factory for Argo CD applications, creates one application per folder, in its own namespace.",
 "Add a folder, an environment appears. Delete it, the environment goes. The course has no Git host, so we model a pull request as a folder."]),
("slide", 11, [
 "And it's safe by default. The recipe is a template, written once by the platform. A namespace with restricted pod security, a quota of a hundred millicores and three pods, and the app. And a rule. A project that can deploy only into preview namespaces. Every preview starts with the guardrails on."]),
("lab", 8, [
 "So the platform side. A recipe, a project with the rule, and the application set."],
 ["Created. The project, the application set, and so far zero applications, because there are no folders yet."]),
("lab", 9, [
 "Now Priya opens a preview. A small script, and then one command."],
 ["Script written.",
  "Opened preview P R one oh one, version two, expiring in eight hours. Ready thirteen seconds after the push. The namespace, a pod, synced and healthy. Priya ran one command, and the folder, the application, the namespace, the quota and the pod followed."]),
("slide", 12, [
 "That's a preview, from one push. Ready about thirteen seconds later, with the version and the eta endpoint answering."]),
("lab", 10, [
 "Now a second preview, with the broken version three. And then we look at all three environments side by side."],
 ["Opened P R one oh two, version three. And now compare. P R one oh one, version two, eta answers two hundred. P R one oh two, version three, the home page looks fine, but eta returns five oh three. And staging, untouched, still version one."]),
("slide", 13, [
 "A second preview finds what a diff would not. The home page of P R one oh two looks fine. The eta endpoint is broken. A reviewer with a live environment finds that before the merge. And staging was not touched."]),
("lab", 11, [
 "Now the boundary. A malicious or careless folder that tries to create something in the payments namespace."],
 ["Refused. Namespace payments is not permitted in project previews. And nothing was created in payments. Then I close the evil preview, and its application lingers, out of sync, so I clean it up. The boundary held."]),
("slide", 14, [
 "A preview cannot write into payments. A folder aimed there still gets an application, but the project refuses to sync it. Same boundary idea as Module eight."]),
("lab", 12, [
 "Now the part nobody likes. Previews must not live forever. Every preview has an expiry. I'll list them, then pretend P R one oh one has expired."],
 ["Both previews with about four hundred and seventy eight minutes left. Then, after faking the expiry, P R one oh one shows minus one minutes.",
  "Now run the janitor. It removes the folder from Git, and Argo CD removes the namespace. Gone seventeen seconds after the janitor ran. P R one oh two is still there.",
  "And closing one by hand. Closed, and gone twenty nine seconds later. Zero previews, zero applications."]),
("slide", 15, [
 "Previews must die. Every preview has an expiry. The janitor removes the folder from Git, and Argo CD removes the namespace. And cleanup is also a Git operation, so it's recorded."]),
("slide", 16, [
 "One more cost. Environments are not free. The checkout team has one C P U quota, and some is already used. A personal environment takes two hundred millicores. Each preview, a hundred. Ten open pull requests are ten previews, and that's a whole C P U of limits. So every environment has a quota, and you need to plan for capacity."]),
("lab", 13, [
 "Finally, record the capability, and clean everything up."],
 ["Developer control reaches three of four. And the record notes personal namespaces plus per folder previews.",
  "Then remove the application set, the staging application, and the personal environment. No preview or personal environments left, and the checkout namespace is back to just cart A P I."]),
("slide", 17, [
 "The inventory moves again. Developer control is three of four, and the cluster snapshot records how developers try changes."]),
("slide", 18, [
 "Honest limits. A folder, not a pull request. The course has no Git host, and real previews react to pull requests. No data. A preview has no database of its own. And the timings are laptop timings."]),
("slide", 19, [
 "Quiz. What does the inner loop answer that the outer loop does not? Does my code work, right now? Answer b."]),
("slide", 20, [
 "That's Module nine. A personal environment in one command, previews that appear and disappear, and the discipline that keeps them from piling up.",
 "In Module ten we replace the scripts with something developers can discover. A C L I and an A P I. See you there.",
 "Let me recap. We measured the slow way to test a change, through Git and staging. Then Priya got a personal environment in about two seconds. Previews appear for a pull request and disappear when it's done. And we added the unglamorous controls, boundaries, expiry and capacity, because environments that never die pile up and cost money. Fast feedback is a platform feature, as long as someone owns cleaning up."]),
]

# lab -> list of paragraph indexes (or literal strings) spoken after each command block
MAP = {4:[[0],[1]], 6:[[0],[1,2],[3]]}
