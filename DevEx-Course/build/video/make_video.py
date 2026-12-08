import sys, json, re, wave, html, pathlib, subprocess, struct
sys.path.insert(0, ".")
from bs4 import BeautifulSoup
import importlib
MODN = int(sys.argv[1]); MODDIR = sys.argv[2]; LABDIR = sys.argv[3]; WORKDIR = pathlib.Path(sys.argv[4])
_SM = importlib.import_module(f"spoken_m{MODN:02d}")
SEQ = _SM.SEQ
MAP = getattr(_SM, "MAP", {})   # optional: {lab: [[paragraph indexes for block 1], [for block 2], ...]}
from piper import PiperVoice, SynthesisConfig
M = pathlib.Path("/home/user/platform-engineering/DevEx-Course") / MODDIR
O = WORKDIR / "v"; O.mkdir(parents=True, exist_ok=True)
voice = PiperVoice.load(str(pathlib.Path(__file__).parent / "en_US-ryan-high.onnx")) if (pathlib.Path(__file__).parent / "en_US-ryan-high.onnx").exists() else PiperVoice.load("/tmp/claude-0/s/328153418567/scratchpad/vid/en_US-ryan-high.onnx")
CFG = SynthesisConfig(length_scale=float(__import__("os").environ.get("VOICE_SCALE","1.06")), noise_scale=0.75, noise_w_scale=0.9)
RATE = voice.config.sample_rate
def sh(*a): subprocess.run(a, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def tts(text, name):
    f = O / f"{name}.wav"
    if not f.exists():
        with wave.open(str(f), "wb") as w: voice.synthesize_wav(text, w, syn_config=CFG)
    with wave.open(str(f)) as w: return f, w.getnframes() / w.getframerate()

_sc = [0]
def silence(sec, name):
    _sc[0] += 1
    f = O / f"sil{_sc[0]}.wav"
    with wave.open(str(f), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(b"\0\0" * int(RATE * sec))
    return f

def join_wavs(files, out):
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
        for f in files:
            with wave.open(str(f)) as r: w.writeframes(r.readframes(r.getnframes()))

# ---- lab blocks from the real lab page
demo = BeautifulSoup((M / "demo.html").read_text(), "html.parser")
LAB = {}
for i, s in enumerate(demo.select("section.step"), 1):
    blocks = []
    for pre in s.find_all("pre"):
        k = "out" if "output" in (pre.parent.get("class") or []) else "cmd"
        txt = pre.get_text().rstrip("\n")
        if k == "cmd": blocks.append(dict(cmd=txt, out=""))
        elif blocks: blocks[-1]["out"] = txt
    LAB[i] = blocks

CSS = """<style>body{margin:0;background:#0b0f14;font-family:'DejaVu Sans Mono','Liberation Mono',monospace}
.win{position:absolute;inset:40px 90px;background:#0d1117;border-radius:14px;border:1px solid #30363d;overflow:hidden;display:flex;flex-direction:column}
.bar{height:46px;background:#161b22;display:flex;align-items:center;padding:0 18px;gap:10px;color:#8b949e;font-size:20px;flex:none}
.dot{width:14px;height:14px;border-radius:50%}
.body{flex:1;display:flex;flex-direction:column;justify-content:flex-end;padding:22px 30px;overflow:hidden}
pre{margin:0;font-size:24px;line-height:1.38;color:#c9d1d9;white-space:pre;overflow:hidden}
.p{color:#7ee787}.d{color:#58a6ff}.c{color:#ffa657}</style>"""
PROMPT = "<span class='p'>priya@fastbite</span>:<span class='d'>~/" + LABDIR + "</span>$ "
def term_html(buffer_lines, title=None):
    title = title or f"priya@fastbite: ~/{LABDIR}"
    body = html.escape("\n".join(buffer_lines))
    body = body.replace("\x01", PROMPT).replace("\x02", "<span class='c'>").replace("\x03", "</span>")
    body = re.sub(r"(\x01)", PROMPT, body)
    return f"<html><head>{CSS}</head><body><div class='win'><div class='bar'><span class='dot' style='background:#ff5f56'></span><span class='dot' style='background:#ffbd2e'></span><span class='dot' style='background:#27c93f'></span><span style='margin-left:18px'>{title}</span></div><div class='body'><pre>{body}</pre></div></div></body></html>"

def cmd_lines(cmd, upto=None):
    ls = cmd.split("\n")
    return ls if upto is None else ls[:upto]

def prompt_line(text): return "\x01" + "\x02" + text + "\x03"
def clip(lines, n=30): return lines[-n:]

# ---- build segments
timeline = []   # (title, start, [(t0, t1, text)])
parts = []; clock = 0.0
def make_video(key, frames, audio_files, caps):
    """frames: [(png, seconds)]; audio_files: wavs concatenated; caps: [(offset, dur, text)]"""
    global clock
    aud = O / f"{key}.audio.wav"; join_wavs(audio_files, aud)
    lst = O / f"{key}.txt"
    lst.write_text("".join(f"file '{p.resolve()}'\nduration {d:.3f}\n" for p, d in frames) + f"file '{frames[-1][0].resolve()}'\n")
    total = sum(d for _, d in frames)
    out = O / f"{key}.mp4"
    sh("ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(aud), "-vf", "scale=1920:1080,format=yuv420p,fps=25",
       "-c:v", "libx264", "-preset", "veryfast", "-crf", "27", "-c:a", "aac", "-b:a", "64k", "-t", f"{total:.3f}", str(out))
    parts.append(out)
    return clock, [(clock + a, clock + a + d, t) for a, d, t in caps], total

chapters = []; captions = []; script_rows = []
term_jobs = []
plans = []
for si, seg in enumerate(SEQ):
    kind, n = seg[0], seg[1]
    if kind == "slide":
        paras = seg[2]
        files = []; caps = []; off = 0.0
        for pi, p in enumerate(paras):
            f, d = tts(p, f"s{n}_{pi}"); files.append(f); caps.append((off, d, p)); off += d
            sp = silence(0.55, "gap"); files.append(sp); off += 0.55
        files.append(silence(0.5, "gap2")); off += 0.5
        plans.append(dict(kind="slide", n=n, key=f"slide{n}", files=files, caps=caps, total=off, png=str(WORKDIR / f"seg/slide{n}.png"), frames=None, title=f"Slide {n}"))
    else:
        intro = seg[2]; comments = [c for lst in seg[3:] for c in lst]
        if seg[1] in MAP: comments = [" ".join(comments[i] if isinstance(i, int) else i for i in idxs) for idxs in MAP[seg[1]]]
        blocks = LAB[n]
        files = []; caps = []; off = 0.0; frames = []; buf = []
        def add_frame(lines_, dur, title=None):
            idx = len(term_jobs)
            png = O / f"t{n}_{idx}.png"
            term_jobs.append(dict(png=str(png), html=term_html(clip(lines_))))
            frames.append((png, dur))
        # intro narration over an idle prompt
        buf = [prompt_line("")]
        idle = 0.0
        for pi, p in enumerate(intro):
            f, d = tts(p, f"l{n}_i{pi}"); files += [f, silence(0.5, "gap")]; caps.append((off, d, p)); off += d + 0.5; idle += d + 0.5
        add_frame(buf, idle)
        for bi, b in enumerate(blocks):
            cmd = b["cmd"]; clines = cmd_lines(cmd)
            hist = buf[:-1]
            # typing animation
            if len(cmd) <= 420:
                steps = min(10, max(4, len(cmd) // 8)); tdur = min(5.0, max(1.5, len(cmd) / 35))
                for k in range(1, steps + 1):
                    upto = int(len(cmd) * k / steps); shown = cmd[:upto].split("\n")
                    cur = hist + [prompt_line(shown[0])] + shown[1:]
                    add_frame(cur, tdur / steps)
            else:
                steps = 10; tdur = 3.5
                for k in range(1, steps + 1):
                    upto = max(1, int(len(clines) * k / steps)); shown = clines[:upto]
                    cur = hist + [prompt_line(shown[0])] + shown[1:]
                    add_frame(cur, tdur / steps)
                tdur = 3.5
            cur_cmd = hist + [prompt_line(clines[0])] + clines[1:]
            files.append(silence(tdur + 0.4, "typing")); off += tdur + 0.4
            add_frame(cur_cmd, 0.4)
            # output reveal
            olines = b["out"].split("\n") if b["out"] else []
            ostep = min(8, max(1, len(olines) // 3 or 1))
            odur = min(3.0, 0.4 + len(olines) * 0.08)
            for k in range(1, ostep + 1):
                upto = int(len(olines) * k / ostep)
                add_frame(cur_cmd + olines[:upto], odur / ostep)
            files.append(silence(odur, "outwait")); off += odur
            buf = cur_cmd + olines + [prompt_line("")]
            # comment narration
            c = comments[bi] if (bi < len(comments) - 1 and bi < len(blocks) - 1) else " ".join(comments[bi:])
            if c:
                f, d = tts(c, f"l{n}_c{bi}")
                add_frame(buf, d + 1.2)
                files += [f, silence(1.2, "gap3")]; caps.append((off, d, c)); off += d + 1.2
            else:
                add_frame(buf, 0.8); files.append(silence(0.8, "gap4")); off += 0.8
        plans.append(dict(kind="lab", n=n, key=f"lab{n}", files=files, caps=caps, total=off, frames=frames, title=f"Lab step {n}"))
json.dump(term_jobs, open(O / "term_jobs.json", "w"))
subprocess.run(["node", str(pathlib.Path(__file__).parent / "term.js"), str(O / "term_jobs.json")], check=True)

titles = {}
t = BeautifulSoup((M / "Transcript.html").read_text(), "html.parser")
for s in t.select("section.slide"): titles[("slide", int(s["id"][1:]))] = s.h3.get_text()
for s in t.select("section.step"): titles[("lab", int(s["id"][1:]))] = s.h3.get_text()
for pl in plans:
    frames = pl["frames"] or [(pathlib.Path(pl["png"]), pl["total"])]
    # for lab, trim/extend last frame so video length equals audio length
    vt = sum(d for _, d in frames)
    if abs(vt - pl["total"]) > 0.05:
        p, d = frames[-1]; frames[-1] = (p, max(0.1, d + pl["total"] - vt))
    start, caps, tot = make_video(pl["key"], frames, pl["files"], pl["caps"])
    chapters.append((start, f"{pl['title']}: {titles[(pl['kind'], pl['n'])]}"))
    captions += caps
    script_rows.append(dict(kind=pl["kind"], n=pl["n"], title=titles[(pl["kind"], pl["n"])], start=start, caps=[(a, b, c) for a, b, c in caps]))
    clock += tot
(O / "list.txt").write_text("\n".join(f"file '{p.name}'" for p in parts))
def ts(x, vtt=False):
    h, r = divmod(x, 3600); m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:06.3f}".replace(".", "." if vtt else ",")
(O / "captions.srt").write_text("\n".join(f"{i}\n{ts(a)} --> {ts(b)}\n{re.sub(r'(.{1,70})(\\s+|$)', r'\\1\\n', c).strip()}\n" for i, (a, b, c) in enumerate(captions, 1)))
(O / "chapters.txt").write_text("\n".join(f"{int(a//60):02d}:{int(a%60):02d}  {n}" for a, n in chapters))
json.dump(script_rows, open(O / "script_rows.json", "w"))
sh("ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(O / "list.txt"), "-c", "copy", str(O / "joined.mp4"))
sh("ffmpeg", "-y", "-i", str(O / "joined.mp4"), "-i", str(O / "captions.srt"), "-map", "0", "-map", "1", "-c", "copy", "-c:s", "mov_text", "-metadata:s:s:0", "language=eng", str(O / "Video.mp4"))
print("total", round(clock / 60, 1), "min", len(term_jobs), "terminal frames")
