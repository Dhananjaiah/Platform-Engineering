import json, html, sys, re, pathlib
MODN=int(sys.argv[1]); MODDIR=sys.argv[2]; W=pathlib.Path(sys.argv[3])
sl=(pathlib.Path("/home/user/platform-engineering/DevEx-Course")/MODDIR/"Slides.html").read_text()
TITLE=re.search(r"<title>(.*?)</title>",sl).group(1).replace(" — Slides","")
rows = json.load(open(W/"v/script_rows.json"))
def ts(x): return f"{int(x//60):02d}:{int(x%60):02d}"
out = [("""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>"+TITLE+" — Spoken transcript</title><style>
body{font-family:-apple-system,Segoe UI,Arial,sans-serif;background:#f3f5f8;color:#17212b;margin:0;line-height:1.65}
header{background:linear-gradient(135deg,#21295c,#1c7293);color:#fff;padding:32px 6%}header h1{margin:0 0 6px;font-size:1.8em}header p{margin:4px 0;opacity:.9}
.wrap{max-width:900px;margin:0 auto;padding:24px 5%}
.seg{background:#fff;border:1px solid #dfe6ec;border-radius:12px;padding:18px 24px;margin:18px 0}
.seg h2{margin:0 0 4px;font-size:1.15em;color:#21295c}.t{font:700 .8em monospace;color:#1c7293;margin-right:8px}
.screen{font-size:.85em;color:#5b6b7a;margin:0 0 10px}.say p{margin:.6em 0}.lab{border-left:4px solid #1c7293;padding-left:12px}
.note{background:#fff8e8;border:1px solid #e0a526;border-radius:10px;padding:12px 16px;font-size:.9em}
</style></head><body><header><h1>"+TITLE+" — Spoken transcript</h1><p>Exactly what is said in the video, in order, with timestamps. Written as speech, not as slide text.</p></header><div class="wrap">
<div class="note"><b>About the voice.</b> The video is narrated by a synthetic voice (Piper, <code>en_US-ryan-high</code>) reading this script. Use the script as the lines for your own recording: the words are written to be said out loud, with asides and pauses, and every number comes from the lab run.</div>
<p>Slide numbers refer to <code>Slides.html</code>.</p>""").replace("\"+TITLE+\"", TITLE)]
for r in rows:
    k, n = r["kind"], r["n"]
    label = f"Slide {n}" if k == "slide" else f"Lab step {n}"
    out.append(f'<div class="seg"><h2><span class="t">{ts(r["start"])}</span>{html.escape(label)}: {html.escape(r["title"])}</h2>')
    out.append('<p class="screen">On screen: ' + ("a terminal. The commands are typed, then the real output from the lab run appears." if k == "lab" else "the slide.") + "</p>")
    out.append('<div class="say%s">' % (" lab" if k == "lab" else ""))
    for a, b, c in r["caps"]: out.append(f'<p><span class="t">{ts(a)}</span>{html.escape(c)}</p>')
    out.append("</div></div>")
out.append("</div></body></html>")
open(W/"v/Spoken-Transcript.html", "w").write("\n".join(out))
print("ok", len(rows))
