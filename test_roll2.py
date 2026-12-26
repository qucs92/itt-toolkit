import base64, subprocess
from studio import Studio

SETUP = """
local sp = workspace:FindFirstChildOfClass("SpawnLocation")
if sp then sp:Destroy() end
local c = workspace.CurrentCamera
c.CameraType = Enum.CameraType.Scriptable
c.FieldOfView = math.deg(2 * math.atan(math.tan(math.rad(55) / 2) * 9 / 16))
c.CFrame = CFrame.lookAt(Vector3.new(10, 5, -12), Vector3.new(10, 3, 0)) * CFrame.Angles(0, 0, math.rad(90))
c.Focus = CFrame.new(10, 3, 0)
return tostring(c.CFrame.UpVector)
"""

s = Studio()
try:
    print("UP NGAY:", s.luau(SETUP)[0]["text"])
    for i in (1, 2):
        content = s.tool("screen_capture", {"studio_id": s.sid, "capture_id": "E_%d" % i})
    print("UP SAU: ", s.luau("return tostring(workspace.CurrentCamera.CFrame.UpVector)")[0]["text"])
    img = [c for c in content if c.get("type") == "image"][0]
    with open("roll.jpg", "wb") as f:
        f.write(base64.b64decode(img["data"]))
finally:
    s.luau("""
local c = workspace.CurrentCamera
c.CameraType = Enum.CameraType.Fixed
c.FieldOfView = 70
c.CFrame = CFrame.lookAt(Vector3.new(10, 5, -12), Vector3.new(10, 3, 0))
""")
    s.close()

subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "roll.jpg", "-vf",
    "transpose=2,crop=iw:trunc(iw*16/9),scale=1080:1920:flags=lanczos", "test_roll.png"], check=True)
print("XONG")
