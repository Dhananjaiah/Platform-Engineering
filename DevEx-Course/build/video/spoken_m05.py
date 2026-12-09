SEQ = [
("slide", 1, [
 "Welcome to Module five. Today we build the front door. A developer portal, with Backstage. A developer portal is a website where developers can find every service the company runs, who owns it, how it connects to other things, and where its docs are. Backstage is an open source project that started at Spotify, and it's the most widely used way to build one.",
 "And we'll start where every portal should start, with a question somebody asked in Slack."]),
("slide", 2, [
 "Monday morning. Three weeks into the job, Priya asks in Slack, who owns payments A P I, and what does cart A P I talk to?",
 "Six people reply with six guesses. The real answer lives in three different places. This is the finding docs friction from Module two's survey, showing up as a real, annoying morning."]),
("slide", 3, [
 "Here's what we'll do. Understand what a portal is, and what it is not. Create a real Backstage app. Model Fastbite in it, components, resources, systems, teams and people. Generate the catalog from the cluster, so it stays true. Query it through its A P I. And then deliberately find its blind spots."]),
("slide", 4, [
 "First, the concept. A portal is a front door. It is not the platform.",
 "It shows what exists and who owns it. It links to docs, runbooks and dashboards. And it can offer self service, which is next module.",
 "What it is not. It's not the thing that runs your workloads. It's not useful if its data is stale. And it's never finished. A portal with stale data is worse than no portal, because people trust it."]),
("slide", 5, [
 "Backstage is an open source framework, not a product. You get a software catalog, a scaffolder for templates, search and tech docs, and you assemble and run it yourself.",
 "You run create app, you get a Node project that you own, you add plugins and your config, and that's your portal. It needs Node twenty four, which is why we checked the version."]),
("lab", 1, [
 "Let's check the tools and the cluster first. Node, yarn, and what's running with a team label."],
 ["Node twenty four, yarn one. And three team labelled deployments, one per team, plus the cart database from Module four. That's everything the portal should know about.",
  "Now a folder for this module."]),
("lab", 2, [
 "Now create the Backstage app. One command, with the version pinned to zero point nine point four. It installs dependencies and compiles, so give it a minute."],
 ["Successfully created fastbite portal. It even tells you the next steps. Run the app, set up the catalog, add authentication. We'll do the first two, and I'll be honest about the third at the end."]),
("slide", 6, [
 "Let's look at what the scaffolding gives you. A web front end in React. A back end server with plugins. An app config file for settings. And Backstage's own version, one point fifty seven point zero.",
 "The back end already has the catalog, auth, scaffolder, search and kubernetes plugins. One rule I'll push hard. Your own settings go in app config local, never in the generated file. And the local database is in memory. The files are the source of truth."]),
("lab", 3, [
 "Let's look inside. The version file, the folders, and which back end plugins are wired in."],
 ["Version one point fifty seven. The project layout, and the plugin list.",
  "And here's where the catalog is configured, locations. Right now it points at example data. We'll replace that with Fastbite's own."]),
("slide", 7, [
 "Now the catalog. The catalog is the list of everything the company runs. Everything in it is an entity, a small YAML file with a shared shape.",
 "A component is a service or library, like cart A P I. A resource is infrastructure it uses, like cart D B. A system is things that work together. Groups and users are teams and people. Once everything has the same shape, you can ask questions across all of it."]),
("slide", 8, [
 "But here's the real problem. Who keeps this up to date? Nobody. Hand written catalogs go stale.",
 "So we generate it from the cluster. kubectl lists the team labelled deployments, a small Python script turns them into entities, and Backstage reads the result. The team label becomes the owner. The Module four database becomes a resource, and cart A P I is marked as depending on it."]),
("lab", 4, [
 "Here's the generator. About sixty lines of Python. It asks the cluster what's running and writes catalog entities. I'll run it."],
 ["Three components, three groups, one resource, one system. Three services, one per team labelled deployment. Three teams, one per namespace we onboarded in Module three.",
  "Now the part that can't come from the cluster. The people, and the platform team. I write those by hand, because people change by H R process, not by cluster. And look, I've also added a draft, called loyalty A P I, on purpose. Keep an eye on its owner. Watch what happens."]),
("slide", 9, [
 "Real counts from a real cluster. Three components, three groups, one resource, one system, generated. The people are written by hand.",
 "And that draft, loyalty A P I, was added on purpose. We'll come back to it."]),
("lab", 5, [
 "Now point the portal at our catalog. A small local config. Notice the static token, which lets scripts call the A P I, because the A P I rejects anonymous calls."],
 ["Seventeen lines of config.",
  "And start it. The portal is ready after about twelve seconds, in our run, because the dependencies were already cached. The back end is listening on seventh thousand and seven, and the catalog plugin has initialised."]),
("slide", 10, [
 "On screen, the config that matters. An external access token, and a catalog location that points at our file.",
 "The front end is on port three thousand, the back end on seven thousand and seven. And note the A P I rejects anonymous calls. Scripts need a token."]),
("lab", 6, [
 "Now ask the catalog the question from Slack. First, how many of each kind."],
 ["Four components, five groups, three locations, one resource, one system, two users. Now the real answer. Every component, with its owner and what it depends on. Cart A P I, owned by team checkout, depends on cart D B. Menu A P I, team catalog. Payments A P I, team payments. And loyalty A P I, team loyalty. One A P I call answers Monday's Slack thread, and the page, scripts, C I and later the A I assistants all use the same A P I."]),
("slide", 11, [
 "That's the answer on a slide. One call, four components, each with an owner. And owned by, part of, depends on, they're all computed from the files."]),
("lab", 7, [
 "Now let's find the catalog's blind spot. I wrote a script that lists relations pointing at an entity that doesn't exist."],
 ["There it is. One dangling relation. Loyalty A P I points at team loyalty as its owner, and team loyalty doesn't exist. And the catalog accepted it without complaint."]),
("slide", 12, [
 "Accepted is not the same as correct. This is the same lesson as the network policy in Module three. The system took the file, and nothing was checked.",
 "An ownerless service is the exact problem the portal exists to remove. So the check exits with one, which means a pipeline can fail on it. We'll do that in Module seven."]),
("lab", 8, [
 "Next, validate an entity before it reaches the catalog. Here's a bad one, with a name that has a space and an exclamation mark."],
 ["Rejected, with a clear message. Metadata name is not valid, expected letters, digits, and dashes, underscores or dots.",
  "And a good one, order A P I, owned by team checkout. Valid, H T T P two hundred."]),
("slide", 13, [
 "Notice what each check catches. The validate endpoint checks a file without registering it, so it catches a malformed file. It does not catch the dangling owner. Two checks, two different mistakes. You need both."]),
("lab", 9, [
 "Let's see it in the browser. I'll check the front end is up."],
 ["H T T P two hundred. Open localhost three thousand, click enter for the guest sign in, and browse to cart A P I. The lab page has two real screenshots from this run, so you can see what I'd see."]),
("slide", 14, [
 "In the browser a developer sees the catalog, every component with owner and lifecycle. The entity page shows the owner, the system, what it depends on, and a relations graph. Click team checkout, and you see everything the team owns."]),
("lab", 10, [
 "Last step. Record the capability in the architecture, and stop the portal."],
 ["Developer control goes from one of four to two of four. And the config map records sixteen catalog entities, from Backstage. That is how the architecture scorecard learns the portal now exists.",
 "Then I stop the portal, so nothing is left running, and it confirms it's stopped."]),
("slide", 15, [
 "The inventory moves again. The portal capability is built, and recorded in the cluster. Six of fourteen capabilities built.",
 "By the survey data, build automation is next. But templates come first, because they plug into this portal."]),
("slide", 16, [
 "Honest limits. Guest login and an in memory database. Fine for learning, wrong for production. Entities came from local files. Real teams keep them in Git and register them by U R L. There's no Kubernetes plugin view yet, and no tech docs content. And a portal you don't keep alive becomes a graveyard."]),
("slide", 17, [
 "Quick quiz. Why generate catalog files from the cluster? Because hand written catalogs go stale. Answer b.",
 "A component's owner names a team that doesn't exist. What happens? The catalog accepts it, and the relation dangles. That's what we saw."]),
("slide", 18, [
 "That's Module five. A real portal, a catalog generated from the cluster, and an honest look at its blind spot.",
 "In Module six we create a service, its team entity and its pipeline from one form, and that fixes the dangling owner for good.",
 "Let's recap in plain words. A portal is the front door. It answers the questions developers keep asking in Slack, who owns this and what does it depend on. We generated the catalog from the cluster, because a hand written one goes stale. And we found its blind spot, an owner that doesn't exist, which the catalog accepts without complaint. A portal is only as good as the data behind it, and keeping that data true is part of the platform team's job."]),
]
