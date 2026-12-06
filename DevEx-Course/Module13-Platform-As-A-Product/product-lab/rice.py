import csv
rows = list(csv.DictReader(open("roadmap.csv")))
for r in rows:
    r["score"] = float(r["reach"]) * float(r["impact"]) * float(r["confidence"]) / float(r["effort"])
print(f"{'rank':5}{'item':42}{'score':8}reach impact conf effort")
for i, r in enumerate(sorted(rows, key=lambda r: -r["score"]), 1):
    print(f"{i:<5}{r['item']:42}{r['score']:<8.1f}{r['reach']:>5} {r['impact']:>6} {r['confidence']:>5} {r['effort']:>6}")
