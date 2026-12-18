#!/usr/bin/env python3
"""Builds DevEx-Course/workspace/index.html and transcript.html from lessons_m01.py (data) + template/ (engine)."""
import json, os, re
from html import escape as e
import lessons_m01 as M
import lessons_m02, autolessons

MODS = [dict(num=1, lessons=M.LESSONS), dict(num=2, lessons=lessons_m02.LESSONS)] + [dict(num=k, lessons=v) for k, v in autolessons.all_modules().items()]
TITLE = {n: t for n, t, _ in M.MODULES}
ALL = [l for m in MODS for l in m['lessons']]
BUILT = {m['num'] for m in MODS}

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, "..", "..", "workspace"))
os.makedirs(OUT, exist_ok=True)
T = lambda n: open(os.path.join(HERE, "template", n), encoding="utf-8").read()
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
         'family=Red+Hat+Display:wght@500;700&family=Red+Hat+Mono:wght@400;600&family=Red+Hat+Text:wght@400;600&display=swap">')

def strip_for_js(l):
    d = {k: v for k, v in l.items() if k != "talk"}
    return d

def data():
    days = [dict(num=m["num"], title=TITLE[m["num"]], phase=f"Module {m['num']}", lessons=[strip_for_js(l) for l in m["lessons"]]) for m in MODS]
    allp = [dict(phase=f"Module {m['num']} · {TITLE[m['num']]}", title=l["title"], day=m["num"], built=True, n=l["n"]) for m in MODS for l in m["lessons"]]
    for n, t, _ in M.MODULES:
        if n not in BUILT: allp.append(dict(phase=f"Module {n} · {t}", title=f"Module {n}: {t}", day=n, built=False, n=0))
    return dict(total=len(ALL), days=days, all=allp, dayList=[dict(num=n, label=t) for n, t, _ in M.MODULES])

BODY = """<header class="bar">
  <a class="logo" href="../Instructor-Guide.html">Platform Eng <i>PE</i></a>
  <nav aria-label="Course"><a href="../Instructor-Guide.html">Course guide</a><a href="transcript.html">Instructor transcript</a><a href="./" aria-current="page">Lesson workspace</a></nav>
  <span class="sp"></span>
  <label class="sr" for="tlen">Time box</label>
  <select id="tlen" class="tlen" title="Time box: 10 minutes keeps only the core steps">
    <option value="0">Lesson default</option><option value="10">10 min · core only</option><option value="15">15 min</option><option value="20">20 min</option><option value="30">30 min</option></select>
  <div class="timer" id="timer" title="Lesson timer"><span id="tm">15:00</span>
    <button type="button" class="btn" id="tstart" aria-label="Start the lesson timer">▶</button>
    <button type="button" class="btn" id="treset" aria-label="Reset the timer">↺</button></div>
</header>
<div class="strip">
  <label class="days"><span class="sr">Module</span><select id="day" aria-label="Module"></select></label>
  <div class="lessons" id="strip" role="list" aria-label="Lessons in this module"></div>
  <div class="all"><button type="button" class="btn" id="allbtn" aria-expanded="false" aria-controls="menu">All lessons ▾</button>
    <div class="menu" id="menu" hidden></div></div>
</div>
<main class="grid">
  <section class="panel" aria-labelledby="q">
    <div class="head"><p class="kicker" id="kick"></p><h1 id="q"></h1></div>
    <dl class="star" id="star"></dl>
    <div class="foot">
      <span class="tag" id="sesstag"></span>
      <a id="ls" href="#">Slides</a><a id="ll" href="#">Full lab</a><a id="lt" href="#">Module transcript</a>
      <span class="sp"></span>
      <button type="button" class="btn" id="prev">← Prev</button>
      <button type="button" class="btn" id="next">Next →</button>
      <button type="button" class="btn check" id="done" aria-pressed="false">Mark complete</button>
    </div>
  </section>
  <section class="panel" aria-label="Lesson steps">
    <div class="tabs" id="stabs" role="tablist"></div>
    <div class="body" id="sbody"></div>
  </section>
  <section class="panel term" aria-label="Captured terminal">
    <div class="tbar"><b>dev@kind-fastbite-platform</b><span>captured from a real lab run</span><span class="sp"></span>
      <button type="button" id="tspeed">Speed: typing</button><button type="button" id="tclear">Clear</button></div>
    <div class="screen" id="screen" aria-live="polite"></div>
    <div class="status" id="tstatus">Ready</div>
  </section>
  <section class="panel" aria-label="Walkthrough and diagrams">
    <div class="tabs" id="ftabs" role="tablist"></div>
    <div class="body" id="fbody"></div>
  </section>
</main>"""

def build_index():
    js = T("app.js").replace("$('#ls').href = l.links.slides; $('#ll').href = l.links.lab;",
                              "$('#ls').href = l.links.slides; $('#ll').href = l.links.lab; $('#lt').href = l.links.transcript;")
    assert "#lt" in js
    blob = json.dumps(data(), ensure_ascii=False).replace("</", "<\\/")
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Platform Engineering lesson workspace</title>
<meta name="description" content="Platform Engineering lesson workspace: 15-minute guided lessons with a walkthrough, diagrams and a terminal captured from the real lab.">
{FONTS}
<style>
{T("style.css")}
</style>
</head>
<body>
{BODY}
<script type="application/json" id="ws-data">{blob}</script>
<script>
{js}
</script>
</body>
</html>
"""
    open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(html)

def mm(x):
    m = int(x); s = int(round((x - m) * 60)); return f"{m:02d}:{s:02d}"

def lesson_article(l):
    parts, words = [], 0
    for start, label, hint, items in l["talk"]:
        opt = "optional" in hint.lower()
        hint_txt = hint.replace(" · optional, cut for a 10-minute lesson", "").replace(" · optional", "")
        body = [f'<p class="hint">{e(hint_txt)}</p>']
        for kind, text in items:
            if kind == "say":
                body.append(f"<p>{e(text)}</p>"); words += len(text.split())
            elif kind == "do": body.append(f'<p class="do"><b>Do</b>{e(text)}</p>')
            elif kind == "ask": body.append(f'<p class="ask"><b>Ask</b>{e(text)}</p>')
            elif kind == "ans": body.append(f'<p class="ans"><b>Expect</b>{e(text)}</p>')
        badge = '<span class="badge">cut for 10 min</span>' if opt else ""
        parts.append(f'<div class="part{" cut" if opt else ""}"><div class="mark"><b>{mm(start)}</b><span>{e(label)}</span>{badge}</div><div class="say">{"".join(body)}</div></div>')
    f = l.get("faq")
    if f:
        q = []
        if f.get("pitfalls"): q.append("<p class=\"hint\">Watch out for</p>" + "".join(f"<p>{e(x)}</p>" for x in f["pitfalls"]))
        if f.get("qa"): q.append("<p class=\"hint\">If someone asks</p>" + "".join(f"<p class=\"ask\"><b>Q</b>{e(x[0])}</p><p class=\"ans\"><b>A</b>{e(x[1])}</p>" for x in f["qa"]))
        if f.get("limits"): q.append("<p class=\"hint\">Say these honest limits out loud</p>" + "".join(f"<p>{e(x)}</p>" for x in f["limits"]))
        parts.append(f'<div class="part"><div class="mark"><b>Q&amp;A</b><span>Reference</span></div><div class="say">{"".join(q)}</div></div>')
    art = f'''<article class="lesson" id="lesson-{l["n"]}">
<header><span class="n">{l["n"]:02d}</span><div><p class="kick">{e(l["sessionLabel"])} · {l["minutes"]} minutes</p><h3>{e(l["title"])}</h3><p class="q">{e(l["q"])}</p></div><a class="btn" href="./#lesson-{l["n"]}">Open on screen</a></header>
{"".join(parts)}
<p class="wc">About {words} words to say aloud, roughly {round(words / 135)} minutes at a steady teaching pace. The rest of the {l["minutes"]} minutes is the class predicting, running the commands and answering.</p>
</article>'''
    return art, words

def build_transcript():
    sections = []
    for m in MODS:
        arts, words_total = [], 0
        for l in m["lessons"]:
            a, w = lesson_article(l); arts.append(a); words_total += w
        toc = "".join(f'<a href="#lesson-{l["n"]}"><b>{l["n"]:02d}</b> {e(l["title"])}</a>' for l in m["lessons"])
        k = len(m["lessons"])
        sections.append(f'''<section class="day" id="day-{m["num"]}"><h2>Module {m["num"]} · {e(TITLE[m["num"]])}</h2><p class="sub">{k} lessons · {k} talk tracks written · about {words_total} spoken words in all</p>
<nav class="ltoc">{toc}</nav>
{"".join(arts)}
</section>''')
    nav = "".join((f'<a href="#day-{n}">Module {n}<small>{e(t)}</small></a>' if n in BUILT else f'<span>Module {n}<small>{e(t)} · coming</small></span>') for n, t, _ in M.MODULES)
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>Instructor transcripts · Platform Engineering</title>
{FONTS}
<style>
{T("transcript.css")}
</style>
</head>
<body>
<header class="top">
  <p class="crumb"><a href="./">Lesson workspace</a> · Instructor only</p>
  <h1>Instructor transcripts: 15-minute lessons</h1>
  <p class="lede">What to say in each lesson, minute by minute, in the same order as the workspace screen. Plain text is spoken; Do lines are what you click or run; Ask and Expect are the check questions. {len(ALL)} lessons across {len(MODS)} modules have a talk track so far.</p>
</header>
<div class="wrapg">
<nav class="daynav" aria-label="Modules">{nav}</nav>
<main>
<div class="plan"><b>Running short?</b> Set the time box to <b>10 min</b> in the workspace. It keeps only the core steps. In this transcript the parts marked <span class="badge">cut for 10 min</span> are the ones to drop first: the steps tagged extra, and the Diagrams tab. Running long? Pick 20 or 30 and spend the time on the Check questions.</div>
{"".join(sections)}
</main>
</div>
</body>
</html>
"""
    open(os.path.join(OUT, "transcript.html"), "w", encoding="utf-8").write(html)

if __name__ == "__main__":
    build_index(); build_transcript(); print("built", OUT)
