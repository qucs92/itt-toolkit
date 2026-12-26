import base64, json, os, queue, subprocess, threading, time

class Studio:
    def __init__(self):
        bat = os.path.expandvars(r"%LOCALAPPDATA%\Roblox\mcp.bat")
        self.log = open("mcp.log", "w", encoding="utf-8")
        self.p = subprocess.Popen(["cmd.exe", "/c", bat], stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=self.log, encoding="utf-8", errors="replace")
        self.q = queue.Queue()
        threading.Thread(target=lambda: [self.q.put(l) for l in self.p.stdout], daemon=True).start()
        self.n = 0
        self.sid = None
        try:
            self._rpc("initialize", {"protocolVersion": "2025-03-26", "capabilities": {},
                                     "clientInfo": {"name": "toolkit", "version": "0.1"}})
            self._send({"jsonrpc": "2.0", "method": "notifications/initialized"})
            for _ in range(10):
                time.sleep(2)
                text = self.tool("list_roblox_studios", {})[0]["text"]
                studios = json.loads(text)["studios"]
                if len(studios) == 1:
                    self.sid = studios[0]["id"]
                    return
            raise RuntimeError("Can dung 1 cua so Studio dang mo. Ket qua: " + text)
        except Exception:
            self.close()
            raise

    def _send(self, msg):
        self.p.stdin.write(json.dumps(msg) + "\n")
        self.p.stdin.flush()

    def _rpc(self, method, params):
        self.n += 1
        self._send({"jsonrpc": "2.0", "id": self.n, "method": method, "params": params})
        while True:
            line = self.q.get(timeout=60)
            try:
                data = json.loads(line)
            except ValueError:
                continue
            if data.get("id") == self.n:
                if "error" in data:
                    raise RuntimeError(data["error"])
                return data["result"]

    def tool(self, name, args):
        r = self._rpc("tools/call", {"name": name, "arguments": args})
        if r.get("isError"):
            raise RuntimeError(r["content"])
        return r["content"]

    def luau(self, code):
        return self.tool("execute_luau", {"code": code, "datamodel_type": "Edit", "studio_id": self.sid})

    def capture(self, pos, look, path):
        self.n_cap = getattr(self, "n_cap", 0) + 1
        content = self.tool("screen_capture", {"studio_id": self.sid, "datamodel_type": "Edit",
            "capture_id": "ScreenCapture_%d" % self.n_cap,
            "camera_position": pos, "look_at_position": look})
        for c in content:
            if c.get("type") == "image":
                with open(path, "wb") as f:
                    f.write(base64.b64decode(c["data"]))
                return c.get("mimeType")
        raise RuntimeError("Khong co anh: " + str(content)[:500])

    def close(self):
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(self.p.pid)], capture_output=True)
        self.log.close()
