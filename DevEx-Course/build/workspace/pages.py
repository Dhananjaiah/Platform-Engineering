"""Builds the three single-page companions of the workspace: transcript.html (what to say, every 10 seconds),
record.html (say it on the left, run it on the right) and student.html (the course without any instructor text)."""
import base64, mimetypes, os, re
from html import escape as e

WORDS_PER_LINE = 26   # about 10 seconds at a normal speaking pace
COURSE = "Platform Engineering & DevEx"
CHANNEL = ("Hi all, welcome back. Please subscribe the channel Jayops and also if you have any queries and feedbacks, "
           "please comment in the comment section and also don't forget to like this video.")
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
         'family=Red+Hat+Display:wght@500;700&family=Red+Hat+Mono:wght@400;600&family=Red+Hat+Text:wght@400;600&display=swap">')
ts = lambda s: f"{int(s) // 60:02d}:{int(s) % 60:02d}"
q = lambda t: e(t, quote=True)
tick = lambda h: re.sub(r"`([^`]+)`", r"<code>\1</code>", h)

def low(t):
    w = t.split()[0]
    return t if (len(w) > 1 and w[1].isupper()) or w in ("Argo", "DevOps", "DevEx", "Crossplane", "Backstage") else t[0].lower() + t[1:]

def script_of(l):
    """Modules 3-16 carry a script; Modules 1-2 carry hand-written talk entries. Return one shape for both."""
    if l.get("script"): return l["script"]
    out = []
    for _, label, hint, items in l["talk"]:
        extra = " (extra: skip it if you are short of time)" if "optional" in hint.lower() else ""
        for i, (k, t) in enumerate(items):
            if k == "say": out.append(("say", t))
            elif k == "do": out.append(("do", t + extra))
            elif k == "ask": out += [("say", "Quick check. " + t), ("wait", 5, "Pause for about five seconds so people can answer.")]
            elif k == "ans": out.append(("say", t))
    return out

def rows(l):
    """-> list of (kind, clock, payload), total seconds, words. Consecutive speech is joined, then cut into 10-second lines."""
    merged = [("say", f"So this is lesson {l['n']} of our course, {COURSE.replace('&', 'and')}, and in this one we are looking at: {low(l['title'])}.")]
    for it in script_of(l):
        if it[0] == "say" and merged[-1][0] == "say": merged[-1] = ("say", merged[-1][1] + " " + it[1])
        else: merged.append(it)
    out, clock, words = [], 0, 0
    for it in merged:
        if it[0] == "say":
            w = it[1].split(); words += len(w)
            for i in range(0, len(w), WORDS_PER_LINE):
                out.append(("say", clock, " ".join(w[i:i + WORDS_PER_LINE]))); clock += 10
        elif it[0] == "wait": out.append(("wait", clock, it[2])); clock += it[1]
        elif it[0] == "run": out.append(("run", clock, (it[1], it[2]))); clock += 10
        else: out.append((it[0], clock, it[1]))
    return out, clock, words

def say_rows(l, copyable):
    rs, clock, words = rows(l)
    H = [f'<div class="part dol yt"><div class="mark"><span>YouTube only</span></div><div class="say"><p class="do">{e(CHANNEL)}</p></div></div>']
    part = lambda mark, body, cls="dol": f'<div class="part {cls}"><div class="mark">{mark}</div><div class="say">{body}</div></div>'
    for k, c, x in rs:
        if k == "say": H.append(part(f"<b>{ts(c)}</b>", f"<p>{e(x)}</p>", "ln"))
        elif k == "do": H.append(part("<span>Do</span>", f'<p class="do">{e(x)}</p>', "dol cue"))
        elif k == "chk": H.append(part("<span>Check</span>", f'<p class="do">You should see: {e(x)}</p>', "dol cue"))
        elif k == "wait": H.append(part(f"<span>{ts(c)}</span>", f'<p class="hint">{e(x)}</p>', "dol cue"))
        elif k == "run":
            short = re.sub(r"(?m)^# … (\d+) lines: open “Show file” below …$", r"# … \1 lines, copied for you …" if copyable else r"# … \1 lines …", x[0])
            btn = f'<button class="cp" type="button" data-c="{q(x[1])}">Copy</button>' if copyable else ""
            H.append(part("<span>Run</span>", f'<div class="cmd"><code>{e(short)}</code>{btn}</div>'))
    return H, clock, words

def css_vars(T):
    s = T("style.css"); return s[:s.index("/* top bar */")]

TERM = """.cmd{background:var(--term);color:var(--termink);border-radius:10px;padding:10px 14px;margin:8px 0;overflow:auto;position:relative}
.cmd code{display:block;color:#7fe3d3;white-space:pre-wrap;overflow-wrap:anywhere;padding-right:66px;font:14px/1.5 "Red Hat Mono",monospace;background:none}
.cmd pre{margin:8px 0 0;padding-top:8px;border-top:1px solid #2a3868;white-space:pre-wrap;overflow-wrap:anywhere;font:13px/1.45 "Red Hat Mono",monospace;max-height:420px;overflow:auto}
.cmd .cp{position:absolute;top:8px;right:8px;font-size:12px;padding:4px 10px;border-radius:6px;border:1px solid #3a4a7a;background:#16224a;color:#dfe6f7;cursor:pointer}
.nocap{color:#9aa6c8;font-size:13px;margin-top:4px}.note{background:var(--accfill);border-radius:8px;padding:9px 13px;margin:10px 0 2px;line-height:1.5}
details{border:1px solid var(--line);border-radius:10px;margin:8px 0;background:var(--bg)}summary{cursor:pointer;padding:9px 13px;font-weight:600;overflow-wrap:anywhere}
details>*:not(summary){margin-left:13px;margin-right:13px}details pre.f{background:var(--term);color:var(--termink);border-radius:8px;padding:12px;overflow:auto;font:13px/1.5 "Red Hat Mono",monospace;max-height:460px}
figure.shot{margin:12px 0}figure.shot img{max-width:100%;border:1px solid var(--line);border-radius:8px}figcaption{font-size:14px;color:var(--mute)}
.from{font-size:14px;color:var(--mute)}.from code,.slide code{background:var(--soft);padding:1px 5px;border-radius:5px}
button:focus-visible,a:focus-visible,summary:focus-visible,select:focus-visible{outline:3px solid #18a999;outline-offset:2px}
"""
SLIDE = """.slide{line-height:1.55}.slide h3{display:none}.slide .flow{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:10px 0;padding:0}.slide .flow .b{border:1px solid var(--line);background:var(--bg);border-radius:8px;padding:5px 10px}
.slide .flow .a{color:var(--mute)}.slide .cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px}.slide .cols h3{display:block;font-size:16px;margin:4px 0}
.slide ul,.slide ol{padding-left:22px;margin:8px 0}.slide li{margin:4px 0}.slide table{border-collapse:collapse;width:100%;font-size:14px;display:block;overflow-x:auto}.slide th,.slide td{border-bottom:1px solid var(--line);padding:7px;text-align:left;vertical-align:top}
.slide pre{background:var(--term);color:var(--termink);border-radius:10px;padding:12px;white-space:pre-wrap;overflow-wrap:anywhere;font-size:13px;line-height:1.5}.slide pre *{background:none!important;color:inherit}
"""
JS_COPY = """document.addEventListener('click',ev=>{const c=ev.target.closest('.cp');if(!c)return;const ok=t=>{c.textContent=t;setTimeout(()=>c.textContent='Copy',1300)};navigator.clipboard.writeText(c.dataset.c).then(()=>ok('Copied'),()=>ok('Select it'))});"""

def cmdbox(show, full=None, out=None, none=""):
    body = f"<pre>{e(out)}</pre>" if out else (f'<div class="nocap">{none}</div>' if none else "")
    return f'<div class="cmd"><code>{e(show)}</code><button class="cp" type="button" data-c="{q(full or show)}">Copy</button>{body}</div>'

def filebox(f):
    name = f["name"]; d = os.path.dirname(name)
    src = f.get("src") or (f"mkdir -p {d} && " if d else "") + f"cat > {name} <<'EOF'\n{f['text']}\nEOF"
    return src, f'<details><summary>File: {e(name)} ({len(f["text"].splitlines())} lines)</summary><pre class="f">{e(f["text"])}</pre></details>'

def shown(c): return re.sub(r"(?m)^# … (\d+) lines: open “Show file” below …$", r"# … \1 lines: the full text is in the file box below, and Copy includes it …", c)

def lab_body(st):
    """Commands and files of one step, in the order they must be run."""
    H = []
    if st.get("blocks"):
        for b in st["blocks"]:
            H.append(cmdbox(shown(b["c"]), b["full"], b["out"], "This command prints nothing."))
            H += [filebox(f)[1] for f in b["files"]]
    else:
        F = []
        for f in st.get("files", []):
            src, box = filebox(f); F.append(cmdbox(src.split("\n")[0] + f"\n# … {len(f['text'].splitlines())} lines: the full text is in the file box below, and Copy includes it …\nEOF", src, None, "Creates the file.")); F.append(box)
        C = [cmdbox(c["c"], None, c.get("out"), "This command prints nothing.") for c in st.get("cmds", [])]
        H = C + F if st.get("files_after") else F + C   # a file goes last when the commands create its folder
    return H

# ---------------------------------------------------------------- transcript.html
def build_transcript(MODS, TITLE, T, OUT):
    total = sum(len(m["lessons"]) for m in MODS); words = secs = 0; S = []
    for m in MODS:
        A = []
        for l in m["lessons"]:
            H, clock, w = say_rows(l, False); words += w; secs += clock
            A.append(f'''<article class="lesson" id="lesson-{l["n"]}"><header><span class="n">{l["n"]:02d}</span><div><p class="kick">Module {m["num"]} · Lesson {l["n"]} · about {ts(clock)}</p><h3>{e(l["title"])}</h3><p class="q">{e(l["q"])}</p></div>
<a class="btn" href="index.html#lesson-{l["n"]}">Open on screen</a><a class="btn" href="record.html#lesson-{l["n"]}">Record</a></header>{"".join(H)}{faq_block(l)}
<div class="part dol"><div class="mark"><span>End</span></div><div class="say"><p class="hint">About {ts(clock)} with the pauses above.</p></div></div></article>''')
        toc = "".join(f'<a href="#lesson-{l["n"]}"><b>{l["n"]:02d}</b> {e(l["title"])}</a>' for l in m["lessons"])
        S.append(f'<section class="day" id="day-{m["num"]}"><h2>Module {m["num"]} · {e(TITLE[m["num"]])}</h2><nav class="ltoc">{toc}</nav>{"".join(A)}</section>')
    nav = "".join(f'<a href="#day-{m["num"]}">Module {m["num"]}<small>{e(TITLE[m["num"]])}</small></a>' for m in MODS)
    html = f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex">
<title>Instructor transcripts · {e(COURSE)}</title>{FONTS}
<style>{T("transcript.css")}
.part.ln .mark b{{font:600 14px "Red Hat Mono",monospace}}.part.ln .say p{{margin:0}}.part.dol .say{{padding:8px 18px}}.cmd{{background:#0a1330;color:#dfe6f7;border-radius:8px;padding:8px 12px;margin:0}}.cmd code{{color:#7fe3d3;white-space:pre-wrap;overflow-wrap:anywhere;background:none;font-size:13px}}
body.noyt .yt{{display:none}}.tgl{{margin-top:8px;padding:6px 12px;border-radius:8px;border:1px solid #bfeee6;background:transparent;color:#fff;cursor:pointer;font:inherit}}
</style></head><body class="noyt"><header class="top"><p class="crumb"><a href="index.html">Lesson workspace</a> · <a href="record.html">Recording guide</a> · <a href="student.html">Student page</a> · Instructor only</p>
<h1>Instructor transcripts: what to say, every 10 seconds</h1>
<p class="lede">Word for word, in the order of the slides and the lab. Timestamped lines are what you say, about {WORDS_PER_LINE} words per 10 seconds. Shaded lines are what you click, run or show. {total} lessons, about {words:,} spoken words, {secs // 3600} h {secs % 3600 // 60} min. Timings are a guide: installs and waits take as long as they take.</p>
<button class="tgl" type="button" id="yt">Show the YouTube opening line</button></header>
<div class="wrapg"><nav class="daynav" aria-label="Modules">{nav}</nav><main>{"".join(S)}</main></div>
<script>document.getElementById('yt').onclick=e=>{{e.target.textContent=document.body.classList.toggle('noyt')?'Show the YouTube opening line':'Hide the YouTube opening line'}};</script></body></html>'''
    open(os.path.join(OUT, "transcript.html"), "w", encoding="utf-8").write(html)
    return total, words, secs

def faq_block(l):
    f = l.get("faq") or {}; H = []
    if f.get("pitfalls"): H.append('<p class="hint">Watch out for</p>' + "".join(f"<p>{e(x)}</p>" for x in f["pitfalls"]))
    if f.get("qa"): H.append('<p class="hint">If someone asks</p>' + "".join(f'<p class="ask"><b>Q</b>{e(a)}</p><p class="ans"><b>A</b>{e(b)}</p>' for a, b in f["qa"]))
    if f.get("limits"): H.append('<p class="hint">Honest limits</p>' + "".join(f"<p>{e(x)}</p>" for x in f["limits"]))
    return f'<div class="part dol cue"><div class="mark"><span>Notes</span></div><div class="say">{"".join(H)}</div></div>' if H else ""

# ---------------------------------------------------------------- record.html
def build_record(MODS, TITLE, T, OUT):
    N = sum(len(m["lessons"]) for m in MODS); tcss = T("transcript.css")
    opts = "".join(f'<optgroup label="Module {m["num"]} · {q(TITLE[m["num"]])}">' + "".join(f'<option value="{l["n"]}">{l["n"]} · {e(l["title"])}</option>' for l in m["lessons"]) + "</optgroup>" for m in MODS)
    P = []
    for m in MODS:
        for l in m["lessons"]:
            H, clock, _ = say_rows(l, True); R = []
            for i, st in enumerate(l["steps"], 1):
                if st.get("quiz"):
                    R.append(f'<div class="step"><h4>{i}. {e(st["h"])}</h4>' + "".join(f'<p><b>{e(x["q"])}</b><br>{" · ".join(e(o) for o in x["o"])}<br>Answer: {e(x["o"][x["a"]])}. {e(x["why"])}</p>' for x in st["quiz"]) + "</div>"); continue
                tag = f'Lab step {st["labn"]}' if st.get("labn") else ("Slide" if st.get("html") else "")
                b = [f'<div class="step"><h4>{i}. {e(st["h"])}{f"<span class=pill>{tag}</span>" if tag else ""}</h4>' + (f'<p>{e(st["p"])}</p>' if st.get("p") else "")]
                if st.get("folder"): b.append(f'<p class="from">Run from: <code>{e(st["folder"])}</code></p>')
                if st.get("html"): b.append(f'<div class="slide">{st["html"]}</div>')
                if st.get("body"): b.append("<ul>" + "".join(f"<li>{x}</li>" for x in st["body"]) + "</ul>")
                b += lab_body(st)
                b += [f'<figure class="shot"><img loading="lazy" src="{q(x["src"])}" alt="{q(x["alt"])}"><figcaption>{e(x["cap"] or x["alt"])}</figcaption></figure>' for x in st.get("shots", [])]
                if st.get("note"): b.append(f'<div class="note"><b>What to notice.</b> {e(st["note"])}</div>')
                R.append("".join(b) + "</div>")
            P.append(f'''<section class="lesson-pane" id="p{l["n"]}"><div class="lh"><span class="n">{l["n"]}</span><h2>{e(l["title"])}</h2></div>
<p class="meta">Module {m["num"]}: {e(TITLE[m["num"]])} · about {ts(clock)} of talk with the pauses · <a href="{q(l["links"]["slides"])}">Slides</a> · <a href="{q(l["links"]["lab"])}">Full lab page</a> · <b>{e(l["q"])}</b></p>
<div class="cols"><div class="col"><h3>Say this</h3><div class="say-col">{"".join(H)}{faq_block(l)}</div></div><div class="col run-col"><h3>On screen: slides, commands and the output to expect</h3>{"".join(R)}</div></div>
<div class="nav2"><a data-go="-1">← Previous lesson</a><a data-go="1">Next lesson →</a></div></section>''')
    html = f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex">
<title>Recording guide · {e(COURSE)}</title>{FONTS}
<style>{css_vars(T)}
{tcss[tcss.index(".part{display:grid"):]}
.top{{background:var(--blue);color:#fff;padding:14px 22px}}.top a{{color:#bfeee6}}.top h1{{margin:2px 0;font:700 22px "Red Hat Display",sans-serif}}
.bar{{display:flex;gap:10px;align-items:center;flex-wrap:wrap}}.bar select{{padding:6px 8px;border-radius:8px;border:1px solid var(--line);max-width:min(100%,460px);color:var(--ink);background:#fff}}
.bar button{{padding:6px 12px;border-radius:8px;border:1px solid #bfeee6;background:transparent;color:#fff;cursor:pointer}}
.lesson-pane{{display:none;max-width:1500px;margin:0 auto;padding:16px 20px}}.lesson-pane.on{{display:block}}
.lh{{display:flex;gap:14px;align-items:baseline;flex-wrap:wrap}}.lh .n{{font:700 26px "Red Hat Display",sans-serif;color:var(--magtext)}}.lh h2{{margin:0;font:700 24px "Red Hat Display",sans-serif}}.meta{{color:var(--mute);font-size:14px;margin:2px 0 10px}}
.cols{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.15fr);gap:20px;align-items:start}}.col>h3{{margin:0 0 8px;font:700 13px "Red Hat Text",sans-serif;text-transform:uppercase;letter-spacing:.06em;color:var(--mute)}}
.say-col{{background:var(--bg);border:1px solid var(--line);border-radius:12px;overflow:hidden}}.run-col{{position:sticky;top:8px;max-height:calc(100vh - 16px);overflow:auto}}
.step{{background:var(--bg);border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:0 0 12px}}.step h4{{margin:0 0 4px;font-size:15px}}.step>p{{margin:2px 0 6px;color:var(--mute);font-size:14px}}
.pill{{font-size:12px;font-weight:400;border-radius:999px;padding:1px 8px;margin-left:8px;background:var(--accfill);color:var(--magtext)}}
.nav2{{display:flex;justify-content:space-between;margin-top:14px}}.nav2 a{{cursor:pointer;color:var(--magtext);font-weight:600}}
{TERM}{SLIDE}
body.noprep .cue{{display:none}}body.noyt .yt{{display:none}}body.big .say p,body.big .cmd code,body.big .cmd pre{{font-size:19px;line-height:1.55}}
@media (max-width:1000px){{.cols{{grid-template-columns:minmax(0,1fr)}}.run-col{{position:static;max-height:none}}}}
@media print{{.top,.nav2,.cp{{display:none}}.lesson-pane.on .run-col{{position:static;max-height:none}}.cols{{grid-template-columns:1fr}}}}
</style></head><body class="noyt"><header class="top"><div class="bar"><h1>Recording guide: say it, run it</h1><select id="pick" aria-label="Lesson">{opts}</select>
<button id="big" type="button">Big text</button><button id="prep" type="button">Hide my notes</button><button id="yt" type="button">Add YouTube opening</button>
<span style="font-size:13px;opacity:.85">Left: what to say and run, in order. Right: slides, commands and the output to expect. Keys: ← → change lesson. <a href="transcript.html">Transcript</a> · <a href="index.html">Workspace</a></span></div></header>
{"".join(P)}<script>
const sel=document.getElementById('pick'),N={N};
function show(n){{n=Math.min(N,Math.max(1,n));document.querySelectorAll('.lesson-pane').forEach(p=>p.classList.toggle('on',p.id==='p'+n));sel.value=n;
 try{{history.replaceState(null,'','#lesson-'+n);localStorage.setItem('pe.rec',n)}}catch(e){{}}window.scrollTo(0,0)}}
const hash=()=>{{const m=location.hash.match(/lesson-(\\d+)/);return m?+m[1]:0}};
sel.onchange=()=>show(+sel.value);addEventListener('hashchange',()=>hash()&&show(hash()));
document.addEventListener('click',e=>{{const g=e.target.closest('[data-go]');if(g)show(+sel.value+ +g.dataset.go)}});
document.addEventListener('keydown',e=>{{if(e.target.tagName==='SELECT')return;if(e.key==='ArrowRight')show(+sel.value+1);if(e.key==='ArrowLeft')show(+sel.value-1)}});
const tg=(id,cls,on,off)=>document.getElementById(id).onclick=e=>{{const x=document.body.classList.toggle(cls);if(on)e.target.textContent=x?on:off}};
tg('big','big');tg('prep','noprep','Show my notes','Hide my notes');tg('yt','noyt','Add YouTube opening','Remove YouTube opening');
{JS_COPY}
let s0=1;try{{s0=+localStorage.getItem('pe.rec')||1}}catch(e){{}}show(hash()||s0);
</script></body></html>'''
    open(os.path.join(OUT, "record.html"), "w", encoding="utf-8").write(html)

# ---------------------------------------------------------------- student.html
from student_notes import TOOLS, FIXES, START, WATCH

def embed(src, OUT):
    p = os.path.normpath(os.path.join(OUT, src))
    return f"data:{mimetypes.guess_type(p)[0]};base64," + base64.b64encode(open(p, "rb").read()).decode()

def build_student(MODS, TITLE, T, OUT):
    N = sum(len(m["lessons"]) for m in MODS); nav = ['<a href="#start" data-n="0"><i></i><span>Start here</span></a>']; opts = []; P = []
    tr = lambda xs: "".join("<tr>" + "".join(f"<td>{tick(e(c))}</td>" for c in r) + "</tr>" for r in xs)
    P.append('<section class="pane" id="p0"><h2>Start here</h2><p class="intro">Each lesson has short notes, then the lab: the commands to run and the output to expect. Names, ages, times and IDs on your machine will differ. Do the lessons in order, because each lab builds on the one before.</p><dl class="pts">'
             + "".join(f"<dt>{e(a)}</dt><dd>{tick(e(b))}</dd>" for a, b in START) + '</dl><h3>Tools</h3><div class="tw"><table><tr><th>Tool</th><th>Version used</th><th>Needed for</th></tr>' + tr(TOOLS)
             + '</table></div><h3>If something goes wrong</h3><div class="tw"><table><tr><th>You see</th><th>Do this</th></tr>' + tr(FIXES)
             + '</table></div><div class="rule">Run these labs only on the course cluster, never on a real one.</div><div class="foot"><span></span><button type="button" data-go="1">First lesson</button></div></section>')
    for m in MODS:
        nav.append(f'<b>{m["num"]}. {e(TITLE[m["num"]])}</b>'); opts.append(f'<optgroup label="{m["num"]}. {q(TITLE[m["num"]])}">')
        for l in m["lessons"]:
            n = l["n"]; nav.append(f'<a href="#lesson-{n}" data-n="{n}"><i>{n}</i><span>{e(l["title"])}</span></a>'); opts.append(f'<option value="{n}">{n} {e(l["title"])}</option>')
            H = [f'<section class="pane" id="p{n}"><p class="kick">Module {m["num"]}: {e(TITLE[m["num"]])} · Lesson {n}</p><h2>{e(l["title"])}</h2><p class="q">{e(l["q"])}</p><p class="intro">{e(l["situation"])}</p>',
                 f'<dl class="pts"><dt>What you will do</dt><dd>{e(l["task"])}</dd><dt>What you will have at the end</dt><dd>{e(l["result"])}</dd></dl>']
            fl = l["flow"]
            cards = fl["nodes"] if m["num"] < 3 else [[s["h"], f'lab step {s["labn"]}'] for s in l["steps"] if s.get("labn")]
            if l["diagrams"] or cards:
                H.append("<h3>How it fits together</h3>")
                H.append('<div class="fl">' + '<i aria-hidden="true">→</i>'.join(f"<div>{e(a)}<small>{e(b)}</small></div>" for a, b in cards) + "</div>")
                # one marker id per diagram: a shared id resolves to a copy inside a hidden lesson, and the arrowheads disappear
                H += [f'<figure class="dia">{d["svg"].replace(chr(34) + "ar" + chr(34), chr(34) + f"ar{n}-{i}" + chr(34)).replace("url(#ar)", f"url(#ar{n}-{i})")}<figcaption>{e(d["caption"])}</figcaption></figure>' for i, d in enumerate(l["diagrams"])]
                if m["num"] < 3: H.append('<ol class="how">' + "".join(f"<li>{e(x)}</li>" for _, x in fl["steps"]) + "</ol>")
            H.append("<h3>Notes and lab, in order</h3>")
            for i, s in enumerate([x for x in l["steps"] if not x.get("quiz")], 1):
                lab = bool(s.get("cmds") or s.get("blocks") or s.get("files"))
                num = f'Lab step {s["labn"]}' if s.get("labn") else f"Step {i}"
                H.append((f'<div class="step"><h4><span>{num}</span>{e(s["h"])}</h4>' if lab else f'<div class="nt"><h4>{e(s["h"])}</h4>') + (f'<p>{e(s["p"])}</p>' if s.get("p") else "")
                         + (f'<div class="slide">{s["html"]}</div>' if s.get("html") else "") + (f'<p class="from">Run from: <code>{e(s["folder"])}</code></p>' if s.get("folder") else "")
                         + (f'<p>{e(s["story"])}</p>' if s.get("story") else "") + ("<ul>" + "".join(f"<li>{x}</li>" for x in s["body"]) + "</ul>" if s.get("body") else "") + "".join(lab_body(s))
                         + "".join(f'<figure class="shot"><img src="{embed(x["src"], OUT)}" alt="{q(x["alt"])}"><figcaption>{e(x["cap"] or x["alt"])}</figcaption></figure>' for x in s.get("shots", []))
                         + (f'<div class="note"><b>{"What just happened." if lab else "Remember."}</b> {e(s["note"])}</div>' if s.get("note") else "") + (f'<div class="note"><b>Check.</b> {e(s["check"])}</div>' if s.get("check") else "") + "</div>")
            f = l.get("faq") or {}
            if WATCH.get(n): H.append("<h3>Watch out</h3><ul>" + "".join(f"<li>{e(x)}</li>" for x in WATCH[n]) + "</ul>")
            qa = f.get("qa", [])
            if qa: H.append('<h3>Common questions</h3><dl class="pts">' + "".join(f"<dt>{e(a)}</dt><dd>{e(b)}</dd>" for a, b in qa) + "</dl>")
            if f.get("limits"): H.append("<h3>What this lab did not do</h3><ul>" + "".join(f"<li>{e(x)}</li>" for x in f["limits"]) + "</ul>")
            H.append("<h3>Check yourself</h3>")
            ask, ans = (l["ask"], l["ans"]) if l.get("ask") else ([t for g in l["talk"] for k, t in g[3] if k == "ask"] + [""])[0:1] + ([t for g in l["talk"] for k, t in g[3] if k == "ans"] + [""])[0:1]
            if ask and ans: H.append(f'<details><summary>{e(ask)}</summary><p>{e(ans)}</p></details>')
            for s in l["steps"]:
                for x in s.get("quiz", []):
                    H.append(f'<details><summary>{e(x["q"])}<br><span class="op">{"<br>".join(f"{c}) {e(o)}" for c, o in zip("abc", x["o"]))}</span></summary><p><b>{"abc"[x["a"]]}) {e(x["o"][x["a"]])}.</b> {e(x["why"])}</p></details>')
            H.append(f'<div class="foot"><button type="button" data-go="-1">Previous</button><button type="button" class="mk" data-mk="{n}">Mark as done</button>' + ('<button type="button" data-go="1">Next</button>' if n < N else "<span></span>") + "</div></section>")
            P.append("".join(H))
        opts.append("</optgroup>")
    sty = T("style.css"); dia = "\n".join(x for x in sty.split("\n") if x.startswith((".dia", ":root{--dia")) or "--diabox" in x)
    html = f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Course and labs · {e(COURSE)}</title>{FONTS}
<style>{css_vars(T)}{dia}
.top{{background:var(--blue);color:#fff;padding:12px 22px;display:flex;gap:14px;align-items:center;flex-wrap:wrap}}.top h1{{margin:0;font:700 20px "Red Hat Display",sans-serif;flex:1 1 260px}}
.top select{{display:none;padding:7px 8px;border-radius:8px;border:1px solid var(--line);max-width:100%;color:var(--ink);background:#fff}}#prog{{font-size:14px;color:#bfeee6}}
.wrap{{display:grid;grid-template-columns:290px minmax(0,1fr);gap:28px;max-width:1260px;margin:0 auto;padding:20px}}
nav.toc{{position:sticky;top:12px;align-self:start;max-height:calc(100vh - 24px);overflow:auto;padding-right:6px}}nav.toc b{{display:block;margin:14px 8px 3px;color:var(--mute);font-size:13px}}
nav.toc a{{display:flex;gap:8px;padding:5px 8px;border-radius:6px;text-decoration:none;color:var(--ink);font-size:14px;line-height:1.35}}nav.toc a:hover{{background:var(--soft)}}nav.toc a.on{{background:var(--accfill);font-weight:600}}
nav.toc a i{{font-style:normal;color:var(--magtext);flex:0 0 32px}}nav.toc a.done i::after{{content:" \\2713"}}
.pane{{display:none;max-width:900px}}.pane.on{{display:block}}.pane h2{{margin:0;font:700 28px/1.2 "Red Hat Display",sans-serif}}.kick{{color:var(--magtext);font-weight:600;font-size:14px;margin:0 0 4px}}
.pane>h3{{font:700 20px "Red Hat Display",sans-serif;margin:30px 0 10px}}.q{{font-size:18px;color:var(--mute);margin:6px 0 14px}}.intro{{font-size:17px;line-height:1.55}}
dl.pts{{margin:0}}dl.pts dt{{font-weight:600;margin-top:12px}}dl.pts dd{{margin:2px 0 0;line-height:1.5}}.pane li{{margin:4px 0;line-height:1.5}}ol.how{{padding-left:22px}}.fl{{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:10px 0 16px}}.fl div{{border:1px solid var(--line);background:var(--bg);border-radius:10px;padding:8px 12px;font-weight:600;font-size:14px;max-width:200px}}.fl small{{display:block;font-weight:400;color:var(--mute);font-size:12px}}.fl i{{font-style:normal;color:var(--magtext)}}
.rule{{background:var(--accfill);border-radius:10px;padding:12px 16px;margin:20px 0;font-size:17px;font-weight:600}}.op{{font-weight:400;color:var(--mute)}}
.nt{{border-bottom:1px solid var(--line);padding:4px 0 12px;margin:0 0 12px}}.nt h4{{margin:6px 0;font-size:17px}}figure.dia{{margin:14px 0}}figure.dia svg{{width:100%;height:auto;display:block;font-family:"Red Hat Text",sans-serif}}
.step{{background:var(--bg);border:1px solid var(--line);border-radius:12px;padding:14px 18px;margin:0 0 16px}}.step h4{{margin:0 0 4px;font-size:17px;display:flex;gap:10px}}.step h4 span{{color:var(--magtext);white-space:nowrap}}.step p{{margin:4px 0 8px;line-height:1.5}}
{TERM}{SLIDE}
.tw{{overflow-x:auto}}table{{border-collapse:collapse;width:100%;font-size:15px}}td,th{{border-bottom:1px solid var(--line);padding:8px;text-align:left;vertical-align:top}}
.foot{{display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;margin:28px 0 40px}}.foot button{{padding:9px 16px;border-radius:8px;border:1px solid var(--line);background:var(--bg);color:var(--ink);font:600 15px "Red Hat Text",sans-serif;cursor:pointer}}.foot .mk{{background:var(--blue);color:#fff;border-color:var(--blue)}}
@media (max-width:900px){{.wrap{{grid-template-columns:minmax(0,1fr);padding:16px}}nav.toc{{display:none}}.top select{{display:block}}.pane h2{{font-size:24px}}}}
@media print{{.top select,nav.toc,.foot,.cp{{display:none}}.wrap{{display:block}}.pane.on{{max-width:none}}.cmd pre{{max-height:none}}}}
</style></head><body><header class="top"><h1>{e(COURSE)}</h1><select id="pick" aria-label="Lesson"><option value="0">Start here</option>{"".join(opts)}</select><span id="prog" aria-live="polite"></span></header>
<div class="wrap"><nav class="toc" aria-label="Lessons">{"".join(nav)}</nav><main>{"".join(P)}</main></div><script>
const N={N},$=s=>document.querySelectorAll(s),sel=document.getElementById('pick');let cur=0,done=new Set();
try{{done=new Set(JSON.parse(localStorage.getItem('pe.student')||'[]'))}}catch(e){{}}
function paint(){{$('nav.toc a').forEach(a=>{{const n=+a.dataset.n;a.classList.toggle('on',n===cur);a.classList.toggle('done',done.has(n));if(n===cur&&a.offsetParent)a.parentNode.scrollTop=a.offsetTop-a.parentNode.offsetTop-200}});
 $('[data-mk]').forEach(b=>b.textContent=done.has(+b.dataset.mk)?'Done. Undo?':'Mark as done');document.getElementById('prog').textContent=done.size+' of '+N+' lessons done'}}
function show(n){{cur=Math.min(N,Math.max(0,n));$('.pane').forEach(p=>p.classList.toggle('on',p.id==='p'+cur));sel.value=cur;paint();window.scrollTo(0,0);try{{history.replaceState(null,'',cur?'#lesson-'+cur:'#start')}}catch(e){{}}}}
const fromHash=()=>{{const m=location.hash.match(/lesson-(\\d+)/);return m?+m[1]:0}};sel.onchange=()=>show(+sel.value);addEventListener('hashchange',()=>show(fromHash()));
document.addEventListener('click',ev=>{{const a=ev.target.closest('nav.toc a'),g=ev.target.closest('[data-go]'),m=ev.target.closest('[data-mk]');if(a){{ev.preventDefault();show(+a.dataset.n)}}if(g)show(cur+ +g.dataset.go);
 if(m){{const n=+m.dataset.mk;done.has(n)?done.delete(n):done.add(n);try{{localStorage.setItem('pe.student',JSON.stringify([...done]))}}catch(e){{}}paint()}}}});
{JS_COPY}
show(fromHash());
</script></body></html>'''
    text = re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>|<style.*?</style>", "", html, flags=re.S))
    for bad in ("the room", "your students", "students will", "Instructor", "transcript", "Udemy", "ubscribe", "On screen:", "Before you record", "Ask the class", "Say it"):
        hits = [text[max(0, x.start() - 70):x.end() + 40].replace("\n", " ") for x in re.finditer(re.escape(bad), text)]
        if hits: print(f"  student.html: instructor-only wording {bad!r} x{len(hits)}: {hits[0]}")
    open(os.path.join(OUT, "student.html"), "w", encoding="utf-8").write(html)
