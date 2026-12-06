import csv, pathlib, sys
course = pathlib.Path(sys.argv[1])
rows = list(csv.DictReader(open("skills.csv")))
ok = 0
for r in rows:
    found = (course / r["artifact"]).exists()
    ok += found
    print(f"{'found  ' if found else 'MISSING'}  {r['skill']:38}module {r['module']:>2}  {r['artifact'].split('/')[-1]}")
print(f"\n{ok} of {len(rows)} pieces of evidence are in your course folder")
