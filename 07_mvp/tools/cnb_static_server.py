from __future__ import annotations

import gzip
import io
import mimetypes
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer


mimetypes.add_type("image/webp", ".webp")
mimetypes.add_type("audio/mpeg", ".mp3")
mimetypes.add_type("text/css; charset=utf-8", ".css")
mimetypes.add_type("application/javascript; charset=utf-8", ".js")


class FutureCityHandler(SimpleHTTPRequestHandler):
    server_version = "FutureCityStatic/1.0"

    def end_headers(self) -> None:
        path = self.translate_path(self.path.split("?", 1)[0])
        name = os.path.basename(path)
        ext = os.path.splitext(name)[1].lower()
        if name == "index.html" or self.path in ("/", "") or ext in {".js", ".css", ".json"}:
            self.send_header("Cache-Control", "no-store")
        else:
            self.send_header("Cache-Control", "public, max-age=31536000, immutable")
        self.send_header("X-Content-Type-Options", "nosniff")
        super().end_headers()

    def send_head(self):
        path = self.translate_path(self.path)
        if os.path.isdir(path):
            index = os.path.join(path, "index.html")
            if os.path.exists(index):
                path = index
        if not os.path.exists(path):
            return super().send_head()

        ctype = self.guess_type(path)
        try:
            with open(path, "rb") as f:
                raw = f.read()
        except OSError:
            self.send_error(404, "File not found")
            return None

        accepts_gzip = "gzip" in self.headers.get("Accept-Encoding", "")
        should_gzip = accepts_gzip and (
            ctype.startswith("text/")
            or ctype.startswith("application/javascript")
            or ctype.startswith("application/json")
        )

        body = raw
        if should_gzip and len(raw) > 1024:
            body = gzip.compress(raw, compresslevel=6)

        self.send_response(200)
        self.send_header("Content-type", ctype)
        self.send_header("Content-Length", str(len(body)))
        if body is not raw:
            self.send_header("Content-Encoding", "gzip")
            self.send_header("Vary", "Accept-Encoding")
        self.end_headers()
        return io.BytesIO(body)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8686"))
    os.chdir(os.environ.get("WEB_ROOT", os.getcwd()))
    server = ThreadingHTTPServer(("0.0.0.0", port), FutureCityHandler)
    print(f"Serving Future City on 0.0.0.0:{port}")
    server.serve_forever()
