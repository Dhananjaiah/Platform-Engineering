SEQ = [
("slide", 1, [
 "Welcome to Module twelve. Security and policy. And the theme is one sentence. Test every answer from the side of the person it's meant to stop. In plain terms, don't just read a security setting and trust it. Log in as the developer and try to get around it."]),
("slide", 2, [
 "Wednesday morning. A customer's security team sends Fastbite ten questions. Can a developer escalate their own access? Can one team see another's data? Can an unapproved image run?",
 "Marco could answer yes, we have that. But in this module we don't answer from memory. We answer by trying, as Priya, to break it."]),
("slide", 3, [
 "The plan. Attack the platform as a developer, five ways. Find a secret that can be guessed. Fix it. Scan an image for known vulnerabilities, and turn the report into a decision. Write a policy that only approved images may run. And test network isolation inside a namespace, and be honest about what the test shows."]),
("slide", 4, [
 "Security is layers, and each layer catches something different. Identity and roles. Tenancy. Pod security. Admission policy. Network. Supply chain. No single layer is enough, and each layer's job is to catch what the one before it can't."]),
("lab", 1, [
 "Check what Module four left behind. The cart database, the namespaces and their pod security level, and any network policies."],
 ["The database is ready, and so are the services. Checkout and payments both enforce restricted pod security.",
  "New folder."]),
("slide", 5, [
 "Five things Priya should not be able to do. Read secrets in her own namespace. Look at another team's pods. Make herself an administrator. Run a privileged container. And open a shell in a running pod."]),
("lab", 2, [
 "Let's try. All five, as Priya."],
 ["Five refusals. One, read secrets, forbidden. Two, another team's pods, forbidden. Three, make herself an administrator, cluster role bindings, forbidden. Four, a privileged container, refused by pod security, restricted. And five, a shell in a running pod, refused. Three layers did that. Roles, tenancy, and pod security."]),
("slide", 6, [
 "Five refusals, from three layers. That feels good, and that's the danger. Now let's look for what we haven't tested."]),
("lab", 3, [
 "The weak spot. Priya can't read the database secret. Let me confirm. Can she get secrets? No. And she's refused the secret itself."],
 ["No, and forbidden.",
  "But she can read her own Database object. That's the thing she's allowed to create. And it has a unique I D.",
  "Now remember from Module four. The composition made the password from that unique I D. Priya can compute it. And now compare with the real secret."],
 ["Worked out by Priya, and the real secret. Identical. Role based access said no, and it did not matter. The password was derived from public data. This was Module four's own flaw, and I flagged it back then. A secret computed from public data is not secret."]),
("slide", 7, [
 "That's the weak spot. She can't read the secret. But she can read her own database object and its unique I D, and Module four made the password from that I D. The recipe is readable by anyone who can read the composition."]),
("slide", 8, [
 "Worked out by Priya, and the real secret, identical. A secret computed from public data is not secret. Test from the attacker's side."]),
("slide", 9, [
 "The fix. Random, and kept once chosen. If the database already has a stored password, keep it. If not, make twenty four random characters.",
 "And a subtle trap. The database sets its password at first start, so a new random value on each run would lock everyone out. So it's random once, and then stable."]),
("lab", 4, [
 "I change the composition. A small patch to the template. The old line that derives the password, and the new lines that keep an existing one, or make a random one."],
 ["That's the difference. The derived password line is gone, and the new logic keeps what exists, or generates a random value.",
  "Apply it, and create a new database, so it gets a random password.",
  "And now repeat Priya's computation against the new one. What she works out doesn't match the real password. The existing databases keep their old derived passwords, though. That's a limit I'll list at the end."]),
("slide", 10, [
 "Next, the supply chain. Images age. A scanner compares what's inside an image with known vulnerabilities. New ones appear in old software. The golden path base image shows one critical, thirteen high, and two medium findings with a fix. The database image, twenty eight high. Only findings that have a fix are counted."]),
("lab", 5, [
 "Let's scan the golden path base image. I save it to a file, and run a scanner called grype."],
 ["First, get the scanner. It runs as a container, so there is nothing to install. I pull the two images, and make a short command called grype.",
  "One critical, thirteen high, two medium, with a fix available.",
  "Now turn the report into a decision. The packages with a critical or high fix. Zlib, busybox, libcrypto. Eight fixes across six packages, each with the version that fixes it.",
  "And a gate. Fail on high, exit code two. A gate turns findings into a pipeline that stops."]),
("slide", 11, [
 "A report becomes a decision. Eight critical or high fixes, in six packages. And a gate, with fail on high, exits with two. But, careful. Too strict and every build fails, so people bypass it. Too loose and it means nothing. Choose a threshold you'll actually enforce, and tighten over time."]),
("slide", 12, [
 "Now policy as code. Only approved images, with a pinned version. Rule one, from our registry, or from the nginx repository, or postgres. Rule two, a version tag or digest, never latest. It applies to deployments and pods, in every namespace with a team label.",
 "A source says who built it. A pinned version says which build."]),
("lab", 6, [
 "I write the policy, a validating admission policy, and its binding."],
 ["Created.",
  "Now four images, as Priya. Nginx latest, refused, not from an approved source. An image from some stranger called evil slash miner, refused. The right nginx image but with no version, refused, needs a version tag or digest. And the right image, pinned, accepted. Refused with a reason she can read, and the approved, pinned image is accepted.",
  "Then I restart the database, to prove the policy doesn't break the platform's own images."]),
("slide", 13, [
 "Four images, as Priya. Refused, refused, refused, accepted. With clear reasons. Test it from her side, not from the policy file."]),
("slide", 14, [
 "Now network. Inside a namespace, every pod can reach every pod. Module three's default deny is meant to keep other teams out, if the network plugin enforces it. But a compromised workload in the same team could reach the database.",
 "So we write a network policy on cart D B. Allow only pods labelled cart A P I, on port five four three two."]),
("lab", 7, [
 "I start a probe pod, which isn't cart A P I, and try to reach the database."],
 ["Probe created.",
  "Reached. As expected, before any policy.",
  "Now apply the policy, allow only cart A P I on five four three two.",
  "And test again. Reached. The probe still got through. The policy was accepted, and the traffic still flowed.",
  "That's the same lesson as Module three. In this build environment, the network plugin doesn't enforce policy. So I delete the policy, rather than leave a rule that looks like protection and isn't."]),
("slide", 15, [
 "Accepted is not enforced. Before the policy, the probe reached the database. After, it still did. In this environment the network plugin can't enforce it. On a cluster with an enforcing plugin, this test is how you'd prove it works. And a test that can't fail is the real risk."]),
("slide", 16, [
 "So here's what each layer stopped. Secrets, escalation, shells, roles. Other teams, tenancy. Privileged pods, pod security. Unapproved images, admission policy. The derived password, fixed in the recipe. And the network isolation inside the team, not proven here."]),
("lab", 8, [
 "Finally, record the capability, and clean up the scan files."],
 ["Security reaches two of two. The new recipe and the image policy stay installed, and later modules use them.",
  "And the scan files removed."]),
("slide", 17, [
 "The inventory moves again. Security reaches two of two. The new recipe and the image policy stay installed. The next step is for the platform to be treated as a product."]),
("slide", 18, [
 "Honest limits. This is not a secret manager. Passwords still live in Kubernetes secrets, with no rotation. Existing databases keep their old derived passwords. The network policy isn't enforced here. And there are no image signature checks yet."]),
("slide", 19, [
 "Quiz. Priya can't read the database secret, yet she can work out its password. Why? Because the password was computed from information she may read. That's answer b, not a bug in role based access."]),
("slide", 20, [
 "That's Module twelve. Five attacks, a real weakness found and fixed, an image policy, and an honest gap on network enforcement.",
 "In Module thirteen we run the platform as a product. Users, feedback, roadmap, and the numbers that tell you it works. See you there.",
 "Let me recap. We attacked the platform as a developer, five ways, instead of reading settings and hoping. We found a real weakness, a database password that could be worked out from public data, and fixed it with a random one. We turned an image scan into a decision, wrote a policy that only approved images may run, and tested network isolation, and we said honestly what that test could not prove. Security work is mostly this loop. Try to break it as the person it's meant to stop, then fix what you find."]),
]

# lab -> list of paragraph indexes (or literal strings) spoken after each command block
MAP = {3:[[0],[1,2],[3]], 4:[[0,1],["Applied. The composition is updated, and a brand new database, ledger D B, is created and ready."],[2,"And the database accepts the real password."],["Now I wait seventy seconds, long enough for Crossplane to reconcile, to check that the password stays put. It does. It is the same value as before, so a reconcile does not change it. And the first database, cart D B, was not touched."],["And I clean up. Ledger D B is deleted, and cart D B is still there."]]}
