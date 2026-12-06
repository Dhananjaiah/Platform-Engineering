import csv, collections
rows = list(csv.DictReader(open("platform_survey.csv")))
AREAS = ["portal", "golden_paths", "environments", "docs", "support_speed", "reliability"]
print(f"{len(rows)} responses (sample data)\n")
print(f"{'area':16}{'average':9}{'low (1-2)':10}")
res = []
for a in AREAS:
    v = [int(r[a]) for r in rows]
    res.append((sum(v) / len(v), a, sum(1 for x in v if x <= 2)))
for avg, a, low in sorted(res):
    print(f"{a:16}{avg:<9.2f}{low:<10}")
rec = [int(r["recommend"]) for r in rows]
prom = sum(1 for x in rec if x >= 9); det = sum(1 for x in rec if x <= 6)
print(f"\nWould recommend (0-10): promoters {prom}, passives {len(rec) - prom - det}, detractors {det}")
print(f"Net promoter score: {round(100 * (prom - det) / len(rec))}")
by = collections.defaultdict(list)
for r in rows: by[r["team"]].append(int(r["recommend"]))
print("\nBy team, average 'would recommend':")
for t, v in sorted(by.items()): print(f"  {t:10}{sum(v) / len(v):.1f}")
