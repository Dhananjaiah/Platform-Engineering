import csv, html, pathlib, re, sys
course = pathlib.Path(sys.argv[1])
def outputs(page):
    """the text of every command output on a lab page"""
    if not page or not page.exists(): return ""
    found = re.findall(r'<div class="output[^>]*>.*?<pre>(.*?)</pre>', page.read_text(), re.S)
    return "\n".join(html.unescape(re.sub(r"<[^>]+>", "", t)) for t in found)
ok = 0; rows = list(csv.DictReader(open("interview.csv")))
for r in rows:
    d = next(course.glob(f"Module{int(r['module']):02d}-*/demo.html"), None)
    text = outputs(d)
    hit = re.search(r["evidence_pattern"], text)
    ok += bool(hit)
    print(f"{'evidence' if hit else 'NONE    '}  M{int(r['module']):02d}  {r['question']}" + (f"\n          you can say: \"{hit.group(0)[:70]}\"" if hit else ""))
print(f"\n{ok} of {len(rows)} questions have a real lab output to point at")
