"""Serve only public files, never .env or the private database."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from pathlib import Path
import argparse
p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=8000);a=p.parse_args()
class Handler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control','no-store');super().end_headers()
server=ThreadingHTTPServer(('127.0.0.1',a.port),partial(Handler,directory=str(Path(__file__).resolve().parent/'public')))
print(f'The Blue Hour: http://localhost:{a.port} (Ctrl+C to stop)',flush=True)
try: server.serve_forever()
except KeyboardInterrupt: pass
finally: server.server_close()
