# Seeded sample, so every student gets the same file. Real platform surveys replace it.
import csv, random
random.seed(1306)
AREAS = ["portal", "golden_paths", "environments", "docs", "support_speed", "reliability"]
BIAS = {"portal": 3.9, "golden_paths": 4.2, "environments": 3.8, "docs": 2.6, "support_speed": 3.1, "reliability": 4.0}
rows = []
for i in range(1, 31):
    team = ["checkout", "payments", "catalog"][i % 3]
    r = {"dev": f"dev{i:02d}", "team": team}
    for a in AREAS:
        r[a] = max(1, min(5, round(random.gauss(BIAS[a], 0.8))))
    base = sum(r[a] for a in AREAS) / len(AREAS)
    r["recommend"] = max(0, min(10, round(random.gauss(base * 2 - 0.4, 1.3))))
    rows.append(r)
with open("platform_survey.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["dev", "team"] + AREAS + ["recommend"]); w.writeheader(); w.writerows(rows)
print("wrote platform_survey.csv:", len(rows), "responses")
