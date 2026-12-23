# Pinned versions (checked 2026-12-04)

Every lab installs exactly these. The build aborts if the tools on the machine differ (`build/versions.json`).

| Tool | Version | How it was verified | Course note |
|---|---|---|---|
| Kubernetes | 1.37 (node `v1.37.0`) | kind v0.33.0 default node image; `dl.k8s.io/release/stable.txt` = v1.37.3 | 1.37 patch support ends 2027-10-28 (endoflife.date) |
| kubectl | v1.37.3 | `dl.k8s.io/release/stable.txt` | |
| kind | v0.33.0 | Go module proxy `sigs.k8s.io/kind@latest` (a 0.34 *alpha* exists; not used) | |
| Helm | **v4.3.2** | `get.helm.sh/helm-latest-version`; helm.sh docs | Helm 3 reached end of feature releases Sept 2026. Renamed flags: `--atomic`→`--rollback-on-failure`, `--force`→`--force-replace`. Server-side apply is the default. |
| Argo CD | v3.6.4 | Go module proxy | planned (Module 8) |
| Argo Rollouts | v1.10.2 | Go module proxy | planned (Module 8) |
| Crossplane | v2.5.0 | Go module proxy | planned (Module 4) |
| Kyverno | v1.20.0 | Go module proxy | planned (Module 12) |
| Terraform / OpenTofu | v1.17.3 / v1.13.11 | Go module proxy | planned (Module 4) |
| Gateway API | v1.7.0 | Go module proxy; kubernetes.io blog (v1.6 post) | **Ingress NGINX was retired March 2026** (kubernetes.io blog), so the course teaches Gateway API |
| Envoy Gateway / NGINX Gateway Fabric | v1.10.0 / v2.9.1 | Go module proxy | planned (Module 7/9), one will be chosen |
| cert-manager | v1.21.3 | Go module proxy | |
| Backstage | `@backstage/cli` 0.36.8 | npm registry | planned (Module 5); `create-app` version to be re-checked then |
| App image | nginx-unprivileged 1.31.10-alpine | quay.io tag list | runs as non-root, port 8080 |

## Docs read for Module 1 and what they changed
- **Pod Security Standards** (kubernetes.io): our manifest already satisfies the `restricted` profile (non-root, `allowPrivilegeEscalation: false`, `seccompProfile`, `capabilities.drop: [ALL]`), so the lab enforces `restricted`, not `baseline`, and proves it with a rejected root pod.
- **Helm 4** (helm.sh overview/blog): course teaches Helm 4 only; renamed flags above.
- **Ingress NGINX retirement + Gateway API v1.6** (kubernetes.io blog): HTTP routing modules use Gateway API.
- Release-note pages for 1.36/1.37 could only be read partially; items taken from them are limited to those the sources state directly.

## Sources read for Module 2 (checked 2026-12-05)
- **DORA metrics** — dora.dev/guides/dora-metrics (updated Jan 2026) and dora.dev/insights/dora-metrics-history: five metrics (change lead time, deployment frequency, failed deployment recovery time, change fail rate, deployment rework rate); MTTR renamed/narrowed in 2023, rework rate added in 2024. **The guide publishes no performance-tier thresholds**, so the course quotes none; it teaches comparing a service with its own history and warns against metrics as targets (Goodhart's law), as the page does.
- **DevEx framework** — Noda, Storey, Forsgren, Greiler, ACM Queue: three dimensions (feedback loops, cognitive load, flow state). Confirmed from secondary summaries and the ACM Queue listing; the full paper text was not read, so no publication year is stated on the slides.
- **SPACE** — Forsgren, Storey et al., "The SPACE of Developer Productivity", ACM Queue / CACM 2021: Satisfaction & well-being, Performance, Activity, Communication & collaboration, Efficiency & flow. Confirmed from search results to the ACM pages; full text not read.
- **Sample data:** the Module 2 developer survey (30 fictional developers) is generated with a fixed seed and is labelled as sample data on the page and slides. All deployment, rollout and DORA numbers are measured on the lab cluster.

## Sources read for Module 3 (checked 2026-12-05)
- **CNCF Platforms White Paper** (tag-app-delivery.cncf.io/whitepapers/platforms, v1): platform definition ("an integrated collection of capabilities..."), the 13 capability domains, 7 platform attributes. The PDF, glossary and the book *Team Topologies* were not read. **Its measurement section cites "the four DORA metrics"; DORA now defines five (see Module 2)** — the slides call this out as a lesson in checking a reference's age.
- **CNCF Platform Engineering Maturity Model** (tag-app-delivery.cncf.io/whitepapers/platform-eng-maturity-model, © 2025): four levels and five aspects. About 14,000 characters at the end of the page, and some Operations/Measurement level descriptions, were only available as a summary. **The slides use only the level names, aspect names and the per-aspect level labels from the model table.** The page names Level 2 both "Operationalized" and "Operational"; the slide uses "Operational".
- **Thinnest Viable Platform** — teamtopologies.com key-concepts: "just enough capability without unnecessary complexity"; "could be just a wiki page". No formal one-line definition was found on the site; the book was not read.
- **Five-plane reference architecture** — vendor/community sources (Humanitec, platformengineering.org, The New Stack, DevOps.com). **No standards-body definition exists**; the slides say so.
- **NetworkPolicy enforcement on kind** — sources conflict (kindnet docs claim support; minikube/Datadog/Medium say not enforced). **Measured instead:** in the sandbox that produced the captured output, a default-deny policy did not block cross-namespace traffic. The lab teaches the test, not a claim; Module 12 will install an enforcing plugin and re-test. Students' results may differ and the page says so.
- **Kubernetes behaviours demonstrated and observed first-hand:** quota counts terminating pods; `edit` ClusterRole permits deleting NetworkPolicies; RoleBinding `roleRef` is immutable; server-side vs client-side apply warning.

## Sources read for Module 4 (checked 2026-12-05)
- **Versions:** OpenTofu 1.13.11, Crossplane 2.5.0, `function-go-templating` v0.9.2, `function-auto-ready` v0.6.0, providers `kubernetes` 3.6.0 and `random` 3.9.1 (a 4.0.0 pre-release exists and is not used), `postgres:18-alpine` (ran as PostgreSQL 18.7). Terraform v1.17.3 is mentioned for comparison only; it was not run.
- **Crossplane v2 model** (docs.crossplane.io): XRD `apiextensions.crossplane.io/v2` with `scope: Namespaced`; Compositions are `mode: Pipeline` only; Functions are `pkg.crossplane.io/v1`. The Crossplane provider install flow and `crossplane render` were **not read or used**; the lab uses functions only.
- **Not confirmed:** the licences of OpenTofu and Terraform, so the slides make no licence claim.
- **Measured in the lab:** all line counts (177+3 for OpenTofu, 36+116 for Crossplane, 7 for the developer's request), the 7 s time to Ready, the quota arithmetic (650m used, 500m requested, 1 CPU limit), and the drift and self-healing behaviour.
- **Simplification flagged in the lab:** the Crossplane password is derived from the resource UID so the composition is stable; Module 12 replaces it with a proper secret manager.

## Sources read for Module 5 (checked 2026-12-05)
- **Versions:** `@backstage/create-app` 0.9.4 (npm registry; generates a Backstage app reporting release 1.57.0 in `backstage.json`), `@backstage/cli` 0.36.8, Node.js 24.23.0, Yarn 1.22.22. **Node 22 is rejected by create-app 0.9.4**, which asks for 24.15+ or 26.13+; the lab states this.
- **What was read vs measured:** the Backstage documentation pages were **not** read this session. Everything the lab and slides assert about Backstage was **measured** by running it: the generated project layout, the back-end plugin list, that the catalog API rejects anonymous calls, the static `externalAccess` token setup, relation computation, the `validate-entity` endpoint and its naming-rule message, and that a dangling `owner` is accepted.
- **Not claimed:** no statement about Backstage's governance, adoption or roadmap.
- **Sample data:** Priya, Marco and the draft `loyalty-api` are fictional; services, teams, the database and all counts come from the live cluster.

## Sources read for Module 6 (checked 2026-12-05)
- **Versions:** Backstage app from create-app 0.9.4 (release 1.57.0); `@backstage/plugin-scaffolder-node` 1.0.1; Node 24.23.0. Template apiVersion `scaffolder.backstage.io/v1beta3`.
- **Read vs measured:** as in Module 5, the Backstage docs pages were **not** read. Behaviour was **measured**: the template parameter validation (HTTP 400 with the failing rule), `if:` on steps, `fetch:template` placeholders, the custom action API, and that registration by API accepts only `url` locations (a `file` location is refused with "must be of an allowed type [url]"). **API change found while building:** `scaffolderActionsExtensionPoint` is exported from the main `@backstage/plugin-scaffolder-node` entry in this version, not from `/alpha`; older tutorials show the alpha path.
- **Not claimed:** no statement about how other companies define or measure golden paths. The "paved road" wording is a teaching analogy.
- **Real findings kept as lessons:** the generated ServiceAccount was refused by the Module 3 developer role (fixed in the role file); a `( cd x && cmd & )` shell pattern keeps stdout open and hung the build (the lab uses `--directory` instead).
- **Simplification:** the publish step writes to a local folder and the catalog registration is manual, because the course has no Git host. Timings (0.5 to 0.6 s to scaffold) are from this machine.

## Sources read for Module 7 (checked 2026-12-05)
- **Versions:** `act` v0.2.99 (Go module proxy; its source requires Go 1.26.11, which the Go tool downloaded automatically), runner image `ghcr.io/catthehacker/ubuntu:act-latest`, `hadolint` v2.15.1, `syft` v1.57.2 (CycloneDX 1.7 output), Distribution registry 3.1.3 (`registry:3`), Docker engine 29.9.3 on the build host.
- **Read vs measured:** none of these tools' documentation pages were read this session. Versions come from the Go module proxy and the tools' own `--version` output; behaviour was **measured** by running them: act's need for `--bind` to see the workspace, hadolint's DL3002 and its non-zero exit on warnings, that a failing step stops later steps, the registry pattern for kind nodes, and that **two runs on the same commit produced two different digests** (so the lab deploys the recorded digest and says tags can move).
- **Not done, and why:** no vulnerability scanner. Trivy 0.77.0 was tried, but its database download failed behind the build sandbox's TLS-intercepting proxy. The lab says vulnerability matching is deferred to Module 12 rather than showing an unverified command.
- **Not claimed:** the workflow has no `actions/checkout` step (act cannot fetch actions offline); the file says to add one on GitHub. I did not verify any GitHub-hosted action versions.
- **Simplifications:** the pipeline runs locally with act, the registry is plain HTTP, and deploy is a manual script (Module 8 replaces it).

## Sources read for Module 8 (checked 2026-12-05)
- **Versions:** Argo CD v3.6.4 (Helm chart `argo-cd` 10.20.4), Argo Rollouts v1.10.2 (chart `argo-rollouts` 2.43.12), Redis `redis:8.6.4-alpine` pulled from the ECR public mirror, Helm v4.3.2. Chart and app versions come from the chart repositories' indexes and the running pods' own version output.
- **Read vs measured:** the Argo documentation pages were **not** read this session. Behaviour was **measured** by running it: automated sync with prune and self-heal, the AppProject destination refusal, the canary steps and analysis, and the abort of the faulty version. Sync and heal timings are from this machine and vary with load.
- **Findings kept as lessons:** Argo CD's Git client (go-git) cannot read a plain "dumb" HTTP Git server, so the lab serves the repository with read-only `git daemon`. `Endpoints` objects are deprecated, so the in-cluster name for the host uses a `Service` plus an `EndpointSlice`.
- **Simplifications:** one cluster and one repository; the Git server runs on the host and is reached through the kind network gateway (on Docker Desktop use `host.docker.internal`); the analysis is a single HTTP probe, not metrics. Argo CD is polled every 15 s (default is 3 min) to keep the lab short.
- **Not claimed:** no comparison with Flux beyond saying it implements the same idea.

## Sources read for Module 9 (checked 2026-12-05)
- **Versions:** no new tools. Argo CD v3.6.4 (chart 10.20.4) provides the ApplicationSet controller; the registry, Helm 4.3.2 and the nginx base image are as in Modules 7 and 8.
- **Read vs measured:** the Argo CD ApplicationSet documentation was **not** read this session. Behaviour was **measured**: the `git` directory generator creating one application per folder, the finalizer deleting the namespace when a folder is removed, the project refusing a resource aimed at `payments`, the quota refusing extra pods, and every timing in the lab.
- **Findings kept as lessons:** the refusal message from Argo CD appears in the application's `operationState.message`, not in its `conditions`. The `previews/` folder must exist (a README keeps it) or the generator has nothing to read.
- **Simplifications:** a folder in Git stands in for a pull request (the course has no Git host; a real setup uses the pull-request generator); previews have no data; the janitor is run by hand; the preview namespace is part of the template, and the project allows cluster-scoped `Namespace` objects, so a malicious folder may be able to create a namespace with a different name. **This was not tested in the lab**; Module 12's policy engine is where that gap is closed.
- **Timings** (about 30 s for the slow loop, about 3 s for the inner loop) are from this machine and vary with load.

## Sources read for Module 10 (checked 2026-12-06)
- **Versions:** no new packages. Crossplane 2.5.0 with `function-go-templating` v0.9.2 and `function-auto-ready` v0.6.0 (Module 4), Kubernetes 1.37 (the cluster accepted `ValidatingAdmissionPolicy` at `admissionregistration.k8s.io/v1`), Python 3 standard library for the `fb` CLI.
- **Read vs measured:** the Crossplane and Kubernetes documentation pages for cluster-scoped composite resources, `bind` permissions and ValidatingAdmissionPolicy were **not** read this session. Behaviour was **measured**: a cluster-scoped XRD composing a Namespace, a ResourceQuota and a RoleBinding; Crossplane needing the `bind` verb on the one role it hands out; schema validation running before the admission policy; the policy denying a developer's create and delete of someone else's environment; and an optional field with a default being added to an existing XRD without touching existing objects.
- **Real findings kept as lessons:** (1) a role that allows `create` and `delete` on a kind cannot say *whose* object it is, so Priya could create one for another person and delete Marco's until the identity policy was added; (2) a first draft of the policy exempted only `system:masters`, but the cluster administrator in kind belongs to `kubeadm:cluster-admins`, so the admin was blocked too; the rule now applies only to members of `team-*` groups; (3) a developer who may `create` but not `patch` cannot re-apply an existing object, so the role includes `update` and `patch`.
- **Simplifications:** `FB_USER` and `FB_GROUP` simulate a login (a real CLI reads the kubeconfig identity); the CLI shells out to `kubectl`; there is one API version, so the lab shows a safe additive change, not a version migration or conversion.
- **Not claimed:** nothing about how other platforms design their APIs or CLIs.

## Sources read for Module 11 (checked 2026-12-06)
- **Versions:** Prometheus v3.16.0 and Alertmanager v0.35.1 (images from quay.io, the latest non-release-candidate tags found), Python 3.15.2-alpine for the demo service, receiver and traffic generator. Kubernetes 1.37.
- **Read vs measured:** the Prometheus and Alertmanager documentation pages were **not** read in full this session. Behaviour was **measured**: pod discovery with annotations, recording rules, a two-window burn-rate alert, and the webhook route with `send_resolved`. The times in the lab (time to alert, time to resolve) are the real ones from the run.
- **Synthetic traffic:** about 8 requests per second from a load generator. Real traffic is noisier, so the thresholds would need tuning.
- **Scaled windows:** the burn-rate alert uses 30 s and 2 m windows with `for: 10s`, scaled down from the usual 5 m and 1 h so the lab finishes in minutes. The factor 14.4 and the 99% target are the usual ones.
- **Real finding kept as a lesson:** the error-budget figure is a multiple (above 1 means overspent); the lab window holds minutes of traffic, so the budget is tiny and the incident overspends it.
- **Not included:** Grafana, a log store, traces. Logs are read with `kubectl logs`. The receiver prints alerts and is not a real pager.
- **Not claimed:** nothing about other monitoring products.

## Sources read for Module 12 (checked 2026-12-06)
- **Versions:** grype v0.122.1 (image `ghcr.io/anchore/grype`, with its vulnerability database downloaded on the day of the build), ValidatingAdmissionPolicy at `admissionregistration.k8s.io/v1`, Crossplane 2.5.0 with function-go-templating v0.9.2, Kubernetes 1.37.
- **Read vs measured:** the grype, CEL and NetworkPolicy documentation pages were **not** read in full this session. Behaviour was **measured**: the five refused attempts, the password calculation, the new Composition (random and stable), the scan counts and exit codes, the image policy refusals and the network probe.
- **Real findings kept as lessons:** (1) Module 4's derived password could be recomputed by a developer from the Database's UID, so RBAC on the Secret did not protect it; (2) the scan found a Critical and several High findings with fixes in the golden path's own base image; (3) a NetworkPolicy was accepted and the probe still got through: the network plugin in the build environment did not enforce it (the sandbox kernel lacks the packet-queue support kindnet's policy controller needs), so the lab says so rather than claiming enforcement; (4) a first run of the image-policy step timed out restarting `cart-db` because the team quota had no room for a surge pod while the demo database existed; the demo database is now removed first.
- **Earlier promises corrected:** Modules 3, 4, 5, 7 and 8 had said Module 12 would install an enforcing network plugin, add a secret manager and single sign-on. Module 12 does not build those; the earlier text now says so.
- **Added 2026-12-22:** the "Get the scanner" commands in step 5 (grype as a container). They were run on their own, with both scans and the critical gate; the rest of the lab was not re-run.
- **Not included:** a secret manager, single sign-on, image signature verification, runtime detection.
- **Not claimed:** nothing about how other scanners or policy engines behave. Scan counts change daily.

## Sources read for Module 13 (checked 2026-12-06)
- **Versions:** no new packages. kubectl v1.37.3, Kubernetes 1.37 (`ValidatingAdmissionPolicy` with `Warn` and `Deny` actions), Python 3 standard library.
- **Read vs measured:** no documentation was read for this module. Behaviour was **measured**: the scorecard reads the live cluster, the warning and refusal are real admission results, and the cost script reads real pod requests.
- **Sample and assumed data, labelled as such:** the satisfaction survey is a seeded sample of 30 fictional developers; the RICE inputs are the team's estimates; the prices (`$0.04` per vCPU-hour, `$0.005` per GiB-hour) are assumed.
- **Real finding:** the paved-road scorecard found one gap, the single-replica database. In the build, only Crossplane ran as platform overhead because Module 11's monitoring is not part of the rebuilt state; the lab says so.
- **Not claimed:** nothing about what other organisations measure. The survey scores are not findings about real developers.

## Sources read for Module 14 (checked 2026-12-06)
- **Versions:** Model Context Protocol specification revision **2026-07-28** (the current stable revision). Kubernetes 1.37 RBAC and ValidatingAdmissionPolicy. Python 3 standard library only. **No AI model, SDK or API key is used.**
- **Read vs measured:** the MCP changelog, the stdio transport page, the tools page and the schema were **read** (via a web search and fetch); the server and client implement only what those pages state: `server/discover`, `tools/list`, `tools/call`, the required `_meta` fields, `resultType`, `ttlMs`/`cacheScope`, newline-delimited stdio, and error codes `-32602` and `-32022`. The server's behaviour was **measured** against the live cluster. The schema's `tools/list` and `tools/call` definitions were not read verbatim, so those two shapes follow the tools page examples. This revision has **no `initialize` handshake**; many older tutorials still show one.
- **Fixed 2026-12-22:** the first server passed tool arguments to kubectl unchecked, so `--as-group=system:masters` sent as a name replaced the read-only identity (shown with kubectl 1.37 against a stand-in API). The server now refuses arguments that start with a dash. The new test at the end of step 5 was run on its own; the rest of the lab was not re-run.
- **Not implemented:** pagination, notifications, cancellation, subscriptions, HTTP transport, authentication of the client.
- **Synthetic by design:** the documents, the 14 + 8 evaluation questions and the four "proposed" manifests are written by hand. The retrieval scores measure a keyword search, not a model.
- **Real findings kept as lessons:** (1) the first search answered a "go back" question with the images page first; (2) tuning the documents on the evaluation questions gave 14 of 14 while unseen questions scored 7 of 8; (3) Pod Security only warns at Deployment dry run, so the gate treats warnings as failures.
- **Not claimed:** nothing about any model's quality, safety or cost.

## Sources read for Module 15 (checked 2026-12-06)
- **Versions:** no new packages. Everything the course installed, at the versions pinned in `build/versions.json`. The hidden setup re-applies Module 12's Composition (random passwords) and `approved-images` policy.
- **Read vs measured:** no documentation was read. Everything shown was **measured** on the live cluster: the fourteen-check review, the onboarding, the refused deploy, the service answering through the API server's service proxy, the database, the sabotage and the repair.
- **Timings:** the three timeline numbers are **machine seconds** on one machine and do not include a person writing YAML. They will differ elsewhere.
- **Real finding kept as a lesson:** "developers cannot…" checks pass vacuously for a team that does not exist, so each first confirms the namespace exists.
- **Not claimed:** nothing about how long real onboarding takes. The platform is a teaching platform (see the open items in the last lab step).

## Sources read for Module 16 (checked 2026-12-06)
- **Versions:** no new packages. Python 3 standard library only, and `kubectl`.
- **Read vs measured:** no documentation was read. The evidence checks, the numbers pulled from the lab pages and the cluster record were all **measured** on the live run.
- **Corrected 2026-12-23:** the portfolio quoted the tuned 10 of 14 score as the unseen one (it is 7 of 8), and it presented the course's recorded numbers as the student's own. Each line now says `course example` or `my own run`. The Python steps were re-run; the cluster steps were not.
- **Sample data:** the self-assessment levels are the author's and the role targets are a teaching framework, not an industry standard.
- **Not claimed:** nothing about salaries, hiring demand, job titles or certifications. Those change and differ by market.
