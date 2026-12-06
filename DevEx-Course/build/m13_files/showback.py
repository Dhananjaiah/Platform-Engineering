import json, subprocess, collections
CPU_HOUR, GIB_HOUR, HOURS = 0.04, 0.005, 730   # assumed prices, dollars
pods = json.loads(subprocess.run(["kubectl", "get", "pods", "-A", "-o", "json"], capture_output=True, text=True, check=True).stdout)["items"]
def cpu(v): return float(v[:-1]) / 1000 if v.endswith("m") else float(v)
def mem(v):
    for s, f in (("Gi", 1), ("Mi", 1 / 1024), ("Ki", 1 / 1048576)):
        if v.endswith(s): return float(v[:-len(s)]) * f
    return float(v) / 2**30
use = collections.defaultdict(lambda: [0.0, 0.0])
for p in pods:
    if p["status"].get("phase") != "Running": continue
    for c in p["spec"]["containers"]:
        r = c.get("resources", {}).get("requests", {})
        use[p["metadata"]["namespace"]][0] += cpu(r.get("cpu", "0")); use[p["metadata"]["namespace"]][1] += mem(r.get("memory", "0"))
TEAMS = {"checkout", "payments", "catalog"}
print(f"{'namespace':20}{'cpu req':9}{'mem req':10}{'$/month':8}")
team_total = plat_total = 0
for ns in sorted(use):
    if ns in ("kube-system", "local-path-storage"): continue
    c, m = use[ns]; cost = (c * CPU_HOUR + m * GIB_HOUR) * HOURS
    kind = "team" if ns in TEAMS else "platform"
    if kind == "team": team_total += cost
    else: plat_total += cost
    print(f"{ns:20}{c:<9.2f}{m:<10.2f}{cost:<8.2f} {kind}")
print(f"\nteams ${team_total:.2f}/month, platform ${plat_total:.2f}/month ({100 * plat_total / (team_total + plat_total):.0f}% of the total is platform overhead)")
print(f"prices assumed: ${CPU_HOUR}/vCPU-hour, ${GIB_HOUR}/GiB-hour, {HOURS} hours/month")
