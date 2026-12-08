SEQ = [
("slide", 1, [
 "Welcome to Module four. Today we answer a very ordinary request. We need a database.",
 "And we're going to build it twice, on the same cluster, two different ways, so you can see the difference. First as infrastructure as code. That means describing infrastructure in files, instead of clicking or typing commands one by one. Then as a platform A P I, where a developer just asks for a database and gets one.",
 "Why does this matter? In Module one Priya lost days to tickets. A database is a classic ticket. By the end of this module you'll know two ways a platform team turns that ticket into something a developer can do alone, and when to pick which."]),
("slide", 2, [
 "Friday morning. Priya, on the checkout team, needs PostgreSQL for the cart service. Today that means a ticket, a wait, and a platform engineer's afternoon.",
 "Marco will build it twice, and let you see the difference. First as code he runs. Then as an A P I that Priya calls herself."]),
("slide", 3, [
 "Here's the plan. Define a database with OpenTofu. Init, plan, apply, destroy. Watch drift go undetected until someone runs the tool. Drift just means reality no longer matches what the files say. Then install Crossplane and publish a Database A P I. Let Priya self serve it, and then break it on purpose. And test the guardrails, schema and quota."]),
("slide", 4, [
 "First, what does a database really mean? It's not one thing. It's a password, a secret, a deployment with non root settings, limits and a probe, a service, and then a ready database. Several objects that must agree.",
 "And every one of them must follow the cluster's rules from Module three. Restricted pod security, quota, labels. That's a lot to get right every time."]),
("slide", 5, [
 "Way one. Infrastructure as code. You declare the end state in files, and the tool works out the steps.",
 "A few words you need. OpenTofu is an open source tool in the Terraform family, so if you've used Terraform it will feel familiar. Providers are plug ins that talk to an A P I. Here, kubernetes version three point six, and random three point nine, pinned exactly. State is the tool's memory of what it created. Plan shows the change before it happens. Apply does it."]),
("lab", 1, [
 "Let's start. I check where we are, and make a folder for this module."],
 ["The architecture lab is there, and data is still marked planned in the inventory. Four of fourteen capabilities built. That's about to change.",
  "New folder."]),
("lab", 2, [
 "Way one needs a tool. I install OpenTofu, pinned to one point thirteen point eleven. It's one binary, downloaded, unzipped, and put on the path."],
 ["OpenTofu one point thirteen point eleven. That's it. No installer, no daemon."]),
("lab", 3, [
 "Now describe the database as code. One file, main dot t f. A hundred and seventy seven lines. I'll show it typing but you don't need to read it all. Just see the shape. A random password, a secret, a deployment, and a service."],
 ["A hundred and seventy seven lines of definition, and a three line inputs file. The name, the namespace, and the size. The safe defaults are in the definition. Non root, dropped capabilities, limits, a readiness probe.",
  "Now tofu init."],
 ["Init downloaded both providers and wrote a lock file of checksums. Commit that lock file. It's how everyone gets the exact same provider versions."]),
("slide", 6, [
 "That's the shape. One file, a hundred and seventy seven lines, written once. And three lines of inputs. The definition holds the safe defaults, so the person using it can't forget them."]),
("lab", 4, [
 "Now plan, and save the plan to a file."],
 ["Four things to add, none to change, none to destroy. And look at the passwords. They show as sensitive value in the plan. Hold that thought.",
  "Now apply exactly that saved plan."],
 ["Four added. And because I applied the saved plan, it did exactly what was reviewed, nothing more.",
  "Does it actually work? The deployment is ready, the service exists, and the database answers. PostgreSQL eighteen point seven. A real database, from one file."]),
("slide", 7, [
 "Plan first, then apply. Four to add. Apply complete, four added. And a real PostgreSQL answering.",
 "A saved plan means apply does exactly what was reviewed. But one warning. Passwords show as sensitive value in the plan, yet they sit in plain text in the state file. Protect the state. Real teams use a shared, locked, backed up state backend."]),
("lab", 5, [
 "Now drift. What happens when reality changes behind the tool's back? I delete the database's service by hand, wait twenty seconds, and check."],
 ["Gone. Twenty seconds later, still not found. Nothing repaired it.",
  "Now ask the tool. Tofu plan with the detailed exit code. It sees one resource to add, and exits with code two, which means changes pending. That exit code is something you could use in a scheduled check.",
  "And repair is one apply. If someone notices."]),
("slide", 8, [
 "That's the drift finding. Someone deleted the service, and the tool did nothing, because it only looks when you run it. Exit code two means changes pending, usable in a scheduled check. And repair is one apply, if someone notices."]),
("lab", 6, [
 "Let's clean up. I list the state, destroy, and check what's left."],
 ["Four resources in the state, destroyed, and nothing left in checkout. Clean."]),
("slide", 9, [
 "So where does infrastructure as code stop being enough? Its strengths are real. Excellent plan review, a huge provider ecosystem, familiar to ops teams.",
 "But for self service, the developer needs the tool, state access and credentials. Or files a ticket for a platform engineer. And there's no continuous repair. Marco's question was, can Priya just ask for a database?"]),
("slide", 10, [
 "Way two. Crossplane, a control plane for your own A P I. A developer applies a Database. Crossplane reconciles it. Reconciling means a controller keeps comparing what you asked for with what actually exists, and fixes any difference. It's the same loop Kubernetes itself runs all day. A composition builds the objects. And it's ready, and kept ready.",
 "You define new Kubernetes resource kinds, here, Database. They work with kubectl, role based access and GitOps like any other."]),
("lab", 7, [
 "Install Crossplane with Helm four, pinned to two point five point zero."],
 ["Installed. The Crossplane pods are running in their own namespace. Roughly twenty lines of output, mostly Helm telling us about itself."]),
("lab", 8, [
 "Crossplane version two builds databases with functions. A function renders the objects, and another marks readiness. I install both, pinned."],
 ["Both functions installed and healthy. Go templating zero point nine point two, auto ready zero point six point zero.",
  "And now, least privilege applies to the platform too. Crossplane may only create what we let it. So I give it a cluster role, labelled to aggregate into Crossplane's permissions, that adds deployments, services and secrets, and nothing else."]),
("slide", 11, [
 "That's functions and only the permissions they need. Compositions in version two are pipelines of functions. And Crossplane can only create what you allow. Least privilege applies to the platform itself."]),
("lab", 9, [
 "Now define the platform A P I. Two files. The X R D, which is the schema developers see, and the composition, which is what a Database actually contains."],
 ["Thirty six lines for the schema, a hundred and sixteen for the composition. Apply them.",
  "The resource definition is established, and there's a new kind. Database, in platform dot fastbite dot I O, version one alpha one, namespaced.",
  "And kubectl explain documents it for free. Spec, size, with the allowed values."]),
("slide", 12, [
 "The X R D, short for composite resource definition, is the schema developers see. Kind Database, namespaced, with size as an enum, small or medium. That enum is guardrail layer one. An invalid size never reaches the composition.",
 "Namespaced scope, new in version two, means a team's databases live in the team's namespace, under the team's quota and role based access."]),
("slide", 13, [
 "And the composition is what a database contains. Render with go templating, then auto ready. A hundred and sixteen lines, the same four objects as way one.",
 "The password is derived from the resource's unique I D, so it's stable across reconciles. I want to flag that for later. Derived passwords are convenient, but we'll see in Module twelve why that's a weakness. Readiness is computed from the deployment's available replicas."]),
("lab", 10, [
 "Self service. First, I extend the developer role so developers can create databases in their own namespace."],
 ["Priya can create databases in checkout, yes. In payments, no. And she can still create deployments in checkout. Role based access from Module three is still in charge.",
  "Now Priya asks for a database. Seven lines. Name, namespace, size small."],
 ["Created, and ready after seven seconds. Synced true, ready true, responsive true.",
  "And what did that seven lines produce? A deployment, a service, a secret, all labelled, and a PostgreSQL that answers. Current user app, version eighteen point seven."]),
("slide", 14, [
 "That's Priya self serving. Seven lines of YAML. She can create databases in checkout, not in payments. And in seven seconds it's ready. No ticket, no tool install, no state file."]),
("lab", 11, [
 "Now the contrast with way one. I delete cart D B's service, and time how long until it comes back."],
 ["Recreated after zero seconds. Nobody ran anything. Crossplane saw the difference and fixed it before I could even measure."]),
("slide", 15, [
 "That's the contrast. With OpenTofu, the service was deleted, and twenty seconds later, not found. With Crossplane, recreated after zero seconds, and nobody ran anything.",
 "Continuous reconciliation repairs drift by itself. But there's a price. It also repairs changes you wanted to keep. So change the Database, not the children."]),
("lab", 12, [
 "Now the guardrails on the new A P I. First, an invalid size. Huge."],
 ["Rejected at the schema. Unsupported value huge, supported values small, medium. That's layer one.",
  "Layer two. A valid size that doesn't fit. A medium database."],
 ["It's accepted, but never becomes ready. The condition times out. And the event names the exact limit. Exceeded quota, checkout quota. A valid size can still not fit, and the Module three quota stopped the pod.",
  "Priya deletes it, and nothing else is harmed. Cart A P I and cart D B are still fine."]),
("slide", 16, [
 "Two layers stop a bad request. Layer one is the schema. Layer two is the quota. A valid size can still not fit, and the database stays not ready, with an event that names the exact limit."]),
("lab", 13, [
 "Finally, record what we built, and compare the two ways."],
 ["The resource plane goes to three of four. And a config map records the data service.",
  "And the comparison. Developer written lines, three, plus must ask a platform engineer, against seven, self service. Platform written, a hundred and seventy seven, against a hundred and fifty two. Repairs drift, no against yes. And reviewed change preview, yes for OpenTofu, none built in for Crossplane."]),
("slide", 17, [
 "The decision. Neither way wins on everything. OpenTofu has an excellent plan, and it's familiar. Crossplane gives self service and continuous repair, but no built in plan. For an internal platform where developers must ask for databases themselves, Crossplane fits. For cloud infrastructure that a platform team reviews, OpenTofu is great. Many teams use both."]),
("slide", 18, [
 "Quiz. Someone deletes a resource managed by OpenTofu. When does it come back? After the next plan or apply. Answer b.",
 "A medium Database is accepted but never becomes ready. Why? The team quota has no room for its pod. Answer b."]),
("slide", 19, [
 "That's Module four. The same database, two ways, with real numbers. And the data capability is now built.",
 "In Module five we build the portal, where Priya can find all of this.",
 "Let's recap. We described a database as code with OpenTofu, and saw its strength, a very good plan before anything changes, and its weakness, that nobody repairs drift until someone runs it, and that every developer would need the tool. Then we published a Database A P I with Crossplane, where Priya asked in seven lines and got a database in seven seconds, repaired continuously, with guardrails at the schema and the quota. The lesson isn't a tool. It's that a platform team can offer a capability as something developers request, instead of a ticket they wait on."]),
]

# lab -> list of paragraph indexes (or literal strings) spoken after each command block
MAP = {3:[[0,1],[2]], 4:[[0,1],[2],[3]], 10:[[0,1],[2],[3]], 12:[[0,1],[2],[3]]}
