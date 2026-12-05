#!/usr/bin/env python3
"""Ask the portal to run a template: scaffold.py <template-name> <values.json>"""
import json, os, re, sys, time, urllib.request, urllib.error

BASE = "http://localhost:7007/api/scaffolder/v2"
HEAD = {"Authorization": "Bearer " + os.environ["PORTAL_TOKEN"], "Content-Type": "application/json"}

def call(method, path, body=None):
    req = urllib.request.Request(BASE + path, method=method, headers=HEAD,
                                 data=json.dumps(body).encode() if body is not None else None)
    return json.load(urllib.request.urlopen(req))

template, values_file = sys.argv[1], sys.argv[2]
values = json.load(open(values_file))
start = time.time()
try:
    task = call("POST", "/tasks", {"templateRef": f"template:default/{template}", "values": values})
except urllib.error.HTTPError as e:                       # the form's rules rejected the input
    for err in json.load(e).get("errors", []):
        print(f"REJECTED  {'/'.join(map(str, err['path'])) or '(form)'}: {err['message']}")
    sys.exit(2)

while call("GET", f"/tasks/{task['id']}")["status"] in ("open", "processing"):
    time.sleep(0.5)
status = call("GET", f"/tasks/{task['id']}")["status"]
for ev in call("GET", f"/tasks/{task['id']}/events"):
    msg = re.sub(r"\x1b\[[0-9;]*m", "", ev.get("body", {}).get("message", ""))
    if re.match(r"(Beginning step|Skipping step|Run completed)", msg) or re.search(r"Published|Error:|Writing file", msg):
        print(msg.split("\n")[0][:150])
print(f"status: {status}, {time.time() - start:.1f} s")
sys.exit(0 if status == "completed" else 1)
