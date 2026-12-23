import csv, pathlib, sys
course = pathlib.Path(sys.argv[1])
rows = list(csv.DictReader(open("skills.csv")))
ok = 0
for r in rows:
    path = r["artifact"]                       # in the course folder, or in your own folder of labs
    found = (course / path).exists() or (course / path.split("/", 1)[1]).exists()
    ok += found
    print(f"{'found  ' if found else 'MISSING'}  {r['skill']:38}module {r['module']:>2}  {r['artifact'].split('/')[-1]}")
print(f"\n{ok} of {len(rows)} pieces of evidence are in this folder")
