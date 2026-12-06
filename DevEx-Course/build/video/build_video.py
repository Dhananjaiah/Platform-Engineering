import json, re, subprocess, pathlib, sys
from bs4 import BeautifulSoup
M = pathlib.Path("/home/user/platform-engineering/DevEx-Course/Module01-Platform-Mindset")
W = pathlib.Path(".").resolve(); (W/"seg").mkdir(exist_ok=True)
t = BeautifulSoup((M/"Transcript.html").read_text(), "html.parser")

def clean(s):
    s = s.replace("→", " to ").replace("—", ", ").replace("–", " to ").replace("≠", " is not ").replace("“", "").replace("”", "")
    s = re.sub(r"\s+", " ", s).strip()
    return s

def slide_text(sec):
    say = sec.select_one(".say")
    return [clean(p.get_text(" ")) for p in say.find_all(["p", "li"])] or [clean(say.get_text(" ").replace("Say", "", 1))]

def step_text(sec):
    out = [clean(p.get_text(" ")) for p in sec.select(".say p, .say li")]
    expl = sec.find(lambda e: e.name == "div" and "lbl" in (e.get("class") or []) and e.get_text() == "Explain")
    if expl:
        ul = expl.find_next_sibling("ul")
        if ul: out += [clean(li.get_text(" ")) for li in ul.find_all("li", recursive=False)]
    return out

items = []
for i, sec in enumerate(t.select("section.slide"), 1):
    items.append(dict(kind="slide", n=i, title=sec.h3.get_text(), text=slide_text(sec)))
for i, sec in enumerate(t.select("section.step"), 1):
    items.append(dict(kind="step", n=i, title=sec.h3.get_text(), text=step_text(sec)))
json.dump(items, open("items.json", "w"), indent=1)
print(len(items), "segments;", sum(len(" ".join(x["text"]).split()) for x in items), "words")
