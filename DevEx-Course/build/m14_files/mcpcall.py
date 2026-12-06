#!/usr/bin/env python3
"""A tiny MCP client: one request per run. There is no handshake in revision 2026-07-28."""
import json, os, subprocess, sys
VERSION = os.environ.get("MCP_VERSION", "2026-07-28")
def send(method, params=None, meta=True):
    p = dict(params or {})
    if meta:
        p["_meta"] = {"io.modelcontextprotocol/protocolVersion": VERSION,
                      "io.modelcontextprotocol/clientInfo": {"name": "lab-client", "version": "1.0.0"},
                      "io.modelcontextprotocol/clientCapabilities": {}}
    req = {"jsonrpc": "2.0", "id": 1, "method": method, "params": p}
    out = subprocess.run([sys.executable, "server.py"], input=json.dumps(req) + "\n", capture_output=True, text=True, timeout=60).stdout
    return json.loads(out.splitlines()[0])
cmd = sys.argv[1]
if cmd == "discover": r = send("server/discover")
elif cmd == "tools": r = send("tools/list")
elif cmd == "nometa": r = send("tools/list", meta=False)
elif cmd == "call": r = send("tools/call", {"name": sys.argv[2], "arguments": json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}})
else: sys.exit("usage: mcpcall.py discover|tools|nometa|call NAME [JSON]")
if "error" in r:
    print("ERROR", json.dumps(r["error"])); sys.exit(1)
res = r["result"]
if cmd == "tools":
    for t in res["tools"]: print(f"{t['name']:16}{t['description']}")
elif cmd == "call":
    print(("[tool error] " if res["isError"] else "") + res["content"][0]["text"])
    sys.exit(1 if res["isError"] else 0)
else:
    print(json.dumps({k: v for k, v in res.items() if k != "_meta"}))
