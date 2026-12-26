import base64
from studio import Studio

STATE = """
local c = workspace.CurrentCamera
local f = workspace:FindFirstChild("ITT_Test")
return string.format("type=%s fov=%.1f pos=(%s) look=(%s) nhanvat=%s",
    c.CameraType.Name, c.FieldOfView, tostring(c.CFrame.Position),
    tostring(c.CFrame.LookVector), tostring(f ~= nil))
"""

s = Studio()
try:
    for name, roll in (("A", 0), ("B", 90)):
        s.luau("""
local c = workspace.CurrentCamera
c.CameraType = Enum.CameraType.Scriptable
c.FieldOfView = 40
c.CFrame = CFrame.lookAt(Vector3.new(10, 5, -12), Vector3.new(10, 3, 0)) * CFrame.Angles(0, 0, math.rad(%d))
""" % roll)
        print(name, "TRUOC:", s.luau(STATE)[0]["text"])
        for i in (1, 2):
            content = s.tool("screen_capture", {"studio_id": s.sid, "capture_id": "%s_%d" % (name, i)})
        print(name, "SAU:  ", s.luau(STATE)[0]["text"])
        img = [c for c in content if c.get("type") == "image"][0]
        with open("diag_%s.jpg" % name, "wb") as f:
            f.write(base64.b64decode(img["data"]))
finally:
    s.luau("local c = workspace.CurrentCamera c.CameraType = Enum.CameraType.Fixed c.FieldOfView = 70")
    s.close()
