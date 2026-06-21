#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""08_showcase08 自包含静态服务：正确解码中文 URL 路径。"""
import http.server
import os
import socket
import socketserver
import sys
import webbrowser
from urllib.parse import unquote

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE
DEFAULT_PORTS = [18765, 18766, 18888, 19090, 8765, 8766, 8767, 8888, 9090]
SHOWCASE = ""

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def translate_path(self, path):
        path = unquote(path, encoding="utf-8", errors="surrogatepass")
        path = path.split("?", 1)[0].split("#", 1)[0]
        trailing = path.endswith("/")
        parts = [p for p in path.split("/") if p and p not in (".", "..")]
        local = ROOT
        for part in parts:
            local = os.path.join(local, part)
        if trailing:
            local += os.sep
        return local

    def guess_type(self, path):
        ctype = super().guess_type(path)
        if ctype.startswith("text/") or ctype in ("application/javascript", "application/json"):
            return ctype + "; charset=utf-8"
        return ctype

    def end_headers(self):
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
        self.send_header("Expires", "0")
        super().end_headers()

class ReuseTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

def port_free(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind(("127.0.0.1", port))
            return True
        except OSError:
            return False

def pick_port(preferred: int | None) -> int:
    if preferred and port_free(preferred):
        return preferred
    for p in DEFAULT_PORTS:
        if port_free(p):
            return p
    raise SystemExit("没有可用端口，请手动指定: python serve.py 9000")

def main() -> None:
    args = [a for a in sys.argv[1:] if a != "--open"]
    open_browser = "--open" in sys.argv[1:]
    preferred = int(args[0]) if args else None
    port = pick_port(preferred)
    os.chdir(ROOT)
    url = f"http://127.0.0.1:{port}/index.html"
    with ReuseTCPServer(("127.0.0.1", port), Handler) as httpd:
        print("未来之城 · 原型档案馆 · 08_showcase08")
        print(f"  打开: {url}")
        print(f"  根目录: {ROOT}")
        print("  Ctrl+C 停止")
        if open_browser:
            webbrowser.open(url)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n已停止")

if __name__ == "__main__":
    main()
