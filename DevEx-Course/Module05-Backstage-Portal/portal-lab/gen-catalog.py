#!/usr/bin/env python3
"""Turn what is running in the cluster into Backstage catalog entities."""
import json, subprocess

def kube(*args):
    return json.loads(subprocess.check_output(["kubectl", *args, "-o", "json"], text=True))["items"]

teams = sorted({ns["metadata"]["labels"]["team"]
                for ns in kube("get", "ns", "-l", "platform.fastbite.io/managed-by=onboard-team")})
deploys = [d for d in kube("get", "deploy", "-A", "-l", "team")
           if d["metadata"]["labels"].get("platform.fastbite.io/managed-by") != "crossplane"]
dbs = kube("get", "databases.platform.fastbite.io", "-A")

docs = ["""apiVersion: backstage.io/v1alpha1
kind: System
metadata:
  name: fastbite-ordering
  description: Everything a hungry customer touches between the menu and the doorbell.
spec:
  owner: group:default/platform-team"""]
for t in teams:
    docs.append(f"""apiVersion: backstage.io/v1alpha1
kind: Group
metadata:
  name: team-{t}
  description: The {t} team.
spec:
  type: team
  parent: engineering
  children: []""")
for d in deploys:
    m = d["metadata"]
    needs = ", ".join("resource:default/" + b["metadata"]["name"] for b in dbs
                      if b["metadata"]["namespace"] == m["namespace"])
    docs.append(f"""apiVersion: backstage.io/v1alpha1
kind: Component
metadata:
  name: {m['name']}
  description: {m['name']} (namespace {m['namespace']}, {d['spec']['replicas']} replicas).
  annotations:
    fastbite.io/namespace: {m['namespace']}
spec:
  type: service
  lifecycle: production
  owner: group:default/team-{m['labels']['team']}
  system: fastbite-ordering
  dependsOn: [{needs}]""")
for b in dbs:
    m = b["metadata"]
    docs.append(f"""apiVersion: backstage.io/v1alpha1
kind: Resource
metadata:
  name: {m['name']}
  description: PostgreSQL database ({b['spec']['size']}) requested through the platform Database API.
  annotations:
    fastbite.io/namespace: {m['namespace']}
spec:
  type: database
  owner: group:default/team-{m['namespace']}
  system: fastbite-ordering""")
print("\n---\n".join(docs))
