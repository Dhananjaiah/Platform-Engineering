import sys, os, pathlib, shutil, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from common import *
import common, sandbox_prep

VERS = check_versions()
TOFU = VERS["opentofu"]
MOD = ROOT / "Module04-Infrastructure-Foundations"
WORK = pathlib.Path(tempfile.mkdtemp(prefix="m04-"))
shutil.copytree(ROOT / "Module03-Platform-Architecture" / "arch-lab", WORK / "arch-lab")
L = Lab(WORK / "infra-lab")
common.ENV["PATH"] = str(WORK / "infra-lab" / "bin") + ":" + common.ENV["PATH"]   # a student's `export PATH` persists; each build block is a fresh shell

pre = run("kubectl -n platform-system get cm platform-architecture -o name", WORK, allow_fail=True)
if "platform-architecture" not in pre:
    raise SystemExit("Module 1-3 cluster state missing. Rebuild Modules 1-3 first.")
sandbox_prep.prepare(VERS)   # sandbox-only: images + local registry; see SANDBOX-NOTES.md

# ===================================================================== 1
L.step("Check the starting point and create the lab folder",
       "Confirm Module 3's architecture snapshot, then see that <code>data</code> is still a planned capability.",
       ["Slide 3", "~2 min"],
       [("Terminal", """ls
grep -E '^(capability|data),' arch-lab/capabilities.csv
kubectl -n platform-system get cm platform-architecture -o jsonpath='{.data.capabilities_built}'; echo""", {"from_parent": True}),
        ("Create this module's lab folder", 'mkdir -p infra-lab && cd infra-lab && echo "now in: $(basename "$PWD")"', {"from_parent": True})],
       why=["The <code>data</code> row is <code>planned</code> in the inventory you wrote in Module 3. By the end of this module it is <code>built</code>.",
            "Your folder should now hold <code>pe-lab</code>, <code>devex-lab</code>, <code>arch-lab</code> and the new <code>infra-lab</code>."],
       check="<code>data</code> shows <code>planned</code> and the snapshot shows <code>4/14</code> capabilities built.",
       story="<b>Friday 09:30.</b> The checkout team's cart service needs a PostgreSQL database. In the old world that was a ticket to the DBA team and five working days (a typical figure at companies like Fastbite, not a measurement). Marco has an idea: solve it <i>twice</i>, two different ways, and let the team see the difference.",
       folder="folder that holds pe-lab/, devex-lab/ and arch-lab/")

# ===================================================================== 2
L.step("Way 1 — Infrastructure as Code: install OpenTofu",
       "Install the IaC tool the platform team will use to describe infrastructure as reviewable code.",
       ["Slide 5", "~3 min"],
       [("Download the binary", f"""mkdir -p bin
curl -fsSL -o tofu.zip https://github.com/opentofu/opentofu/releases/download/v{TOFU}/tofu_{TOFU}_linux_amd64.zip
unzip -oq tofu.zip tofu -d bin && rm tofu.zip
export PATH=$PWD/bin:$PATH
tofu version"""),
        ],
       why=[f"This is the <b>standalone binary</b> install: one file, no package manager. The OpenTofu docs list package installs for most distributions too; use whichever your team can audit. On macOS or Windows pick the matching archive name.",
            f"We pin <b>v{TOFU}</b>. Terraform (HashiCorp) is the sibling tool; the docs show Terraform 1.17.x as latest. Both read the same HCL language, and the providers used here are <code>hashicorp/*</code> ones that OpenTofu installs from its own public registry. Check each tool's licence terms yourself before adopting it for your company.",
            "Everything in this lab uses <code>tofu</code>; with Terraform you would type <code>terraform</code> instead."],
       check=f"<code>tofu version</code> prints <b>OpenTofu v{TOFU}</b>.")

# ===================================================================== 3
HCL_MAIN = r'''cat > main.tf <<'EOF'
terraform {
  required_version = ">= 1.13"
  required_providers {
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "3.6.0"
    }
    random = {
      source  = "hashicorp/random"
      version = "3.9.1"
    }
  }
}

provider "kubernetes" {
  config_path    = "~/.kube/config"
  config_context = "kind-fastbite-platform"
}

variable "name" {
  type = string
}

variable "namespace" {
  type = string
}

variable "size" {
  type    = string
  default = "small"
  validation {
    condition     = contains(["small", "medium"], var.size)
    error_message = "size must be small or medium."
  }
}

locals {
  sizes  = { small = { cpu = "250m", mem = "256Mi" }, medium = { cpu = "500m", mem = "512Mi" } }
  labels = { app = var.name, "platform.fastbite.io/managed-by" = "opentofu" }
}

resource "random_password" "db" {
  length  = 24
  special = false
}

resource "kubernetes_secret_v1" "db" {
  metadata {
    name      = "${var.name}-credentials"
    namespace = var.namespace
    labels    = local.labels
  }
  data = {
    username = "app"
    password = random_password.db.result
    database = "app"
  }
}

resource "kubernetes_deployment_v1" "db" {
  metadata {
    name      = var.name
    namespace = var.namespace
    labels    = local.labels
  }
  spec {
    replicas = 1
    selector {
      match_labels = { app = var.name }
    }
    template {
      metadata {
        labels = local.labels
      }
      spec {
        security_context {
          run_as_non_root = true
          run_as_user     = 70
          run_as_group    = 70
          fs_group        = 70
          seccomp_profile {
            type = "RuntimeDefault"
          }
        }
        container {
          name  = "postgres"
          image = "postgres:18-alpine"
          port {
            container_port = 5432
          }
          env {
            name = "POSTGRES_USER"
            value_from {
              secret_key_ref {
                name = kubernetes_secret_v1.db.metadata[0].name
                key  = "username"
              }
            }
          }
          env {
            name = "POSTGRES_PASSWORD"
            value_from {
              secret_key_ref {
                name = kubernetes_secret_v1.db.metadata[0].name
                key  = "password"
              }
            }
          }
          env {
            name = "POSTGRES_DB"
            value_from {
              secret_key_ref {
                name = kubernetes_secret_v1.db.metadata[0].name
                key  = "database"
              }
            }
          }
          resources {
            requests = { cpu = "50m", memory = "128Mi" }
            limits   = { cpu = local.sizes[var.size].cpu, memory = local.sizes[var.size].mem }
          }
          readiness_probe {
            exec {
              command = ["pg_isready", "-U", "app"]
            }
            period_seconds = 5
          }
          security_context {
            run_as_non_root            = true
            allow_privilege_escalation = false
            capabilities {
              drop = ["ALL"]
            }
          }
          volume_mount {
            name       = "data"
            mount_path = "/var/lib/postgresql"
          }
          volume_mount {
            name       = "run"
            mount_path = "/var/run/postgresql"
          }
        }
        volume {
          name = "data"
          empty_dir {}
        }
        volume {
          name = "run"
          empty_dir {}
        }
      }
    }
  }
}

resource "kubernetes_service_v1" "db" {
  metadata {
    name      = var.name
    namespace = var.namespace
    labels    = local.labels
  }
  spec {
    selector = { app = var.name }
    port {
      port        = 5432
      target_port = 5432
    }
  }
}

output "endpoint" {
  value = "${var.name}.${var.namespace}.svc:5432"
}
output "credentials_secret" {
  value = kubernetes_secret_v1.db.metadata[0].name
}
EOF
printf 'name      = "pg-tofu"\nnamespace = "checkout"\nsize      = "small"\n' > terraform.tfvars
wc -l main.tf terraform.tfvars'''
L.step("Describe the database as code, then initialise",
       "Write one reusable definition of a safe PostgreSQL service, and download the providers it needs.",
       ["Slide 6", "~6 min"],
       [("Write the configuration", HCL_MAIN),
        ("Initialise", "tofu init", {"max_lines": 25})],
       why=["<code>main.tf</code> is the <b>whole definition</b>: a generated password, a Secret, a Deployment (non-root, dropped capabilities, resource limits, a readiness probe) and a Service. It follows the same restricted-profile rules as Module 1's golden path, so the cluster accepts it.",
            "<code>terraform.tfvars</code> holds the three <b>inputs</b>. The platform engineer copies this file per database; the 160-odd lines of definition never change.",
            "<code>tofu init</code> downloads the <b>providers</b> — plug-ins that talk to an API. Here: <code>kubernetes</code> 3.6.0 and <code>random</code> 3.9.1, pinned exactly. A pre-release 4.0.0 beta exists; we do not use it. Pinning is what makes yesterday's plan equal today's.",
            "<code>init</code> also writes <code>.terraform.lock.hcl</code>, which records the provider checksums. Commit it to Git."],
       check="The output ends with <b>OpenTofu has been successfully initialized!</b> and shows both providers installed.",
       story="<b>Friday 10:00.</b> Way 1: Marco writes the database as code. He has done it a hundred times; the file is long, but it only needs writing once.")

# ===================================================================== 4
L.step("Plan, apply, and use the database",
       "See exactly what will change <i>before</i> anything changes, then apply it and connect to the result.",
       ["Slide 7", "~5 min"],
       [("Preview the change", "tofu plan -out=tfplan 2>&1 | tail -30", {"max_lines": 34}),
        ("Apply the saved plan", "tofu apply tfplan", {"max_lines": 24}),
        ("Use the database", """kubectl -n checkout get deploy,svc,secret -l app=pg-tofu
kubectl -n checkout exec deploy/pg-tofu -- psql -U app -d app -tAc "select version()" | cut -c1-70""", {"max_lines": 12})],
       why=["<b>plan</b> is the heart of IaC: a <b>diff between your code and reality</b>, reviewed by a human <i>before</i> anything is touched. <code>-out=tfplan</code> saves it, so <code>apply</code> executes exactly what was reviewed and nothing else.",
            "Four resources are created: the password, the Secret, the Deployment and the Service. OpenTofu works out the order from references (the Deployment reads the Secret's name, so the Secret comes first).",
            "<code>apply</code> waits for the Deployment to roll out, so when it returns the database is <b>up</b>. The <code>psql</code> call proves a real PostgreSQL 18 answers.",
            "OpenTofu also wrote <code>terraform.tfstate</code> — its <b>memory</b> of what it created. Lose it and the tool no longer knows what it owns. Real teams keep state in a shared, locked, backed-up backend, which this course does not build."],
       check="Apply ends with <b>Apply complete! Resources: 4 added</b>, and <code>psql</code> prints a line beginning <code>PostgreSQL 18</code>.")

# ===================================================================== 5
L.step("Drift: when reality changes behind the tool's back",
       "Delete the Service by hand, then see when — and how — OpenTofu finds out.",
       ["Slide 8", "~4 min"],
       [("Break it by hand", """kubectl -n checkout delete svc pg-tofu
sleep 20
echo "--- 20 seconds later: is the Service back?"
kubectl -n checkout get svc pg-tofu 2>&1 | tail -1""", {"allow_fail": True}),
        ("Ask OpenTofu what it sees", "tofu plan -detailed-exitcode 2>&1 | tail -14; echo \"exit code: ${PIPESTATUS[0]}\"", {"allow_fail": True, "max_lines": 20}),
        ("Repair", "tofu apply -auto-approve 2>&1 | tail -4", {"max_lines": 8})],
       why=["Twenty seconds later the Service is <b>still gone</b>. OpenTofu runs only when someone runs it. Between runs nothing watches, nothing repairs — that is the defining property of the <b>plan/apply workflow</b>.",
            "<code>plan</code> compares the state file and the real world, sees the missing Service, and proposes to create it. <code>-detailed-exitcode</code> returns <b>2</b> when changes are pending — handy for a scheduled 'is anything drifting?' job.",
            "This is not a flaw; it is a <b>trade-off</b>. Human-reviewed, explicit changes suit shared foundations like networks and clusters. The cost is that drift lives until the next run. Keep this result in mind for Crossplane (step 10).",
            "<b>Note:</b> if the Service reappears on its own in your cluster, something else is reconciling it — which is exactly what the next half of the module builds, on purpose."],
       check="The Service is <b>NotFound</b> after 20 s, <code>plan</code> shows <b>1 to add</b> with exit code <b>2</b>, and <code>apply</code> restores it.",
       story="<b>Friday 11:00.</b> Priya deletes the Service to see what happens. Nothing happens. For a while. Marco: <i>“It is not broken — it is just not watching.”</i>")

# ===================================================================== 6
L.step("Destroy the IaC database",
       "Remove everything OpenTofu created, in the right order, and free the team's quota for the next half.",
       ["Slide 8", "~2 min"],
       [("Terminal", """tofu state list
tofu destroy -auto-approve 2>&1 | tail -4
echo "--- what is left in checkout?"
kubectl -n checkout get deploy""", {"max_lines": 16})],
       why=["<code>state list</code> shows the four things OpenTofu owns. <code>destroy</code> removes them in reverse dependency order and nothing else — it never touches <code>cart-api</code>, which it did not create.",
            "Cleanup being <b>one command that knows exactly what it owns</b> is a major IaC strength. Hand-made resources are the ones that get forgotten and keep costing money."],
       check="<b>Destroy complete! Resources: 4 destroyed.</b> and only <code>cart-api</code> remains.")

# ===================================================================== 7
L.step("Way 2 — a platform API: install Crossplane with Helm 4",
       "Install a controller that turns infrastructure into Kubernetes APIs developers can call, using Helm 4 as the docs describe.",
       ["Slide 10", "~4 min"],
       [("Terminal", f"""helm repo add crossplane-stable https://charts.crossplane.io/stable
helm repo update
helm install crossplane --namespace crossplane-system --create-namespace crossplane-stable/crossplane --version {VERS['crossplane']} --wait
kubectl -n crossplane-system get pods""", {"max_lines": 30})],
       why=[f"Crossplane <b>v{VERS['crossplane']}</b> (pinned with <code>--version</code>; the docs' own command pins nothing). <code>--wait</code> blocks until the pods are ready. Helm 4 uses <b>server-side apply</b> by default, as noted in Module 3.",
            "Two pods: the <b>core</b> controller, and an <b>rbac-manager</b> that creates roles for the APIs you define later. Crossplane itself does almost nothing until you give it <i>functions</i> and a <i>definition</i> of the API you want.",
            "Crossplane v2 changed a lot from v1: composite resources are <b>namespaced by default</b>, and Compositions run only as <b>pipelines of functions</b>. Older tutorials that use 'claims' or inline patch lists describe the v1 model."],
       check="Helm reports <b>STATUS: deployed</b> and two pods, <code>crossplane</code> and <code>crossplane-rbac-manager</code>, are <b>1/1 Running</b>.",
       story="<b>Friday 13:00.</b> Way 2. Marco installs Crossplane. The idea: instead of a platform engineer running a tool <i>for</i> the developer, the developer asks the cluster for a database and the cluster delivers it, and keeps delivering it.")

# ===================================================================== 8
L.step("Give Crossplane its functions — and only the permissions it needs",
       "Install the two functions the composition will use, and explicitly allow Crossplane to manage the objects a database is made of.",
       ["Slide 11", "~4 min"],
       [("Install the functions", f"""cat > functions.yaml <<'EOF'
apiVersion: pkg.crossplane.io/v1
kind: Function
metadata:
  name: function-go-templating
spec:
  package: xpkg.crossplane.io/crossplane-contrib/function-go-templating:{VERS['fn_go_templating']}
---
apiVersion: pkg.crossplane.io/v1
kind: Function
metadata:
  name: function-auto-ready
spec:
  package: xpkg.crossplane.io/crossplane-contrib/function-auto-ready:{VERS['fn_auto_ready']}
EOF
kubectl apply -f functions.yaml
kubectl wait function --all --for=condition=Healthy --timeout=180s
kubectl get functions""", {"max_lines": 12}),
        ("Grant least-privilege access", """cat > crossplane-rbac.yaml <<'EOF'
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: crossplane-compose-database-parts
  labels:
    rbac.crossplane.io/aggregate-to-crossplane: "true"
rules:
  - apiGroups: [""]
    resources: [secrets, services]
    verbs: [get, list, watch, create, update, patch, delete]
  - apiGroups: [apps]
    resources: [deployments]
    verbs: [get, list, watch, create, update, patch, delete]
EOF
kubectl apply -f crossplane-rbac.yaml""")],
       why=["A <b>function</b> is a small program Crossplane calls to decide <i>what objects a request needs</i>. <code>function-go-templating</code> renders Go templates (like Helm); <code>function-auto-ready</code> works out when the whole bundle is ready. Packages come from the public <code>xpkg.crossplane.io</code> registry.",
            "Crossplane installs each function as its own <b>pod</b> — you will see them in <code>crossplane-system</code>. 'Healthy' means the package was fetched, unpacked and the pod answers.",
            "Crossplane starts with <b>no</b> permission to create Deployments, Services or Secrets. The aggregated ClusterRole (label <code>rbac.crossplane.io/aggregate-to-crossplane</code>) grants exactly those three kinds and nothing else. Least privilege applies to the platform's own controller too."],
       check="Both functions show <code>INSTALLED True</code> and <code>HEALTHY True</code>.")

# ===================================================================== 9
XRD = r'''cat > database-xrd.yaml <<'EOF'
apiVersion: apiextensions.crossplane.io/v2
kind: CompositeResourceDefinition
metadata:
  name: databases.platform.fastbite.io
spec:
  scope: Namespaced
  group: platform.fastbite.io
  names:
    kind: Database
    plural: databases
  defaultCompositionRef:
    name: database-postgres
  versions:
    - name: v1alpha1
      served: true
      referenceable: true
      schema:
        openAPIV3Schema:
          type: object
          properties:
            spec:
              type: object
              description: A PostgreSQL database for one team.
              properties:
                size:
                  type: string
                  description: small = 250m CPU, medium = 500m CPU.
                  enum: [small, medium]
                  default: small
            status:
              type: object
              properties:
                endpoint:
                  type: string
                credentialsSecret:
                  type: string
EOF'''
COMP = r'''cat > database-composition.yaml <<'EOF'
apiVersion: apiextensions.crossplane.io/v1
kind: Composition
metadata:
  name: database-postgres
spec:
  compositeTypeRef:
    apiVersion: platform.fastbite.io/v1alpha1
    kind: Database
  mode: Pipeline
  pipeline:
    - step: render
      functionRef:
        name: function-go-templating
      input:
        apiVersion: gotemplating.fn.crossplane.io/v1beta1
        kind: GoTemplate
        source: Inline
        inline:
          template: |
            {{- $xr := .observed.composite.resource }}
            {{- $name := $xr.metadata.name }}
            {{- $ns := $xr.metadata.namespace }}
            {{- $size := $xr.spec.size | default "small" }}
            {{- $cpu := "250m" }}
            {{- $mem := "256Mi" }}
            {{- if eq $size "medium" }}
            {{- $cpu = "500m" }}
            {{- $mem = "512Mi" }}
            {{- end }}
            {{- $pw := sha256sum (printf "%s-fastbite" $xr.metadata.uid) | trunc 24 }}
            {{- $obs := .observed.resources | default (dict) }}
            {{- $dep := index $obs "deployment" | default (dict) }}
            {{- $ready := "False" }}
            {{- if eq (dig "resource" "status" "availableReplicas" 0 $dep | int) 1 }}
            {{- $ready = "True" }}
            {{- end }}
            ---
            apiVersion: v1
            kind: Secret
            metadata:
              name: {{ $name }}-credentials
              namespace: {{ $ns }}
              annotations:
                gotemplating.fn.crossplane.io/composition-resource-name: credentials
                gotemplating.fn.crossplane.io/ready: "True"
            stringData:
              username: app
              password: {{ $pw }}
              database: app
            ---
            apiVersion: apps/v1
            kind: Deployment
            metadata:
              name: {{ $name }}
              namespace: {{ $ns }}
              annotations:
                gotemplating.fn.crossplane.io/composition-resource-name: deployment
                gotemplating.fn.crossplane.io/ready: {{ $ready | quote }}
            spec:
              replicas: 1
              selector:
                matchLabels: {app: {{ $name }}}
              template:
                metadata:
                  labels: {app: {{ $name }}, platform.fastbite.io/managed-by: crossplane}
                spec:
                  securityContext:
                    runAsNonRoot: true
                    runAsUser: 70
                    runAsGroup: 70
                    fsGroup: 70
                    seccompProfile: {type: RuntimeDefault}
                  containers:
                    - name: postgres
                      image: postgres:18-alpine
                      ports: [{containerPort: 5432}]
                      env:
                        - {name: POSTGRES_USER, valueFrom: {secretKeyRef: {name: {{ $name }}-credentials, key: username}}}
                        - {name: POSTGRES_PASSWORD, valueFrom: {secretKeyRef: {name: {{ $name }}-credentials, key: password}}}
                        - {name: POSTGRES_DB, valueFrom: {secretKeyRef: {name: {{ $name }}-credentials, key: database}}}
                      resources:
                        requests: {cpu: 50m, memory: 128Mi}
                        limits: {cpu: {{ $cpu }}, memory: {{ $mem }}}
                      readinessProbe:
                        exec: {command: [pg_isready, -U, app]}
                        periodSeconds: 5
                      securityContext:
                        allowPrivilegeEscalation: false
                        capabilities: {drop: [ALL]}
                      volumeMounts:
                        - {name: data, mountPath: /var/lib/postgresql}
                        - {name: run, mountPath: /var/run/postgresql}
                  volumes:
                    - {name: data, emptyDir: {}}
                    - {name: run, emptyDir: {}}
            ---
            apiVersion: v1
            kind: Service
            metadata:
              name: {{ $name }}
              namespace: {{ $ns }}
              annotations:
                gotemplating.fn.crossplane.io/composition-resource-name: service
                gotemplating.fn.crossplane.io/ready: "True"
            spec:
              selector: {app: {{ $name }}}
              ports: [{port: 5432, targetPort: 5432}]
            ---
            apiVersion: {{ $xr.apiVersion }}
            kind: {{ $xr.kind }}
            status:
              endpoint: {{ $name }}.{{ $ns }}.svc:5432
              credentialsSecret: {{ $name }}-credentials
    - step: auto-ready
      functionRef:
        name: function-auto-ready
EOF
wc -l database-xrd.yaml database-composition.yaml'''
L.step("Define the platform API: the Database resource",
       "Write the <b>interface</b> developers will see (an XRD) and the <b>recipe</b> behind it (a Composition), then look at the new API as a developer would.",
       ["Slides 12–13", "~8 min"],
       [("Write the interface and the recipe", XRD + "\n" + COMP),
        ("Install both and wait for the API to exist", """kubectl apply -f database-xrd.yaml -f database-composition.yaml
kubectl wait xrd/databases.platform.fastbite.io --for=condition=Established --timeout=60s
kubectl api-resources --api-group=platform.fastbite.io""", {"max_lines": 12}),
        ("Read the API's own documentation", "kubectl explain database.spec", {"max_lines": 16})],
       why=["The <b>XRD</b> (<code>CompositeResourceDefinition</code>, <code>apiextensions.crossplane.io/v2</code>) declares a <b>new Kubernetes API</b>: kind <code>Database</code> in group <code>platform.fastbite.io</code>, namespaced, with one field, <code>size</code>, restricted to <code>small</code> or <code>medium</code>. That is the <b>entire surface a developer sees</b>.",
            "The <b>Composition</b> is the platform team's recipe: one <i>pipeline</i> with two steps. Step 1 renders a Secret, a Deployment, a Service and the Database's own status. Step 2 (<code>function-auto-ready</code>) works out when the bundle is ready.",
            "<b>Honest caveat:</b> the password is derived from the object's unique ID so it stays stable between runs without storing state. That is fine for a lab and <b>not</b> how you would manage production secrets — Module 12 shows how it can be guessed and replaces it with a random one. A secret manager is the next step.",
            "<code>kubectl explain</code> shows the API's documentation, taken from the XRD's descriptions. <b>Self-service is only real if developers can discover how to use it</b> without asking you."],
       check="The <code>databases</code> API appears under <code>platform.fastbite.io/v1alpha1</code>, and <code>explain</code> prints the <code>size</code> field with its description.",
       story="<b>Friday 13:45.</b> Marco writes the recipe. It is long. Priya asks why. <i>“Because it is the last time anyone writes it. Now watch how little <b>you</b> have to.”</i>")

# ===================================================================== 10
L.step("Self-service: the developer asks for a database",
       "Let a checkout developer — not an admin — request a database with six lines of YAML, and time it.",
       ["Slide 14", "~6 min"],
       [("Allow developers to request databases", """cat >> ../arch-lab/onboarding/developer-role.yaml <<'EOF'
  - apiGroups: [platform.fastbite.io]
    resources: [databases]
    verbs: [get, list, watch, create, update, patch, delete]
EOF
kubectl apply --server-side --field-manager=fastbite-platform --force-conflicts -f ../arch-lab/onboarding/developer-role.yaml
who="--as=priya --as-group=team-checkout"
echo "priya can create databases in checkout: $(kubectl auth can-i create databases.platform.fastbite.io -n checkout $who)"
echo "priya can create databases in payments: $(kubectl auth can-i create databases.platform.fastbite.io -n payments $who)"
echo "priya can create deployments in checkout: $(kubectl auth can-i create deployments -n checkout $who)"
"""),
        ("Priya requests a database", """cat > cart-db.yaml <<'EOF'
apiVersion: platform.fastbite.io/v1alpha1
kind: Database
metadata:
  name: cart-db
  namespace: checkout
spec:
  size: small
EOF
start=$(date +%s)
kubectl apply -f cart-db.yaml --as=priya --as-group=team-checkout
kubectl -n checkout wait database/cart-db --for=condition=Ready --timeout=180s
echo "ready after $(( $(date +%s) - start )) s"
kubectl -n checkout get database cart-db""", {"max_lines": 12}),
        ("Look at what Crossplane built, and use it", """kubectl -n checkout get deploy,svc,secret -l crossplane.io/composite=cart-db
kubectl -n checkout get database cart-db -o jsonpath='{.status}'; echo
kubectl -n checkout exec deploy/cart-db -- psql -U app -d app -tAc "select current_user, split_part(version(), ' ', 2)" """, {"max_lines": 14})],
       why=["Priya applies the request <b>as herself</b> (<code>--as=priya</code>). She may create <code>databases</code> but <b>not</b> Deployments — and she does not need to. <b>Crossplane</b>, with its own narrow permissions, creates the Deployment, Service and Secret on her behalf. The platform acts for the developer without handing the developer extra power.",
            "The request is <b>six lines</b>: a name, a namespace and a size. Compare with the 160-odd lines of HCL and the platform engineer needed for Way 1.",
            "The XR's <code>status</code> was filled by the composition: the <b>endpoint</b> and the <b>Secret</b> holding credentials. That is the contract the application uses — no hunting through other people's code.",
            "The role file lives in Module 3's <code>arch-lab/onboarding</code>. Extending it there, then re-applying, is platform-as-code in action: the new permission reaches <b>every team</b> from one reviewed change."],
       check="Priya can create <b>databases</b> (yes in checkout, no in payments) but <b>not</b> deployments; the Database reaches <code>READY True</code>; <code>psql</code> connects as <code>app</code>.",
       story="<b>Friday 14:15.</b> Priya types six lines. The database is ready before she finishes her coffee. She never learned what a PodDisruptionBudget is, and she never had to.")

# ===================================================================== 11
L.step("Self-healing: the contrast with Way 1",
       "Delete the same Service by hand that you deleted from the IaC database, and watch what happens this time.",
       ["Slide 15", "~3 min"],
       [("Terminal", """kubectl -n checkout delete svc cart-db
start=$(date +%s)
until kubectl -n checkout get svc cart-db >/dev/null 2>&1; do sleep 1; done
echo "Service recreated after $(( $(date +%s) - start )) s — nobody ran anything"
kubectl -n checkout get database cart-db""", {"max_lines": 8})],
       why=["Way 1: the missing Service stayed missing until someone ran <code>plan</code>. Way 2: Crossplane runs a <b>control loop</b> — it constantly compares the request with reality and <b>repairs differences automatically</b>. This is the same pattern Kubernetes itself uses for Deployments.",
            "Neither is 'better'. IaC's <b>explicit, reviewed, human-run</b> changes suit foundations that change rarely and carry high blast radius (clusters, networks). Crossplane's <b>continuous reconciliation behind a developer API</b> suits resources developers request often. Mature platforms use both — OpenTofu to build the cluster Crossplane runs on."],
       check="The Service is recreated within seconds and the Database is still <code>READY True</code>.")

# ===================================================================== 12
L.step("Test the guardrails on the new API",
       "Ask for something invalid, then ask for something valid that exceeds the team's quota. Two different layers should say no.",
       ["Slide 16", "~5 min"],
       [("An invalid size is rejected immediately", """cat > bad-size.yaml <<'EOF'
apiVersion: platform.fastbite.io/v1alpha1
kind: Database
metadata: {name: huge-db, namespace: checkout}
spec: {size: huge}
EOF
kubectl apply -f bad-size.yaml --as=priya --as-group=team-checkout 2>&1 | cut -c1-260""", {"allow_fail": True}),
        ("A valid request that does not fit the quota", """cat > big-db.yaml <<'EOF'
apiVersion: platform.fastbite.io/v1alpha1
kind: Database
metadata: {name: big-db, namespace: checkout}
spec: {size: medium}
EOF
kubectl apply -f big-db.yaml --as=priya --as-group=team-checkout
kubectl -n checkout wait database/big-db --for=condition=Ready --timeout=40s
kubectl -n checkout get database big-db
kubectl -n checkout get events --field-selector reason=FailedCreate -o custom-columns=OBJECT:.involvedObject.name,MESSAGE:.message | grep '^big-db' | tail -1 | cut -c1-300""", {"allow_fail": True, "max_lines": 14}),
        ("Remove the oversized request", "kubectl -n checkout delete database big-db --as=priya --as-group=team-checkout\nkubectl -n checkout get deploy")],
       why=["<b>Layer 1 — schema:</b> the XRD's <code>enum</code> rejects <code>huge</code> at the API server, instantly, with a message naming the allowed values. Bad input never reaches the composition.",
            "<b>Layer 2 — quota:</b> <code>medium</code> is a valid size, so the request is accepted and Crossplane builds the bundle. But the Deployment's pod needs <b>500m</b> of CPU limit; <code>cart-api</code> and <code>cart-db</code> already use 650m of the team's 1000m. Module 3's ResourceQuota stops the pod. The Database stays <b>not Ready</b> and the event names the exact limit.",
            "Notice that the quota — built for a different purpose in a different module — protects this new API <b>for free</b>. Guardrails compose. A platform that stacks <b>schema</b>, <b>admission</b>, <b>quota</b> and <b>RBAC</b> needs no custom code for each new resource type.",
            "The wait of 40 seconds <b>timing out</b> is the expected result here, not a failure."],
       check="<code>huge</code> is rejected with <b>Unsupported value</b>; <code>big-db</code> never becomes Ready and an <b>exceeded quota</b> event appears; deleting it leaves <code>cart-api</code> and <code>cart-db</code>.",
       story="<b>Friday 15:30.</b> Priya tries to be clever and asks for a <code>medium</code>. The platform says yes — then the quota says not yet. She files a request for more quota, with data. That is how it should feel.")

# ===================================================================== 13
L.step("Record what you built and compare the two ways",
       "Mark <code>data</code> as built in the inventory, update the architecture snapshot, and put numbers on Way 1 versus Way 2.",
       ["Slide 17", "~4 min"],
       [("Update the inventory and snapshot", """sed -i 's/^data,\\(.*\\),planned$/data,\\1,built/' ../arch-lab/capabilities.csv
(cd ../arch-lab && ./coverage.sh)
built=$(awk -F, 'NR>1 && $5=="built"' ../arch-lab/capabilities.csv | wc -l); total=$(($(wc -l < ../arch-lab/capabilities.csv)-1))
kubectl -n platform-system patch configmap platform-architecture --type merge \\
  -p "{\\"data\\":{\\"capabilities_built\\":\\"$built/$total\\",\\"data_service\\":\\"Database XRD platform.fastbite.io/v1alpha1 (Crossplane)\\"}}"
kubectl -n platform-system get cm platform-architecture -o jsonpath='{.data}'; echo""", {"max_lines": 14}),
        ("Compare the two ways", """echo "                        Way 1 (OpenTofu)        Way 2 (Crossplane)"
printf 'developer-written lines  %-23s %s\\n' "$(wc -l < terraform.tfvars) (+ must ask a platform eng.)" "$(wc -l < cart-db.yaml) (self-service)"
printf 'platform-written lines   %-23s %s\\n' "$(wc -l < main.tf)" "$(( $(wc -l < database-xrd.yaml) + $(wc -l < database-composition.yaml) ))"
printf 'repairs drift by itself  %-23s %s\\n' "no (next plan/apply)" "yes (continuous)"
printf 'reviewed change preview  %-23s %s\\n' "yes (tofu plan)" "no built-in plan"
""")],
       why=["Both ways have a cost. Way 2's <b>platform-written</b> lines are higher (the XRD and the composition) — you pay once, up front, to make every later request tiny. Way 1 is cheaper to write and richer for review, but the developer cannot self-serve it.",
            "The rule of thumb: <b>build the foundation with IaC; offer capabilities to developers through an API.</b> In Module 8 the same Git-driven delivery will manage both.",
            "You now have <b>5 of 14</b> capabilities built, and the resource plane has a data service. The architecture snapshot in the cluster says so."],
       check="Coverage shows the <code>resource</code> plane improved (data built), the snapshot shows <code>5/14</code>, and the comparison table prints.")

meta = ["Level: intermediate", "~110 min", "Needs: Modules 1–3", "Uses: OpenTofu, Helm 4, Crossplane"]
mod = dict(
    title="Module 4 Lab — Infrastructure Foundations: IaC and Platform APIs",
    eyebrow="Platform Engineering & DevEx · Module 4",
    intro="One problem, two solutions. Provision a PostgreSQL database for the checkout team with OpenTofu, then offer the same capability as a self-service API with Crossplane — and measure the difference.",
    meta=meta,
    story="<p>The checkout team's cart service needs a database. Marco solves it twice so the team can feel the trade-off: <b>Way 1</b>, infrastructure as code that a platform engineer runs; <b>Way 2</b>, a platform API that developers call themselves. Both run on the <code>fastbite-platform</code> cluster from Module 1, inside the checkout namespace from Module 3.</p>"
          "<p><b>What is real:</b> every apply, plan, deployment, drift, repair and rejection in this lab ran for real. The database is PostgreSQL 18 running in the cluster so the lab needs no cloud account; the same patterns apply to a managed cloud database (AWS RDS, Azure, Google Cloud SQL) by swapping the provider.</p>",
    steps=L.steps,
    cleanup="<p><b>Keep Crossplane, the Database API and <code>cart-db</code></b> — Module 5 (the portal) shows them in the catalog. To remove the Crossplane half: <code>kubectl delete database cart-db -n checkout</code>, then <code>helm uninstall crossplane -n crossplane-system</code>. The OpenTofu half was already destroyed in step 6.</p>",
    summary="<ul class=\"rules\"><li><b>OpenTofu</b> workflow end to end: init, plan, apply, drift detection, destroy — with pinned providers.</li><li>A real <b>Crossplane v2.5</b> install with Helm 4, two functions and least-privilege RBAC.</li><li>A custom <b>Database API</b> (XRD + Composition) developers can call with six lines.</li><li><b>Layered guardrails</b> demonstrated: schema, RBAC and quota.</li><li>An evidence-based view of <b>when to use IaC and when to use a platform API</b>.</li></ul>",
)
(MOD / "demo.html").write_text(lab_page(mod))
dest = MOD / "infra-lab"
if dest.exists(): shutil.rmtree(dest)
for junk in (".terraform", "tfplan", "terraform.tfstate.backup", "bin"):
    p = WORK / "infra-lab" / junk
    if p.is_dir(): shutil.rmtree(p, ignore_errors=True)
    elif p.exists(): p.unlink()
shutil.copytree(WORK / "infra-lab", dest)
print("lab built:", len(L.steps), "steps")
