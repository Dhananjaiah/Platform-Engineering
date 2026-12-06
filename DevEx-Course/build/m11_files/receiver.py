"""A stand-in for a pager: prints every alert Alertmanager sends, one JSON line each."""
import http.server, json

class H(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        for a in body["alerts"]:
            print(json.dumps({"status": a["status"], "alert": a["labels"]["alertname"], "severity": a["labels"].get("severity"),
                              "summary": a["annotations"].get("summary")}), flush=True)
        self.send_response(200); self.end_headers()
    def log_message(self, *args): pass

http.server.HTTPServer(("", 8080), H).serve_forever()
