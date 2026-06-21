#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""固定入口启动「未来之城4」本地预览。

普通开发服务 `tools/serve.py` 需要前台终端保持打开。这个脚本用于验收场景：
如果固定端口已有可用服务，就直接复用；否则在后台启动一个独立进程。

用法:
  python3 tools/preview.py
  python3 tools/preview.py status
  python3 tools/preview.py restart
  python3 tools/preview.py stop
"""
from __future__ import annotations

import http.client
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PYTHON = sys.executable or "python3"
PORT = 18765
HOST = "127.0.0.1"
RUNTIME_DIR = ROOT / "output" / ".preview"
PID_FILE = RUNTIME_DIR / "server.pid"
LOG_FILE = RUNTIME_DIR / "server.log"
GAME_PATH = "/index.html"
STAGE_URL = f"http://{HOST}:{PORT}{GAME_PATH}"


def request_ok(path: str = GAME_PATH) -> bool:
    try:
        conn = http.client.HTTPConnection(HOST, PORT, timeout=1.5)
        conn.request("HEAD", path)
        resp = conn.getresponse()
        conn.close()
        return 200 <= resp.status < 400
    except OSError:
        return False


def read_pid() -> int | None:
    try:
        return int(PID_FILE.read_text(encoding="utf-8").strip())
    except (OSError, ValueError):
        return None


def process_alive(pid: int | None) -> bool:
    if not pid:
        return False
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def start() -> int:
    if request_ok():
        print_ready("已复用")
        return 0

    RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
    log = LOG_FILE.open("ab")
    proc = subprocess.Popen(
        [PYTHON, str(ROOT / "tools" / "serve.py"), str(PORT)],
        cwd=str(ROOT),
        stdout=log,
        stderr=subprocess.STDOUT,
        stdin=subprocess.DEVNULL,
        start_new_session=True,
    )
    PID_FILE.write_text(str(proc.pid), encoding="utf-8")

    for _ in range(30):
        if request_ok():
            print_ready("已启动")
            return 0
        if proc.poll() is not None:
            break
        time.sleep(0.2)

    print("预览服务启动失败，请查看日志:", LOG_FILE)
    return 1


def stop() -> int:
    pid = read_pid()
    if pid and process_alive(pid):
        try:
            os.killpg(pid, signal.SIGTERM)
        except OSError:
            try:
                os.kill(pid, signal.SIGTERM)
            except OSError:
                pass
        for _ in range(20):
            if not process_alive(pid):
                break
            time.sleep(0.1)
    if PID_FILE.exists():
        PID_FILE.unlink()
    print("预览服务已停止")
    return 0


def status() -> int:
    pid = read_pid()
    alive = process_alive(pid)
    served = request_ok()
    print("预览服务状态")
    print(f"  端口: {PORT}")
    print(f"  PID: {pid or '-'}")
    print(f"  进程: {'运行中' if alive else '未记录或已停止'}")
    print(f"  页面: {'可访问' if served else '不可访问'}")
    if served:
        print_ready("当前")
        return 0
    print("  启动: python3 tools/preview.py")
    return 1


def print_ready(prefix: str) -> None:
    print(f"{prefix}: 未来之城4 本地预览")
    print(f"  最终版游戏: {STAGE_URL}")
    print(f"  日志: {LOG_FILE}")


def main() -> int:
    command = sys.argv[1] if len(sys.argv) > 1 else "start"
    if command == "start":
        return start()
    if command == "status":
        return status()
    if command == "stop":
        return stop()
    if command == "restart":
        stop()
        return start()
    print("未知命令。可用: start/status/stop/restart")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
