import subprocess, threading, webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer

proc = subprocess.Popen(
    ["java", "-cp", ".:lib/mysql-connector-j-26.10.0.jar", "Mars"],
    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
    text=True, bufsize=1
)
lock = threading.Lock()

HTML = """<!doctype html><html><body style="font-family:system-ui;background:#1e1e1e;color:#fff;max-width:600px;margin:24px auto;padding:0 12px">
<h3>Mars AI</h3>
<div id="chat" style="height:360px;overflow-y:auto;background:#252526;border:1px solid #444;border-radius:8px;padding:12px;margin-bottom:10px;white-space:pre-wrap"></div>
<form onsubmit="send(event)" style="display:flex;gap:8px">
  <input id="msg" autofocus placeholder="Ask Mars..." style="flex:1;padding:10px;border-radius:6px;border:1px solid #555;background:#2d2d30;color:#fff">
  <button style="padding:10px 18px;border-radius:6px;border:0;background:#007acc;color:#fff;cursor:pointer">Send</button>
</form>
<script>
async function send(e) {
  e.preventDefault();
  const m = msg.value.trim(); if (!m) return;
  msg.value = "";
  chat.textContent += "You: " + m + "\\n";
  const r = await fetch("/ask", {method:"POST", body:m});
  chat.textContent += await r.text() + "\\n\\n";
  chat.scrollTop = chat.scrollHeight;
}
</script></body></html>"""

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.send_header("Content-Type", "text/html"); self.end_headers()
        self.wfile.write(HTML.encode())
    def do_POST(self):
        msg = self.rfile.read(int(self.headers["Content-Length"])).decode().strip()
        with lock:
            proc.stdin.write(msg + "\n"); proc.stdin.flush()
            reply = ""
            while (line := proc.stdout.readline()):
                clean = line.rstrip("\n").removeprefix("You: ")
                if clean.startswith("Mars:"):
                    reply = clean; break
        self.send_response(200); self.end_headers()
        self.wfile.write((reply or "No response").encode())
    def log_message(self, *args): pass

webbrowser.open("http://localhost:8765")
HTTPServer(("localhost", 8765), Handler).serve_forever()
