import csv, sys
from docsearch import search
rows = list(csv.DictReader(open(sys.argv[1] if len(sys.argv) > 1 else "questions.csv")))
h1 = h3 = 0; misses = []
for r in rows:
    got = [n for n, _ in search(r["question"], 3)]
    if got[:1] == [r["expected"]]: h1 += 1
    else: misses.append((r["question"], r["expected"], got))
    if r["expected"] in got: h3 += 1
n = len(rows)
print(f"questions: {n}   right answer first: {h1}/{n} ({100*h1//n}%)   in top 3: {h3}/{n} ({100*h3//n}%)")
for q, e, got in misses: print(f"  NOT FIRST  '{q}'  wanted {e}, got {got or 'nothing'}")
