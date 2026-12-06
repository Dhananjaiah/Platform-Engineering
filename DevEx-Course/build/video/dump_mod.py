import sys, pathlib
from bs4 import BeautifulSoup
M = pathlib.Path("/home/user/platform-engineering/DevEx-Course") / sys.argv[1]
t = BeautifulSoup((M / "Slides.html").read_text(), "html.parser")
for i, s in enumerate(t.select("section.slide"), 1):
    print(f"## SLIDE {i}: " + " | ".join(x.strip() for x in s.get_text("|").split("|") if x.strip())[:520])
d = BeautifulSoup((M / "demo.html").read_text(), "html.parser")
for i, s in enumerate(d.select("section.step"), 1):
    h = s.find(["h2","h3"]); print(f"\n### LAB {i}: {h.get_text()}  [{[x.get_text() for x in s.select('.tag, .chip')][:3]}]")
    bi = 0
    for pre in s.find_all("pre"):
        if "output" in (pre.parent.get("class") or []):
            o = pre.get_text().rstrip().split("\n"); print("   OUT:", "\n        ".join(l[:130] for l in o[:int(sys.argv[2]) if len(sys.argv) > 2 else 10]), "" if len(o) <= 10 else f"\n        ... ({len(o)} lines)")
        else:
            c = pre.get_text().rstrip().split("\n"); bi += 1; print(f"  CMD#{bi}:", "\n        ".join(l[:130] for l in c[:5]), "" if len(c) <= 5 else f"\n        ... ({len(c)} lines)")
