"""Shared helpers: read the captured lab page of a module and slice real commands/outputs verbatim."""
import os
from bs4 import BeautifulSoup

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

class Lab:
    def __init__(self, folder):
        self.folder = folder
        s = BeautifulSoup(open(os.path.join(ROOT, folder, "demo.html"), encoding="utf-8").read(), "html.parser")
        self._out, self._cmd = {}, {}
        for st in s.select("section.step"):
            n = int(st["id"].split("-")[1]); bi = -1
            for pre in st.select("pre"):
                if pre.find_parent(class_="output"):
                    self._out[(n, bi)] = pre.get_text().rstrip("\n")
                else:
                    bi += 1; self._cmd[(n, bi)] = pre.get_text().rstrip("\n")
        self.links = {"slides": f"../{folder}/Slides.html", "lab": f"../{folder}/demo.html", "transcript": f"../{folder}/Transcript.html"}

    @staticmethod
    def _sl(text, a, b):
        lines = text.split("\n"); return "\n".join(lines[(a or 1) - 1:(b or len(lines))])

    def o(self, step, block, a=None, b=None):
        return self._sl(self._out[(step, block)], a, b)

    def cm(self, step, block, a=None, b=None):
        return self._sl(self._cmd[(step, block)], a, b)

    def heredocs(self, step, block):
        out, cur = [], None
        for line in self._cmd[(step, block)].split("\n"):
            if cur is None:
                for key in ("cat > ", "&& cat > "):
                    if key in line and "<<'EOF'" in line:
                        cur = (line.split(key)[1].split(" ")[0], []); break
            elif line == "EOF":
                out.append((cur[0], "\n".join(cur[1]))); cur = None
            else:
                cur[1].append(line)
        return out

    def after_heredoc(self, step, block):
        """The command lines that follow the last heredoc terminator (the part you actually run)."""
        lines = self._cmd[(step, block)].split("\n")
        last = max(i for i, l in enumerate(lines) if l == "EOF")
        return "\n".join(lines[last + 1:])

    def hd(self, step, block, i=0):
        p, t = self.heredocs(step, block)[i]; return dict(name=p, text=t)

def lesson(links, **k):
    k.setdefault("minutes", 15); k["links"] = links; return k
