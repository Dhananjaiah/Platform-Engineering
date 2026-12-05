"""SANDBOX-ONLY helpers (see SANDBOX-NOTES.md). Students with normal internet access never need this.

Cluster nodes and pods in the build sandbox have no internet. The host's Docker can pull, so we copy what the
cluster needs from the host: images are imported into each node, and Crossplane function packages are served from
a local registry on the kind network. Pods get NO internet access; nothing here exposes the sandbox proxy.
"""
import os, subprocess

def sh(cmd):
    return subprocess.run(["bash", "-c", cmd], capture_output=True, text=True, env=dict(os.environ))

def load_into_nodes(image, cluster="fastbite-platform"):
    r = sh(f"docker save --platform linux/amd64 {image} -o /tmp/prep.tar && for n in $(kind get nodes --name {cluster}); do docker exec -i $n ctr -n k8s.io images import --digests - < /tmp/prep.tar >/dev/null 2>&1; done")
    if r.returncode: raise SystemExit(f"prep failed loading {image}: {r.stderr}")

def pull(image):
    r = sh(f"docker pull -q {image}")
    if r.returncode: raise SystemExit(f"prep failed pulling {image}: {r.stderr}")

def prepare(versions):
    pg = "docker.io/library/" + versions["postgres_image"]
    pull("mirror.gcr.io/library/" + versions["postgres_image"]); sh(f"docker tag mirror.gcr.io/library/{versions['postgres_image']} {pg}")
    load_into_nodes(pg)
    core = f"xpkg.crossplane.io/crossplane/crossplane:v{versions['crossplane']}"
    pull(core); load_into_nodes(core)
    sh("docker rm -f kind-registry >/dev/null 2>&1")
    pull("mirror.gcr.io/library/registry:2")
    sh("docker run -d --name kind-registry --network kind -p 127.0.0.1:5001:5000 mirror.gcr.io/library/registry:2")
    ip = sh("docker inspect kind-registry --format '{{(index .NetworkSettings.Networks \"kind\").IPAddress}}'").stdout.strip()
    for fn, ver in (("function-go-templating", versions["fn_go_templating"]), ("function-auto-ready", versions["fn_auto_ready"])):
        src = f"xpkg.crossplane.io/crossplane-contrib/{fn}:{ver}"; pull(src)
        sh(f"docker tag {src} 127.0.0.1:5001/crossplane-contrib/{fn}:{ver} && docker push -q 127.0.0.1:5001/crossplane-contrib/{fn}:{ver}")
        sh(f"docker tag {src} {ip}:5000/crossplane-contrib/{fn}:{ver}")
        load_into_nodes(f"{ip}:5000/crossplane-contrib/{fn}:{ver}")
    # build-time view: commands mention the public registry, the sandbox runs them against the local one
    os.environ["PE_REWRITE"] = f"xpkg.crossplane.io/crossplane-contrib={ip}:5000/crossplane-contrib"
