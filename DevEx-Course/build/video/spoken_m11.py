SEQ = [
("slide", 1, [
 "Welcome to Module eleven. Observability. The goal is simple. Find out from a number, not from a customer.",
 "Observability just means being able to tell what is happening inside a system from the data it produces. We'll use three ideas. Metrics, which are numbers over time. Logs, which are the detailed story of requests. And an S L O, a service level objective, which is a target like, ninety nine percent of requests should succeed. By the end you'll have an alert that fires when a release goes wrong, before a customer notices."]),
("slide", 2, [
 "Tuesday afternoon, twenty past three. Priya's team ships often now, and that's good, until a release goes wrong.",
 "Today, the first sign of trouble would be a customer tweeting about it. We can do better. We want the platform to notice, and to tell the right person, before anyone outside does."]),
("slide", 3, [
 "The plan. Deploy a service that explains itself, with metrics and structured logs. Install Prometheus and Alertmanager. Ask the three questions you should ask of any service. Write an S L O, and an alert that watches how fast the error budget is being spent. Then ship a bad release on purpose, and watch the alert fire. And be honest about what's synthetic."]),
("slide", 4, [
 "A distinction worth knowing. Monitoring tells you it's broken. Observability tells you why. Metrics are numbers over time. Cheap, fast, good for alerts. Logs are the detailed story of individual requests. Good for causes. You need both, and they answer different questions."]),
("lab", 1, [
 "Check the starting point first. The registry, and what's running in checkout."],
 ["Registry answers. Cart A P I and cart D B are the only things running, and about six hundred and fifty millicores of the quota are used.",
  "New folder."]),
("slide", 5, [
 "Here's what observable by default means. The service explains itself. A slash metrics endpoint with counts by path and status, and how long requests took. And one J S O N log line per request, with a request I D, built to be searched."]),
("slide", 6, [
 "One log line, built to be searched. A timestamp, a level, a message, a request I D, the path, the status code. Structured, not a sentence. That's the difference between searching and scrolling."]),
("lab", 2, [
 "I write the service. About sixty lines of Python. It answers a page, an eta endpoint, and the metrics endpoint."],
 ["Sixty lines.",
  "Build it, push it to the registry, and record the digest. As before, we deploy a digest.",
  "Now the deployment, with two replicas.",
  "And a peek script, to look at a page through a short lived tunnel."],
 ["There. The eta page says twenty five minutes. And below it, the metrics. Requests by path and code. The eta path, status two hundred, once. And the time requests took. The service already tells us what it's doing."]),
("slide", 7, [
 "Now Prometheus. It asks the service, every few seconds. Prometheus scrapes the metrics endpoint, evaluates rules and alerts, and sends the alerts to Alertmanager, which decides who hears about them."]),
("lab", 3, [
 "A little tool first. A tiny script named q, to ask Prometheus a question, and list alerts."],
 ["Eighteen lines.",
  "Now install Prometheus itself, in its own namespace, with restricted pod security like everything else. It discovers the pods by an annotation, so any service on the golden path is found automatically."],
 ["Both eta A P I pods are found, and a one means the last scrape worked."]),
("slide", 8, [
 "Both pods found and healthy. A one means the last scrape worked. And notice, the labels came along for free, app, namespace, pod and team. That's how we'll slice everything later."]),
("slide", 9, [
 "Three questions for any service. Rate. How many requests per second? Errors. What share of them fail? Duration. How long do they take? Rate, errors, duration. It's called the R E D method, and it works for almost anything with requests."]),
("lab", 4, [
 "I need traffic. So I add a small load generator, and wait a minute for numbers to build up. Then ask the three questions. Important, this traffic is synthetic. It's a script, not real customers."],
 ["About seven requests per second, all two hundreds, none returning five hundreds. The share failing is zero. And the ninety fifth percentile latency is about forty seven milliseconds. A healthy service, in numbers."]),
("slide", 10, [
 "That's a healthy service in numbers. About seven requests per second, none failing. Ninety five percent of requests finish within about forty seven milliseconds. Remember those. We'll compare them in a moment."]),
("slide", 11, [
 "Now say what good means, in one sentence. The S L I is the measurement. The share of eta A P I requests that succeed. The S L O is the target. Ninety nine percent of them. And the error budget is the one percent that may fail.",
 "It's a nice reframing. Failure isn't a sin. A little is allowed. What matters is how fast you're spending it."]),
("slide", 12, [
 "Burn rate is how fast the budget is being spent. The failure ratio divided by the allowed ratio. We alert when the burn rate is above fourteen point four, over a short window and a longer one.",
 "Fourteen point four means a whole month's budget would be gone in about two days. Two windows, because the long one says it's real, and the short one says it's still happening. In the lab the windows are thirty seconds and two minutes. Real ones are five minutes and an hour."]),
("slide", 13, [
 "And an alert is worthless if nobody reads it. Alertmanager receives alerts and decides who hears. Here, a route, a pager receiver, and a webhook to a small receiver that prints what it gets. In real life that's a paging service or a chat channel."]),
("lab", 5, [
 "I write the S L O rule, the alert, and the routing. Then redeploy Prometheus, with Alertmanager and the receiver beside it."],
 ["Everything's rolled out. Prometheus, Alertmanager, and the receiver. And no alerts right now, which is what we want. The recorded failure ratio is zero."]),
("slide", 14, [
 "Now the incident. Priya ships a bad release. At time zero, it starts failing thirty percent of eta requests. At a hundred and four seconds, the alert is firing in Prometheus. At a hundred and eight, the pager receives it. Nobody looked at a graph. The platform told us.",
 "Time to detect, about a hundred and eight seconds, with scaled windows."]),
("lab", 6, [
 "Let's do it. Priya releases a change with a bug that fails thirty percent of eta requests, using only her normal permissions. And I count seconds."],
 ["Time zero, the release. And then we wait. A hundred and four seconds in, the alert is firing in Prometheus. Four seconds after that, the pager received it. And here's what it said, and the failure ratio at that moment. That's detection, with nobody watching a graph."]),
("slide", 15, [
 "What the pager said. A message with the facts. Which alert, how serious, and what it means in plain words. Error budget fast burn, severity page, eta A P I is using its error budget fourteen times too fast. A page should say what it means, not just that something is wrong."]),
("lab", 7, [
 "Now find the cause. Metrics said what, logs say why. First, which paths fail?"],
 ["The metric points at slash eta. Now the logs, summarised by path and status. The home page, all two hundreds. Eta, a few hundred two hundreds, and a hundred and thirty three five hundreds. The failures are only on eta.",
  "And one failing request, with its request I D, shows the full log line, so you can follow that one request through everything the service logged."]),
("slide", 16, [
 "That's metrics saying what, and logs saying why. The metric pointed at slash eta. The logs, summarised by path and status, show five hundreds only on slash eta. And one request I D gives you the whole story of one request."]),
("lab", 8, [
 "Recovery. Priya rolls the release back, again with her normal permissions. Rollback is her tool."],
 ["Rolled back. And the alert cleared about thirty four seconds later, and seven seconds after that the pager was told it's resolved. The pager's messages, in order. Firing, then resolved. The page ended on its own."]),
("slide", 17, [
 "Roll back, and the page ends. About thirty four seconds until the alert cleared, then the pager is told it's resolved. And time to detect, plus time to recover, is the incident."]),
("slide", 18, [
 "What did the incident cost? Thirteen point seven one. That's failures, divided by the failures the target allowed. A value of one means the budget is spent. This is far past one. Which is exactly the kind of number that should change what you do next. Slow down releases, or invest in testing."]),
("lab", 9, [
 "Finally, record the capability, and clean up."],
 ["Monitoring and logging goes to one of one. And the record names Prometheus, Alertmanager, the S L O burn rate alert, and J S O N logs.",
  "Then remove the load generator and the demo service."]),
("slide", 19, [
 "The inventory moves again. Monitoring and logging reaches one of one. The platform now sees what's happening inside it. The next gap is security."]),
("slide", 20, [
 "Honest limits. Synthetic traffic. Real traffic is noisier and needs tuned thresholds. Scaled windows. Thirty seconds and two minutes, not five minutes and an hour. And just metrics and logs here. No traces, no dashboards, and no long term storage."]),
("slide", 21, [
 "Quiz. Which signal tells you why requests are failing? A log line. Answer b."]),
("slide", 22, [
 "That's Module eleven. A service that explains itself, an S L O, an alert that fired in about a hundred and four seconds, and a page that ended itself.",
 "In Module twelve we close the gaps that the labs kept finding. Network policy, scanning, secrets, and policy as code. See you there.",
 "Let me recap. We made a service explain itself with metrics and logs. We installed Prometheus to collect them. We wrote an S L O and an alert that watches how fast the error budget is being used. Then we shipped a bad release on purpose, and the alert fired in about a hundred and four seconds. Remember that the traffic was synthetic, so the timing is for learning, not a benchmark. The point is that the platform noticed before a customer did."]),
]

# lab -> list of paragraph indexes (or literal strings) spoken after each command block
MAP = {2:[[0,1],[2],[3],[4]], 3:[[0,1],[2]]}
