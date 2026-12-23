"""Captions: short, readable cues (at most two lines of 42 characters), timed inside each spoken paragraph.
As a script it rebuilds the captions of finished videos: python3 captions.py 1 2 3 ... (timings come from the old .srt,
text from Spoken-Transcript.html; picture and sound are copied, not encoded again)."""
import re, sys, glob, pathlib, subprocess, textwrap

def ts(x):
    ms = round(x * 1000); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

def chunks(text):
    """whole short sentences when they fit in two lines, else split at word borders"""
    out = []
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"\b(?:[A-Z] )+[A-Z](?=s?\b)", lambda m: m.group(0).replace(" ", ""), text)   # "A P I" is spoken, "API" is read
    text = re.sub(r"\bA(CLI|CI)\b", r"a \1", text).replace("CICD", "CI/CD")                            # "a C L I"
    for sent in re.split(r"(?<=[.?!])\s+", text):
        short = out and min(len(sent), len(out[-1])) < 16          # never flash a two-word caption on its own
        if out and len(textwrap.wrap(out[-1] + " " + sent, 42)) <= (3 if short else 2): out[-1] += " " + sent; continue
        n = -(-len(textwrap.wrap(sent, 42)) // 2)                  # captions needed; then find equal-sized pieces
        out += next(ps for w in range(max(20, len(sent) // n), 200) for ps in [textwrap.wrap(sent, w)]
                    if len(ps) <= n + (w > 90) and all(len(textwrap.wrap(x, 42)) <= 3 for x in ps))
    return out

def srt(caps):
    """caps: [(start, end, spoken text)]"""
    cues = []
    for a, b, text in caps:
        parts = chunks(text); total = sum(map(len, parts)); t = a
        for p in parts:
            e = t + (b - a) * len(p) / total; cues.append((t, e, "\n".join(textwrap.wrap(p, 42)))); t = e
    return "\n".join(f"{i}\n{ts(a)} --> {ts(b)}\n{c}\n" for i, (a, b, c) in enumerate(cues, 1))

if __name__ == "__main__":
    from bs4 import BeautifulSoup
    root = pathlib.Path(__file__).resolve().parents[2]
    for n in map(int, sys.argv[1:]):
        mod = next(root.glob(f"Module{n:02d}-*")); f = next(mod.glob("*Video.srt")); v = f.with_suffix(".mp4")
        sec = lambda t: sum(float(x) * k for x, k in zip(t.replace(",", ".").split(":"), (3600, 60, 1)))
        times = [tuple(map(sec, m)) for m in re.findall(r"^(\d\d:\d\d:\d\d,\d+) --> (\d\d:\d\d:\d\d,\d+)", f.read_text(), re.M)]
        page = BeautifulSoup((mod / "Spoken-Transcript.html").read_text(), "html.parser")
        texts, marks = [], []
        for p in page.select(".say p"):
            marks.append(p.select_one(".t").extract().get_text()); texts.append(p.get_text())
        if len(texts) != len(times): raise SystemExit(f"module {n}: {len(texts)} paragraphs, {len(times)} timings")
        for (a, _), m in zip(times, marks):
            if f"{int(a//60):02d}:{int(a%60):02d}" != m: raise SystemExit(f"module {n}: {a} is not {m}")
        f.write_text(srt([(a, b, t) for (a, b), t in zip(times, texts)]))
        tmp = v.with_name("tmp.mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", v, "-i", f, "-map", "0:v", "-map", "0:a", "-map", "1", "-c", "copy", "-c:s", "mov_text", "-metadata:s:s:0", "language=eng", tmp], check=True)
        tmp.replace(v); print(n, len(texts), "paragraphs ->", f.read_text().count(" --> "), "captions")
