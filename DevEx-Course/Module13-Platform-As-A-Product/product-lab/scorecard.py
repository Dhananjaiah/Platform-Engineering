#!/usr/bin/env python3
"""Paved-road scorecard: which workloads in team namespaces follow the golden path's defaults?"""
import json, subprocess, sys
raw = subprocess.run(["kubectl", "get", "deploy", "-A", "-l", "!platform.fastbite.io/system", "-o", "json"], capture_output=True, text=True, check=True).stdout
ns_raw = json.loads(subprocess.run(["kubectl", "get", "ns", "-l", "team", "-o", "json"], capture_output=True, text=True, check=True).stdout)
teams = {n["metadata"]["name"] for n in ns_raw["items"]}
CHECKS = [
    ("nonroot",  "runs as non-root",       lambda p, c: p.get("securityContext", {}).get("runAsNonRoot") or c.get("securityContext", {}).get("runAsNonRoot")),
    ("limits",   "has resource limits",    lambda p, c: bool(c.get("resources", {}).get("limits"))),
    ("probe",    "has a readiness probe",  lambda p, c: "readinessProbe" in c),
    ("pinned",   "image is pinned",        lambda p, c: ":" in c["image"].split("/")[-1] and not c["image"].endswith(":latest")),
    ("replicas", "runs 2+ replicas",       lambda p, c: None),
]
rows = []
for d in json.loads(raw)["items"]:
    if d["metadata"]["namespace"] not in teams: continue
    spec = d["spec"]["template"]["spec"]; c = spec["containers"][0]
    r = {"name": d["metadata"]["namespace"] + "/" + d["metadata"]["name"]}
    for key, _, fn in CHECKS:
        r[key] = (d["spec"].get("replicas", 1) >= 2) if key == "replicas" else bool(fn(spec, c))
    rows.append(r)
rows.sort(key=lambda r: r["name"])
print(f"{'workload':24}" + "".join(f"{k:10}" for k, _, _ in CHECKS))
for r in rows:
    print(f"{r['name']:24}" + "".join(f"{('yes' if r[k] else 'NO'):10}" for k, _, _ in CHECKS))
print()
tot = 0
for k, label, _ in CHECKS:
    n = sum(r[k] for r in rows); tot += n
    print(f"{label:24}{n}/{len(rows)}  ({100 * n // len(rows)}%)")
print(f"\nPaved-road adoption: {100 * tot // (len(rows) * len(CHECKS))}% of checks pass across {len(rows)} workloads")
