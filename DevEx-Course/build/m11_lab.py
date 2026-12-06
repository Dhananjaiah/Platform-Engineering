import sys, os, pathlib, shutil, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from common import *
import sandbox_prep as sp

VERS = check_versions()
MOD = ROOT / "Module11-Observability"
(MOD / "img").mkdir(parents=True, exist_ok=True)
FILES = pathlib.Path(__file__).parent / "m11_files"
WORK = pathlib.Path(tempfile.mkdtemp(prefix="m11-"))
os.environ["PE_REWRITE"] = "5001:5000 registry:3=5001:5000 mirror.gcr.io/library/registry:3"
PROM = f"quay.io/prometheus/prometheus:{VERS['prometheus']}"
AM = f"quay.io/prometheus/alertmanager:{VERS['alertmanager']}"
PY = f"docker.io/library/{VERS['python_image']}"
WHO = "--as=priya --as-group=team-checkout"

def heredoc(path, src, mode=None):
    body = f"mkdir -p {pathlib.Path(path).parent}\ncat > {path} <<'EOF'\n{(FILES / src).read_text().rstrip()}\nEOF"
    return body + (f"\nchmod +x {path}" if mode else "")

# ---- sandbox-only preparation: nodes have no internet, so copy images in from the host (see SANDBOX-NOTES.md)
sp.pull(PROM); sp.load_into_nodes(PROM)
sp.pull(AM); sp.load_into_nodes(AM)
sp.pull("mirror.gcr.io/library/" + VERS["python_image"])
run(f"docker tag mirror.gcr.io/library/{VERS['python_image']} {PY}", WORK)
sp.load_into_nodes(PY)
shutil.copytree(ROOT / "Module03-Platform-Architecture" / "arch-lab", WORK / "arch-lab")
run("""sed -i 's/^data,\\(.*\\),planned$/data,\\1,built/; s/^portal,\\(.*\\),planned$/portal,\\1,built/; s/^build_test,\\(.*\\),planned$/build_test,\\1,built/; s/^artifact_storage,\\(.*\\),planned$/artifact_storage,\\1,built/; s/^deliver_verify,\\(.*\\),planned$/deliver_verify,\\1,built/; s/^dev_environments,\\(.*\\),planned$/dev_environments,\\1,built/; s/^cli_api,\\(.*\\),planned$/cli_api,\\1,built/' arch-lab/capabilities.csv
docker rm -f kind-registry > /dev/null 2>&1 || true
docker run -d --restart=always --name kind-registry --network kind -p 127.0.0.1:5001:5000 registry:3 > /dev/null
for node in $(kind get nodes --name fastbite-platform); do
  docker exec $node mkdir -p /etc/containerd/certs.d/localhost:5001
  printf '[host."http://kind-registry:5000"]\\n' | docker exec -i $node tee /etc/containerd/certs.d/localhost:5001/hosts.toml > /dev/null
done
sleep 2""", WORK)
L = Lab(WORK / "obs-lab")
pre = run("kubectl -n checkout get deploy cart-api -o name; curl -s localhost:5001/v2/", WORK, allow_fail=True)
if "cart-api" not in pre or "{}" not in pre:
    raise SystemExit("Earlier-module state missing:\n" + pre)

# ------------------------------------------------------------------ 1
L.step("Check what Modules 3 and 7 left behind",
       "Confirm the registry and the team namespace, and see how much capacity is left in the quota.",
       ["Slide 3", "~3 min"],
       [("Terminal", """curl -s localhost:5001/v2/ && echo " <- registry answers"
kubectl -n checkout get deploy
kubectl -n checkout describe resourcequota checkout-quota | grep limits.cpu""", {"from_parent": True, "max_lines": 8}),
        ("Create this module's lab folder", 'mkdir -p obs-lab && cd obs-lab && echo "now in: $(basename "$PWD")"', {"from_parent": True})],
       why=["The registry from Module 7 is still running, and <code>checkout</code> runs <code>cart-api</code> and <code>cart-db</code>, using <b>650m of the 1 CPU</b> quota. The service you deploy next needs 100m of what is left.",
            "Nothing else is needed. The monitoring stack is something <b>the platform</b> installs in this module, in a namespace of its own."],
       check="The registry answers, <code>cart-api</code> and <code>cart-db</code> are listed, and the quota shows <code>650m</code> used.",
       story="<b>Tuesday 09:00.</b> Priya's service is live. At 17:40 a customer tweets that the ETA page \"sometimes breaks\". Nobody on the team knew until the tweet. Marco: \"We are flying blind.\"",
       folder="folder that holds arch-lab/")

# ------------------------------------------------------------------ 2
DEPLOY = r'''cat > deploy.yaml <<EOF
apiVersion: apps/v1
kind: Deployment
metadata:
  name: eta-api
  labels: {app: eta-api, team: checkout}
spec:
  replicas: 2
  selector:
    matchLabels: {app: eta-api}
  template:
    metadata:
      labels: {app: eta-api, team: checkout}
      annotations:
        prometheus.io/scrape: "true"
        prometheus.io/port: "8080"
        prometheus.io/path: /metrics
    spec:
      securityContext:
        runAsNonRoot: true
        seccompProfile: {type: RuntimeDefault}
      containers:
        - name: app
          image: $(awk '{print $1}' image.txt)
          env: [{name: FAULT_RATE, value: "0"}]
          ports: [{containerPort: 8080}]
          readinessProbe: {httpGet: {path: /healthz, port: 8080}, periodSeconds: 2}
          resources:
            requests: {cpu: 25m, memory: 32Mi}
            limits: {cpu: 50m, memory: 64Mi}
          securityContext:
            allowPrivilegeEscalation: false
            capabilities: {drop: [ALL]}
---
apiVersion: v1
kind: Service
metadata: {name: eta-api}
spec:
  selector: {app: eta-api}
  ports: [{port: 80, targetPort: 8080}]
EOF
kubectl apply -n checkout -f deploy.yaml %(who)s
kubectl -n checkout rollout status deploy/eta-api --timeout=120s'''
PEEK = r'''#!/usr/bin/env bash
# ./peek.sh <path>   fetch one page from the service through a short-lived tunnel
kubectl -n checkout port-forward svc/eta-api 18090:80 > /dev/null 2>&1 &
pf=$!
for i in $(seq 1 20); do curl -s -o /dev/null localhost:18090/healthz && break; sleep 0.5; done
curl -s "localhost:18090$1"
kill $pf; wait $pf 2>/dev/null || true'''
L.step("A service that explains itself",
       "Build a small service that follows the golden path for observability: it exposes metrics and writes structured logs. Deploy it as Priya.",
       ["Slides 5–6", "~9 min"],
       [("Write the service", heredoc("app/app.py", "app.py") + """
cat > app/Dockerfile <<'EOF'
FROM python:3.15.2-alpine
RUN adduser -D -u 10001 app
COPY app.py /app/app.py
USER 10001
CMD ["python", "-u", "/app/app.py"]
EOF
wc -l app/app.py""", {"max_lines": 3}),
        ("Build it, push it, and record its digest", """cd app
docker build -q -t localhost:5001/eta-api:v1 . > /dev/null
docker push -q localhost:5001/eta-api:v1 > /dev/null
docker inspect --format '{{index .RepoDigests 0}}' localhost:5001/eta-api:v1 | tee ../image.txt
cd ..""", {"max_lines": 3, "timeout": 300}),
        ("Deploy it as Priya", DEPLOY % dict(who=WHO), {"max_lines": 6, "timeout": 200}),
        ("Look at what it tells us", f"""cat > peek.sh <<'EOF'
{PEEK}
EOF
chmod +x peek.sh
./peek.sh /eta
./peek.sh /metrics | grep -E '^http_requests_total|duration_seconds_(count|sum)'
echo '--- one log line'
kubectl -n checkout logs deploy/eta-api {WHO} --tail=1""", {"max_lines": 12})],
       why=["The service is about <b>70 lines of Python</b> and no libraries. It does <b>two things beyond its job</b>: it counts every request by path and status code, and times every request into a <b>histogram</b>, published as text on <code>/metrics</code>; and it writes <b>one JSON log line per request</b>, with a request id.",
            "This is what \"observable by default\" means for a golden path: the template's service <b>already emits the standard signals</b>, so a team does not have to remember to add them. In a company this comes from a shared library or a sidecar.",
            "Look at the <b>annotations</b> in the Deployment. <code>prometheus.io/scrape: \"true\"</code> is the only thing the team writes to be monitored. The platform finds the rest.",
            "Priya deployed it <b>as herself</b>, and she can read its logs. The role from Module 3 already allows <code>pods/log</code>. A developer who cannot see their own logs is not observing anything."],
       check="The Deployment rolls out, <code>/eta</code> prints <code>ETA 25 minutes</code>, the metric lines show counts, and the last line is JSON with <code>request_id</code>, <code>path</code> and <code>code</code>.",
       story="<b>Tuesday 09:30.</b> Before any dashboard, the service has to produce something worth looking at. Priya's service now says how many requests it served, how long they took, and what it did, one line at a time.")

# ------------------------------------------------------------------ 3
PROMYAML = r'''kubectl create namespace observability --dry-run=client -o yaml | kubectl label --local -f - pod-security.kubernetes.io/enforce=restricted -o yaml | kubectl apply -f - > /dev/null
cat > prometheus.yaml <<EOF
apiVersion: v1
kind: ServiceAccount
metadata: {name: prometheus, namespace: observability}
---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata: {name: prometheus-discovery}
rules:
  - apiGroups: [""]
    resources: [pods]
    verbs: [get, list, watch]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata: {name: prometheus-discovery}
roleRef: {apiGroup: rbac.authorization.k8s.io, kind: ClusterRole, name: prometheus-discovery}
subjects: [{kind: ServiceAccount, name: prometheus, namespace: observability}]
---
apiVersion: v1
kind: ConfigMap
metadata: {name: prometheus-config, namespace: observability}
data:
  prometheus.yml: |
    global:
      scrape_interval: 5s
      evaluation_interval: 5s
    rule_files: ["/etc/prom-rules/*.yml"]
    alerting:
      alertmanagers:
        - static_configs: [{targets: ["alertmanager.observability.svc:9093"]}]
    scrape_configs:
      - job_name: golden-path-services
        kubernetes_sd_configs: [{role: pod}]
        relabel_configs:
          - source_labels: [__meta_kubernetes_pod_annotation_prometheus_io_scrape]
            action: keep
            regex: "true"
          - source_labels: [__meta_kubernetes_pod_annotation_prometheus_io_path]
            action: replace
            target_label: __metrics_path__
            regex: (.+)
          - source_labels: [__address__, __meta_kubernetes_pod_annotation_prometheus_io_port]
            action: replace
            regex: ([^:]+)(?::\d+)?;(\d+)
            replacement: \$1:\$2
            target_label: __address__
          - {source_labels: [__meta_kubernetes_namespace], target_label: namespace}
          - {source_labels: [__meta_kubernetes_pod_name], target_label: pod}
          - {source_labels: [__meta_kubernetes_pod_label_app], target_label: app}
          - {source_labels: [__meta_kubernetes_pod_label_team], target_label: team}
---
apiVersion: v1
kind: ConfigMap
metadata: {name: prometheus-rules, namespace: observability}
data:
  placeholder.yml: "groups: []"
---
apiVersion: apps/v1
kind: Deployment
metadata: {name: prometheus, namespace: observability}
spec:
  replicas: 1
  selector:
    matchLabels: {app: prometheus}
  template:
    metadata:
      labels: {app: prometheus}
    spec:
      serviceAccountName: prometheus
      securityContext: {runAsNonRoot: true, runAsUser: 65534, fsGroup: 65534, seccompProfile: {type: RuntimeDefault}}
      containers:
        - name: prometheus
          image: ${PROM}
          args: [--config.file=/etc/prom/prometheus.yml, --storage.tsdb.path=/prometheus, --storage.tsdb.retention.time=2h, --web.enable-lifecycle]
          ports: [{containerPort: 9090}]
          readinessProbe: {httpGet: {path: /-/ready, port: 9090}, periodSeconds: 3}
          resources:
            requests: {cpu: 50m, memory: 128Mi}
            limits: {cpu: 300m, memory: 384Mi}
          securityContext: {allowPrivilegeEscalation: false, capabilities: {drop: [ALL]}}
          volumeMounts:
            - {name: config, mountPath: /etc/prom}
            - {name: rules, mountPath: /etc/prom-rules}
            - {name: data, mountPath: /prometheus}
      volumes:
        - {name: config, configMap: {name: prometheus-config}}
        - {name: rules, configMap: {name: prometheus-rules}}
        - {name: data, emptyDir: {}}
---
apiVersion: v1
kind: Service
metadata: {name: prometheus, namespace: observability}
spec:
  selector: {app: prometheus}
  ports: [{port: 9090}]
EOF
kubectl apply -f prometheus.yaml > /dev/null
kubectl -n observability rollout status deploy/prometheus --timeout=180s
sleep 15
./q 'up{app="eta-api"}' '''.replace("${PROM}", PROM)
L.step("The platform's monitoring: Prometheus",
       "Install Prometheus in its own namespace, set to find any pod that asks to be scraped. Then ask it whether it found the service.",
       ["Slides 7–8", "~9 min"],
       [("Write the query helper", heredoc("q", "q", mode=True) + "\nwc -l q", {"max_lines": 2}),
        ("Install Prometheus and look for the service", PROMYAML, {"max_lines": 8, "timeout": 300})],
       why=["<b>Prometheus</b> v3.16 <b>pulls</b>: every 5 seconds it fetches <code>/metrics</code> from each target and stores the numbers with a timestamp. The same pull idea as Argo CD in Module 8: the platform reaches out, the service just answers.",
            "The scrape config does <b>not list any service</b>. It says: find every pod, <b>keep</b> those annotated <code>prometheus.io/scrape: \"true\"</code>, take the port and path from the other annotations, and copy the <b>namespace, pod, app and team</b> onto every number as labels. That is why one annotation is all a team writes, and why every metric already says whose it is.",
            "<code>up</code> is a number Prometheus makes up for every target: <b>1</b> if the last scrape worked. Two pods, two lines, both <code>1</code>. The service was found without anyone configuring anything for it.",
            "Prometheus lives in <code>observability</code>, owned by the platform, with the same <code>restricted</code> profile as everything else, and it may only <b>read pods</b>. It cannot change anything."],
       check="Prometheus rolls out and the query prints <b>two</b> lines (one per pod) with <code>app=eta-api</code>, <code>namespace=checkout</code>, <code>team=checkout</code> and the value <code>1</code>.",
       story="<b>Tuesday 10:30.</b> Marco does not ask the checkout team to configure anything. He installs one monitoring system and lets it find whatever asks to be found.")

# ------------------------------------------------------------------ 4
LOAD = r'''cat > observe-scripts.yaml <<'EOF'
apiVersion: v1
kind: ConfigMap
metadata: {name: observe-scripts, namespace: observability}
data:
  loadgen.py: |
%(loadgen)s
  receiver.py: |
%(receiver)s
---
apiVersion: apps/v1
kind: Deployment
metadata: {name: loadgen, namespace: observability}
spec:
  replicas: 1
  selector:
    matchLabels: {app: loadgen}
  template:
    metadata:
      labels: {app: loadgen}
    spec:
      securityContext: {runAsNonRoot: true, runAsUser: 65534, seccompProfile: {type: RuntimeDefault}}
      containers:
        - name: loadgen
          image: %(py)s
          command: [python, -u, /app/loadgen.py]
          resources:
            requests: {cpu: 10m, memory: 24Mi}
            limits: {cpu: 100m, memory: 64Mi}
          securityContext: {allowPrivilegeEscalation: false, capabilities: {drop: [ALL]}}
          volumeMounts: [{name: scripts, mountPath: /app}]
      volumes: [{name: scripts, configMap: {name: observe-scripts}}]
EOF
kubectl apply -f observe-scripts.yaml > /dev/null
kubectl -n observability rollout status deploy/loadgen --timeout=120s
echo "waiting 60 s for a minute of traffic to build up..."
sleep 60
echo "--- requests per second, by status code"
./q 'sum by (code) (rate(http_requests_total[30s]))'
echo "--- share of requests that fail"
./q 'sum(rate(http_requests_total{code=~"5.."}[30s])) / sum(rate(http_requests_total[30s]))'
echo "--- 95th percentile latency, in seconds"
./q 'histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket[30s])))' '''
ind = lambda f: "\n".join("    " + l if l else l for l in (FILES / f).read_text().rstrip().splitlines())
L.step("Send traffic and ask the first questions",
       "Run a steady stream of requests against the service, then ask Prometheus the three questions every service owner needs answered.",
       ["Slides 9–10", "~7 min"],
       [("Start the synthetic traffic and ask", LOAD % dict(loadgen=ind("loadgen.py"), receiver=ind("receiver.py"), py=PY), {"max_lines": 14, "timeout": 300})],
       why=["Nobody is using the service at 10:45, so a small <b>synthetic load generator</b> sends about 8 requests a second. In production this is real traffic. It is a lab stand-in, and it is the only thing here that is not.",
            "Three questions, three numbers: <b>how much traffic</b> (requests per second, split by status code), <b>how many fail</b> (the share of 5xx), and <b>how slow</b> (the 95th percentile: 95 of every 100 requests are faster than this). With the traffic <b>rate</b>, <b>errors</b> and <b>duration</b>, this set is known as <b>RED</b>.",
            "<code>rate(...[30s])</code> turns a counter that only goes up into a speed. <code>histogram_quantile</code> reads the latency histogram the service publishes. These are the building blocks of nearly every alert you will write.",
            "The failure share is <code>0</code>: a healthy baseline to compare against. You cannot tell what is abnormal until you know what normal looks like."],
       check="The first query shows about <b>8</b> requests per second with <code>code=200</code>, the failure share is <code>0</code>, and the 95th percentile is a few hundredths of a second.",
       story="<b>Tuesday 11:00.</b> Before alerting on anything, Marco asks three plain questions of the service. It answers all three in a second.")

# ------------------------------------------------------------------ 5
SLO = r'''cat > slo.yaml <<'EOF'
apiVersion: v1
kind: ConfigMap
metadata: {name: prometheus-rules, namespace: observability}
data:
  slo.yml: |
    groups:
      - name: eta-api-slo
        interval: 5s
        rules:
          - record: sli:errors:ratio_rate30s
            expr: sum by (app) (rate(http_requests_total{code=~"5.."}[30s])) / sum by (app) (rate(http_requests_total[30s]))
          - record: sli:errors:ratio_rate2m
            expr: sum by (app) (rate(http_requests_total{code=~"5.."}[2m])) / sum by (app) (rate(http_requests_total[2m]))
          - record: sli:latency:p95_30s
            expr: histogram_quantile(0.95, sum by (app, le) (rate(http_request_duration_seconds_bucket[30s])))
          - alert: ErrorBudgetFastBurn
            expr: sli:errors:ratio_rate30s > 14.4 * 0.01 and sli:errors:ratio_rate2m > 14.4 * 0.01
            for: 10s
            labels: {severity: page}
            annotations:
              summary: "{{ $labels.app }} is using its error budget 14 times too fast (SLO: 99%% of requests succeed)"
EOF
cat > alerting.yaml <<EOF
apiVersion: v1
kind: ConfigMap
metadata: {name: alertmanager-config, namespace: observability}
data:
  alertmanager.yml: |
    route:
      receiver: pager
      group_by: [alertname, app]
      group_wait: 5s
      group_interval: 10s
      repeat_interval: 5m
    receivers:
      - name: pager
        webhook_configs:
          - {url: "http://receiver.observability.svc:8080/", send_resolved: true}
---
apiVersion: apps/v1
kind: Deployment
metadata: {name: alertmanager, namespace: observability}
spec:
  replicas: 1
  selector:
    matchLabels: {app: alertmanager}
  template:
    metadata:
      labels: {app: alertmanager}
    spec:
      securityContext: {runAsNonRoot: true, runAsUser: 65534, fsGroup: 65534, seccompProfile: {type: RuntimeDefault}}
      containers:
        - name: alertmanager
          image: %(am)s
          args: [--config.file=/etc/alertmanager/alertmanager.yml, --storage.path=/alertmanager]
          ports: [{containerPort: 9093}]
          readinessProbe: {httpGet: {path: /-/ready, port: 9093}, periodSeconds: 3}
          resources:
            requests: {cpu: 20m, memory: 32Mi}
            limits: {cpu: 100m, memory: 96Mi}
          securityContext: {allowPrivilegeEscalation: false, capabilities: {drop: [ALL]}}
          volumeMounts: [{name: config, mountPath: /etc/alertmanager}, {name: data, mountPath: /alertmanager}]
      volumes: [{name: config, configMap: {name: alertmanager-config}}, {name: data, emptyDir: {}}]
---
apiVersion: v1
kind: Service
metadata: {name: alertmanager, namespace: observability}
spec:
  selector: {app: alertmanager}
  ports: [{port: 9093}]
---
apiVersion: apps/v1
kind: Deployment
metadata: {name: receiver, namespace: observability}
spec:
  replicas: 1
  selector:
    matchLabels: {app: receiver}
  template:
    metadata:
      labels: {app: receiver}
    spec:
      securityContext: {runAsNonRoot: true, runAsUser: 65534, seccompProfile: {type: RuntimeDefault}}
      containers:
        - name: receiver
          image: %(py)s
          command: [python, -u, /app/receiver.py]
          ports: [{containerPort: 8080}]
          resources:
            requests: {cpu: 10m, memory: 24Mi}
            limits: {cpu: 100m, memory: 64Mi}
          securityContext: {allowPrivilegeEscalation: false, capabilities: {drop: [ALL]}}
          volumeMounts: [{name: scripts, mountPath: /app}]
      volumes: [{name: scripts, configMap: {name: observe-scripts}}]
---
apiVersion: v1
kind: Service
metadata: {name: receiver, namespace: observability}
spec:
  selector: {app: receiver}
  ports: [{port: 8080}]
EOF
kubectl apply -f slo.yaml -f alerting.yaml > /dev/null
kubectl -n observability rollout restart deploy/prometheus > /dev/null
kubectl -n observability rollout status deploy/prometheus --timeout=180s
kubectl -n observability rollout status deploy/alertmanager --timeout=120s
kubectl -n observability rollout status deploy/receiver --timeout=120s
sleep 40
echo "--- alerts right now"
./q --alerts
echo "--- the recorded failure ratio"
./q 'sli:errors:ratio_rate30s'
echo "--- the 95th percentile, recorded"
./q 'sli:latency:p95_30s' ''' % dict(am=AM, py=PY)
L.step("Say what good means, and who gets told",
       "Write a service level objective, turn it into an alert that fires early but not for nothing, and connect it to a receiver that stands in for a pager.",
       ["Slides 11–13", "~11 min"],
       [("Write the rules and the alert routing, and apply", SLO, {"max_lines": 12, "timeout": 400})],
       why=["<b>The objective:</b> <b>99% of requests succeed</b>. That leaves an <b>error budget</b> of 1%: the amount of failure the team has agreed is acceptable. Spending it is allowed. Spending it <i>too fast</i> is what pages someone.",
            "<b>The alert</b> asks: are we failing at <b>14.4 times</b> the rate the budget allows, <b>both right now</b> (30 seconds) <b>and for a while</b> (2 minutes)? Two windows is the trick: the short one makes it <b>react fast</b> and the long one stops <b>one bad second</b> from waking anyone. The windows here are <b>scaled down</b> so the lab takes minutes. Real ones are typically 5 minutes and 1 hour.",
            "<b>Recording rules</b> compute the failure ratio and the p95 once, every 5 seconds, and store the result as new series. Dashboards and alerts then read a cheap number instead of recomputing.",
            "<b>Alertmanager</b> decides <b>who is told</b>: it groups related alerts, waits a few seconds, retries, and sends a message when the alert <b>fires</b> and another when it <b>resolves</b>. The receiver here is a tiny web service that prints what it was sent. In a company it would be a pager or a chat channel.",
            "Both numbers read <code>0</code> and there are <b>no alerts</b>: the system is quiet because the service is healthy."],
       check="Prometheus, Alertmanager and the receiver all roll out, the alerts list says <code>(no alerts)</code>, and the recorded failure ratio is <code>0</code>.",
       story="<b>Tuesday 13:00.</b> Marco writes down what \"working\" means in one sentence, and who should hear if it stops. Then he waits for something to break.")

# ------------------------------------------------------------------ 6
BREAK = r'''start=$SECONDS
echo "T+0s  Priya releases a change (it has a bug that fails 30%% of /eta requests)"
kubectl -n checkout set env deploy/eta-api FAULT_RATE=0.3 %(who)s | cut -c1-60
fired=""
for i in $(seq 1 90); do
  state=$(./q --alerts | grep ErrorBudgetFastBurn | awk '{print $2}')
  if [ "$state" = "firing" ] && [ -z "$fired" ]; then fired=$((SECONDS-start)); echo "T+${fired}s  the alert is FIRING in Prometheus"; break; fi
  sleep 3
done
for i in $(seq 1 30); do
  kubectl -n observability logs deploy/receiver --tail=5 | grep -q '"firing"' && { echo "T+$((SECONDS-start))s  the pager received it"; break; }
  sleep 2
done
echo "--- what the pager received"
kubectl -n observability logs deploy/receiver | grep firing | tail -1
echo "--- the failure ratio now"
./q 'sli:errors:ratio_rate30s' ''' % dict(who=WHO)
L.step("Ship a bad release and watch the alert",
       "Release a version that fails about a third of the requests to <code>/eta</code>, and time how long it takes for a person to be told.",
       ["Slide 14", "~7 min"],
       [("Release it", BREAK, {"max_lines": 12, "timeout": 400})],
       why=["The \"bug\" is a setting, <code>FAULT_RATE=0.3</code>, that makes 30% of <code>/eta</code> requests return HTTP 500. The pods still start. The readiness probe passes. <b>Nothing in a normal deploy would notice</b>, which is exactly the Module 8 lesson, now seen from the other side.",
            "Follow the clock. The ratio climbs as new pods take over, crosses the threshold in <b>both</b> windows, waits the 10 seconds in <code>for:</code>, and the alert goes <b>firing</b>. Alertmanager groups it and the receiver gets the message a few seconds later.",
            "That interval, from the bad release to a person being told, is <b>time to detect</b>. Module 2 taught you to measure how long recovery takes. Here you can also measure how long <b>noticing</b> takes. Before this module the answer was: until a customer tweets.",
            "The pager message says <b>what</b> is wrong in plain words, from the annotation you wrote. Writing a good summary is part of writing the alert."],
       check="The timeline shows the alert firing and the pager receiving it, with times in seconds, and the failure ratio is well above <code>0.144</code>.",
       story="<b>Tuesday 15:00.</b> Priya ships a change. It passes every check she has. Seventy seconds later Marco's phone buzzes, before any customer notices.")

# ------------------------------------------------------------------ 7
FIND = r'''echo "--- which paths fail?"
./q 'sum by (path) (rate(http_requests_total{code=~"5.."}[30s]))'
echo "--- the logs, summarised"
kubectl -n checkout logs -l app=eta-api --tail=300 --prefix=false %(who)s | python3 -c "
import json, sys, collections
c = collections.Counter()
last = None
for line in sys.stdin:
    r = json.loads(line)
    c[(r['path'], r['code'])] += 1
    if r['code'] >= 500: last = r
for (path, code), n in sorted(c.items()): print(f'{path:6} {code}  {n} requests')
print('one failing request:', json.dumps(last))
open('/tmp/last_failure_id', 'w').write(last['request_id'])"
echo "--- everything the service logged for that one request"
kubectl -n checkout logs -l app=eta-api --tail=300 --prefix=false %(who)s | grep "$(cat /tmp/last_failure_id)"''' % dict(who=WHO)
L.step("Metrics say what, logs say why",
       "Use the numbers to narrow the problem down, then use the logs to look at one failing request.",
       ["Slide 15", "~7 min"],
       [("Narrow it down", FIND, {"max_lines": 16, "timeout": 120})],
       why=["<b>Metrics</b> narrowed it down in one query: only <code>/eta</code> is failing. The home page <code>/</code> is fine. That already tells you where <b>not</b> to look.",
            "<b>Logs</b> then show individual requests. Summarising the last 300 lines by path and status confirms it, and the last failing request shows <b>everything the service recorded about it</b>: when it happened, how long it took, and a <b>request id</b>.",
            "That is the division of labour. <b>Metrics</b> are cheap, summarised and good at <i>noticing</i>. <b>Logs</b> are detailed and good at <i>explaining</i>. You start with the first and finish with the second.",
            "Because each line is JSON with named fields, the summary took six lines of code. A free-text log line would have needed a pattern for each. <b>Structure is what makes logs searchable.</b>",
            "A <b>trace</b> follows one request across several services. This module has one service, so the request id does that job; Honest limits (slide 18) comes back to it."],
       check="Only <code>/eta</code> shows a failure rate, the log summary lists failing requests for <code>/eta</code> only, and the last block prints the single log line for one request id.",
       story="<b>Tuesday 15:20.</b> Marco has been told something is wrong. Now Priya has to find out what. The numbers say <i>where</i>. The logs say <i>which request</i>.")

# ------------------------------------------------------------------ 8
SHOT = r'''const {chromium}=require('playwright');
(async()=>{const [,, out]=process.argv;const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1300,height:800}});
const q=encodeURIComponent('sli:errors:ratio_rate30s{app="eta-api"}');
await pg.goto('http://localhost:19091/query?g0.expr='+q+'&g0.tab=0&g0.range_input=15m');
await pg.waitForSelector('canvas, svg, .uplot', {timeout: 60000});await pg.waitForTimeout(4000);
await pg.screenshot({path:out});await b.close()})();'''
RECOVER = r'''start=$SECONDS
echo "T+0s  Priya rolls the release back"
kubectl -n checkout rollout undo deploy/eta-api %(who)s | cut -c1-60
for i in $(seq 1 90); do
  [ "$(./q --alerts)" = "(no alerts)" ] && { echo "T+$((SECONDS-start))s  the alert has cleared"; break; }
  sleep 3
done
for i in $(seq 1 30); do
  kubectl -n observability logs deploy/receiver --tail=5 | grep -q '"resolved"' && { echo "T+$((SECONDS-start))s  the pager was told it is resolved"; break; }
  sleep 2
done
echo "--- what the pager received, in order"
kubectl -n observability logs deploy/receiver | cut -c1-150
echo "--- failures divided by the failures the 99%% target allowed (1 = budget spent)"
./q 'sum(increase(http_requests_total{code=~"5.."}[15m])) / (0.01 * sum(increase(http_requests_total[15m])))' ''' % dict(who=WHO)
L.step("Roll back, and count the cost",
       "Undo the release, watch the alert clear, and work out how much of the error budget the incident used.",
       ["Slide 16", "~7 min"],
       [("Roll back", RECOVER, {"max_lines": 14, "timeout": 400})],
       why=["<code>kubectl rollout undo</code> returns the Deployment to its previous version. The failure ratio drops, the alert <b>clears</b>, and Alertmanager sends a second message, <b>resolved</b>. The pager's story has a beginning and an end.",
            "The last number is the <b>error budget</b>: failures divided by the failures a 99% target allows for the traffic seen. A value of <code>1</code> means the whole budget is spent, and more than <code>1</code> means it is overspent. Here the lab only has minutes of traffic, so the budget is tiny and the incident overspends it many times over. In a real service the budget covers 30 days, and the same incident would use a visible slice of it. Teams use this to decide whether to <b>keep shipping features</b> or <b>stop and fix reliability</b>.",
            "Compare with Module 8: there the platform <b>aborted</b> a bad release by itself, before customers saw it. Here the release <b>reached customers</b>, and the platform's job was to <b>tell a human fast</b>. A good platform has both.",
            "<b>Time to detect</b> plus <b>time to recover</b> is the incident's cost in minutes. They are the numbers Module 2's metrics (time to restore) need to be real."],
       check="The alert clears, the receiver's log shows a <code>firing</code> line followed by a <code>resolved</code> line, and the budget figure prints as a number above 1 (overspent, because the lab's window is short).",
       story="<b>Tuesday 15:40.</b> Priya rolls back. The page ends, and the first thing Marco does is open the numbers: how much did that cost?")
run("(kubectl -n observability port-forward svc/prometheus 19091:9090 > /dev/null 2>&1 & echo $! > /tmp/pf-prom.pid) ; for i in $(seq 1 20); do curl -s -o /dev/null localhost:19091 && break; sleep 1; done", WORK)
(WORK / "promshot.js").write_text(SHOT)
(MOD / "img" / "prometheus-incident.png").unlink(missing_ok=True)
run(f"node {WORK}/promshot.js {MOD}/img/prometheus-incident.png", WORK, timeout=120, allow_fail=True)
if (MOD / "img" / "prometheus-incident.png").exists():
    L.steps[-1]["blocks"].append(dict(type="html", html='<figure class="shot"><img src="img/prometheus-incident.png" alt="Prometheus graph of the error ratio rising during the incident and falling after the rollback" style="max-width:100%;border:1px solid #d5dde4;border-radius:8px"><figcaption>The failure ratio of the incident as Prometheus drew it. Screenshot taken during this lab.</figcaption></figure>'))
run("kill $(cat /tmp/pf-prom.pid) || true", WORK)

# ------------------------------------------------------------------ 9
L.step("Record the capability, and clean up",
       "Update the inventory and snapshot, then remove the demo service and the traffic generator.",
       ["Slide 17", "~5 min"],
       [("Inventory and snapshot", """sed -i 's/^observability,\\(.*\\),planned$/observability,\\1,built/' ../arch-lab/capabilities.csv
(cd ../arch-lab && ./coverage.sh)
built=$(awk -F, 'NR>1 && $5=="built"' ../arch-lab/capabilities.csv | wc -l); total=$(($(wc -l < ../arch-lab/capabilities.csv)-1))
kubectl -n platform-system patch configmap platform-architecture --type merge \\
  -p "{\\"data\\":{\\"capabilities_built\\":\\"$built/$total\\",\\"observability\\":\\"Prometheus %(prom)s + Alertmanager %(am)s; SLO burn-rate alert; JSON logs via kubectl\\",\\"next_slice\\":\\"identity_secrets\\"}}"
kubectl -n platform-system get cm platform-architecture -o jsonpath='{.data.observability}'; echo""" % dict(prom=VERS["prometheus"], am=VERS["alertmanager"]), {"max_lines": 12, "from_parent": False}),
        ("Remove the demo service and the traffic", f"""kubectl -n observability delete deploy loadgen | cut -c1-60
kubectl -n checkout delete deploy,svc eta-api {WHO} | cut -c1-60
kubectl -n checkout get deploy""", {"max_lines": 8})],
       why=["<code>monitoring-logging</code> reaches <b>1/1</b>, and the architecture record now names the stack and the alert.",
            "The <b>platform's monitoring stays</b>: Prometheus, Alertmanager and the receiver are the platform's now. Only the demo service and the traffic that exercised it are removed.",
            "Next, Module 12 turns to <b>security and policy</b>: secrets, identity, and policy as code."],
       check="Coverage shows <code>monitoring-logging</code> at <b>1/1</b>, and only <code>cart-api</code> and <code>cart-db</code> remain in <code>checkout</code>.")

meta = ["Level: intermediate", "~100 min", "Needs: Modules 1–3, 7, Docker, kubectl", f"Uses: Prometheus {VERS['prometheus']}, Alertmanager {VERS['alertmanager']}, Python 3"]
mod = dict(
    title="Module 11 Lab — Observability",
    eyebrow="Platform Engineering & DevEx · Module 11",
    intro="Let the platform see what is happening inside it: a service that explains itself, a monitoring system that finds it, an objective for what good means, and an alert that tells a person fast.",
    meta=meta,
    story="<p>A customer tweets that the ETA page \"sometimes breaks\", and nobody on the team knew. Marco installs <b>one monitoring system for the whole platform</b>, makes <b>observability a default of the golden path</b>, writes down what \"working\" means, and tests it with a bad release.</p>"
          "<p><b>What is real:</b> the metrics, the logs, Prometheus, Alertmanager, the burn-rate alert, the incident, the page and the rollback all ran for real in this lab. Four simplifications: the traffic is <b>synthetic</b>, the \"bug\" is a setting, the <b>windows are scaled down</b> so an incident takes minutes not hours, and the receiver prints instead of paging a person.</p>",
    steps=L.steps,
    cleanup="<p>The demo service and the traffic generator are removed. <b>Keep</b> Prometheus, Alertmanager and the receiver in <code>observability</code>: they are the platform's now. If you want them gone: <code>kubectl delete namespace observability</code>.</p>",
    summary="<ul class=\"rules\"><li>A service that is <b>observable by default</b>: metrics on <code>/metrics</code> and one JSON log line per request.</li><li><b>Prometheus</b> that finds services by an annotation and labels every number with whose it is.</li><li>The <b>three questions</b> (traffic, errors, duration) answered in a second.</li><li>A <b>service level objective</b>, an <b>error budget</b>, and a <b>burn-rate alert</b> with two windows.</li><li>A real incident: <b>time to detect</b>, then metrics to find <i>what</i> and logs to find <i>which request</i>, then a rollback and the <b>cost in budget</b>.</li><li>The inventory records <code>observability</code> as built.</li></ul>",
)
(MOD / "demo.html").write_text(lab_page(mod))
dest = MOD / "obs-lab"
if dest.exists(): shutil.rmtree(dest)
dest.mkdir()
for f in ("q", "peek.sh", "deploy.yaml", "prometheus.yaml", "observe-scripts.yaml", "slo.yaml", "alerting.yaml"):
    if (WORK / "obs-lab" / f).exists(): shutil.copy(WORK / "obs-lab" / f, dest / f)
shutil.copytree(WORK / "obs-lab" / "app", dest / "app", ignore=shutil.ignore_patterns("__pycache__"))
print("lab built:", len(L.steps), "steps")
