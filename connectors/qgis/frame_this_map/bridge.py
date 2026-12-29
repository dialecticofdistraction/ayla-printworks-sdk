# SPDX-License-Identifier: GPL-2.0-or-later
"""Short-lived, private loopback-only browser preview."""
import secrets
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

MAX_BYTES = 24 * 1024 * 1024
TTL_SECONDS = 5 * 60
ROOT = Path(__file__).parent
ORIGIN = "https://studio.aylaprintworks.com"


class LocalPreview:
    def __init__(self, payload, mime, ttl=TTL_SECONDS):
        if mime not in ("image/png", "image/jpeg") or not payload or len(payload) > MAX_BYTES:
            raise ValueError("Choose a PNG or JPEG under 24 MB.")
        if not (
            mime == "image/png" and payload.startswith(b"\x89PNG\r\n\x1a\n")
            or mime == "image/jpeg" and payload.startswith(b"\xff\xd8\xff")
        ):
            raise ValueError("Image signature did not match its format.")
        self._payload = payload
        self._mime = mime
        self._token = secrets.token_urlsafe(24)
        self._closed = False
        self._lock = threading.Lock()
        owner = self

        class Handler(BaseHTTPRequestHandler):
            timeout = 10

            def log_message(self, *args):
                pass

            def reply(self, body, content_type, download=False):
                self.send_response(200)
                self.send_header("Content-Type", content_type)
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                self.send_header("Referrer-Policy", "no-referrer")
                self.send_header("X-Content-Type-Options", "nosniff")
                self.send_header("X-Frame-Options", "DENY")
                self.send_header("Cross-Origin-Resource-Policy", "same-origin")
                self.send_header("Content-Security-Policy",
                                 "default-src 'none'; script-src 'self'; style-src 'self'; "
                                 "img-src 'self'; connect-src 'self'; frame-ancestors 'none'; "
                                 "base-uri 'none'; form-action 'none'")
                if download:
                    suffix = "png" if owner._mime == "image/png" else "jpg"
                    self.send_header("Content-Disposition", f'attachment; filename="map.{suffix}"')
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                # Exact Host and unpredictable URL prevent other network pages using
                # loopback DNS rebinding to fetch the map. No CORS permission.
                if owner._closed or self.headers.get("Host") != owner.host:
                    self.send_error(404)
                    return
                prefix = "/" + owner._token + "/"
                if not self.path.startswith(prefix):
                    self.send_error(404)
                    return
                path = self.path[len(prefix):]
                static = {"": ("preview.html", "text/html; charset=utf-8"),
                          "preview.js": ("preview.js", "text/javascript; charset=utf-8"),
                          "preview.css": ("preview.css", "text/css; charset=utf-8")}
                if path in static:
                    name, kind = static[path]
                    self.reply((ROOT / name).read_bytes(), kind)
                elif path in ("map", "download"):
                    payload = owner._payload
                    if not payload:
                        self.send_error(404)
                        return
                    self.reply(payload, owner._mime, download=path == "download")
                else:
                    self.send_error(404)

        # Bind only the loopback interface: never expose on the local network.
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.server.daemon_threads = True
        self.host = f"127.0.0.1:{self.server.server_port}"
        self.url = f"http://{self.host}/{self._token}/"
        self.thread = threading.Thread(target=self.server.serve_forever,
                                       name="FrameThisMapPreview", daemon=True)
        self.thread.start()
        self.timer = threading.Timer(ttl, self.close)
        self.timer.daemon = True
        self.timer.start()

    def close(self):
        with self._lock:
            if self._closed:
                return
            self._closed = True
            self._payload = None
        self.timer.cancel()
        self.server.shutdown()
        self.server.server_close()
