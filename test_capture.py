import subprocess
from studio import Studio

SCENE = """
local old = workspace:FindFirstChild("ITT_Test")
if old then old:Destroy() end
local f = Instance.new("Folder") f.Name = "ITT_Test" f.Parent = workspace
local function part(size, pos, color)
    local p = Instance.new("Part")
    p.Anchored = true p.Size = size p.Position = pos p.Color = color p.Parent = f
end
part(Vector3.new(2, 2, 1), Vector3.new(10, 1, 0), Color3.fromRGB(40, 60, 110))
part(Vector3.new(2, 2, 1), Vector3.new(10, 3, 0), Color3.fromRGB(200, 50, 50))
part(Vector3.new(1.25, 1.25, 1.25), Vector3.new(10, 4.65, 0), Color3.fromRGB(245, 205, 160))
pcall(function() settings().Rendering.EditQualityLevel = Enum.QualityLevel.Level21 end)
return "ok"
"""

s = Studio()
try:
    print("SCENE:", s.luau(SCENE))
    pos, look = [10, 5, -12], [10, 3, 0]
    s.capture(pos, look, "warmup.jpg")
    print("ANH:", s.capture(pos, look, "test.jpg"))
    s.luau("workspace.CurrentCamera.CameraType = Enum.CameraType.Fixed")
finally:
    s.close()

print("KICH THUOC:")
subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height",
                "-of", "csv=p=0", "test.jpg"])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "test.jpg", "-vf",
                "crop=ih*9/16:ih,scale=1080:1920:flags=lanczos", "test_916.png"], check=True)
print("XONG")
