#!/usr/bin/env python3
"""Builds DevEx-Course/workspace/: index.html (lesson screen), transcript.html, record.html and student.html (pages.py)."""
import json, os, re
from html import escape as e
import lessons_m01 as M
import lessons_m02, autolessons, pages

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
    d = {k: v for k, v in l.items() if k not in ("talk", "script", "ask", "ans")}
    d["steps"] = [{k: v for k, v in s.items() if k != "blocks"} for s in d["steps"]]
    return d

def data():
    days = [dict(num=m["num"], title=TITLE[m["num"]], phase=f"Module {m['num']}", lessons=[strip_for_js(l) for l in m["lessons"]]) for m in MODS]
    allp = [dict(phase=f"Module {m['num']} · {TITLE[m['num']]}", title=l["title"], day=m["num"], built=True, n=l["n"]) for m in MODS for l in m["lessons"]]
    for n, t, _ in M.MODULES:
        if n not in BUILT: allp.append(dict(phase=f"Module {n} · {t}", title=f"Module {n}: {t}", day=n, built=False, n=0))
    return dict(total=len(ALL), days=days, all=allp, dayList=[dict(num=n, label=t) for n, t, _ in M.MODULES])

BODY = """<header class="bar">
  <a class="logo" href="../Instructor-Guide.html">Platform Eng <i>PE</i></a>
  <nav aria-label="Course"><a href="../Instructor-Guide.html">Course guide</a><a href="transcript.html">Transcript</a><a href="record.html">Record</a><a href="student.html">Student page</a><a href="./" aria-current="page">Lesson workspace</a></nav>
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

if __name__ == "__main__":
    build_index()
    n, words, secs = pages.build_transcript(MODS, TITLE, T, OUT); pages.build_record(MODS, TITLE, T, OUT); pages.build_student(MODS, TITLE, T, OUT)
    print(f"built {OUT}: {n} lessons, {words} spoken words, {secs // 60} min")
