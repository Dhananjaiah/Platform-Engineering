import sys, os, pathlib, shutil, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from common import *

VERS = check_versions()
MOD = ROOT / "Module10-Platform-APIs-CLIs"
MOD.mkdir(parents=True, exist_ok=True)
FILES = pathlib.Path(__file__).parent / "m10_files"
WORK = pathlib.Path(tempfile.mkdtemp(prefix="m10-"))

def heredoc(path, src, mode=None):
    body = f"mkdir -p {pathlib.Path(path).parent}\ncat > {path} <<'EOF'\n{(FILES / src).read_text().rstrip()}\nEOF"
    return body + (f"\nchmod +x {path}" if mode else "")

# ---- recreate what Modules 5 to 9 left behind in the inventory (see SANDBOX-NOTES.md)
shutil.copytree(ROOT / "Module03-Platform-Architecture" / "arch-lab", WORK / "arch-lab")
run("""sed -i 's/^data,\\(.*\\),planned$/data,\\1,built/; s/^portal,\\(.*\\),planned$/portal,\\1,built/; s/^build_test,\\(.*\\),planned$/build_test,\\1,built/; s/^artifact_storage,\\(.*\\),planned$/artifact_storage,\\1,built/; s/^deliver_verify,\\(.*\\),planned$/deliver_verify,\\1,built/; s/^dev_environments,\\(.*\\),planned$/dev_environments,\\1,built/' arch-lab/capabilities.csv""", WORK)
L = Lab(WORK / "api-lab")
pre = run("kubectl get crd databases.platform.fastbite.io -o name; kubectl get functions -o name", WORK, allow_fail=True)
if "databases.platform" not in pre or "function-go-templating" not in pre:
    raise SystemExit("Earlier-module state missing:\n" + pre)
WHO = "--as=priya --as-group=team-checkout"

# ------------------------------------------------------------------ 1
L.step("Check what Module 4 left behind, and discover it",
       "Confirm Crossplane and the Database API are there, then explore the API the way a developer would: with the platform's own documentation.",
       ["Slides 3, 5", "~6 min"],
       [("Terminal", """kubectl get functions --no-headers | awk '{print $1, "healthy:", $3}'
kubectl api-resources --api-group=platform.fastbite.io
kubectl explain database.spec""", {"from_parent": True, "max_lines": 20}),
        ("Create this module's lab folder", 'mkdir -p api-lab && cd api-lab && echo "now in: $(basename "$PWD")"', {"from_parent": True})],
       why=["Module 4 turned a database into <b>an API</b>: <code>databases.platform.fastbite.io</code>. It is a real Kubernetes resource, so the cluster already knows how to <b>list and document it</b>.",
            "<code>kubectl explain</code> prints the descriptions the platform wrote in the schema. A developer can learn what to ask for <b>without opening a wiki</b>. That is the first test of a good API: can a newcomer find out what it does?",
            "This module adds a second platform API, and a command line on top of both."],
       check="Both functions are healthy, <code>databases</code> is listed under <code>platform.fastbite.io</code>, and <code>kubectl explain</code> shows the <code>size</code> field with its description.",
       story="<b>Monday 09:00.</b> Priya can now get a database with seven lines of YAML and a personal environment with a script. Marco's next question: what does she have to <i>remember</i>?",
       folder="folder that holds arch-lab/")

# ------------------------------------------------------------------ 2
XRD = r'''cat > environment-xrd.yaml <<'EOF'
apiVersion: apiextensions.crossplane.io/v2
kind: CompositeResourceDefinition
metadata:
  name: environments.platform.fastbite.io
spec:
  scope: Cluster
  group: platform.fastbite.io
  names:
    kind: Environment
    plural: environments
  defaultCompositionRef:
    name: environment-personal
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
              description: A private place for one developer to try changes.
              required: [owner]
              properties:
                owner:
                  type: string
                  description: Username of the person who owns this environment.
                  minLength: 2
                  maxLength: 30
                  pattern: '^[a-z][a-z0-9-]*$'
                size:
                  type: string
                  description: small = 200m CPU and 6 pods, medium = 400m CPU and 10 pods.
                  enum: [small, medium]
                  default: small
            status:
              type: object
              properties:
                namespace:
                  type: string
                  description: The namespace that was created.
EOF
wc -l environment-xrd.yaml'''
L.step("Design the Environment API",
       "Write the schema developers will see: two fields, one required, with limits and a default.",
       ["Slide 6", "~6 min"],
       [("Write the API definition", XRD, {"max_lines": 4})],
       why=["Module 9's <code>devenv.sh</code> took a name and made a namespace. As an <b>API</b>, the same idea is a resource with a <b>schema</b>: what you may ask for, what is required, what the limits are.",
            "Only <b>two fields</b>. <code>owner</code> is required and must look like a username. <code>size</code> can only be <code>small</code> or <code>medium</code>, and defaults to small. <b>A small API is easy to learn and hard to misuse.</b>",
            "Every field has a <b>description</b>. Those become the text <code>kubectl explain</code> shows, and what a portal or CLI can show too. Writing them is part of the design.",
            "<code>scope: Cluster</code> because a namespace belongs to the cluster, not to another namespace."],
       check="The file prints a line count of about <code>40</code> lines.",
       story="<b>Monday 09:30.</b> Marco writes down what a developer should have to say to get a place to work. It fits in two fields.")

# ------------------------------------------------------------------ 3
COMP = r'''cat > environment-composition.yaml <<'EOF'
apiVersion: apiextensions.crossplane.io/v1
kind: Composition
metadata:
  name: environment-personal
spec:
  compositeTypeRef:
    apiVersion: platform.fastbite.io/v1alpha1
    kind: Environment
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
            {{- $size := $xr.spec.size | default "small" }}
            {{- $cpu := "200m" }}{{- $rcpu := "100m" }}{{- $mem := "256Mi" }}{{- $rmem := "128Mi" }}{{- $pods := "6" }}
            {{- if eq $size "medium" }}
            {{- $cpu = "400m" }}{{- $rcpu = "200m" }}{{- $mem = "512Mi" }}{{- $rmem = "256Mi" }}{{- $pods = "10" }}
            {{- end }}
            ---
            apiVersion: v1
            kind: Namespace
            metadata:
              name: {{ $name }}
              annotations:
                gotemplating.fn.crossplane.io/composition-resource-name: namespace
                gotemplating.fn.crossplane.io/ready: "True"
              labels:
                platform.fastbite.io/kind: personal-environment
                platform.fastbite.io/owner: {{ $xr.spec.owner }}
                pod-security.kubernetes.io/enforce: restricted
            ---
            apiVersion: v1
            kind: ResourceQuota
            metadata:
              name: personal-quota
              namespace: {{ $name }}
              annotations:
                gotemplating.fn.crossplane.io/composition-resource-name: quota
                gotemplating.fn.crossplane.io/ready: "True"
            spec:
              hard:
                limits.cpu: {{ $cpu | quote }}
                limits.memory: {{ $mem | quote }}
                requests.cpu: {{ $rcpu | quote }}
                requests.memory: {{ $rmem | quote }}
                pods: {{ $pods | quote }}
            ---
            apiVersion: rbac.authorization.k8s.io/v1
            kind: RoleBinding
            metadata:
              name: owner
              namespace: {{ $name }}
              annotations:
                gotemplating.fn.crossplane.io/composition-resource-name: owner-binding
                gotemplating.fn.crossplane.io/ready: "True"
            roleRef: {apiGroup: rbac.authorization.k8s.io, kind: ClusterRole, name: fastbite-developer}
            subjects:
              - {apiGroup: rbac.authorization.k8s.io, kind: User, name: {{ $xr.spec.owner }}}
            ---
            apiVersion: {{ $xr.apiVersion }}
            kind: {{ $xr.kind }}
            status:
              namespace: {{ $name }}
    - step: auto-ready
      functionRef:
        name: function-auto-ready
EOF
cat > crossplane-rbac-env.yaml <<'EOF'
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: crossplane-compose-environment-parts
  labels:
    rbac.crossplane.io/aggregate-to-crossplane: "true"
rules:
  - apiGroups: [""]
    resources: [namespaces, resourcequotas]
    verbs: [get, list, watch, create, update, patch, delete]
  - apiGroups: [rbac.authorization.k8s.io]
    resources: [rolebindings]
    verbs: [get, list, watch, create, update, patch, delete]
  - apiGroups: [rbac.authorization.k8s.io]
    resources: [clusterroles]
    verbs: [bind]
    resourceNames: [fastbite-developer]
EOF
wc -l environment-composition.yaml crossplane-rbac-env.yaml'''
L.step("Say what an environment contains",
       "Write the recipe: a namespace, a quota and a role binding for the owner. Then give Crossplane exactly the permissions the recipe needs.",
       ["Slide 7", "~7 min"],
       [("Write the composition and its permissions", COMP, {"max_lines": 6})],
       why=["The <b>composition</b> is Module 9's <code>devenv.sh</code> written as data: the <b>namespace</b> with the restricted profile, a <b>quota</b> that depends on <code>size</code>, and a <b>role binding</b> so the owner can use it.",
            "Developers see the two-field API. They <b>never see this file</b>. The platform team can change what an environment contains without anyone's request changing.",
            "Look at the permissions. Crossplane may create namespaces, quotas and role bindings, and <b>bind</b> only one role: <code>fastbite-developer</code>. Without <code>bind</code>, Kubernetes would refuse to let a controller hand out a role it does not itself hold. <b>It cannot grant anything stronger.</b>"],
       check="Two files are written, about <code>90</code> lines for the composition and <code>20</code> for the permissions.")

# ------------------------------------------------------------------ 4
L.step("Install the API and create one environment",
       "Register the API with the cluster, then create an environment for Marco as the platform admin.",
       ["Slide 8", "~6 min"],
       [("Install", """kubectl apply -f crossplane-rbac-env.yaml -f environment-xrd.yaml -f environment-composition.yaml
kubectl wait xrd/environments.platform.fastbite.io --for=condition=Established --timeout=120s
kubectl api-resources --api-group=platform.fastbite.io""", {"max_lines": 12, "timeout": 200}),
        ("Create an environment for Marco", """cat > env-marco.yaml <<'EOF'
apiVersion: platform.fastbite.io/v1alpha1
kind: Environment
metadata: {name: dev-marco}
spec: {owner: marco}
EOF
start=$SECONDS
kubectl apply -f env-marco.yaml
kubectl wait environment/dev-marco --for=condition=Ready --timeout=120s
echo "ready after $((SECONDS-start)) s"
kubectl get environment dev-marco
kubectl get ns dev-marco -L platform.fastbite.io/owner,pod-security.kubernetes.io/enforce
kubectl -n dev-marco get resourcequota,rolebinding""", {"max_lines": 16, "timeout": 200})],
       why=["Two new resource types appeared in the cluster: <code>environments</code> is now a kind like <code>databases</code>. <code>size</code> was not in Marco's request, so it was <b>defaulted</b> to small.",
            "One object, three results: a <b>namespace</b> (restricted, with the owner label), a <b>quota</b> and a <b>role binding</b>. Crossplane keeps them in line with the request. Delete the namespace and it comes back.",
            "This is the same pattern as Module 4's database, applied to something <b>else</b>. That is what a platform API gives you: <b>one way to build many things</b>."],
       check="<code>environments</code> is listed, the environment becomes <code>Ready</code>, and the namespace <code>dev-marco</code> has a quota and a role binding.",
       story="<b>Monday 10:00.</b> Marco tries his own API first. He asks for an environment and gets one.")

# ------------------------------------------------------------------ 5
ROLE = r'''cat > developer-environments.yaml <<'EOF'
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata: {name: fastbite-environments}
rules:
  - apiGroups: [platform.fastbite.io]
    resources: [environments]
    verbs: [get, list, watch, create, update, patch, delete]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata: {name: team-environments}
roleRef: {apiGroup: rbac.authorization.k8s.io, kind: ClusterRole, name: fastbite-environments}
subjects:
  - {apiGroup: rbac.authorization.k8s.io, kind: Group, name: team-checkout}
  - {apiGroup: rbac.authorization.k8s.io, kind: Group, name: team-payments}
  - {apiGroup: rbac.authorization.k8s.io, kind: Group, name: team-catalog}
EOF
kubectl apply -f developer-environments.yaml
echo "priya can create environments: $(kubectl auth can-i create environments %(who)s 2>/dev/null)"'''
HOLE = r'''who="%(who)s"
cat > env-priya.yaml <<'EOF'
apiVersion: platform.fastbite.io/v1alpha1
kind: Environment
metadata: {name: dev-priya}
spec: {owner: priya}
EOF
cat > env-sam.yaml <<'EOF'
apiVersion: platform.fastbite.io/v1alpha1
kind: Environment
metadata: {name: dev-sam}
spec: {owner: sam}
EOF
echo "--- Priya creates her own"
kubectl apply -f env-priya.yaml $who
echo "--- Priya creates one for someone else"
kubectl apply -f env-sam.yaml $who
echo "--- Priya deletes Marco's"
kubectl delete environment dev-marco --wait=false $who
sleep 3
kubectl get environments''' % dict(who=WHO)
L.step("Open it to developers, and find the gap",
       "Let Priya create environments, then try the things she should not be able to do.",
       ["Slide 9", "~8 min"],
       [("Give the three teams access", ROLE % dict(who=WHO), {"max_lines": 6}),
        ("Try it as Priya", HOLE, {"max_lines": 14, "timeout": 200})],
       why=["The role lets developers <b>create, change, list and delete</b> environments, and nothing else. That is the usual answer to \"who may use this API?\" And it is <b>not enough</b>.",
            "Look at the three results. Priya created her own. Fine. She also created one <b>for Sam</b>, and she <b>deleted Marco's</b>. The API <b>accepted every request</b>, because each was a valid object and she was allowed to create and delete environments.",
            "This is the lesson from Module 3 again: <b>an accepted request is not necessarily a correct one</b>. A role says <i>what kind of thing</i> you may touch. It cannot say <i>whose</i>. For that the platform needs a rule about identity."],
       check="Priya's own environment is accepted, the one for Sam is accepted, and <b>dev-marco is being deleted</b>. All three should worry you.",
       story="<b>Monday 11:00.</b> Priya has access. In a quiet moment she wonders what happens if she asks for something that is not hers. Nothing stops her.")

# ------------------------------------------------------------------ 6
VAP = r'''cat > environment-owner-policy.yaml <<'EOF'
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingAdmissionPolicy
metadata: {name: environment-owner-is-caller}
spec:
  failurePolicy: Fail
  matchConstraints:
    resourceRules:
      - apiGroups: [platform.fastbite.io]
        apiVersions: ["*"]
        operations: [CREATE, UPDATE, DELETE]
        resources: [environments]
  matchConditions:
    - name: people-only
      expression: "request.userInfo.groups.exists(g, g.startsWith('team-'))"
  validations:
    - expression: "request.operation == 'DELETE' ? oldObject.spec.owner == request.userInfo.username : object.spec.owner == request.userInfo.username"
      message: "you can only manage your own environment: spec.owner must be your own username"
    - expression: "request.operation == 'DELETE' || object.metadata.name == 'dev-' + object.spec.owner"
      message: "the environment name must be dev-<owner>"
---
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingAdmissionPolicyBinding
metadata: {name: environment-owner-is-caller}
spec:
  policyName: environment-owner-is-caller
  validationActions: [Deny]
EOF
kubectl delete environment dev-sam > /dev/null
kubectl wait --for=delete environment/dev-marco --timeout=120s > /dev/null 2>&1 || true
kubectl apply -f env-marco.yaml > /dev/null
kubectl wait environment/dev-marco --for=condition=Ready --timeout=120s > /dev/null
kubectl apply -f environment-owner-policy.yaml
sleep 8
echo "(the gap is closed; dev-sam removed and dev-marco restored by the platform team)"'''
TRY = r'''who="%(who)s"
echo "--- Priya creates one for Sam"
kubectl apply -f env-sam.yaml $who 2>&1 | sed 's/.*denied request: /denied: /'
echo "--- Priya deletes Marco's"
kubectl delete environment dev-marco $who 2>&1 | sed 's/.*denied request: /denied: /'
echo "--- Priya re-applies her own"
kubectl apply -f env-priya.yaml $who
echo "--- the platform admin is not affected"
kubectl apply -f env-sam.yaml
kubectl delete -f env-sam.yaml --wait=false
kubectl get environments --no-headers | awk '{print $1}' ''' % dict(who=WHO)
L.step("Close the gap with a rule about identity",
       "Add an admission policy that ties each environment to the person who is asking, and test it as Priya.",
       ["Slides 10–11", "~9 min"],
       [("Restore the state, then add the rule", VAP, {"max_lines": 6, "timeout": 120}),
        ("Try again as Priya", TRY, {"max_lines": 14, "allow_fail": True})],
       why=["A <b>ValidatingAdmissionPolicy</b> is a rule the API server runs on every request, written in a small expression language (CEL). This one says: <b>spec.owner must be the caller's own username</b>, and the name must be <code>dev-&lt;owner&gt;</code>. For delete it checks the object being removed.",
            "<code>matchConditions</code> makes the rule apply <b>only to developers</b>, that is, members of a <code>team-*</code> group. Crossplane itself is a system account that updates these objects all the time, and it must not be blocked; platform admins are not developers either. <b>Developers are checked; controllers and admins are not.</b> (A common mistake is to exempt only <code>system:masters</code>. In this cluster the admin belongs to a different group, so that rule would have blocked the admin too. Test the exemption, not just the rule.)",
            "Now the same requests are <b>refused, with a reason Priya can read</b>. Creating her own still works, and so does the admin.",
            "The role answers <i>what may you touch</i>. The policy answers <i>whose is it</i>. <b>You need both.</b>"],
       check="Both attempts print <code>denied:</code> with the owner message, Priya's own environment is accepted, and the admin can still create and delete one for Sam.",
       story="<b>Monday 11:30.</b> Marco restores what was deleted, writes one rule, and tests it. The same requests now fail, with a clear message.")

# ------------------------------------------------------------------ 7
BAD = r'''who="%(who)s"
cat > bad-size.yaml <<'EOF'
apiVersion: platform.fastbite.io/v1alpha1
kind: Environment
metadata: {name: dev-test}
spec: {owner: priya, size: huge}
EOF
cat > bad-owner.yaml <<'EOF'
apiVersion: platform.fastbite.io/v1alpha1
kind: Environment
metadata: {name: dev-test}
spec: {owner: "Priya!"}
EOF
cat > no-owner.yaml <<'EOF'
apiVersion: platform.fastbite.io/v1alpha1
kind: Environment
metadata: {name: dev-nobody}
spec: {size: small}
EOF
for f in bad-size bad-owner no-owner; do echo "--- $f"; kubectl apply -f $f.yaml $who 2>&1 | cut -c1-230; done''' % dict(who=WHO)
L.step("Bad requests never get in",
       "Send three invalid requests and read the raw errors.",
       ["Slide 12", "~5 min"],
       [("Try them", BAD, {"max_lines": 12, "allow_fail": True})],
       why=["The <b>schema</b> refuses all three <b>before the policy even runs</b>: a size that is not allowed, an owner that is not a valid username, and a missing required field. Nothing reached Crossplane.",
            "The messages are accurate, but they are the <b>API server's words</b>: \"Unsupported value\", \"spec.owner in body should match\". A developer who has not met Kubernetes will not know what to do with them.",
            "That is what the <b>command line</b> is for. It cannot make the API safer. It can make the API <b>kinder</b>."],
       check="Three different messages: an unsupported value for <code>size</code>, a pattern mismatch for <code>owner</code>, and a required field missing.")

# ------------------------------------------------------------------ 8
L.step("Write the command line",
       "Wrap both platform APIs in one small command, <code>fb</code>, with help, friendly errors, and JSON output.",
       ["Slide 13", "~8 min"],
       [("Write the command", heredoc("fb", "fb", mode=True) + "\nwc -l fb", {"max_lines": 3}),
        ("Read its help", """./fb --help
echo
./fb env --help | head -8""", {"max_lines": 24})],
       why=["<code>fb</code> is about <b>120 lines of Python</b> and no libraries. It does not hold any secret or any power of its own: it calls <code>kubectl</code> with <b>the developer's own identity</b>, so the API, the role and the policy you just wrote still decide everything. <b>A CLI is a friendlier door into the same room.</b>",
            "Look at how it is organised: <b>nouns and verbs</b> (<code>fb env create</code>, <code>fb db list</code>), <b>help on every level</b>, and the same words the API uses. A developer who learns one command can guess the next.",
            "In the lab, <code>FB_USER</code> and <code>FB_GROUP</code> stand in for being logged in. A real CLI reads the identity from the developer's kubeconfig."],
       check="<code>fb --help</code> lists <code>env</code>, <code>db</code>, <code>whoami</code> and <code>explain</code>, and <code>fb env --help</code> lists <code>create</code>, <code>list</code> and <code>delete</code>.",
       story="<b>Monday 13:00.</b> Marco notices that Priya has to remember three different tools and their flags. He wraps them in one command.")

# ------------------------------------------------------------------ 9
USE = r'''export FB_USER=priya FB_GROUP=team-checkout
kubectl delete environment dev-priya --wait=true > /dev/null
for i in $(seq 1 90); do kubectl get ns dev-priya > /dev/null 2>&1 || break; sleep 1; done
./fb whoami
echo "--- create"
start=$SECONDS
./fb env create
echo "took $((SECONDS-start)) s"
echo "--- list"
./fb env list
echo "--- a database"
./fb db create loyalty-db
./fb db list'''
ERR = r'''export FB_USER=priya FB_GROUP=team-checkout
echo "--- a size that does not exist"
./fb env create --size huge; echo "exit code: $?"
echo "--- somebody else's environment"
./fb env delete dev-marco; echo "exit code: $?"
echo "--- one that does not exist"
./fb env delete dev-nobody; echo "exit code: $?"'''
L.step("Use it, and break it",
       "Do Priya's day with the command line, then make it fail on purpose.",
       ["Slides 14–15", "~9 min"],
       [("Create, list and ask for a database", USE, {"max_lines": 16, "timeout": 300}),
        ("Make it fail", ERR, {"allow_fail": True, "max_lines": 14})],
       why=["Compare with Module 9: there Priya ran a script she had to <b>find, read and trust</b>. Here she types <code>fb env create</code> and gets the environment, <b>with the quota, the security profile and her own access</b>, and it refuses anyone else's.",
            "The same command line also asks for a <b>database</b>, the API from Module 4. One tool, two platform APIs.",
            "Now the failures. Compare them with the <b>raw errors</b> from the previous step: <code>error:</code> says what went wrong in plain words, and <code>hint:</code> says <b>what to do next</b>. And look at the exit code: <code>2</code> for a mistake in the command, <code>1</code> for a request the platform refused. <b>A script can tell them apart.</b>"],
       check="The environment is ready and listed, the database is requested, and the three failures print <code>error:</code> and <code>hint:</code> lines with exit codes <code>2</code>, <code>1</code>, <code>1</code>.",
       story="<b>Monday 14:00.</b> Priya types one command. Her environment is there before she has finished reading the help text.")

# ------------------------------------------------------------------ 10
L.step("Make it scriptable",
       "Use the JSON output and the exit codes to build something on top of the CLI.",
       ["Slide 16", "~5 min"],
       [("Count the ready environments", """export FB_USER=priya FB_GROUP=team-checkout
./fb env list -o json | python3 -c "
import json, sys
rows = json.load(sys.stdin)
for r in rows: print(r['name'], r['size'], r['ready'])
print(len(rows), 'environments,', sum(r['ready'] == 'True' for r in rows), 'ready')"
if ./fb env delete dev-marco 2>/dev/null; then echo "deleted"; else echo "script knows it failed (exit $?)"; fi""", {"max_lines": 8, "allow_fail": True}),
        ("Clean up the database", f"kubectl -n checkout delete database loyalty-db {WHO} | cut -c1-70", {"max_lines": 2})],
       why=["<code>-o json</code> gives a script <b>data instead of a table</b>. Tables are for people; JSON is for programs. A CLI that offers both can be used by a person today and a pipeline tomorrow.",
            "The exit code decides the <code>if</code>. The attempt to delete Marco's environment fails, <b>so the script knows</b>, without parsing any text.",
            "These two details, <b>a machine-readable output and honest exit codes</b>, are what separate a CLI people use from a CLI that other tools can use."],
       check="The listing shows the environments with a count, and the script prints that the deletion failed.")

# ------------------------------------------------------------------ 11
EVOLVE = r'''echo "before: ttlHours is '$(kubectl get environment dev-priya -o jsonpath='{.spec.ttlHours}')'"
python3 - <<'PY'
s = open("environment-xrd.yaml").read()
s = s.replace("                  default: small\n", "                  default: small\n                ttlHours:\n                  type: integer\n                  description: Hours before the platform may remove it.\n                  minimum: 1\n                  maximum: 72\n                  default: 24\n")
open("environment-xrd.yaml", "w").write(s)
PY
grep -n -A6 "ttlHours" environment-xrd.yaml | head -8
kubectl apply -f environment-xrd.yaml
sleep 8
echo "after:  ttlHours is '$(kubectl get environment dev-priya -o jsonpath='{.spec.ttlHours}')'"
export FB_USER=priya FB_GROUP=team-checkout
./fb env list'''
L.step("Change the API without breaking anyone",
       "Add a new optional field with a default, and check that existing environments and the CLI keep working.",
       ["Slide 17", "~7 min"],
       [("Add <code>ttlHours</code>", EVOLVE, {"max_lines": 14, "timeout": 120})],
       why=["Environments already exist, and Priya's CLI already works. The new field is <b>optional</b> and has a <b>default</b> of 24, so an object that does not mention it simply reads as 24.",
            "<b>Adding an optional field with a default is safe.</b> Renaming a field, removing one, or making a new field required is <b>not</b>: that would break every request already written. A platform API is a promise, and breaking it costs the trust of every team that built on it.",
            "Notice what did <b>not</b> change: <code>fb</code> was not edited and nobody was asked to upgrade. When a change does have to break something, the way out is a <b>new version</b> of the API (<code>v1beta1</code>) served beside the old one, with time to move."],
       check="Before, <code>ttlHours</code> is empty; after, it reads <code>24</code> on the existing environment, and <code>fb env list</code> still works.",
       story="<b>Monday 15:30.</b> A request arrives for a time limit on environments. Marco adds it, and nobody has to change anything.")

# ------------------------------------------------------------------ 12
L.step("Record the capability, and clean up",
       "Update the inventory and snapshot, then remove the demo environments.",
       ["Slide 18", "~5 min"],
       [("Inventory and snapshot", """sed -i 's/^cli_api,\\(.*\\),planned$/cli_api,\\1,built/' ../arch-lab/capabilities.csv
(cd ../arch-lab && ./coverage.sh)
built=$(awk -F, 'NR>1 && $5=="built"' ../arch-lab/capabilities.csv | wc -l); total=$(($(wc -l < ../arch-lab/capabilities.csv)-1))
kubectl -n platform-system patch configmap platform-architecture --type merge \\
  -p "{\\"data\\":{\\"capabilities_built\\":\\"$built/$total\\",\\"platform_apis\\":\\"Database, Environment (Crossplane), owner policy (ValidatingAdmissionPolicy), CLI fb 0.1.0\\",\\"next_slice\\":\\"observability\\"}}"
kubectl -n platform-system get cm platform-architecture -o jsonpath='{.data.platform_apis}'; echo""", {"max_lines": 12, "from_parent": False}),
        ("Remove the demo environments", """kubectl delete environment dev-priya dev-marco --wait=false | cut -c1-70
for i in $(seq 1 90); do kubectl get ns dev-priya dev-marco > /dev/null 2>&1 || break; sleep 1; done
kubectl get ns --no-headers | awk '{print $1}' | grep -E "^dev-" || echo "no personal environments left"
kubectl get environments 2>&1 | head -2""", {"allow_fail": True, "max_lines": 6, "timeout": 150})],
       why=["<code>developer-control</code> reaches <b>4/4</b>: golden paths, portal, development environments, and now <b>APIs and CLIs</b>. The whole developer-facing plane exists.",
            "The platform's <b>APIs stay installed</b>: the Environment API, the owner policy and the roles are the platform's now. Only the demo environments are removed.",
            "Next, the platform needs to know <b>what is happening inside it</b>. Module 11 adds observability."],
       check="Coverage shows <code>developer-control</code> at <b>4/4</b>, and no personal environments remain.")

meta = ["Level: intermediate", "~100 min", "Needs: Modules 1–4, Docker, kubectl", "Uses: Crossplane 2.5.0, ValidatingAdmissionPolicy, Python 3 (standard library)"]
mod = dict(
    title="Module 10 Lab — Platform APIs and CLIs",
    eyebrow="Platform Engineering & DevEx · Module 10",
    intro="Give developers one discoverable way to ask the platform for things: a small, safe, documented API, and a command line that makes it kind.",
    meta=meta,
    story="<p>Priya can get a database and an environment, but through different tools she has to remember. Marco turns environments into a <b>platform API</b> with a schema, a recipe and an identity rule, then wraps both APIs in a single command, <code>fb</code>.</p>"
          "<p><b>What is real:</b> the Environment API, the composition, the admission policy, the refusals, the command line and the schema change all ran for real in this lab. Two simplifications: <code>FB_USER</code> and <code>FB_GROUP</code> stand in for logging in, and the CLI talks to the cluster through <code>kubectl</code> instead of its own web service.</p>",
    steps=L.steps,
    cleanup="<p>The demo environments are removed. <b>Keep</b> the Environment API, the owner policy and the roles: they are the platform's now, and later modules reuse them.</p>",
    summary="<ul class=\"rules\"><li>A second <b>platform API</b>, <code>Environment</code>, with a schema, defaults, and a recipe developers never see.</li><li>A role for <i>what</i> developers may touch, and an <b>admission policy</b> for <i>whose</i> it is.</li><li>A <b>command line</b> with help, friendly errors, JSON output and meaningful exit codes.</li><li>An API <b>evolved without breaking</b> anyone.</li><li>The inventory records <code>cli_api</code> as built: <code>developer-control</code> is complete at 4/4.</li></ul>",
)
(MOD / "demo.html").write_text(lab_page(mod))
dest = MOD / "api-lab"
if dest.exists(): shutil.rmtree(dest)
dest.mkdir()
for f in ("fb", "environment-xrd.yaml", "environment-composition.yaml", "crossplane-rbac-env.yaml", "developer-environments.yaml", "environment-owner-policy.yaml", "env-marco.yaml", "env-priya.yaml"):
    if (WORK / "api-lab" / f).exists(): shutil.copy(WORK / "api-lab" / f, dest / f)
print("lab built:", len(L.steps), "steps")
