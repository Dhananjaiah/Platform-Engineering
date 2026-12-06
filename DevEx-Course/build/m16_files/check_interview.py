import csv, pathlib, re, sys
from bs4 import BeautifulSoup
course = pathlib.Path(sys.argv[1])
ok = 0; rows = list(csv.DictReader(open("interview.csv")))
for r in rows:
    d = next(course.glob(f"Module{int(r['module']):02d}-*/demo.html"), None)
    text = "\n".join(o.get_text() for o in BeautifulSoup(d.read_text(), "html.parser").select(".output pre")) if d else ""
    hit = re.search(r["evidence_pattern"], text)
    ok += bool(hit)
    print(f"{'evidence' if hit else 'NONE    '}  M{int(r['module']):02d}  {r['question']}" + (f"\n          you can say: \"{hit.group(0)[:70]}\"" if hit else ""))
print(f"\n{ok} of {len(rows)} questions have a real number from your own runs to point at")
