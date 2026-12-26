import subprocess
from studio import Studio

BUILD = """
for _, n in ipairs({"ITT_Test", "ITT_Cast"}) do
    local old = workspace:FindFirstChild(n)
    if old then old:Destroy() end
end
local cast = Instance.new("Folder") cast.Name = "ITT_Cast" cast.Parent = workspace
local rgb = Color3.fromRGB

local function part(parent, size, cf, color)
    local p = Instance.new("Part")
    p.Anchored = true p.CanCollide = false p.Size = size p.CFrame = cf
    p.Color = color p.Material = Enum.Material.SmoothPlastic p.Parent = parent
    return p
end

local function character(name, root, shirt, pants, hair, armR, armL)
    local m = Instance.new("Model") m.Name = name m.Parent = cast
    local skin = rgb(245, 205, 160)
    local dark = rgb(30, 25, 25)
    part(m, Vector3.new(2, 2, 1), root * CFrame.new(0, 3, 0), shirt)
    for _, side in ipairs({1, -1}) do
        part(m, Vector3.new(0.98, 2, 1), root * CFrame.new(side * 0.5, 1, 0), pants)
        local angle = side == 1 and armR or armL
        part(m, Vector3.new(1, 2, 1), root * CFrame.new(side * 1.5, 3.5, 0)
            * CFrame.Angles(0, 0, math.rad(side * angle)) * CFrame.new(0, -0.5, 0), skin)
    end
    local head = root * CFrame.new(0, 4.62, 0)
    local h = part(m, Vector3.new(2, 1, 1), head, skin)
    local mesh = Instance.new("SpecialMesh")
    mesh.MeshType = Enum.MeshType.Head mesh.Scale = Vector3.new(1.25, 1.25, 1.25) mesh.Parent = h
    for _, side in ipairs({1, -1}) do
        part(m, Vector3.new(0.13, 0.22, 0.06), head * CFrame.new(side * 0.22, 0.1, -0.61), dark)
    end
    part(m, Vector3.new(0.4, 0.07, 0.06), head * CFrame.new(0, -0.24, -0.61), dark)
    part(m, Vector3.new(1.36, 0.42, 1.36), head * CFrame.new(0, 0.6, 0.04), hair)
end

character("Hero", CFrame.new(10, 0, 0), rgb(200, 50, 50), rgb(40, 60, 110), rgb(60, 40, 30), 150, 8)
character("Friend", CFrame.new(12.5, 0, 5), rgb(240, 190, 40), rgb(50, 50, 55), rgb(20, 20, 20), 8, 8)
workspace.CurrentCamera.FieldOfView = 70
return "ok"
"""

s = Studio()
try:
    print("BUILD:", s.luau(BUILD)[0]["text"])
    for i in (1, 2):
        s.capture([10, 5.5, -10], [10, 3, 0], "shot.jpg")
finally:
    s.close()

subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "shot.jpg", "-vf",
    "crop=trunc(ih*9/16):ih,scale=1080:1920:flags=lanczos", "shot_916.png"], check=True)
print("XONG")
