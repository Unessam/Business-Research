"""Tiny local sink used while sampling competitors in the browser: the page POSTs extracted listing text to
http://127.0.0.1:8765/<name> and it is stored as data/raw/maps/<name>.txt (raw evidence, date-stamped)."""
import datetime, pathlib, re
from http.server import BaseHTTPRequestHandler, HTTPServer
OUT = pathlib.Path(__file__).resolve().parent.parent / 'data' / 'raw' / 'maps'

class H(BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Headers', '*')
        self.send_header('Access-Control-Allow-Private-Network', 'true')
    def do_OPTIONS(self):
        self.send_response(204); self._cors(); self.end_headers()
    def do_POST(self):
        name = re.sub(r'[^a-z0-9_\-]', '_', self.path.strip('/').lower()) or 'unnamed'
        body = self.rfile.read(int(self.headers.get('Content-Length', 0))).decode('utf-8', 'replace')
        (OUT / f'{name}.txt').write_text(f'# saved {datetime.datetime.now().isoformat(timespec="seconds")}\n{body}\n')
        self.send_response(200); self._cors(); self.end_headers(); self.wfile.write(b'ok')
    def log_message(self, *a): pass

HTTPServer(('127.0.0.1', 8765), H).serve_forever()
