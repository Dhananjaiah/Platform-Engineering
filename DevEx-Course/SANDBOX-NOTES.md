# How these labs were verified

Every command in every lab page was **executed for real** by `build/*.py` against a live kind cluster, and the
output shown on the page is the captured output (the build aborts on any non-zero exit).
Re-run a module's build to regenerate its pages: `python3 build/m01_lab.py`.

The build ran in a cloud sandbox that differs from a normal laptop in three ways. None changes what a student types:

| Sandbox limit | Workaround (build-time only) |
|---|---|
| Host uses cgroup v1 and drops `CAP_SYS_RESOURCE`, so `runc` cannot set negative `oom_score_adj` | A node image with a thin `runc` wrapper that rewrites negative `oomScoreAdj` to 0, plus `failCgroupV1: false` on the kubelet |
| Cluster nodes cannot reach registries (proxy is bound to localhost) | App image is pulled by the host Docker and imported into each node (`docker save --platform linux/amd64 … \| ctr images import`) |
| Docker Hub rate-limits the host | App image comes from `quay.io/nginx/nginx-unprivileged` |

Two cosmetic normalisations are applied to captured output: the shim node image name is shown as
`kindest/node:v1.37.0`, and kind's cgroup-v1 deprecation notice is dropped. On a normal cgroup-v2 machine neither appears.
Timings (for example "cluster time: 1s") are real but depend on hardware.

## Module 4 additions
Module 4 needs images and packages nodes cannot fetch. `build/sandbox_prep.py` prepares them at build time only:

| Need | Workaround |
|---|---|
| `postgres` and Crossplane core images | Pulled on the host (mirror.gcr.io), retagged, imported into every node |
| Crossplane function packages (OCI) | A `kind-registry` container on the kind network; packages pushed there and imported into the nodes |
| Package names in the lab | `PE_REWRITE` in `build/common.py` swaps the public package name for the local registry address before a command runs, and swaps it back in the captured output, so students see `xpkg.crossplane.io/crossplane-contrib/...` |

Also: a plan to expose the sandbox's authenticated egress proxy to the container network was **declined by the environment's policy**; it was not retried or worked around. The local registry is the replacement.
Two real failures during the build became part of the lab's lessons: the Kubernetes provider required `run_as_non_root = true` at the container level for the `restricted` profile, and an old event can pollute an event listing, so the lab filters events by object.

## Module 5 additions
- Backstage needs Node 24.15+ and the sandbox shipped Node 22. Node 24.23.0 was downloaded from nodejs.org and linked over the Node 22 binaries (build-time only).
- Dependencies came from the npm registry through the sandbox proxy; the first scaffold took about 2 minutes, later runs less because of caching.
- Screenshots are taken with Playwright against the portal running on localhost during the build, and stored in `Module05-Backstage-Portal/img/`.

## Module 6 additions
- Same Node 24 and npm-registry setup as Module 5. The build re-scaffolds a fresh Backstage app (about 2 minutes) to recreate the Module 5 state; nothing is read from a previous run's temp folders.
- The "Git host" is `python3 -m http.server` on localhost:8099 serving the generated folders.
- Scaffolding speed (0.5 s) and Ready time depend on the machine.

## Module 7 additions
- The registry image `registry:3` comes from `mirror.gcr.io/library/registry:3` because Docker Hub rate-limits the host. `PE_REWRITE` swaps the name at run time; the page shows `registry:3`.
- act, hadolint, syft and the runner image are pulled from `ghcr.io`, which the host can reach. act is built from the Go proxy because GitHub release downloads are not available to the sandbox.
- Trivy could not download its database (TLS interception by the sandbox proxy), so it is not used.
- The Docker daemon stops between turns; restart it with `dockerd` before rebuilding. The registry container has `--restart=always` and returns with it.

## Module 8 additions
- The Argo CD, Argo Rollouts, Redis and probe images are pulled on the host and imported into the nodes, because nodes have no internet. The registry and node config from Module 7 are recreated by the hidden setup.
- `git daemon` runs on the host and the cluster reaches it through the kind network gateway. A daemon left over from an earlier build still bound the port and served a **stale** repository: the build script stops any old daemon first.
- The sandbox's global Git config sets `push.negotiate=true`, which prints a harmless failure on the first push to an empty repository. The build overrides it for the run so the lab output matches a normal machine.
- The Argo CD UI screenshot needs the page to finish loading: the script waits for the login form instead of sleeping.

## Module 9 additions
- The hidden setup recreates Module 8's end state: Argo CD (Helm), the registry, the bare configuration repository, the Git-server Service and EndpointSlice, and the `checkout` project. The Git daemon is started again by the lab's first step.
- Argo CD, Redis and the nginx base image are loaded into the nodes because nodes have no internet. The service images are built in the lab and pulled by the nodes through the registry mapping.
- The build overrides `push.negotiate` for the run, as in Module 8.

## Module 10 additions
- No images need loading: the module uses only what Module 4 installed (Crossplane and its two functions) and the Kubernetes API server.
- In the sandbox's kind cluster the cluster administrator is in the group `kubeadm:cluster-admins`, not `system:masters`. The admission policy therefore selects *developers* (`team-*` groups) instead of trying to exclude administrators by name.

## Module 11 additions
- Images pulled on the host and loaded into the nodes: Prometheus, Alertmanager and Python. The Python image is retagged to `docker.io/library/python:3.15.2-alpine` from the mirror.gcr.io copy.
- The local registry `kind-registry` and the node `hosts.toml` are recreated by the hidden setup, because the demo service is built and pushed there.
- The Prometheus screenshot is taken through a port-forward; the PID file is used to stop it (never `pkill -f` with a pattern that appears in the script).

## Module 12 additions
- The scanner image `ghcr.io/anchore/grype` is pulled on the host. A small wrapper at `/tmp/m12-bin/grype` runs it with the sandbox proxy and CA settings and a cache directory; the lab shows plain `grype`. The build rewrites `grype docker-archive` to that wrapper.
- No new images are loaded into the nodes. The probe pod uses the nginx image the course already loads.
- The cluster's network plugin (kindnet) cannot enforce NetworkPolicy in this sandbox: its policy controller logs repeated nftables sync errors and the kernel has no packet-queue support. The lab keeps that result as a lesson (the page states it).

## Module 13 additions
- No images are loaded. The lab reads cluster state with kubectl and uses a dry-run Deployment for the deprecation test, so no image is pulled.
- The hidden setup rebuilds the architecture inventory with every capability up to Module 12 built.

## Module 14 additions
- No images are loaded and no network is needed beyond the cluster. The MCP server runs `kubectl` as the assistant's service account through impersonation.
- The hidden setup re-applies Module 12's `approved-images` policy from `Module12-Security-Policy/sec-lab/approved-images.yaml` and creates a placeholder `platform-product-report` ConfigMap.

## Module 15 additions
- No images are loaded. The hidden setup applies Module 12's `composition-v2.yaml` and `approved-images.yaml` from the repository.
- The earlier modules' lab pages showed "Run from: devex-lab/" for every step because of a default in `build/common.py`. The default is now the lab's own folder, and the existing pages for Modules 3 to 15 were corrected.

## Module 16 additions
- No images are loaded. The hidden setup builds a folder of links to the built Module folders (so the lab folder sits beside them, as it does for a student) and recreates the `platform-capstone` record from the Module 15 timeline, because a rebuilt cluster starts without it.
- The portfolio and interview checks read the `demo.html` pages from earlier runs, so quoted numbers (for example the lead time, 7 s in this run and 8 s in an earlier one) vary a little between rebuilds.
