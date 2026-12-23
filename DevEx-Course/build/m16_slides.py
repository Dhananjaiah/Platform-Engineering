import sys, pathlib, re
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from common import *
from bs4 import BeautifulSoup

MOD = ROOT / "Module16-Career-Next-Steps"
_lab = BeautifulSoup((MOD / "demo.html").read_text(), "html.parser")
def out(step, idx=0):
    return [o.get_text() for o in _lab.select("section.step")[step - 1].select(".output pre")][idx]
def grab(step, pattern):
    blob = "\n".join(o.get_text() for o in _lab.select("section.step")[step - 1].select(".output pre"))
    m = re.search(pattern, blob)
    if not m: raise SystemExit(f"slide value not found in step {step}: {pattern}")
    return m.group(1)
def lines(step, idx=0, a=0, b=None): return "\n".join(l.rstrip() for l in out(step, idx).strip().splitlines()[a:b])

n_skills = grab(2, r"(\d+) of \d+ pieces")
n_iq = grab(6, r"(\d+) of \d+ questions")
gap_pe = grab(3, r"platform engineer\s+total gap\s+(\d+)")
gap_sre = grab(3, r"sre\s+total gap\s+(\d+)")
gap_pm = grab(3, r"product minded\s+total gap\s+(\d+)")

S = []
def add(kind, body): S.append((kind, body))

add("title", """<div class="kicker">Platform Engineering &amp; DevEx · Module 16</div><h1>Career &amp; Next Steps</h1><p>Turn the course into evidence you can show.</p><p style="opacity:.8">Skills · gaps · a 90-day plan · a portfolio · interviews</p>""")
add("story", """<div class="kicker">Friday, a month later</div><h2>Priya is asked for her goals</h2><p>Her manager wants goals for the next quarter.</p><ul><li>A list of tools would be easy to write</li><li>She wants a list of things she has <b>done</b></li></ul><p>Marco: <i>"The platform is a product. So is your career. Both need a roadmap."</i></p>""")
add("plain", """<div class="kicker">Agenda</div><h2>What you will do in this module</h2><ul><li>Tie every skill to a <b>file you wrote</b></li><li>Rate yourself and <b>rank the gaps</b> for three roles</li><li>Turn the gaps into a <b>90-day plan</b></li><li>Build a <b>portfolio</b> of measured results</li><li>Prepare interview answers with <b>real evidence</b></li></ul><p style="font-size:.8em;opacity:.8">Nothing new is installed. Every step reads what the earlier modules left behind.</p>""")
add("plain", """<div class="kicker">Concepts</div><h2>Evidence beats adjectives</h2><ul><li>"Experienced with platforms" cannot be checked</li><li>"I built a review that took a new team from 0 to 14 passing checks" <b>can</b></li><li>Tools change every couple of years. <b>Habits</b> do not: make it testable, let it fail first, test from the user's side, list what is open</li></ul>""")
add("plain", """<div class="kicker">Skills</div><h2>One row per skill, one file per row</h2>""" + code("skill,module,artifact\nTeam tenancy and onboarding as code,3,.../onboard-team.sh\nInfrastructure as code,4,.../main.tf\nCI/CD pipelines,7,.../Dockerfile\nObservability and SLOs,11,.../slo.yaml\nReadiness reviews and automation,15,.../readiness.sh\n...") + """<ul><li>Fourteen skills, from tenancy to safe AI assistants</li><li>The list is of <b>practices</b>, not products</li></ul>""")
add("plain", """<div class="kicker">Lab result</div><h2>Every skill has a file behind it</h2><div class="stats"><div><div class="big">""" + n_skills + """/14</div><small>skills with evidence</small></div></div><ul><li>The checker tests that each file <b>exists</b></li><li>It does <b>not</b> test that the file is good, or that <b>you</b> wrote it</li><li>The course repository already has these files. Run it on <b>the folder where you did the labs</b></li></ul>""")
add("plain", """<div class="kicker">Self-assessment</div><h2>Four levels, and be harsh</h2>""" + code("0  never done\n1  followed a lab\n2  done alone\n3  could teach it, no page needed") + """<ul><li>The levels in the lab are <b>sample data</b>. Replace them with yours.</li><li>Role targets are the author's teaching framework, <b>not an industry standard</b></li></ul>""")
add("plain", """<div class="kicker">Lab result</div><h2>The same person has a different gap for each role</h2>""" + code("\n".join(re.sub(r"biggest: ([^;]*);.*", r"biggest: \1", l)[:100] for l in lines(3, 0, 2).splitlines())) + f"""<ul><li>Total gaps: <b>{gap_pe}</b>, <b>{gap_sre}</b>, <b>{gap_pm}</b></li><li>Pick the direction first, then spend your hours on <b>that</b> role's gaps</li></ul>""")
add("plain", """<div class="kicker">Plan</div><h2>Ninety days, and deliberately boring</h2>""" + code(lines(4, 0, 2, 6)) + """<ul><li>One gap a month, three practices each</li><li><b>Redo it alone</b>, <b>change one thing and predict</b>, <b>explain it to someone</b></li><li>No new tool anywhere in the plan</li></ul>""")
add("plain", """<div class="kicker">Portfolio</div><h2>Numbers you can defend</h2><ul><li>The first page uses the course's recorded results, marked <code>course example</code></li><li>Add your own number and the line says <code>my own run</code></li><li>Put the <b>limit next to the number</b>: sandbox timing, synthetic traffic, four workloads, a small test set</li></ul>""")
add("plain", """<div class="kicker">Lab result</div><h2>One page, six measured results</h2>""" + code(lines(5, 0, 2)) + """<ul><li>Replace every <b>course example</b> before you show the page to anyone</li><li>Numbers that arrive with their limits are easier to believe</li></ul>""")
add("plain", """<div class="kicker">Interviews</div><h2>Pair every question with something you can point at</h2>""" + code("How do you know a platform is working?   -> Module 13\nHow do you detect a bad release?         -> Module 11\nHow do you protect secrets?              -> Module 12\nHow do you evaluate an AI assistant?     -> Module 14") + """<ul><li>The quote is a pointer. The answer is the <b>story around it</b>.</li></ul>""")
add("plain", """<div class="kicker">Lab result</div><h2>Every question has real evidence behind it</h2><div class="stats"><div><div class="big">""" + n_iq + """/9</div><small>questions with a real lab output</small></div></div><ul><li>The outputs are the course's. <b>Run the lab and quote your own</b> before an interview.</li></ul>""")
add("plain", """<div class="kicker">What is still open</div><h2>A platform's roadmap, in seven lines</h2>""" + code(lines(7, 0, 1, 8).replace("(Module", "(M").replace("(Modules", "(M")) + """<ul><li>Score these with Module 13's RICE script and you have a quarter's plan</li></ul>""")
add("plain", """<div class="kicker">Honest limits</div><h2>What this module did not do</h2><ul><li><b>Sample self-assessment.</b> The levels and role targets are mine. Replace them.</li><li><b>No market claims.</b> Nothing here says what jobs pay, who is hiring or what titles are called. Check current sources for your market.</li><li><b>Course examples are not your results.</b> The files and numbers that come with the course do not show what you did.</li></ul>""")
add("quiz", """<div class="kicker">Check yourself</div><h2>Quiz</h2><div class="q">1. Why does the portfolio mark some lines <code>course example</code>?<div class="opts">a) To look modest · b) Those numbers came from the course's runs, not from yours · c) It saves space</div></div><div class="q">2. Why rank gaps for three roles instead of one?<div class="opts">a) The same person has a different biggest gap for each role, so pick the direction first · b) Three is a standard · c) It makes the plan longer</div></div><div class="q">3. What does the skills checker prove?<div class="opts">a) The files are good · b) The files exist, and nothing more · c) Nothing</div></div><p style="font-size:.8em;opacity:.8">Answers: 1 b · 2 a · 3 b</p>""")
add("title", """<div class="kicker">Course complete</div><h1>You can build a platform, and tell whether it works</h1><p>Make it testable. Let it fail first. Test from the user's side. Write down what is still open.</p>""")

(MOD / "Slides.html").write_text(deck_page("Module 16 — Career & Next Steps", S))
print(len(S), "slides")
