#!/usr/bin/env python3
"""Construye el sitio y lo sirve en http://localhost:8000  (Ctrl+C para detener).
Uso:  python serve.py [puerto]
"""
import sys, threading, webbrowser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import build

build.main()
port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
srv = ThreadingHTTPServer(("", port), partial(SimpleHTTPRequestHandler, directory=str(Path(__file__).parent / "public")))
print(f"Sitio en http://localhost:{port}  (Ctrl+C para salir)")
threading.Timer(0.8, lambda: webbrowser.open(f"http://localhost:{port}")).start()
try:
    srv.serve_forever()
except KeyboardInterrupt:
    pass
