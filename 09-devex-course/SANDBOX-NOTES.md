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
