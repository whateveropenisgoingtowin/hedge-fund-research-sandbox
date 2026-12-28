"""Preview only the bundled exercise on this machine. Never serve a run directory."""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

from hfr import ROOT, load_case, match, read_file
from walkthrough import build


def assets():
    """Expose only the reader and its eight verified PDF companions."""
    result = {"/index.html": ("text/html; charset=utf-8", build(local=True))}
    result["/"] = result["/index.html"]
    for key in ("CSCO", "M4"):
        for name, info in load_case(ROOT / "cases", key)["materials"].items():
            if name.endswith(".pdf"):
                raw = read_file(ROOT / "cases" / "materials" / name)
                match(name, raw, info)
                result["/cases/materials/" + name] = ("application/pdf", raw)
    return result


class Page(BaseHTTPRequestHandler):
    def do_GET(self):
        resource = self.server.files.get(urlsplit(self.path).path)
        if resource is None:
            self.send_error(404)
            return
        mime, body = resource
        self.send_response(200)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Frame-Options', 'DENY')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', default=8874, type=int)
    with ThreadingHTTPServer(('127.0.0.1', parser.parse_args().port), Page) as server:
        server.files = assets()
        print(f'Open http://127.0.0.1:{server.server_port}/   Ctrl+C to stop.', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
