import csv, sys
role = sys.argv[1]
mine = {r["skill"]: int(r["level"]) for r in csv.DictReader(open("assess.csv"))}
roles = list(csv.DictReader(open("roles.csv")))
gaps = sorted(((int(r[role]) - mine[r["skill"]], r["skill"]) for r in roles), reverse=True)[:3]
STEP = ["Re-do the module's lab from an empty folder, without the page open", "Change one thing in it and predict the result before you run it", "Write a one-page explanation for a colleague, and ask them to find the gap"]
print(f"90-day plan for: {role.replace('_', ' ')}\n")
for i, (g, skill) in enumerate(gaps):
    print(f"Days {i*30+1}-{i*30+30}: {skill} (gap {g})")
    for n, s in enumerate(STEP, 1): print(f"  week {n}: {s}")
