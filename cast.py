BUILD = """
for _, n in ipairs({"ITT_Test", "ITT_Cast"}) do
    local old = workspace:FindFirstChild(n)
    if old then old:Destroy() end
end
local cast = Instance.new("Folder") cast.Name = "ITT_Cast" cast.Parent = workspace
local rgb = Color3.fromRGB

local function part(parent, name, size, cf, color)
    local p = Instance.new("Part")
    p.Name = name p.Anchored = true p.CanCollide = false p.Size = size p.CFrame = cf
    p.Color = color p.Material = Enum.Material.SmoothPlastic p.Parent = parent
    return p
end

local function character(name, root, shirt, pants, hair)
    local m = Instance.new("Model") m.Name = name m.Parent = cast
    local skin = rgb(245, 205, 160)
    local dark = rgb(30, 25, 25)
    part(m, "Torso", Vector3.new(2, 2, 1), root * CFrame.new(0, 3, 0), shirt)
    for _, side in ipairs({1, -1}) do
        local s = side == 1 and "R" or "L"
        part(m, "Leg" .. s, Vector3.new(0.98, 2, 1), root * CFrame.new(side * 0.5, 1, 0), pants)
        part(m, "Arm" .. s, Vector3.new(1, 2, 1), root * CFrame.new(side * 1.5, 3, 0), skin)
    end
    local head = root * CFrame.new(0, 4.62, 0)
    local h = part(m, "Head", Vector3.new(2, 1, 1), head, skin)
    local mesh = Instance.new("SpecialMesh")
    mesh.MeshType = Enum.MeshType.Head mesh.Scale = Vector3.new(1.25, 1.25, 1.25) mesh.Parent = h
    for _, side in ipairs({1, -1}) do
        part(m, "Eye", Vector3.new(0.13, 0.22, 0.06), head * CFrame.new(side * 0.22, 0.1, -0.61), dark)
    end
    for i = -3, 3 do
        local x = i * 0.073
        local y = -0.31 + 0.11 * (i / 3) ^ 2
        local tilt = math.atan(0.22 * i / 9 / 0.073)
        part(m, "Mouth", Vector3.new(0.095, 0.06, 0.06),
            head * CFrame.new(x, y, -0.61) * CFrame.Angles(0, 0, tilt), dark)
    end
    local function lock(size, x, y, z, deg)
        part(m, "Hair", size, head * CFrame.new(x, y, z) * CFrame.Angles(0, 0, math.rad(deg or 0)), hair)
    end
    lock(Vector3.new(1.3, 0.26, 1.26), 0, 0.63, 0.04)
    lock(Vector3.new(0.9, 0.16, 0.9), -0.08, 0.8, 0.02, 6)
    lock(Vector3.new(1.3, 0.95, 0.24), 0, 0.2, 0.58)
    lock(Vector3.new(0.14, 0.6, 0.8), 0.63, 0.27, 0.16)
    lock(Vector3.new(0.14, 0.6, 0.8), -0.63, 0.27, 0.16)
    lock(Vector3.new(0.52, 0.24, 0.14), -0.37, 0.49, -0.6, 16)
    lock(Vector3.new(0.5, 0.18, 0.14), 0.04, 0.54, -0.61, 8)
    lock(Vector3.new(0.42, 0.28, 0.14), 0.44, 0.47, -0.59, -14)
end

character("Hero", CFrame.new(10, 0, 0), rgb(200, 50, 50), rgb(40, 60, 110), rgb(60, 40, 30))
character("Friend", CFrame.new(6.8, 0, 5), rgb(240, 190, 40), rgb(50, 50, 55), rgb(20, 20, 20))
workspace.CurrentCamera.FieldOfView = 70
return "ok"
"""

POSE = """
local arm = workspace.ITT_Cast.Hero.ArmR
arm.Size = Vector3.new(1, 2, 1.04)
arm.CFrame = CFrame.new(10, 0, 0) * CFrame.new(%.3f, 3.5, 0)
    * CFrame.Angles(0, 0, math.rad(%.3f)) * CFrame.new(0, -0.5, 0)
"""
