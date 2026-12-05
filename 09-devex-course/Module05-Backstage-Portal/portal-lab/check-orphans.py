#!/usr/bin/env python3
"""List relations that point at an entity the catalog does not have."""
import json, os, sys, urllib.request, urllib.parse

H = {"Authorization": "Bearer " + os.environ["PORTAL_TOKEN"]}
def get(path):
    req = urllib.request.Request("http://localhost:7007/api/catalog/" + path, headers=H)
    try:
        return json.load(urllib.request.urlopen(req))
    except urllib.error.HTTPError as e:
        return None if e.code == 404 else sys.exit(e)

def by_name(ref):                       # "group:default/team-x" -> "group/default/team-x"
    kind, rest = ref.split(":", 1)
    return kind + "/" + rest

bad = 0
for e in get("entities"):
    me = f"{e['kind'].lower()}:{e['metadata'].get('namespace','default')}/{e['metadata']['name']}"
    for r in e.get("relations", []):
        if r["type"] in ("ownedBy", "dependsOn", "partOf") and get("entities/by-name/" + by_name(r["targetRef"])) is None:
            print(f"MISSING  {me}  --{r['type']}-->  {r['targetRef']}")
            bad += 1
print(f"{bad} dangling relation(s)")
sys.exit(1 if bad else 0)
