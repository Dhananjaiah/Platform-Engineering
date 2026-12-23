import csv, html, pathlib, re, sys
course = pathlib.Path(sys.argv[1])
FACTS = [  # name, label, module folder, pattern with one group
    ("lead_time", "Median lead time before the platform", "Module02-DevEx-Fundamentals", r"lead time \(median\)\s*:\s*(\d+ s)"),
    ("alert_time", "Alert fired after a bad release", "Module11-Observability", r"T\+(\d+)s\s+the alert is FIRING"),
    ("adoption", "Paved-road adoption", "Module13-Platform-As-A-Product", r"adoption: (\d+%)"),
    ("unseen", "Document search on unseen questions", "Module14-AI-Platform-Engineering", r"questions: 8\s+right answer first: (\d+/\d+ \(\d+%\))"),
    ("checks", "Readiness checks passing for a new team", "Module15-Capstone", r"--- (14 of 14) checks pass"),
    ("ready_time", "Time from nothing to all checks green", "Module15-Capstone", r"all 14 checks green after (\d+ s)"),
]
def outputs(page):
    """the text of every command output on a lab page"""
    if not page or not page.exists(): return ""
    found = re.findall(r'<div class="output[^>]*>.*?<pre>(.*?)</pre>', page.read_text(), re.S)
    return "\n".join(html.unescape(re.sub(r"<[^>]+>", "", t)) for t in found)
mine_file = pathlib.Path("my-results.csv")     # your own numbers go here
mine = {r["name"]: r["value"] for r in csv.DictReader(mine_file.open())} if mine_file.exists() else {}
print("# Platform engineering portfolio\n")
for name, label, folder, pat in FACTS:
    m = re.search(pat, outputs(course / folder / "demo.html"))
    value, source = (mine[name], "my own run") if mine.get(name) else (m.group(1), "course example") if m else ("no value yet", "run this lab")
    if name == "alert_time" and value.isdigit(): value += " s"
    print(f"- {label}: {value}  (Module {folder[6:8]}, {source})")
