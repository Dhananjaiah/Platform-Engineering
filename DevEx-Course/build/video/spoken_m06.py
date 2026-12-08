SEQ = [
("slide", 1, [
 "Welcome to Module six. The goal is simple to say and hard to do. Make the safe way the easy way.",
 "Today we build a software template, and we write the one step that makes it actually work. A software template is a form in the developer portal that creates a new service with everything already set up. It's the plain script from Module one, grown up. Instead of running a script, a developer answers four questions, and the safe settings come along automatically."]),
("slide", 2, [
 "Tuesday morning. Priya's team needs a new service. Last time, a developer copied cart A P I's YAML and left out the security settings.",
 "Marco doesn't want a rule that says please copy carefully. Rules like that fail. He wants it to be impossible to get wrong. So he'll build the form."]),
("slide", 3, [
 "The plan. Understand golden paths, and what a template is made of. Write a skeleton with the Module one safe defaults baked in. Write the template, the form, the steps, the output. Write our own scaffolder action in TypeScript. And then try to break it, as a developer."]),
("slide", 4, [
 "A golden path is the paved road. An opinionated, supported way to do a common thing. It's the easiest route, so people choose it, and it has safe defaults they never have to know about.",
 "What it isn't. It's not a mandate. Remember the golden cage from Module one. If it's the only way, you've built a cage."]),
("slide", 5, [
 "A template has three parts. Parameters, which is the form. Steps, the actions that run in order. And output, links at the end.",
 "A template is itself a catalog entity, kind Template. And it copies a skeleton, which is ordinary files with placeholders."]),
("slide", 6, [
 "The skeleton is where the safe defaults live. A catalog entry, with the owner filled in, and an app YAML with a deployment, service, service account and config map.",
 "Non root. No privilege escalation. All capabilities dropped. Resource requests and limits. Readiness and liveness probes. A developer who generates a service gets all of that without knowing it exists."]),
("slide", 7, [
 "And there are optional pieces. A database folder, which asks for a database through the Module four A P I. A team folder, which creates the team's catalog entry.",
 "Each folder runs only when its if condition is true. Fewer questions means less to get wrong."]),
("lab", 1, [
 "Let's check what Module five left behind. Files, the team labelled deployments, and whether Priya can still create deployments."],
 ["Good. The catalog folder, the generator, the portal app, and the cluster's three services. Priya can deploy in checkout. We're set."]),
("lab", 2, [
 "Backstage ships an example template. Before writing ours, let's read it the way the scaffolder does. Kind, parameters, steps, output."],
 ["There they are. Kind Template. Parameters at line fourteen. Steps at thirty nine, with fetch template, publish to GitHub, register in the catalog, and a notification. And the output. We'll write ours in the same shape."]),
("lab", 3, [
 "Now the skeleton. Three folders. The main one with the catalog entry and the Kubernetes manifest. And two optional ones, for the database and the team."],
 ["Four files, and the manifest is sixty lines. It's the same safe defaults as Module one, but with placeholders for the name and team."]),
("slide", 8, [
 "Now the form. Four questions. A name, matching a pattern, letters, digits and dashes. A description. A team. And two yes or no questions, database and new team, both default no.",
 "Everything else is decided by the platform. And the rules are enforced by the server, not only by the web page. That matters, and we'll test it. The template's owner is the platform team, who answer for it."]),
("lab", 4, [
 "I write the template. Seventy four lines. A form, and four steps."],
 ["Seventy four lines. The form on top, the steps below."]),
("slide", 9, [
 "The steps. Fetch the service skeleton. Fetch the database skeleton, if asked. Fetch the team skeleton, if it's a new team. And a final step, publish folder.",
 "And that last step doesn't exist in Backstage. Normally you'd publish to GitHub. In our lab there's no Git host, so we write our own action."]),
("slide", 10, [
 "Here's the shape of a custom action in TypeScript. An I D, typed input and output, and a handler. Ours refuses to overwrite existing work, then copies the workspace. The type checker passed.",
 "On a real team, the same slot holds publish to GitHub, or your Git host."]),
("lab", 5, [
 "I write the action as a small back end module, and register it."],
 ["The dependency lines confirm the packages are there, and line nineteen registers our module with the back end."]),
("slide", 11, [
 "Then we register it all. Allow Template as a catalog kind. Add the template file as a location. One catch. The catalog only registers U R L locations from outside, never file paths. So we serve the generated files over a tiny local H T T P server."]),
("lab", 6, [
 "Let's wire it. A config that allows the catalog to read from our local git server on port eighty ninety nine."],
 ["Config written. Next, a small helper script that calls the Backstage A P I.",
  "Now start the local server for generated repos, and restart the portal.",
  "Ready after about twelve seconds. And now ask: is our template registered, and is our action there?"],
 ["Template fastbite service, owned by the platform team. And forty one actions registered, ours among them."]),
("slide", 12, [
 "Guardrails at the front door. Let's try to break the form. A bad name gets rejected. A missing required property gets rejected. Both exit with code two.",
 "And a script, a pipeline or an A I assistant gets the same checks as the web form, because the checks are on the server."]),
("lab", 7, [
 "Let's try. First a name with a space and an exclamation mark. Then a request missing the name entirely."],
 ["Rejected both times. The name doesn't match the pattern. And the form requires the property name. Exit code two both times, before any step ran."]),
("lab", 8, [
 "Now a good request. Order status A P I, for the checkout team. No database, no new team."],
 ["Look at the steps. Create the service files, two files written. Add the database request, skipped, because its condition was false. Add the team, skipped. Then publish.",
  "Two files in the new folder. And the generated catalog entry has the name filled in, and the owner is the checkout team."]),
("slide", 13, [
 "And look at the timing. A complete service in under a second. Name and team filled in everywhere, owner is team checkout. Compare that with the days that Module two's survey reported for new services.",
 "The timing is from the portal's request to finished, on this machine."]),
("lab", 9, [
 "Now deploy it as Priya, not as an admin. This matters, and you'll see why."],
 ["It comes up, one of one. But look at that last line, an event. Failed create, service account not found. The deployment tried to start a pod before its service account existed. In this run it retried and recovered, but it points at something real.",
  "The template creates a service account, and Priya's role has to allow it. So I give her that permission, only in her own namespace.",
  "Priya can create service accounts in checkout, and not in payments. Apply again, and everything is unchanged, rolled out, ready.",
  "And the service answers. The page, with the name and description from the form."]),
("slide", 14, [
 "That's the finding. The template and the role disagreed. The template makes a service account, and the role file from Module 3 never granted that. In this captured run the apply still went through, so all we saw was that event, but a cluster built from the file alone would reject it. An admin would never have seen it, because an admin can do everything. Test as the developer.",
 "The fix goes in the role file, in her namespace only. And timings vary from run to run."]),
("lab", 10, [
 "Now closing the gap from Module five. Remember the dangling owner? Let's create loyalty A P I, for a new team, so it writes the team file too."],
 ["Look at the steps now. The team step runs this time, and writes a team dot yaml. Two files, the service and its team.",
  "I register both. And watch. Before the team entry is registered, the check shows one dangling relation, same as before. Then I register the team file, and after, it's clean."]),
("slide", 15, [
 "Module five found the gap. This module fixed it at the source. When the form says new team, the template writes the team's entry too, so an ownerless service can't be created. A mistake possible by hand should be impossible by template."]),
("lab", 11, [
 "Last step. Record the golden path in the architecture, and clean up."],
 ["Recorded. Anyone, or any script, can see how services are meant to be created here.",
  "And the portal stops, the demo service is deleted so the checkout quota is free again, and only cart A P I is left."]),
("slide", 16, [
 "That's recorded in the cluster. The next step is a pipeline for every generated service, in Module seven."]),
("slide", 17, [
 "Honest limits. The publish step writes to a local folder, not a Git host. Registration is a manual step here, where a real Git provider triggers discovery. And there's no pipeline and no image build yet."]),
("slide", 18, [
 "Quiz. A developer's apply half worked. Deployment created, pods never start. Likely cause? A resource the template makes that the developer's role never granted. Answer b. Test as the developer."]),
("slide", 19, [
 "That's Module six. A template, a custom action, a form that can't be bypassed, and a gap fixed at the source.",
 "In Module seven we give every generated service its own pipeline. See you there.",
 "Let me recap in plain words. In Module one, Marco's golden path was a script. Here it became a form in the portal. A developer fills in a name and a team, and gets a complete, safe service, with its catalog entry, in under a second. We tested it as a developer, which showed that the template and the role file had to agree. And we closed the gap Module five found, so an ownerless service can't be created. The idea is unchanged from Module one: make the safe way the easy way. Only the front door got better."]),
]

# lab -> list of paragraph indexes (or literal strings) spoken after each command block
MAP = {6:[[0],[1],[2],[3]]}
