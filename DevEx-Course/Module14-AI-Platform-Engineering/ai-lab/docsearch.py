import math, pathlib, re
DOCS = pathlib.Path(__file__).parent / "docs"
STOP = set("a an and the to of in is it for on my me i how do can what why who where does with at or be are was this that you your from as by if so we our".split())
def tokens(t): return [w for w in re.findall(r"[a-z0-9]+", t.lower()) if w not in STOP]
def load():
    docs = {}
    for f in sorted(DOCS.glob("*.md")):
        text = f.read_text()
        docs[f.stem] = text
    return docs
def search(query, k=3):
    docs = load(); toks = {n: tokens(t) for n, t in docs.items()}
    df = {}
    for ts in toks.values():
        for w in set(ts): df[w] = df.get(w, 0) + 1
    N = len(docs); q = tokens(query); scores = {}
    for n, ts in toks.items():
        s = 0.0
        for w in q:
            tf = ts.count(w)
            if tf: s += (1 + math.log(tf)) * math.log(1 + N / df[w])
        scores[n] = s
    ranked = sorted(scores.items(), key=lambda kv: -kv[1])
    return [(n, round(s, 2)) for n, s in ranked[:k] if s > 0]
