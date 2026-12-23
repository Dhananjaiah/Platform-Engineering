import sys, pathlib, re
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from common import *
from bs4 import BeautifulSoup

MOD = ROOT / "Module15-Capstone"
_lab = BeautifulSoup((MOD / "demo.html").read_text(), "html.parser")
def out(step, idx=0):
    return [o.get_text() for o in _lab.select("section.step")[step - 1].select(".output pre")][idx]
def grab(step, pattern):
    blob = "\n".join(o.get_text() for o in _lab.select("section.step")[step - 1].select(".output pre"))
    m = re.search(pattern, blob)
    if not m: raise SystemExit(f"slide value not found in step {step}: {pattern}")
    return m.group(1)
def lines(step, idx=0, a=0, b=None): return "\n".join(l.rstrip() for l in out(step, idx).strip().splitlines()[a:b])

t_onb = grab(3, r"onboarded after (\d+) s")
t_svc = grab(4, r"first service ready after (\d+) s")
t_all = grab(5, r"all 14 checks green after (\d+) s")
after_onb = grab(3, r"--- (\d+) of 14")
after_svc = grab(4, r"--- (\d+) of 14")
after_sab = grab(6, r"--- (\d+) of 14")
refusal = [l for l in out(4, 0).splitlines() if l.startswith("REFUSED")][0]

S = []
def add(kind, body): S.append((kind, body))

add("title", """<div class="kicker">Platform Engineering &amp; DevEx · Module 15</div><h1>Capstone</h1><p>Onboard a new team onto the whole platform, and prove it works.</p><p style="opacity:.8">Readiness review · onboarding · first service · database · regression drill</p>""")
add("story", """<div class="kicker">Monday, 09:00</div><h2>A new team starts</h2><p><b>Loyalty</b>: four developers, one goal. Ship the points API with its database.</p><ul><li>They have not read this course</li><li>Marco told the CTO: <i>"They will be live by lunch, and I can prove they are safe."</i></li></ul><p>The proof is a review anyone can run.</p>""")
add("plain", """<div class="kicker">Agenda</div><h2>What you will do in this module</h2><ul><li>Write a <b>readiness review</b> and watch it <b>fail</b></li><li><b>Onboard</b> the team with one command</li><li>Ship a <b>first service</b>, as a developer</li><li>Ask for a <b>database</b> through the platform's API</li><li>Break something, and see the review <b>catch it</b></li></ul><p style="font-size:.8em;opacity:.8">Nothing new is built. This asks whether the parts work together.</p>""")
add("plain", """<div class="kicker">Concepts</div><h2>Fourteen modules of parts. Do they work together?</h2>""" + flow(("Tenancy","o"),("Golden path","o"),("Policy","g"),("Data API","g"),("Review","g")) + """<ul><li>The test is a <b>stranger</b>: someone who was not there when you built it</li><li>The measure is <b>time to ready</b>, and <b>proof</b> of safety</li><li>A platform nobody can use without you is a project, not a platform</li></ul>""")
add("plain", """<div class="kicker">The review</div><h2>"Ready" has to be testable</h2>""" + code("14 yes-or-no checks\n\nthe team's space:     namespace, pod security, quota,\n                      limits, network rule, role binding\nwhat it cannot do:    read secrets, reach neighbours,\n                      weaken its own guardrails\nwhat is refused:      an unapproved image\nwhat the team built:  workload, defaults,\n                      database, random password") + """<ul><li>One sentence each. A person or a pipeline can run it.</li><li>Developer questions are asked <b>as the developer</b></li></ul>""")
add("plain", """<div class="kicker">Lab result</div><h2>It must fail first</h2>""" + code("FAIL  namespace exists and belongs to the team\nFAIL  pod security is restricted\n...\nFAIL  database passwords are random, not derived\n--- 0 of 14 checks pass for team loyalty") + """<ul><li>A test that has never failed has not been shown to test anything</li><li>"Cannot" checks would pass for a team that does not exist. <b>Negative checks need a positive precondition.</b></li></ul>""")
add("plain", """<div class="kicker">Onboarding</div><h2>One command, because it is code</h2>""" + code(lines(3, 0)) + f"""<ul><li>Module 3's work paying off. About <b>{t_onb} seconds</b> on this machine.</li><li>The same for every team</li></ul>""")
add("plain", """<div class="kicker">Lab result</div><h2>Ten checks pass. The platform has done its half.</h2><div class="stats"><div><div class="big">""" + after_onb + """/14</div><small>after onboarding</small></div></div><ul><li>The platform owns the <b>space</b> and its rules: ten checks</li><li>The team owns <b>what it builds in it</b>: the other four</li><li>The review shows exactly where that line is</li></ul>""")
add("plain", """<div class="kicker">First service</div><h2>The quick way is refused, with a reason</h2>""" + code("kubectl create deployment points-api --image=nginx:latest\n\n" + refusal[:110]) + """<ul><li>Sam does what every developer does first</li><li>Module 12's policy answers <b>at the moment of the mistake</b></li><li>Nobody had to be told in advance</li></ul>""")
add("plain", """<div class="kicker">Lab result</div><h2>The golden-path version, and a real answer</h2>""" + code("deployment \"points-api\" successfully rolled out\n\n" + lines(4, 2) + "\n\n" + lines(4, 3).splitlines()[-2]) + f"""<ul><li>Non-root, limits, probe, pinned image, two replicas: <b>{after_svc} of 14</b> now pass</li><li>"Ready" is not "answering". The check asks it a question.</li></ul>""")
add("plain", """<div class="kicker">Data</div><h2>Seven lines of YAML</h2>""" + code("apiVersion: platform.fastbite.io/v1alpha1\nkind: Database\nmetadata:\n  name: points-db\n  namespace: loyalty\nspec:\n  size: small") + """<ul><li>The platform makes the database, the service and the credentials</li><li>The password is <b>random</b>: the last check recomputes the old method and confirms it does not match</li></ul>""")
add("plain", """<div class="kicker">Lab result</div><h2>Fourteen of fourteen, after one onboarding command</h2>""" + code(f"onboarded after              {t_onb} s\nfirst service ready after    {t_svc} s\nall 14 checks green after    {t_all} s") + """<ul><li>Machine time only. A person writing the YAML takes longer.</li><li>After onboarding, Loyalty asked nobody for anything. <b>That is self-service.</b></li></ul>""")
add("plain", """<div class="kicker">Regression</div><h2>Does the review notice when something breaks?</h2><ul><li>An administrator deletes the wrong quota</li><li>A developer tries to delete the network rule</li><li>Repair: the <b>same onboarding command</b></li></ul><p>Onboarding describes the <b>desired state</b>. Run again, it puts back what is missing and changes nothing else.</p>""")
add("plain", """<div class="kicker">Lab result</div><h2>Caught, refused, repaired</h2>""" + code("FAIL  team has a resource quota\n--- " + after_sab + " of 14 checks pass\n\n" + lines(6, 1)[:110] + "\n\n" + lines(6, 2)) + """<ul><li>The review names <b>the exact check</b></li><li>Only the platform team could have done it, not the user</li><li>Run it on a schedule: <b>find drift before an auditor, or an outage, does</b></li></ul>""")
add("plain", """<div class="kicker">What is still open</div><h2>A good capstone lists its gaps</h2>""" + code(lines(7, 2, 1)) + """<ul><li>These are what earlier modules said they could not do</li><li>A platform that hides its gaps cannot plan to close them</li><li>Next step: <b>score them</b> (Module 13) and build the top one</li></ul>""")
add("plain", """<div class="kicker">The whole platform</div><h2>What you built</h2>""" + code(lines(7, 1, 1, 6)) + """<ul><li>Every plane is built, and the last module tested them together</li><li>Messaging is marked <b>later</b>: a real gap, honestly named</li><li>The record is in the cluster, beside the architecture</li></ul>""")
add("plain", """<div class="kicker">Honest limits</div><h2>What this capstone did not do</h2><ul><li><b>A teaching platform.</b> The network plugin did not enforce policy, there is no secret manager, no single sign-on.</li><li><b>Machine time, not human time.</b> Writing the YAML and reading the docs are not in the timeline.</li><li><b>One team, one service.</b> Real onboarding finds the odd cases.</li><li><b>No live traffic or monitoring</b> in this run.</li><li><b>Timings vary</b> by machine and load.</li></ul>""")
add("quiz", """<div class="kicker">Check yourself</div><h2>Quiz</h2><div class="q">1. Why must a readiness review fail before it passes?<div class="opts">a) To look serious · b) A test never seen to fail has not been shown to test anything · c) It is faster</div><div class="ans">Answer: b</div></div><div class="q">2. Why do "developers cannot…" checks first confirm the namespace exists?<div class="opts">a) A missing namespace makes them pass vacuously · b) kubectl requires it · c) For speed</div><div class="ans">Answer: a</div></div><div class="q">3. Why can the same onboarding command also repair a missing quota?<div class="opts">a) It deletes everything first · b) It applies the desired state, so it restores what is missing · c) It is magic</div><div class="ans">Answer: b</div></div>""")
add("title", """<div class="kicker">Next</div><h1>Module 16: Career and Next Steps</h1><p>What to do with this, and where to go from here.</p>""")

(MOD / "Slides.html").write_text(deck_page("Module 15 — Capstone", S))
print(len(S), "slides")
