SEQ = [
("slide", 1, [
 "Welcome to Module eight. Last module ended with a person running a deploy script. Today we replace that person. We'll use GitOps, with Argo CD, and then progressive delivery, with Argo Rollouts, so that measurement decides what reaches customers.",
 "Two plain definitions first. GitOps means Git is the source of truth for what should be running, and a controller inside the cluster keeps making reality match it. Progressive delivery means a new version reaches a small slice of traffic first, a check decides if it's healthy, and only then does it continue. And remember what I said in Module one. GitOps changes who applies the YAML, not who writes it. Today we build exactly that."]),
("slide", 2, [
 "Thursday morning. Priya's team asks Marco three questions. Who deployed this version? What exactly is running right now? And how do we undo it?",
 "With a script on someone's laptop, the honest answer to all three is, it depends who you ask. We want the answer to be, look in Git."]),
("slide", 3, [
 "The plan. Install Argo CD and Argo Rollouts with Helm. Make a Git repository the source of truth for the cluster. Break the cluster by hand and watch Git win. Release by commit, and roll back by revert. And then release gradually, with an automatic check that stops a faulty release by itself."]),
("slide", 4, [
 "The key idea. Push versus pull. In Module seven's model, a script or pipeline holds cluster credentials and pushes the change in. The credentials live outside the cluster, and nothing notices drift later.",
 "In GitOps, it's pull. A controller inside the cluster watches Git, and pulls the change in. The credentials stay inside, and drift is corrected continuously."]),
("slide", 5, [
 "What gets installed. A repo server reads Git. The application controller compares what Git says with what the cluster has. And it applies the difference. We install it with Helm four, the same tool as Module four, pinned."]),
("lab", 1, [
 "First, check what the earlier modules left behind. The registry, the checkout deployments, the quota, and git."],
 ["Registry answers. Cart A P I and cart D B running. Some C P U quota headroom, which matters later. And git installed.",
  "New folder."]),
("lab", 2, [
 "Install Argo CD with Helm four, from its O C I chart, pinned to a version. I turn off the parts we don't need, and set the check interval to fifteen seconds, so the lab doesn't take forever."],
 ["Deployed, revision one.",
  "Now the pods. An application controller, a repo server, the A P I server, redis, and an application set controller. All running within a few seconds, and one completed job, which is a one time secret setup."]),
("slide", 6, [
 "That's two controllers, a few seconds apart. Argo CD reads Git, applies what it finds, and reports synced or out of sync. Argo Rollouts adds a Rollout resource that releases gradually. Both are just Deployments in the cluster. Nothing magic."]),
("lab", 3, [
 "Now Argo Rollouts, also with Helm."],
 ["Deployed.",
  "Two controller pods, and four new resource types. Rollouts, analysis runs, analysis templates, and cluster analysis templates. We'll use the first and the third."]),
("slide", 7, [
 "Now the repository. Desired state lives in Git. A shared bare repository, with an apps folder, and a kustomization with one line that names the image digest, plus a deployment and a service.",
 "A real company hosts this on GitHub, GitLab or Gitea. The lab serves it with git daemon, read only. Argo CD only needs to read. A compromised cluster can't rewrite history."]),
("lab", 4, [
 "Create the repository. A bare one, to act as the server, and a working copy with a first commit."],
 ["Two lines, both the same hash. The repository has its first commit.",
  "Now serve it, read only, over git protocol on port ninety four eighteen.",
  "And the cluster has to reach it. The cluster reaches this machine through the Docker network's gateway, so I make a service and an endpoint for it. And from inside, ls remote works."]),
("slide", 8, [
 "Next, three versions of the service. V one, the first release. V two, a visible change. And v three, which passes its health checks, but its eta page is broken.",
 "Module seven's lesson again. We deploy a digest, never a tag. And v three is the interesting one. It starts, it answers its home page, and only the analysis will find the fault."]),
("lab", 5, [
 "A build script, and then build all three. The third with a flag that breaks it."],
 ["The script, then three builds.",
  "Three versions, three digests, all in the registry. V one, v two, and v three."]),
("lab", 6, [
 "Now describe what should run, in Git. A service account, a deployment, a service, and a kustomization naming the v one digest."],
 ["Two commits now. Run eta A P I v one, on top of the start."]),
("slide", 9, [
 "Now tell Argo CD to watch it. An application. Source, our repo and the path. Destination, the checkout namespace. And a sync policy.",
 "Automated means nobody clicks sync. Prune means delete what was removed from Git. Self heal means undo changes made by hand. First sync took about ten seconds from the application's creation."]),
("lab", 7, [
 "I create two things. A project, which defines a boundary, and the application itself."],
 ["Synced and healthy after ten seconds. Two ready replicas, and the exact digest from Git, v one.",
  "Now the boundary. A sneaky application that tries to deploy into the payments namespace."],
 ["Refused. The message says the destination does not match any of the allowed destinations."]),
("slide", 10, [
 "That's the boundary. The checkout project can deploy only into the checkout namespace. An application aimed at payments is refused, not just warned about. It's the same idea as Module three's guardrails, applied to the delivery tool itself."]),
("lab", 8, [
 "Now make a mess. First, someone scales the deployment to five by hand. Then deletes the service. Let's see who wins."],
 ["Replicas back to two after about four hundred and fifty milliseconds. Argo CD put it back. The service came back after about eight seconds, and nobody ran anything. Compare that with Module four's OpenTofu, which noticed drift only when someone ran it."]),
("slide", 12, [
 "That's drift. Change it by hand, and Git wins. Scale to five, back to two in under a second. Delete the service, back after about eight seconds. The hurried kubectl edit at two in the morning gets undone."]),
("lab", 9, [
 "Release and rollback, both as Git operations. A tiny release script, which points the config repo at a version's digest, commits and pushes."],
 ["Script done. Now release version two.",
  "Pushed, the commit hash, and Argo CD applied that exact commit. The image is now v two's digest, and the history shows the release on top.",
  "Rollback is a git revert. A new commit that undoes the last one."],
 ["Argo CD applied the revert. The image is v one again, and the history is honest. Start, v one, release v two, revert of release v two. No which version was running guesswork."]),
("slide", 13, [
 "On the slide, release is edit one line, commit, push. Rollback is git revert, a new commit. History stays honest. And that answers Marco's three questions. Who deployed? The commit. What's running? Look at Git. How to undo? Revert."]),
("slide", 11, [
 "But a release that goes all at once is still risky. Argo Rollouts gives us a Rollout, which looks like a deployment but replaces pods in steps, and measures between steps."]),
("slide", 14, [
 "The design. Send the new version to a few pods. Run the analysis. If it passes, continue. If it fails, abort. The analysis is a small job that calls the service and checks the answer."]),
("lab", 10, [
 "I replace the deployment with a rollout, plus an analysis template. The template calls the service's eta endpoint, and succeeds only if the answer is correct."],
 ["Argo CD applied it. There's a rollout, with two desired, and the analysis template, eta endpoint."]),
("lab", 11, [
 "Release the good version, gradually. Version two, as a canary."],
 ["Look at the timeline. Step zero, progressing. Four seconds later, step one, a few pods get the new version and the analysis runs. Thirty one seconds, step two. Thirty three seconds, healthy, step three. The analysis run was successful. It promoted itself in about thirty three seconds, with no human at the keyboard."]),
("slide", 15, [
 "That's the good release finishing. Step one sends version two to the first pods. The analysis runs and passes. It promotes in about thirty three seconds."]),
("lab", 12, [
 "Now the real test. Release version three, the one with a hidden fault."],
 ["Progressing, step zero. Step one after two seconds. And after about eight seconds, degraded. The analysis run failed, and the rollout aborted. And the application shows synced, degraded.",
  "And what do customers see? Version two. The old version never went away, so customers never saw the broken one."]),
("slide", 16, [
 "That's the faulty release stopping itself. Version three passed its readiness probe and its home page. Only the analysis found the fault. After about eight seconds, the rollout aborted, and customers still saw version two."]),
("lab", 13, [
 "The aborted state is safe, but Git still says version three. So fix it where it was made. Revert the bad release in Git."],
 ["Argo CD applied the revert, the rollout is healthy, and the application is synced and healthy. And the history tells the story. Release v two, release v three with the hidden fault, and the revert of it."]),
("slide", 17, [
 "Recovery means fixing it in Git. The aborted state is stable and safe, but Git still says version three. A git revert makes Git tell the truth again, and the application returns to healthy."]),
("lab", 14, [
 "Finally, record the capability and clean up."],
 ["Integration and delivery goes to three of three. Build, store and now deliver. And the record names the tools and versions.",
  "Then I remove the application, with a finalizer so the cluster resources go with it, stop the git server, and check checkout."]),
("slide", 18, [
 "The delivery chain is complete. Integration and delivery is three of three. Commit, build, test, store, deliver, and verify, with nobody running a script."]),
("slide", 19, [
 "Honest limits. One cluster, one repository. Real platforms promote through staging to production, often with an ApplicationSet. And no secrets. Nothing in this repository is sensitive, and real configuration repositories need a plan for secrets."]),
("slide", 20, [
 "Quiz. Why does Argo CD pull from Git instead of C I pushing to the cluster? Because credentials stay inside the cluster, and drift is corrected continuously. Answer b."]),
("slide", 21, [
 "That's Module eight. Git is the source of truth, releases and rollbacks are commits, and a faulty release stops itself.",
 "In Module nine we give Priya a safe place to try a change before it reaches Git. See you there.",
 "Let me recap. We replaced the person running a script with a controller that pulls from Git. We broke the cluster by hand and watched Git win. A release is now a commit, and a rollback is a revert, with an honest history. And we released gradually, with an automatic check that stopped a faulty version by itself. The big idea is that nobody needs cluster credentials to deploy, and the answer to who deployed this, and what is running, is always in Git."]),
]

# lab -> list of paragraph indexes (or literal strings) spoken after each command block
MAP = {7:[[0,1],[2]], 9:[[0],[1,2],[3]]}
