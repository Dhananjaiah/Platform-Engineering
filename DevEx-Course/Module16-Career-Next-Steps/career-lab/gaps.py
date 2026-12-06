import csv
mine = {r["skill"]: int(r["level"]) for r in csv.DictReader(open("assess.csv"))}
roles = list(csv.DictReader(open("roles.csv")))
print("levels: 0 never done, 1 followed a lab, 2 done alone, 3 could teach it\n")
for role in ("platform_engineer", "sre", "product_minded"):
    gaps = sorted(((int(r[role]) - mine[r["skill"]], r["skill"], mine[r["skill"]], int(r[role])) for r in roles), reverse=True)
    total = sum(max(0, g[0]) for g in gaps)
    print(f"{role.replace('_', ' '):18} total gap {total:2}   biggest: " + "; ".join(f"{s} ({m} -> {t})" for g, s, m, t in gaps[:3] if g > 0))
