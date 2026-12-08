SEQ = [
("slide", 1, [
 "Welcome to Module seven. Last time Priya got a service made from a template. But that service is just files. Today we put a pipeline in every golden path. A pipeline is a series of automatic steps that runs every time someone changes the code. Ours does lint, build, test, inventory, publish. And then we deploy the exact bytes we tested."]),
("slide", 2, [
 "Wednesday morning. Priya's service from last week is only files. Nothing builds it, nothing tests it, nothing puts it in front of the cluster.",
 "She wants her change live without asking anyone, and Marco wants every change tested the same way. So the pipeline goes in the template, once, and every service gets it."]),
("slide", 3, [
 "The plan. Run a real pipeline locally with a tool called act, using a GitHub Actions workflow. Run a container registry beside the cluster. Add a Dockerfile, a test, a workflow and a deploy script to the template. Then break the pipeline on purpose, twice, and deploy the tested image by its digest."]),
("slide", 4, [
 "Quick concepts. Continuous integration means every change is built and tested automatically. Continuous delivery means the tested result can be deployed, with the artifact sitting in a registry between the two.",
 "Commit, then C I, lint, build, test. Then an artifact in a registry. Then C D, deploy. That artifact in the middle is the important bit. We test one thing, and we deploy that same thing."]),
("slide", 5, [
 "The runner. A pipeline is a file in the repository. Here, a GitHub Actions workflow with a few steps. The first lints the Dockerfile.",
 "A tool called act, version zero point two point ninety nine, runs the same file locally in a container, so you can test it before pushing. All the tool versions in the workflow are pinned."]),
("slide", 6, [
 "A pipeline needs somewhere to put the result. So we run a registry next to the cluster. The pipeline pushes to localhost five thousand one, and nodes pull through the registry's name inside the Docker network.",
 "Inside the cluster, localhost means the node itself, not your laptop. It's a classic trap, and that's why the second command in the lab configures the nodes."]),
("lab", 1, [
 "Let's check what Module six left behind."],
 ["The lab folder, the template, Docker, and Priya can still create service accounts, from last module's fix. Good."]),
("lab", 2, [
 "First, the runner. I install act, version zero point two point ninety nine, with go install."],
 ["Act is installed. And Go decided to switch to a newer toolchain on its own, which is fine.",
  "Now pull the three images the pipeline uses. A base runner image, hadolint, which lints Dockerfiles, and syft, which builds a software bill of materials. All pinned."],
 ["Pulled. I do this once, up front, so the pipeline itself is fast."]),
("lab", 3, [
 "Now run a registry next to the cluster. Registry version three, attached to the same Docker network as kind."],
 ["It answers, and the catalog is empty. Nothing pushed yet.",
  "Then tell each node how to reach it. A small config on each node, mapping localhost five thousand one to the registry container."],
 ["Both nodes configured."]),
("slide", 7, [
 "Now the golden path grows. Every new service gets all of this. A two line Dockerfile, a pinned non root base plus the site. The page itself, baked into the image. A smoke test. The pipeline workflow. A deploy script that applies the recorded image digest. And the Kubernetes manifest with an image placeholder.",
 "And it's written once, into the template, not once per service. That's the whole point of a golden path."]),
("lab", 4, [
 "I add all of those to the template skeleton. The Dockerfile first. Then the test, the workflow, the deploy script."],
 ["Seven files in the skeleton. That's everything a new service now starts with."]),
("slide", 8, [
 "The pipeline has five steps, and each must pass. Lint. Build. Smoke test. S B O M. Push, and record the digest. A failure stops the pipeline right there. Later steps never run."]),
("slide", 9, [
 "One idea I want you to take away. Tag, or digest? A tag is a label, like eta A P I colon a commit hash. It can be moved to different bytes. A digest is a fingerprint of the exact bytes. It can't move.",
 "So we deploy the digest. The thing we tested is the thing that runs."]),
("lab", 5, [
 "Now create a service from the template. Start the portal and the local git server, as before."],
 ["Ready after about twelve seconds.",
  "Now ask for a service. Eta A P I, tells a customer when their food arrives, for the checkout team."],
 ["Same steps as last module. The service files written, database skipped, team skipped, published to the local repos folder.",
  "Now stop the portal. We only needed it to create the service. Then put the service in Git, and commit."],
 ["Our first commit. Git comes first because the image is named after the commit."]),
("slide", 10, [
 "That's what we have. The service folder with its workflow, Dockerfile, deploy script, catalog entry, manifest, page and test. And one commit. The portal is only needed to create the service. Then it's stopped."]),
("lab", 6, [
 "Time to run the pipeline. With act, on this machine. This is the first real run."],
 ["Look at each step. Lint the Dockerfile, success. Build the image. Success, and it names the image after the commit hash. The smoke test starts the image and checks what a customer would see. Pass, the page contains the service name. Pass, it contains owned by team checkout. Then the S B O M, with over twelve hundred components. And the push, by digest.",
  "The whole thing took six seconds, because Docker already had the base image cached. On a fresh machine the first run is slower."]),
("slide", 11, [
 "That's the first green run on a slide. Lint, build, smoke test, S B O M, push. Job succeeded, pipeline took six seconds. A thing to remember. It's fast because the base image was cached."]),
("lab", 7, [
 "Let's look at what the pipeline left behind."],
 ["Three things. The image file, which records the digest reference to deploy. The registry, with exactly one tag, the commit hash. And the S B O M. A CycloneDX document, with twelve hundred and eighty two components."]),
("slide", 12, [
 "That's the pipeline's output. A file with the digest to deploy. A registry with one tag. And an S B O M, a list of everything inside the image. A bill of materials. Matching it against known vulnerabilities comes later, in Module twelve."]),
("lab", 8, [
 "Now break it on purpose. Priya makes a small tidy up change, and by accident deletes the line that says who owns the service. Then pushes."],
 ["Lint passes, build passes, and then the smoke test. Fail. The home page is missing the text owned by team checkout. The pipeline stops there. S B O M and push never ran.",
  "And the registry still has only the first tag. Unchanged. Then I reset the repository to the good commit."]),
("slide", 13, [
 "That's a failing test stopping a change. Priya deleted the owner line by accident. The S B O M and push never ran. And the registry tags are unchanged. A change that breaks the page can't reach the cluster."]),
("lab", 9, [
 "Second break. A policy violation. Priya thinks it's simpler to run as root, and adds user root to the Dockerfile."],
 ["And this time it fails even earlier. The very first step. Lint the Dockerfile. Job failed. And hadolint tells us why. D L three thousand and two. Last user should not be root. Nothing was built, tested or pushed.",
  "Reset again, and the Dockerfile is back to its two safe lines."]),
("slide", 14, [
 "Look at where that failed. The first step. Nothing was built, tested or pushed. Module one made the cluster refuse a root pod. This catches it a stage earlier, with a message that says what to change.",
 "Two layers, same rule. Catch it at lint, and if it gets past, the cluster stops it."]),
("lab", 10, [
 "Now deploy the tested image. First the pipeline again on the good commit. Then the deploy script, run as Priya, which applies the digest the pipeline recorded."],
 ["Green again. The deploy script applied the manifest with the recorded digest, and waited for the rollout.",
  "And the service answers. The title, the name, the description, and owned by team checkout."]),
("slide", 15, [
 "That's the deploy. The tested image, by digest, as Priya. Pipeline five seconds plus deploy two seconds, seven seconds from commit to running.",
 "But I found something worth telling you. Two pipeline runs on the same commit gave two different digests. Builds are not bit for bit repeatable, and the tag moved. That's why we deploy the digest. And the catch? Someone still has to run the deploy script. That's the next module."]),
("lab", 11, [
 "Let's measure and record, and clean up. First, the pod."],
 ["One pod, running.",
  "Now update the inventory. Build and test, and artifact storage, are built. Integration and delivery goes to two of three. Eight of fourteen capabilities now built.",
  "And remove the demo service, so the quota is free."]),
("slide", 16, [
 "The inventory moves again. Eight of fourteen built. Build and test, and artifact storage, are done. The next slice, by data, is deliver and verify. And lead time, from commit to running, is now seconds, compared with the days from the survey."]),
("slide", 17, [
 "Honest limits. No vulnerability scan. The S B O M lists what's inside, and matching it to known flaws is Module twelve. And we ran locally with act, not on GitHub's machines. The workflow is the same, but the environment is not identical."]),
("slide", 18, [
 "Quiz. Why deploy an image digest instead of a tag? Because a tag can move to different bytes, and a digest can't. Answer b."]),
("slide", 19, [
 "That's Module seven. A pipeline in every golden path, two deliberate failures, and a tested image deployed by digest.",
 "In Module eight we replace the person who runs the deploy script, with GitOps. See you there.",
 "Let me recap. Every service made from the template now carries its own pipeline, so nobody has to build one. The pipeline lints, builds, tests, lists what's inside the image, and pushes. We broke it twice on purpose, and each failure stopped early, before anything reached the cluster. And we deployed the exact tested bytes by digest, not by a tag that can move. The pipeline got the change safely into a registry. Getting it from there into the cluster without a person running a script is the next problem."]),
]

# lab -> list of paragraph indexes (or literal strings) spoken after each command block
MAP = {2:[[0,1],[2]], 3:[[0,1],[2]], 5:[[0,1],[2,3],[4]]}
