import pathlib, re, sys
from bs4 import BeautifulSoup
course = pathlib.Path(sys.argv[1])
FACTS = [  # label, module folder, pattern with one group
    ("Median lead time measured before the platform", "Module02-DevEx-Fundamentals", r"lead time \(median\)\s*:\s*(\d+ s)"),
    ("Alert fired after a bad release", "Module11-Observability", r"T\+(\d+s)\s+the alert is FIRING"),
    ("Paved-road adoption", "Module13-Platform-As-A-Product", r"adoption: (\d+%)"),
    ("Retrieval score on unseen questions", "Module14-AI-Platform-Engineering", r"right answer first: (\d+/\d+ \(\d+%\))\s+in top 3: \d+/\d+ \(\d+%\)\n  NOT FIRST"),
    ("Readiness checks passing for a new team (of 14)", "Module15-Capstone", r"all (\d+) checks green after \d+ s"),
    ("Seconds from nothing to all checks green", "Module15-Capstone", r"all 14 checks green after (\d+) s"),
]
def outputs(folder):
    f = course / folder / "demo.html"
    if not f.exists(): return ""
    return "\n".join(o.get_text() for o in BeautifulSoup(f.read_text(), "html.parser").select(".output pre"))
print("# Platform engineering portfolio\n")
print("Results measured in my own lab runs (replace with yours):\n")
for label, folder, pat in FACTS:
    m = re.search(pat, outputs(folder))
    print(f"- {label}: {m.group(1) if m else 'not run yet'}  (Module {folder[6:8]})")
