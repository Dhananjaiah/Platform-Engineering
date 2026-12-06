"""eta-api: a small service that follows the Fastbite golden path for observability.
It exposes Prometheus metrics on /metrics and writes one JSON log line per request."""
import http.server, json, os, random, threading, time, uuid

FAULT_RATE = float(os.environ.get("FAULT_RATE", "0"))      # share of requests that fail with HTTP 500
BUCKETS = [0.025, 0.05, 0.1, 0.25, 0.5, 1.0]
lock = threading.Lock()
requests = {}                                              # (path, code) -> count
durations = {}                                             # path -> [bucket counts..., +Inf count, sum]

for _p, _c in (('/eta', 200), ('/eta', 500), ('/', 200)): requests[(_p, _c)] = 0   # start every series at zero so rates and ratios exist from the first scrape

def observe(path, code, seconds):
    with lock:
        requests[(path, code)] = requests.get((path, code), 0) + 1
        d = durations.setdefault(path, [0] * (len(BUCKETS) + 1) + [0.0])
        for i, le in enumerate(BUCKETS):
            if seconds <= le: d[i] += 1
        d[len(BUCKETS)] += 1
        d[-1] += seconds

def render():
    out = ["# HELP http_requests_total Requests served, by path and status code.", "# TYPE http_requests_total counter"]
    with lock:
        for (path, code), n in sorted(requests.items()):
            out.append(f'http_requests_total{{path="{path}",code="{code}"}} {n}')
        out += ["# HELP http_request_duration_seconds Time to answer a request.", "# TYPE http_request_duration_seconds histogram"]
        for path, d in sorted(durations.items()):
            for i, le in enumerate(BUCKETS):
                out.append(f'http_request_duration_seconds_bucket{{path="{path}",le="{le}"}} {d[i]}')
            out.append(f'http_request_duration_seconds_bucket{{path="{path}",le="+Inf"}} {d[len(BUCKETS)]}')
            out.append(f'http_request_duration_seconds_sum{{path="{path}"}} {d[-1]:.6f}')
            out.append(f'http_request_duration_seconds_count{{path="{path}"}} {d[len(BUCKETS)]}')
    return "\n".join(out) + "\n"

class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        start = time.time(); rid = self.headers.get("X-Request-Id") or uuid.uuid4().hex[:12]
        if self.path == "/metrics":
            body, code, ctype = render().encode(), 200, "text/plain; version=0.0.4"
        elif self.path == "/healthz":
            body, code, ctype = b"ok\n", 200, "text/plain"
        else:
            time.sleep(random.uniform(0.005, 0.04))
            if self.path == "/eta" and random.random() < FAULT_RATE:
                body, code, ctype = b"ETA service failed\n", 500, "text/plain"
            elif self.path == "/eta":
                body, code, ctype = b"ETA 25 minutes\n", 200, "text/plain"
            else:
                body, code, ctype = b"<h1>eta-api</h1>\n", 200, "text/html"
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Request-Id", rid); self.end_headers(); self.wfile.write(body)
        if self.path not in ("/metrics", "/healthz"):
            seconds = time.time() - start
            observe(self.path, code, seconds)
            print(json.dumps({"ts": round(start, 3), "level": "error" if code >= 500 else "info", "msg": "request",
                              "request_id": rid, "path": self.path, "code": code, "duration_ms": round(seconds * 1000, 1)}), flush=True)
    def log_message(self, *args): pass

http.server.ThreadingHTTPServer(("", 8080), Handler).serve_forever()
