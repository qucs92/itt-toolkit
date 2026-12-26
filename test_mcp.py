import json, os, queue, subprocess, threading, time

bat = os.path.expandvars(r"%LOCALAPPDATA%\Roblox\mcp.bat")
print("mcp.bat ton tai:", os.path.exists(bat))
p = subprocess.Popen(["cmd.exe", "/c", bat], stdin=subprocess.PIPE,
                     stdout=subprocess.PIPE, encoding="utf-8", errors="replace")
q = queue.Queue()
threading.Thread(target=lambda: [q.put(l) for l in p.stdout], daemon=True).start()

def send(msg):
    p.stdin.write(json.dumps(msg) + "\n")
    p.stdin.flush()

def rpc(i, method, params):
    send({"jsonrpc": "2.0", "id": i, "method": method, "params": params})
    while True:
        line = q.get(timeout=30)
        try:
            data = json.loads(line)
        except ValueError:
            continue
        if data.get("id") == i:
            return data

try:
    rpc(1, "initialize", {"protocolVersion": "2025-03-26", "capabilities": {},
                          "clientInfo": {"name": "toolkit", "version": "0.1"}})
    send({"jsonrpc": "2.0", "method": "notifications/initialized"})
    time.sleep(3)
    tools = rpc(2, "tools/list", {})["result"]["tools"]
    print("TOOLS:", [t["name"] for t in tools])
    for t in tools:
        if t["name"] in ("execute_luau", "screen_capture"):
            print(t["name"], json.dumps(t["inputSchema"]))
    r = rpc(3, "tools/call", {"name": "list_roblox_studios", "arguments": {}})
    print("STUDIOS:", json.dumps(r, ensure_ascii=False))
except queue.Empty:
    print("LOI: qua 30 giay khong co phan hoi")
finally:
    subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
