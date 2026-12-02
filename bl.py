"""Send a Python file (or inline code) to the running Blender via the MCP addon socket.

Usage:
    python bl.py script.py
    python bl.py -c "print(bpy.app.version_string)"
"""
import json
import socket
import sys


def send(code, host="127.0.0.1", port=9876, timeout=1800):
    with socket.create_connection((host, port), timeout=timeout) as s:
        s.sendall(json.dumps({"type": "execute_code", "params": {"code": code}}).encode("utf-8"))
        buf = b""
        while True:
            chunk = s.recv(65536)
            if not chunk:
                break
            buf += chunk
            try:
                return json.loads(buf.decode("utf-8"))
            except (json.JSONDecodeError, UnicodeDecodeError):
                continue
    raise RuntimeError("connection closed before a full response arrived")


if __name__ == "__main__":
    if sys.argv[1] == "-c":
        code = sys.argv[2]
    else:
        with open(sys.argv[1], encoding="utf-8") as f:
            code = f.read()
    resp = send(code)
    if resp.get("status") == "success":
        print(resp["result"].get("result", ""))
    else:
        msg = resp.get("message", "")
        try:
            detail = json.loads(msg)
            print(detail.get("traceback") or detail.get("message"))
        except (json.JSONDecodeError, TypeError):
            print(msg)
        sys.exit(1)
