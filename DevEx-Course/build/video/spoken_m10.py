SEQ = [
("slide", 1, [
 "Welcome to Module ten. We now have a database A P I, a preview script, a pipeline, GitOps. Lots of ways to ask the platform for things. Today we give them one discoverable front door. An A P I, and a command line on top of it. A C L I is just a command line tool, like kubectl. Ours is called f b, for Fastbite."]),
("slide", 2, [
 "Monday morning. Priya can get a database with seven lines of YAML, and an environment with a script. Two different things, with two different ways of asking, and she has to remember both.",
 "Marco's question is, what would it take for a developer to discover everything the platform offers, without reading a wiki?"]),
("slide", 3, [
 "The plan. Discover the platform's existing A P I with the cluster's own documentation. Design a second A P I, for personal environments. Find a security gap in it, the kind a role can't see, and close it with a rule. Write a small command line, named f b, on top. And change the A P I without breaking anyone."]),
("slide", 4, [
 "The idea. One A P I, several doors. A portal, a C L I, kubectl, and other tools, all talking to the same platform A P I. The A P I holds the rules, the schema, the permissions, the policy. The doors only make it friendlier. And a door has no power of its own."]),
("lab", 1, [
 "Start by asking the cluster what it can do. The functions from Module four are healthy, and then discovery. List the A P I group, and explain a field."],
 ["Both functions healthy. The platform dot fastbite dot I O group lists the Database kind. And kubectl explain documents it. A newcomer can find out what the platform offers without asking anyone.",
  "New folder."]),
("slide", 5, [
 "That's discoverability. The Database A P I from Module four is a real Kubernetes resource, so the cluster can list and document it. A newcomer can find out what's possible with two commands."]),
("slide", 6, [
 "Now we design a second A P I. Environments. Two fields. An owner, required, which looks like a username. And a size, small or medium, with a default. The limits are in the schema, a pattern for owner, and a fixed list for size."]),
("lab", 2, [
 "The schema, as a resource definition. About forty lines."],
 ["Forty two lines. Owner required, size an enum."]),
("slide", 7, [
 "And what an environment contains. A namespace, with restricted pod security. A quota sized by the size field. And a role binding for the owner. One object, and Crossplane builds the three."]),
("lab", 3, [
 "The composition, what an environment contains, and the permissions Crossplane needs to build it."],
 ["Seventy four lines for the composition, seventeen for the permissions."]),
("lab", 4, [
 "Install the A P I. Apply all three files, wait for the definition to be established."],
 ["Installed. And look, the platform group now lists two kinds, Database, and Environment.",
  "Now Marco creates an environment for himself. Two lines of spec. Owner marco."],
 ["Created, and ready after three seconds. Synced, ready, responsive. And a namespace exists with the owner label. One object, three results. A namespace, a quota and a role binding, kept in line by Crossplane."]),
("slide", 8, [
 "That's one object, three results. Ready about three seconds after the request. And Crossplane keeps them in line. If someone deletes the quota, it comes back."]),
("lab", 5, [
 "Now we open it to developers. A role that lets people in the checkout team create, list and delete environments. Then let's try some things as Priya."],
 ["The role is created.",
  "Priya creates her own. Accepted. Priya creates one for Sam. Accepted. Priya deletes Marco's. Accepted. Read that again. Every one of those worked."]),
("slide", 9, [
 "This is the lesson of the module. Accepted is not correct. A role says what, not whose.",
 "Every request was a valid object, from someone allowed to create and delete environments. The role can't say, only your own. Role based access can't see whose environment it is."]),
("slide", 10, [
 "The fix is a rule about identity. A validating admission policy. A rule the A P I server runs on every request. It says, the spec dot owner must equal the caller's user name, and the name must be dev dash that owner.",
 "It's checked for developers only, members of a team group. Controllers and admins are not affected."]),
("lab", 6, [
 "I write the policy and its binding. Then repeat the same three requests."],
 ["The policy is created.",
  "Same requests, different result. Priya creating one for Sam, denied. You can only manage your own environment, owner must be your own username. Priya deleting Marco's, denied, same message. Priya re applying her own, unchanged, fine. And the platform admin is not affected. Refused, with a reason Priya can read."]),
("slide", 11, [
 "The same requests, now refused. And with a reason. Her own environment still works, and so does the admin. A role can't do this. Policy can."]),
("lab", 7, [
 "Schema checks next. Three bad requests. A size that doesn't exist, an owner with an exclamation mark, and no owner at all."],
 ["All three refused, before any policy or controller runs. Unsupported value. Doesn't match the pattern. Required value. The messages are accurate, but they're written for Kubernetes people. That's what the command line will improve."]),
("slide", 12, [
 "Bad requests never get in. The schema refuses all three. The messages are accurate, but they are written for Kubernetes people, not for Priya."]),
("slide", 13, [
 "So, a command line. A friendlier door, with no power of its own. Use nouns and verbs, the A P I's own words. Help on every level. Errors that say what went wrong and what to do next. And it just calls the same A P I, with the same identity, so every rule still applies."]),
("lab", 8, [
 "I write the command line. About a hundred lines of Python, named f b."],
 ["A hundred and six lines.",
  "Help. Usage, f b, with commands. A command line with a help page, which is the first thing a newcomer will try."]),
("lab", 9, [
 "Use it as Priya. First, who am I. Then create an environment, and list them."],
 ["Priya, in the checkout team's group. Create, ready, namespace dev priya, small, try kubectl get pods. Took zero seconds, the lab clock counts whole seconds. And list, a clean table, with Marco's and Priya's.",
  "Now break it. A size that doesn't exist."],
 ["Look at those messages. For a bad size, usage, and an error that lists the valid choices. For somebody else's environment, error, that environment belongs to someone else, and a hint, see yours with f b env list. For one that doesn't exist, error, not found, and a hint. Errors say what went wrong. Hints say what to do next."]),
("slide", 14, [
 "Priya's day with one command. Who am I, create, list. Environment ready in under a second, and the same tool asks for databases."]),
("slide", 15, [
 "And failures that say what to do. Error says what went wrong. Hint says what to do next. Exit codes are two for a usage mistake, one for a refused request."]),
("lab", 10, [
 "Now make it scriptable. A table for people, and J S O N for programs, with the exit code deciding the next step."],
 ["A table of two environments. A count, two environments, two ready. And the script knows it failed with exit one.",
  "And the same A P I serves databases too. I delete the loyalty database the same way."]),
("slide", 16, [
 "Tables for people, J S O N for programs. The dash o json flag gives a script data instead of text to parse. And the exit code decides the if, so the script knows the delete failed."]),
("slide", 17, [
 "How do you change the A P I without breaking anyone? Safe changes. Add an optional field with a default. Add a new value to an enum. Breaking changes. Rename or remove a field, or make an optional field required. Version the A P I when you must, and give people time to move."]),
("lab", 11, [
 "Let's do a safe change. Add an optional field, time to live in hours, with a default, to a running A P I."],
 ["Before, the field doesn't exist on Priya's existing environment. After the change, existing environments keep working, nobody changes a thing, and new ones can use the field. That's a safe change."]),
("lab", 12, [
 "Finally, record the capability, and clean up."],
 ["Developer control reaches four of four. Golden paths, portal, command line, and environments.",
  "Then delete the environments, and they go."]),
("slide", 18, [
 "The inventory moves again. Developer control is four of four. Golden paths, portal, C L I and A P I, and developer environments. The developer facing half of the platform is complete."]),
("slide", 19, [
 "Honest limits. The identity is simulated. F B user stands in for logging in, and a real C L I reads it from a login. No versioned A P I yet. And the policy checks the name, but real ownership needs a real identity provider."]),
("slide", 20, [
 "Quiz. Priya may create environments. Why could she also delete Marco's? A role says what, not whose. Answer b."]),
("slide", 21, [
 "That's Module ten. A discoverable A P I, a policy that closes a gap a role couldn't see, and a command line that makes the whole thing friendly.",
 "In Module eleven, we let the platform see what's happening inside it. Observability. See you there.",
 "Let me recap. The platform now has one front door, an A P I, and anything friendlier sits on top of it, whether that's kubectl, a portal or our f b tool. A developer can discover what's possible without reading a wiki. We found a gap a role couldn't see, that Priya could delete Marco's environment, and closed it with a policy. And we changed the A P I without breaking anyone who already used it. Design the A P I carefully, because everything else depends on it."]),
]

# lab -> list of paragraph indexes (or literal strings) spoken after each command block
MAP = {4:[[0,1],[2]], 9:[[0,1],[2]]}
