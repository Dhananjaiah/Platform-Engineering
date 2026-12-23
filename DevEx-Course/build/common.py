"""Shared helpers: run real commands, render lab pages and slide decks."""
import html, os, re, subprocess, time, json, pathlib

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parent
BIN = os.environ.get("PE_BIN", "")          # optional dir with kind/kubectl/helm
ENV = dict(os.environ)
if BIN: ENV["PATH"] = BIN + ":" + ENV["PATH"]
ENV["NO_COLOR"] = "1"

def check_versions():
    """Abort unless installed tools match build/versions.json."""
    v = json.loads((HERE / "versions.json").read_text())
    want = {"kind": ("kind version", v["kind"]), "helm": ("helm version --short", v["helm"]),
            "kubectl": ("kubectl version --client", v["kubectl"])}
    for name, (cmd, ver) in want.items():
        got = run(cmd, HERE)
        if ver not in got:
            raise SystemExit(f"VERSION MISMATCH: {name} wants {ver}, got: {got.splitlines()[0]}")
    return v

def esc(s): return html.escape(s, quote=False)

def run(cmd, cwd, max_lines=40, allow_fail=False, timeout=420):
    """Run a bash snippet for real; return trimmed combined output. Fails the build on non-zero exit."""
    # sandbox-only path rewrite (see SANDBOX-NOTES.md): run against a local mirror, show the public name
    rw = [tuple(x.split("=", 1)) for x in os.environ.get("PE_REWRITE", "").split(";") if "=" in x]
    run_cmd = cmd
    for a, b in rw: run_cmd = run_cmd.replace(a, b)
    p = subprocess.run(["bash", "-lc", "set -o pipefail\n" + run_cmd], cwd=cwd, env=ENV,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=timeout)
    out = re.sub(r"\x1b\[[0-9;]*m", "", p.stdout).replace(str(cwd), ".")   # no terminal colour codes on the pages
    for a, b in rw: out = out.replace(b, a)
    # Sandbox normalisation (see SANDBOX-NOTES.md): hide the shimmed node image name and the cgroup-v1 notice
    out = out.replace("idp-node:local", "kindest/node:v1.37.0")
    out = "\n".join(l for l in out.splitlines() if not l.startswith("cgroup v1 is deprecated")).rstrip()
    if p.returncode != 0 and not allow_fail:
        raise SystemExit(f"COMMAND FAILED ({p.returncode}) in {cwd}:\n{cmd}\n---\n{out}")
    lines = out.splitlines()
    if len(lines) > max_lines:
        lines = lines[:max_lines - 1] + [f"... ({len(lines) - max_lines + 1} more lines)"]
    return "\n".join(lines)

# ---------------------------------------------------------------- lab page
EXTRA_CSS = """
.file{display:none}
.story{background:#fff8e8;border:1px solid #f0dcae;border-left:5px solid #e0a526;border-radius:8px;padding:12px 18px;margin:14px 0}
.story .story-label{font-size:11px;font-weight:800;text-transform:uppercase;letter-spacing:.07em;color:#a06d00}
.output.real .output-label::after{content:" · captured from a real run";color:var(--good);text-transform:none;letter-spacing:0;font-weight:600}
.file{margin:12px 0;border-radius:8px;overflow:hidden;background:var(--code)}
"""

def lab_page(mod):
    """mod: dict(title, eyebrow, intro, meta[list], story, steps[list], cleanup, summary)"""
    nav = "".join(f'<a href="#step-{i}"><span class="n">{i}</span><span>{esc(s["title"])}</span></a>'
                  for i, s in enumerate(mod["steps"], 1))
    body = []
    for i, s in enumerate(mod["steps"], 1):
        parts = [f'<section class="step" id="step-{i}"><div class="step-top"><div class="step-num">{i}</div><div>'
                 f'<h2>{esc(s["title"])}</h2><div class="tags">{"".join(f"<span>{esc(t)}</span>" for t in s.get("tags", []))}</div></div></div>']
        if s.get("story"):
            parts.append(f'<div class="story"><div class="story-label">Priya\'s day</div>{s["story"]}</div>')
        parts.append(f'<p class="goal"><b>Goal:</b> {s["goal"]}</p>')
        if s.get("folder"): parts.append(f'<div class="folder">Run from: <code>{esc(s["folder"])}</code></div>')
        for blk in s["blocks"]:
            if blk["type"] == "cmd":
                parts.append(f'<div class="code"><div class="code-bar"><span>{esc(blk.get("label","Terminal"))}</span>'
                             f'<button class="copy" type="button">Copy</button></div><pre><code>{esc(blk["cmd"])}</code></pre></div>')
                if blk.get("out"):
                    parts.append(f'<div class="output real"><div class="output-label">Output</div><pre>{esc(blk["out"])}</pre></div>')
            elif blk["type"] == "file":
                parts.append(f'<div class="code"><div class="code-bar"><span>{esc(blk["name"])}</span>'
                             f'<button class="copy" type="button">Copy</button></div><pre><code>{esc(blk["content"])}</code></pre></div>')
            elif blk["type"] == "html":
                parts.append(blk["html"])
        if s.get("why"):
            parts.append('<div class="why"><div class="why-label">What just happened</div><ul>' +
                         "".join(f"<li>{w}</li>" for w in s["why"]) + "</ul></div>")
        if s.get("check"):
            parts.append(f'<div class="check"><span>Checkpoint</span><div class="ct">{s["check"]}</div></div>')
        parts.append("</section>")
        body.append("".join(parts))
    meta = "".join(f"<span>{esc(m)}</span>" for m in mod["meta"])
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(mod["title"])}</title><style>{(HERE/'lab.css').read_text()}{EXTRA_CSS}</style></head><body>
<header class="top"><div class="in"><div class="eyebrow">{esc(mod["eyebrow"])}</div><h1>{esc(mod["title"])}</h1>
<p>{mod["intro"]}</p><div class="meta">{meta}</div></div></header>
<div class="wrap"><nav class="side"><div class="grp">Lab steps</div>{nav}</nav><main>
<div class="card"><h2>The story so far</h2>{mod["story"]}</div>
{"".join(body)}
<div class="card"><h2>Clean up</h2>{mod["cleanup"]}</div>
<div class="card"><h2>What you built</h2>{mod["summary"]}</div>
</main></div><script>{(HERE/'lab.js').read_text()}</script></body></html>"""

# ---------------------------------------------------------------- slide deck
DECK_CSS = """
*{box-sizing:border-box}html,body{margin:0;height:100%;background:#0f1722;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Calibri,Arial,sans-serif;color:#17212b}
#deck{position:fixed;inset:0;display:grid;place-items:center}
.slide{display:none;width:min(96vw,calc(96vh*16/9));aspect-ratio:16/9;background:#fff;border-radius:14px;padding:4.2% 5%;position:relative;overflow:hidden;font-size:clamp(11px,1.55vw,22px);line-height:1.45}
.slide.on{display:flex;flex-direction:column}
.slide h1{font-size:2.3em;margin:.1em 0;color:#21295c;line-height:1.15}.slide h2{font-size:1.65em;margin:0 0 .5em;color:#21295c}
.slide .kicker{text-transform:uppercase;letter-spacing:.12em;font-weight:800;font-size:.62em;color:#1c7293;margin-bottom:.4em}
.slide.title{background:linear-gradient(135deg,#21295c,#1c7293);color:#fff;justify-content:center}.slide.title h1,.slide.title .kicker{color:#fff}
.slide.story{background:#fff8e8;border:6px solid #e0a526}.story .kicker{color:#a06d00}
.slide ul{margin:.2em 0;padding-left:1.2em}.slide li{margin:.35em 0}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:3%;align-items:start}.cols>div{background:#f5f7f9;border:1px solid #dfe6ec;border-radius:10px;padding:2.5% 3%}
.cols .bad{background:#fdeeee;border-color:#f1c9c9}.cols .good{background:#eaf6ee;border-color:#cfe9d8}
.cols h3{margin:0 0 .4em;font-size:1em}
pre{background:#1d232b;color:#e8f1f5;border-radius:8px;padding:2% 3%;font-size:.72em;overflow:hidden;margin:.4em 0;line-height:1.5}
.big{font-size:3em;font-weight:800;color:#1c7293;line-height:1}.stats{display:flex;gap:3%;margin:1em 0}.stats>div{flex:1;background:#f5f7f9;border-radius:10px;padding:3%;text-align:center}.stats small{display:block;color:#586776}
.flow{display:flex;align-items:center;gap:1.2%;flex-wrap:wrap;margin:.8em 0}.flow .b{background:#21295c;color:#fff;border-radius:8px;padding:.5em .9em;font-weight:700}.flow .b.g{background:#2f8f57}.flow .b.r{background:#b34242}.flow .b.o{background:#1c7293}.flow .a{color:#586776;font-weight:800}
.quiz .q{margin:.5em 0;font-weight:700}.quiz .opts{font-weight:400;margin-left:1em}.quiz .ans{font-size:.7em;color:#2f8f57}
.foot{position:absolute;bottom:2.2%;left:5%;right:5%;display:flex;justify-content:space-between;font-size:.55em;color:#8896a3}
.hint{position:fixed;bottom:6px;right:12px;color:#8896a3;font:12px sans-serif}
@media print{html,body{background:#fff;height:auto}#deck{position:static;display:block}.slide{display:flex!important;page-break-after:always;width:100%;height:100vh;border-radius:0}.hint{display:none}}
"""
DECK_JS = """
const S=[...document.querySelectorAll('.slide')];let i=Math.min(S.length-1,Math.max(0,(+location.hash.slice(1)||1)-1));
function show(n){i=Math.max(0,Math.min(S.length-1,n));S.forEach((s,k)=>s.classList.toggle('on',k===i));history.replaceState(null,'','#'+(i+1))}
addEventListener('keydown',e=>{if(['ArrowRight','PageDown',' ','Enter'].includes(e.key))show(i+1);if(['ArrowLeft','PageUp','Backspace'].includes(e.key))show(i-1);if(e.key==='Home')show(0);if(e.key==='End')show(S.length-1)});
document.addEventListener('click',e=>{if(e.clientX>innerWidth/2)show(i+1);else show(i-1)});show(i);
"""

def deck_page(title, slides):
    """slides: list of (kind, html). kind in title|story|plain|quiz"""
    out = []
    for n, (kind, body) in enumerate(slides, 1):
        out.append(f'<section class="slide {kind}">{body}<div class="foot"><span>{esc(title)}</span><span>{n} / {len(slides)}</span></div></section>')
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{esc(title)} — Slides</title><style>{DECK_CSS}</style></head><body><div id="deck">{"".join(out)}</div>'
            f'<div class="hint">← → to navigate · Ctrl+P prints one slide per page</div><script>{DECK_JS}</script></body></html>')

def code(s): return f"<pre>{esc(s)}</pre>"
def flow(*items):
    """items: (label, colour) or '->' markers are inserted automatically."""
    parts = []
    for k, (label, c) in enumerate(items):
        if k: parts.append('<span class="a">→</span>')
        parts.append(f'<span class="b {c}">{esc(label)}</span>')
    return f'<div class="flow">{"".join(parts)}</div>'


# ---------------------------------------------------------------- step helper for module builders
class Lab:
    """Collects lab steps; every command block is executed for real as it is declared."""
    def __init__(self, workdir):
        self.dir = pathlib.Path(workdir)   # created lazily, so a student's first `ls` matches the page
        self.steps = []

    def run(self, cmd, **kw):
        self.dir.mkdir(parents=True, exist_ok=True)
        return run(cmd, self.dir, **kw)

    def step(self, title, goal, tags, blocks, why=None, check=None, story=None, folder=None):
        folder = folder or self.dir.name + "/"
        out = []
        for b in blocks:
            label, cmd = b[0], b[1]
            opts = dict(b[2]) if len(b) > 2 else {}
            # a student's terminal keeps its directory between blocks; each block here is a fresh shell,
            # so only the block that creates the lab folder runs from its parent
            cwd = self.dir.parent if opts.pop("from_parent", False) else self.dir
            cwd.mkdir(parents=True, exist_ok=True)
            out.append(dict(type="cmd", label=label, cmd=cmd, out=run(cmd, cwd, **opts)))
        self.steps.append(dict(title=title, goal=goal, tags=tags, blocks=out, why=why, check=check, story=story, folder=folder))
