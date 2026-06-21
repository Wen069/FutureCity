#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从「未来之城4」项目根目录启动静态服务。

用法:
  python tools/serve.py
  python tools/serve.py 8888   # 指定端口

浏览器打开脚本打印的地址，例如:
  http://127.0.0.1:8765/index.html
"""
import http.server
import os
import socket
import socketserver
import sys
import webbrowser
from urllib.parse import unquote

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DEFAULT_PORTS = [18765, 18766, 18888, 19090, 8765, 8766, 8767, 8888, 9090]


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

    def log_message(self, fmt, *args):
        if args and str(args[0]).startswith(("GET /index", "GET /assets", "GET /apps/showcase", "GET /apps/bookroom")):
            super().log_message(fmt, *args)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
        self.send_header("Expires", "0")
        super().end_headers()


class ReuseTCPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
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
    preferred = int(sys.argv[1]) if len(sys.argv) > 1 else None
    port = pick_port(preferred)
    os.chdir(ROOT)

    with ReuseTCPServer(("127.0.0.1", port), Handler) as httpd:
        url = f"http://127.0.0.1:{port}/index.html"
        print("未来之城4", flush=True)
        print(f"  最终版游戏: {url}", flush=True)
        print(f"  根目录: {ROOT}", flush=True)
        print("  Ctrl+C 停止", flush=True)
        # 默认不自动打开浏览器，避免在某些 shell（PowerShell 隐藏窗口、SSH、Codex）里卡死
        if "--open" in sys.argv[1:]:
            try:
                webbrowser.open(url)
            except Exception:
                pass
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n已停止", flush=True)


if __name__ == "__main__":
    main()
