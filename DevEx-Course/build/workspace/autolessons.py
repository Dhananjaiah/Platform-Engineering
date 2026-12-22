"""Generates the workspace lessons for Modules 3-16 from each module's own Slides.html, demo.html and spoken script.
Authored per-lesson text lives in meta_m03_16.py. Nothing in a terminal is invented: every command and output is read from demo.html."""
import os, re, sys, importlib
from bs4 import BeautifulSoup
from wslib import ROOT, lesson as _lesson
sys.path.insert(0, os.path.join(ROOT, "build"))
import transcript_notes
sys.path.insert(0, os.path.join(ROOT, "build", "video"))
from meta_m03_16 import META
import diag_m03

ANSI = re.compile(r"\x1b?\[[0-9;]*m")

KNOWN = {"API", "DORA", "DB", "CI", "CD", "ID", "AI", "SLO", "SBOM", "PR", "MCP", "CPU", "HTTP", "CNCF", "SRE", "RICE", "JSON", "CLI", "XRD", "URL",
         "IO", "CTO", "SLI", "RED", "OCI", "IT", "HR", "FB", "DNS", "DL", "CSV", "ADR", "YAML", "RBAC", "QR", "TLS", "UID", "IP", "OK", "US", "UI", "VM", "GB", "MB", "SSO", "SQL"}

def dephon(t):
    """Narration was written for a synthetic voice ("A P I"). Write it the way a person reads it ("API")."""
    def fix(m):
        w = m.group(1).replace(" ", ""); plural = m.group(2)
        if w == "CICD": return "CI/CD"
        if w not in KNOWN and w[0] == "A" and w[1:] in KNOWN:
            start = m.start() == 0 or t[:m.start()].rstrip()[-1:] in ".?!:"
            return ("A " if start else "a ") + w[1:] + plural
        return w + plural
    return re.sub(r"\b((?:[A-Z] )+[A-Z])(s?)\b", fix, t)

def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:40]

# ---------------------------------------------------------------- demo.html
HD = re.compile(r"<<-?\s*['\"]?(\w+)['\"]?")
NAME = re.compile(r"(?:cat\s*>>?|tee)\s+(\S+)")

def split_heredocs(cmd):
    """Return (collapsed command, [file dicts]). Heredoc bodies move to files; the command keeps a one-line marker."""
    out, files, lines, i = [], [], cmd.split("\n"), 0
    while i < len(lines):
        ln = lines[i]; m = HD.search(ln)
        if m:
            term = m.group(1); j = i + 1; body = []
            while j < len(lines) and lines[j].strip() != term: body.append(lines[j]); j += 1
            nm = NAME.search(ln); name = nm.group(1) if nm else "manifest (applied from stdin)"
            files.append(dict(name=name, text="\n".join(body), src="\n".join([ln] + body + [term])))
            out.append(ln); out.append(f"# … {len(body)} lines: open “Show file” below …"); out.append(term)
            i = j + 1
        else:
            out.append(ln); i += 1
    return "\n".join(out), files

def unspace(t):
    """get_text(" ") leaves a space before punctuation that follows an inline tag."""
    return re.sub(r" +([.,;:!?)])(?=\s|$)", r"\1", t)

def parse_demo(folder):
    s = BeautifulSoup(open(os.path.join(ROOT, folder, "demo.html"), encoding="utf-8").read(), "html.parser")
    steps = {}
    for st in s.select("section.step"):
        n = int(st["id"].split("-")[1]); blocks = []
        for ch in st.find_all(recursive=False):
            cl = ch.get("class") or []
            if "code" in cl: blocks.append([ch.find("pre").get_text().rstrip("\n"), None])
            elif "output" in cl and blocks and blocks[-1][1] is None: blocks[-1][1] = ch.find("pre").get_text().rstrip("\n")
        tx = lambda sel: (lambda x: re.sub(r"^(Goal|Checkpoint|What just happened)[:.]?\s*", "", unspace(x.get_text(" ", strip=True))) if x else "")(st.select_one(sel))
        for bl in blocks:
            if bl[1]: bl[1] = ANSI.sub('', bl[1])
        steps[n] = dict(title=st.select_one("h2").get_text(" ", strip=True), goal=tx("p.goal"), story=tx(".story"),
                        why=tx(".why"), check=tx(".check"), blocks=blocks, n=n,
                        folder=re.sub(r"^Run from:\s*", "", tx(".folder")),
                        shots=[dict(src=f"../{folder}/{im['src']}", alt=im.get("alt", ""), cap=(im.find_parent("figure").find("figcaption").get_text(" ", strip=True) if im.find_parent("figure").find("figcaption") else ""))
                               for im in st.select("figure.shot img")])
    return steps

def lab_step(d, n):
    cmds, files, blocks = [], [], []
    for cmd, out in d["blocks"]:
        short, fs = split_heredocs(cmd); files += fs
        blocks.append(dict(c=short, full=cmd, out=out, files=fs))
        rest = [l for l in short.split("\n") if l.strip() and not l.startswith("# … ") and l.strip() not in {m.group(1) for m in map(HD.search, cmd.split("\n")) if m}
                and not (HD.search(l) and re.match(r"\s*(cat\s*>>?|tee)\s", l))]
        only_heredoc = bool(fs) and not rest
        if fs and not out and only_heredoc: continue
        c = dict(c=short, out=out or "")
        if short != cmd: c["full"] = cmd
        if not out: c["noout"] = True
        cmds.append(c)
    st = dict(tab=d["title"][:26] + ("…" if len(d["title"]) > 26 else ""), h=d["title"], p=d["goal"], core=True, cmds=cmds, blocks=blocks, labn=d["n"], folder=d["folder"])
    if d["shots"]: st["shots"] = d["shots"]
    if files: st["files"] = files
    if d["story"]: st["story"] = d["story"]
    if d["why"]: st["note"] = d["why"]
    if d["check"]: st["check"] = d["check"]
    return st

# ---------------------------------------------------------------- slides
def parse_slides(folder):
    raw = open(os.path.join(ROOT, folder, "Slides.html"), encoding="utf-8").read().replace("&amp;amp;", "&amp;")
    out = []
    for sl in BeautifulSoup(raw, "html.parser").select("section.slide"):
        k = sl.select_one(".kicker"); h = sl.find("h2")
        d = dict(kicker=k.get_text(strip=True) if k else "", title=h.get_text(" ", strip=True) if h else "", quiz="quiz" in (sl.get("class") or []))
        if d["quiz"]:
            qs = []; fall = dict(re.findall(r"(\d)\s*([abc])\b", (lambda p: p.get_text(" ") if p else "")(next((x for x in sl.find_all("p") if x.get_text().strip().startswith("Answers")), None))))
            for qi, q in enumerate(sl.select("div.q"), 1):
                o = q.select_one(".opts"); a = q.select_one(".ans")
                first = q.find(string=True, recursive=False)
                stem = re.sub(r"^\d+\.\s*", "", q.get_text(" ", strip=True).split(" a) ")[0].strip()) if not first or not first.strip() else re.sub(r"^\d+\.\s*", "", first.strip())
                if first and q.find("code") and q.find("code").parent is q: stem = re.sub(r"^\d+\.\s*", "", q.get_text(" ", strip=True).split(o.get_text(" ", strip=True)[:12])[0].strip())
                opts = [re.sub(r"^[a-c]\)\s*", "", x.strip()) for x in re.split(r"\s·\s", o.get_text(" ", strip=True))]
                letter, why = None, ""
                if a:
                    mm = re.match(r"Answer:\s*([abc])\s*[—:\-]?\s*(.*)", a.get_text(" ", strip=True)); letter, why = mm.group(1), mm.group(2)
                else: letter = fall[str(qi)]
                why = why.strip() or f"The answer is {letter}) {opts['abc'.index(letter)]}."
                qs.append(dict(q=stem, o=opts, a="abc".index(letter), why=why[0].upper() + why[1:]))
            d["qs"] = qs
        else:
            for x in sl.select(".foot, .kicker, h2"): x.decompose()
            for x in sl.find_all(True):
                for a in ("style", "id"): x.attrs.pop(a, None)
            d["html"] = sl.decode_contents().strip()
            d["items"] = [li.get_text(" ", strip=True) for li in sl.select("li")]
        out.append(d)
    return out

def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;")

def concept(group):
    tab = group[0]["title"]; html = "".join(f"<h3>{esc(g['title'])}</h3>{g['html']}" for g in group)
    return dict(tab=tab[:24] + ("…" if len(tab) > 24 else ""), h=tab if len(group) == 1 else f"{tab} and {len(group)-1} more", p="", html=html)

# ---------------------------------------------------------------- build
def build(num, first_n):
    m = META[num]; N = transcript_notes.NOTES[num]; folder = N["folder"]
    lab = parse_demo(folder); slides = parse_slides(folder)
    sm = importlib.import_module(f"spoken_m{num:02d}"); spoken, cmap = sm.SEQ, getattr(sm, "MAP", {})
    links = {"slides": f"../{folder}/Slides.html", "lab": f"../{folder}/demo.html", "transcript": f"../{folder}/Transcript.html"}
    quiz = next((s for s in slides if s["quiz"]), None)
    limits = next((s for s in slides if s["kicker"].lower().startswith("honest limits")), None)
    skip = {0, len(slides) - 1} if m.get('full') else {0, 1, len(slides) - 1}  # title, story and "Next" slides are covered by the card and the wrap
    if quiz: skip.add(slides.index(quiz))
    if limits: skip.add(slides.index(limits))
    FULL = bool(m.get('full'))
    chunks = m["chunks"]; K = len(chunks)
    # assign SEQ items to lessons: each lesson ends after its last lab step
    groups, cur, ci = [[] for _ in chunks], 0, 0
    adv = False
    for it in spoken:
        if adv and m.get("full") and it[0] == "slide" and slides[it[1] - 1]["kicker"].startswith(("Lab", "Run it", "Release and rollback", "Inner loop", "Boundary", "The weak spot")):
            groups[ci - 1].append(it); continue
        adv = False
        groups[min(ci, K - 1)].append(it)
        if it[0] == "lab" and it[1] == chunks[ci][-1] and ci < K - 1: ci += 1; adv = True
    pit, faq = N.get("pitfalls", []), N.get("faq", [])
    pos = lambda lst, k: lst[k * len(lst) // K:(k + 1) * len(lst) // K] if lst else []
    lessons = []
    for k, (chunk, meta) in enumerate(zip(chunks, m["lessons"])):
        steps, pend, firstc, words = [], [], True, []
        def flush():
            nonlocal pend, firstc
            if pend: st = concept(pend); st["core"] = firstc; firstc = False; steps.append(st); pend = []
        for it in groups[k]:
            if it[0] == "slide":
                if it[1] - 1 not in skip:
                    pend.append(slides[it[1] - 1])
                    if FULL: flush()
            else:
                flush(); steps.append(lab_step(lab[it[1]], it[1]))
        flush()
        if k == K - 1:
            if quiz: steps.append(dict(tab="Quiz", h="Check yourself", p="Three questions on this module. Answer before you reveal.", core=True, quiz=quiz["qs"]))
        L = [lab[s] for s in chunk]
        flow = dict(nodes=[[l["title"] if len(l["title"]) <= 20 else l["title"][:19].rstrip() + "…", f"step {s}"] for l, s in zip(L, chunk)],
                    steps=[[i, (l["goal"] or l["title"])] for i, l in enumerate(L)])
        fq = dict(pitfalls=meta.get('pitfalls') or pos(pit, k), qa=[list(x) for x in (meta.get('qa') or pos(faq, k))])
        if meta.get("limits"): fq["limits"] = meta["limits"]
        elif k == K - 1 and limits: fq["limits"] = limits["items"]
        script = make_script(meta, groups[k], slides, lab, k == 0, N if k == K - 1 else None, m['lessons'][k + 1]['title'] if k < K - 1 else None, cmap)
        les = _lesson(links, id=f"m{num:02d}-l{k+1}-{slug(meta['title'])}", n=first_n + k, title=meta["title"], file=meta["file"], q=meta["q"],
                      situation=meta["situation"], task=meta["task"], action=meta["action"], result=meta["result"],
                      sessionLabel=f"Lesson {first_n + k}", flow=flow, steps=steps, diagrams=[dict(svg=diag_m03.D[d['kind']](), caption=d['caption']) for d in meta.get('diagrams', [])], faq=(fq if any(fq.values()) else None), script=script, ask=meta['ask'], ans=meta['ans'])
        lessons.append(les)
    return lessons

def tidy(t): return dephon(re.sub(r"\s+", " ", t)).strip()

def lead(t):
    """'Write the ADR, ...' -> lower-case first word unless it is a name or acronym."""
    w = t.split()[0]
    return t if (len(w) > 1 and w[1].isupper()) or w in ("Argo", "Crossplane", "Backstage", "DevOps", "Git", "Priya", "Marco", "Module") else t[0].lower() + t[1:]

def make_script(meta, items, slides, lab, first, notes, nxt, cmap):
    """The spoken script: every narration paragraph of every slide and lab step, plus what to do on screen, in recording order."""
    out = []
    say = lambda t: out.append(("say", tidy(t)))
    if not first:
        say(meta["situation"]); say("So the question for this lesson is: " + lead(meta["q"]) if meta["q"].endswith("?") else meta["q"])
        say("Here is the plan. " + meta["task"])
    def check():
        say("Quick check before we go on. " + meta["ask"]); out.append(("wait", 5, "Pause for about five seconds so people can answer.")); say(meta["ans"])
    lastlab = max((i for i, it in enumerate(items) if it[0] == "lab"), default=-1)
    for idx, it in enumerate(items):
        if notes and idx == lastlab + 1: check()   # last lesson: ask before the quiz, limits and "next module" slides
        if it[0] == "slide":
            sl = slides[it[1] - 1]
            out.append(("do", f"On screen: slide {it[1]}" + (f", “{sl['title']}”." if sl["title"] else ".")))
            for t in it[2]: say(t)
        else:
            d = lab[it[1]]
            out.append(("do", f"On screen: the terminal, folder {d['folder']}. Lab step {it[1]}: {d['title']}." if d["folder"] else f"On screen: the terminal. Lab step {it[1]}: {d['title']}."))
            for t in it[2]: say(t)
            notes_ = [c for lst in it[3:] for c in lst]
            if it[1] in cmap: notes_ = [" ".join(notes_[i] if isinstance(i, int) else i for i in idxs) for idxs in cmap[it[1]]]
            for i, (cmd, _) in enumerate(d["blocks"]):
                out.append(("run", split_heredocs(cmd)[0], cmd))
                if i < len(notes_): say(notes_[i])
            for t in notes_[len(d["blocks"]):]: say(t)
            if d["check"]: out.append(("chk", d["check"]))
    if not notes or lastlab == len(items) - 1: check()
    if notes: out.append(("do", "To close: " + re.sub(r"<[^>]+>", "", notes["closing"])))
    if notes and notes.get("homework"): out.append(("do", "Homework to give: " + re.sub(r"<[^>]+>", "", notes["homework"])))
    if nxt: say("That is it for this lesson. In the next one: " + lead(nxt) + ".")
    return out

def all_modules():
    res, n = {}, 13
    for num in range(3, 17):
        res[num] = build(num, n); n += len(res[num])
    return res

if __name__ == "__main__":
    for num, ls in all_modules().items():
        print(num, [(l["n"], len(l["steps"]), sum(len(s.get("cmds", [])) for s in l["steps"])) for l in ls])
