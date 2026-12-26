import base64
from studio import Studio

SET_D = """
local c = workspace.CurrentCamera
c.CameraType = Enum.CameraType.Scriptable
c.CFrame = CFrame.lookAt(Vector3.new(10, 5, -12), Vector3.new(10, 3, 0))
c.Focus = CFrame.new(10, 3, 0)
return "type=" .. c.CameraType.Name .. " look=(" .. tostring(c.CFrame.LookVector) .. ")"
"""

s = Studio()
try:
    for i in (1, 2):
        s.capture([10, 5, -12], [10, 3, 0], "diag_C.jpg")
    print("C xong")
    print("D NGAY:", s.luau(SET_D)[0]["text"])
    for i in (1, 2):
        content = s.tool("screen_capture", {"studio_id": s.sid, "capture_id": "D_%d" % i})
    img = [c for c in content if c.get("type") == "image"][0]
    with open("diag_D.jpg", "wb") as f:
        f.write(base64.b64decode(img["data"]))
    print("D SAU: ", s.luau("local c = workspace.CurrentCamera return c.CameraType.Name .. ' look=(' .. tostring(c.CFrame.LookVector) .. ')'")[0]["text"])
finally:
    s.luau("workspace.CurrentCamera.CameraType = Enum.CameraType.Fixed")
    s.close()
