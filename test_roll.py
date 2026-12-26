import base64, subprocess
from studio import Studio

SETUP = """
local cam = workspace.CurrentCamera
cam.CameraType = Enum.CameraType.Scriptable
cam.FieldOfView = math.deg(2 * math.atan(math.tan(math.rad(55) / 2) * 9 / 16))
cam.CFrame = CFrame.lookAt(Vector3.new(10, 5, -12), Vector3.new(10, 3, 0)) * CFrame.Angles(0, 0, math.rad(90))
"""
RESET = """
local cam = workspace.CurrentCamera
cam.CameraType = Enum.CameraType.Fixed
cam.FieldOfView = 70
"""

s = Studio()
try:
    s.luau(SETUP)
    for i in (1, 2):
        content = s.tool("screen_capture", {"studio_id": s.sid, "capture_id": "Roll_%d" % i})
    img = [c for c in content if c.get("type") == "image"][0]
    with open("roll.jpg", "wb") as f:
        f.write(base64.b64decode(img["data"]))
finally:
    s.luau(RESET)
    s.close()

subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "roll.jpg", "-vf",
    "transpose=2,crop=iw:trunc(iw*16/9),scale=1080:1920:flags=lanczos", "test_roll.png"], check=True)
for name in ("roll.jpg", "test_roll.png"):
    print(name)
    subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height", "-of", "csv=p=0", name])
