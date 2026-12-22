"""Builds ModuleNN/Transcript.html for every built module, plus Instructor-Guide.html.
Reads the already-built Slides.html and demo.html (so the script always matches what is on screen)
and adds the hand-written notes from transcript_notes.py."""
import sys, pathlib, html, re
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from bs4 import BeautifulSoup
from transcript_notes import NOTES

ROOT = pathlib.Path(__file__).resolve().parent.parent
esc = lambda s: html.escape(s, quote=False)
txt = lambda el: re.sub(r"\s+", " ", el.get_text(" ", strip=True)).replace(" ,", ",").replace(" .", ".").strip()

def inner(el):
    """text with <b> kept as emphasis"""
    out = []
    for c in el.children:
        if getattr(c, "name", None) in ("b", "strong"): out.append(f"<b>{esc(txt(c))}</b>")
        elif getattr(c, "name", None) == "code": out.append(f"<code>{esc(txt(c))}</code>")
        elif getattr(c, "name", None): out.append(esc(txt(c)))
        else: out.append(esc(str(c)))
    return re.sub(r"\s+", " ", "".join(out)).strip()

COACH = {
 "title": "Pause on this slide for a few seconds. Say who the course is for and what they will have built by the end of the module.",
 "story": "Tell this as a story, not a slide. Slow down, use Priya's name, and let the problem feel real before you offer any solution.",
 "quiz": "Give the room about a minute per question before revealing answers. Ask for reasons, not just letters. A wrong answer with a reason is useful.",
}

def slide_script(sec, n):
    kind = next((c for c in sec.get("class", []) if c in COACH), "plain")
    kick = sec.select_one(".kicker"); head = sec.find(["h1", "h2"])
    items, words = [], 0
    say = []
    cues = []
    if kind in COACH: cues.append(COACH[kind])
    for el in sec.children:
        nm = getattr(el, "name", None)
        if not nm or nm in ("h1", "h2") or "kicker" in el.get("class", []) or "foot" in el.get("class", []): continue
        cl = el.get("class", [])
        if nm == "p": say.append(inner(el))
        elif nm == "ul":
            for li in el.find_all("li", recursive=False): say.append(inner(li))
        elif nm == "pre":
            cues.append("<b>Show the code or output; do not read it aloud.</b> Point at the one or two lines that matter and say what they do:")
            say.append(("pre", el.get_text()))
        elif "flow" in cl:
            steps = [txt(b) for b in el.select(".b")]
            cues.append("Trace the arrows left to right with your cursor, one box at a time.")
            say.append("The path is: " + " → ".join(esc(s) for s in steps) + ".")
        elif "cols" in cl:
            cues.append("Compare the two columns. Read the left, pause, then the right. Let the contrast do the talking.")
            for d in el.find_all("div", recursive=False):
                h = d.find("h3"); body = " ".join(txt(x) for x in d.find_all(["p", "pre", "li"]))
                say.append((f"<b>{esc(txt(h))}</b> — " if h else "") + esc(body))
        elif "stats" in cl:
            cues.append("Let the numbers land. Say them once, slowly, then stop talking for a beat.")
            for d in el.find_all("div", recursive=False): say.append(esc(txt(d)))
        elif "big" in cl: cues.append("Say the number out loud, then explain what it measures."); say.append(esc(txt(el)))
        elif "q" in cl or "quiz" in cl or nm == "div": say.append(esc(txt(el)))
    words = sum(len(re.sub("<[^>]+>", "", s).split()) if isinstance(s, str) else len(s[1].split()) // 3 for s in say)
    secs = max(25, int(words / 2.2) + 20)
    return dict(n=n, kind=kind, kicker=txt(kick) if kick else "", title=txt(head) if head else "?", say=say, cues=cues, secs=secs)

def parse_slides(path):
    s = BeautifulSoup(path.read_text(), "html.parser")
    return [slide_script(sec, i) for i, sec in enumerate(s.select("section.slide"), 1)]

def parse_lab(path):
    d = BeautifulSoup(path.read_text(), "html.parser")
    steps = []
    for sec in d.select("section.step"):
        st = dict(title=txt(sec.find("h2")), tags=[txt(t) for t in sec.select(".tags span")])
        story = sec.select_one(".story"); st["story"] = inner(story.find_all(["p"])[0]) if story and story.find("p") else (txt(story).replace("Priya's day", "").strip() if story else "")
        g = sec.select_one(".goal"); st["goal"] = inner(g).replace("<b>Goal:</b>", "").strip() if g else ""
        st["folder"] = txt(sec.select_one(".folder")).replace("Run from:", "").strip() if sec.select_one(".folder") else ""
        cmds = []
        for blk in sec.select(".code"):
            label = txt(blk.select_one(".code-bar span")); code = blk.find("pre").get_text()
            nxt = blk.find_next_sibling()
            out = nxt.find("pre").get_text() if nxt is not None and "output" in (nxt.get("class") or []) else ""
            cmds.append((label, code, out))
        st["cmds"] = cmds
        st["why"] = [inner(li) for li in sec.select(".why li")]
        c = sec.select_one(".check .ct"); st["check"] = inner(c) if c else ""
        steps.append(st)
    return steps

def mmss(s): return f"{s//60}:{s%60:02d}"

CSS = """
*{box-sizing:border-box}body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Calibri,Arial,sans-serif;color:#17212b;background:#f3f6f8;line-height:1.6}
header{background:linear-gradient(135deg,#21295c,#1c7293);color:#fff;padding:36px 6vw}header h1{margin:.1em 0;font-size:2em}header p{margin:.3em 0;opacity:.92;max-width:900px}
.eyebrow{text-transform:uppercase;letter-spacing:.12em;font-size:.78em;font-weight:800;opacity:.85}
.wrap{display:grid;grid-template-columns:230px 1fr;gap:28px;padding:24px 6vw;max-width:1400px;margin:auto}
nav{position:sticky;top:12px;align-self:start;font-size:.88em}nav a{display:block;padding:5px 9px;color:#21295c;text-decoration:none;border-radius:6px}nav a:hover{background:#e3edf2}nav .g{font-weight:800;margin:12px 0 4px;color:#1c7293;text-transform:uppercase;font-size:.78em;letter-spacing:.1em}
main{min-width:0}.card{background:#fff;border:1px solid #dfe6ec;border-radius:12px;padding:20px 26px;margin:0 0 18px}
h2{color:#21295c;margin:.1em 0 .5em}h3{margin:.2em 0;color:#21295c}
.slide,.step{background:#fff;border:1px solid #dfe6ec;border-left:6px solid #1c7293;border-radius:12px;padding:16px 24px;margin:0 0 16px}
.step{border-left-color:#2f8f57}.meta{font-size:.8em;color:#586776;margin-bottom:6px}.meta b{color:#21295c}
.say{background:#eef6fa;border-radius:8px;padding:10px 16px;margin:8px 0}.say p{margin:.5em 0}.say .lbl,.lbl{font-size:.72em;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:#1c7293}
.cue{background:#fff8e8;border-left:4px solid #e0a526;padding:8px 14px;margin:8px 0;font-size:.92em;border-radius:0 8px 8px 0}
.do{background:#eaf6ee;border-radius:8px;padding:10px 16px;margin:8px 0}.do .lbl{color:#2f8f57}
pre{background:#1d232b;color:#e8f1f5;border-radius:8px;padding:10px 14px;font-size:.82em;overflow:auto;margin:.4em 0;white-space:pre-wrap}
code{background:#eef2f5;padding:1px 5px;border-radius:4px}pre code{background:none;padding:0}
table{border-collapse:collapse;width:100%}td,th{border-bottom:1px solid #e3e9ee;padding:6px 10px;text-align:left;vertical-align:top}
.faq dt{font-weight:700;margin-top:10px}.faq dd{margin:2px 0 0 0}
.warn{background:#fdeeee;border-left:4px solid #b34242;padding:8px 14px;margin:6px 0;border-radius:0 8px 8px 0}
@media(max-width:900px){.wrap{grid-template-columns:1fr}nav{position:static}}
@media print{nav{display:none}.wrap{display:block}}
"""

def page(title, eyebrow, intro, nav, body):
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)}</title><style>{CSS}</style></head><body>
<header><div class="eyebrow">{esc(eyebrow)}</div><h1>{esc(title)}</h1><p>{intro}</p></header><div class="wrap"><nav>{nav}</nav><main>{body}</main></div></body></html>"""

def module_page(num, nt):
    folder = ROOT / nt["folder"]
    slides_p, lab_p = folder / "Slides.html", folder / "demo.html"
    slides = parse_slides(slides_p) if slides_p.exists() else []
    steps = parse_lab(lab_p) if lab_p.exists() else []
    title = f"Module {num} Transcript: {nt['short']}"
    slide_time = sum(s["secs"] for s in slides)
    B = []
    B.append(f'<div class="card" id="overview"><h2>Overview</h2><p><b>Objective.</b> {nt["objective"]}</p>'
             f'<p><b>Plan for about {nt["minutes"]} minutes.</b> The slide script below takes roughly {slide_time//60} minutes spoken; the rest is lab time.</p>'
             f'<h3>Before you start</h3><ul>{"".join(f"<li>{p}</li>" for p in nt["prep"])}</ul>'
             f'<h3>How to open</h3><p>{nt["hook"]}</p>'
             f'<h3>Run of show</h3><table>{"".join(f"<tr><td><b>{a}</b></td><td>{b}</td></tr>" for a, b in nt["flow"])}</table></div>')
    # slides
    B.append('<h2 id="slides">Part 1: Slide script</h2><p>Say it in your own words. The blue box is what to say; the yellow box is what to do. Times are rough speaking estimates.</p>')
    for s in slides:
        say = ""
        for x in s["say"]:
            say += f"<pre>{esc(x[1].rstrip())}</pre>" if isinstance(x, tuple) else f"<p>{x}</p>"
        cue = "".join(f'<div class="cue">{c}</div>' for c in s["cues"])
        B.append(f'<section class="slide" id="s{s["n"]}"><div class="meta"><b>Slide {s["n"]}</b> · {esc(s["kicker"])} · about {mmss(s["secs"])}</div><h3>{esc(s["title"])}</h3>{cue}'
                 f'<div class="say"><div class="lbl">Say</div>{say or "<p>(Slide is a title or divider. Introduce it in a sentence.)</p>"}</div></section>')
    # lab
    B.append('<h2 id="lab">Part 2: Lab walkthrough</h2><p>Run these on screen while students follow the lab page. Every command and output below is the real captured run. When your output differs in timings or hashes, that is normal; say so.</p>')
    for i, st in enumerate(steps, 1):
        cm = ""
        for label, code, out in st["cmds"]:
            lines = out.strip().splitlines()
            ex = "\n".join(lines[:10]) + (f"\n… ({len(lines)-10} more lines)" if len(lines) > 10 else "")
            cm += f'<div class="lbl">Type · {esc(label)}</div><pre>{esc(code.rstrip())}</pre>'
            if ex: cm += f'<div class="lbl">Expect</div><pre>{esc(ex)}</pre>'
        story = f'<div class="cue"><b>Open with Priya:</b> {st["story"]}</div>' if st["story"] else ""
        why = f'<div class="lbl">Explain</div><ul>{"".join(f"<li>{w}</li>" for w in st["why"])}</ul>' if st["why"] else ""
        chk = f'<div class="lbl">Checkpoint: before moving on, ask everyone to confirm</div><p>{st["check"]}</p>' if st["check"] else ""
        B.append(f'<section class="step" id="l{i}"><div class="meta"><b>Step {i}</b> · {esc(", ".join(st["tags"]))}{" · run from "+esc(st["folder"]) if st["folder"] else ""}</div><h3>{esc(st["title"])}</h3>{story}'
                 f'<div class="say"><div class="lbl">Say</div><p>{st["goal"]}</p></div><div class="do">{cm}</div>{why}{chk}</section>')
    # notes
    B.append('<h2 id="notes">Part 3: Teaching notes</h2>')
    B.append('<div class="card"><h3>Where students get stuck</h3>' + "".join(f'<div class="warn">{p}</div>' for p in nt["pitfalls"]) + '</div>')
    B.append('<div class="card"><h3>Questions you will be asked</h3><dl class="faq">' + "".join(f"<dt>{q}</dt><dd>{a}</dd>" for q, a in nt["faq"]) + '</dl></div>')
    B.append(f'<div class="card"><h3>How to close</h3><p>{nt["closing"]}</p><h3>Homework</h3><p>{nt["homework"]}</p></div>')
    nav = ('<div class="g">Module</div><a href="#overview">Overview</a><a href="#slides">1 · Slide script</a><a href="#lab">2 · Lab walkthrough</a><a href="#notes">3 · Teaching notes</a>'
           '<div class="g">Slides</div>' + "".join(f'<a href="#s{s["n"]}">{s["n"]}. {esc(s["title"][:28])}</a>' for s in slides) +
           '<div class="g">Lab steps</div>' + "".join(f'<a href="#l{i}">{i}. {esc(s["title"][:28])}</a>' for i, s in enumerate(steps, 1)))
    (folder / "Transcript.html").write_text(page(title, "Platform Engineering & DevEx · Instructor transcript", nt["objective"], nav, "".join(B)))
    return len(slides), len(steps), slide_time

def guide_page(built):
    rows = "".join(f'<tr><td>{n}</td><td><a href="{NOTES[n]["folder"]}/Transcript.html">{NOTES[n]["short"]}</a></td><td>{NOTES[n]["minutes"]} min</td>'
                   f'<td><a href="{NOTES[n]["folder"]}/Slides.html">Slides</a> · <a href="{NOTES[n]["folder"]}/demo.html">Lab</a></td><td>{sl} slides, {st} lab steps</td></tr>'
                   for n, (sl, st, _) in built.items())
    body = f"""<div class="card"><h2>How to teach and finish this course</h2><ol>
<li><b>Prepare once.</b> Read <code>README.md</code>, <code>VERSIONS.md</code> and <code>SANDBOX-NOTES.md</code>. Pin the versions in <code>build/versions.json</code>. Run Module 1's lab on your machine before recording anything.</li>
<li><b>For each module, in this order:</b> read the Overview and Teaching notes; open the Slides; open the lab page; then rehearse once with the transcript.</li>
<li><b>Record the lecture part</b> from the slide script: say it in your own words, using the yellow cues for what to do on screen. Aim for 10–20 minutes of slides.</li>
<li><b>Record the lab part</b> by running each step on the real lab page while you read the Say lines. Let slow commands finish on camera: students need to see the wait.</li>
<li><b>Say the honest limits.</b> Each module ends with what it did not do. Students trust a course that says so.</li>
<li><b>Keep the story thread.</b> Priya starts every module with a problem; Marco on the platform team solves it. Every module ends by moving the capability inventory on one step.</li>
<li><b>Module order matters.</b> Each module starts from what the previous one left in the cluster, and the first lab step checks that for you.</li></ol></div>
<div class="card"><h2>Modules</h2><table><tr><th>#</th><th>Transcript</th><th>Time</th><th>Material</th><th>Size</th></tr>{rows}</table></div>
<div class="card"><h2>Recording tips</h2><ul><li>Use a large terminal font and keep the lab page on a second screen; follow the Copy buttons.</li><li>Do not read code aloud. Point at the lines that matter.</li><li>When a command fails on purpose, pause and ask the room what they expect before running it.</li><li>Timings and hashes in your output will differ from the page. Say so once, early.</li><li>After each module, update the capability line: the last lab step does it for you.</li></ul></div>"""
    (ROOT / "Instructor-Guide.html").write_text(page("Instructor Guide", "Platform Engineering & DevEx", "How to teach every module, with links to each module's transcript, slides and lab.", '<div class="g">Guide</div><a href="#top">Top</a>', body))

if __name__ == "__main__":
    built = {}
    for n, nt in NOTES.items():
        if (ROOT / nt["folder"] / "Slides.html").exists() or (ROOT / nt["folder"] / "demo.html").exists():
            built[n] = module_page(n, nt); print(n, built[n])
    guide_page(built)
