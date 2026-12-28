# props.py: dao cu dung bang Part (vali, moc khoa, soi xich)
PROPS = """
local shown, age = "%s", %.3f
local set = workspace.ITT_Set
local old = set:FindFirstChild("Props") if old then old:Destroy() end
local box = Instance.new("Folder") box.Name = "Props" box.Parent = set
local rig, V, rgb = workspace.ITT_Rig, Vector3.new, Color3.fromRGB
local function part(size, cf, color, mat)
    local p = Instance.new("Part") p.Anchored = true p.CanCollide = false
    p.Size = size p.CFrame = cf p.Color = color p.Material = mat or Enum.Material.SmoothPlastic
    p.Parent = box
    return p
end
local function has(n) return string.find(shown, n, 1, true) ~= nil end
local function foot(m) return m.HumanoidRootPart.CFrame * CFrame.new(0, -3, 0) end
local metal = rgb(190, 195, 205)
local function link(cf, i)
    local ring = cf * CFrame.Angles(0, 0, math.rad((i %% 2) * 90))
    local steel = rgb(85, 91, 100)
    for _, s in ipairs({-1, 1}) do
        part(V(0.42, 0.055, 0.055), ring * CFrame.new(0, s * 0.1025, 0), steel, Enum.Material.Metal)
        part(V(0.055, 0.15, 0.055), ring * CFrame.new(s * 0.1825, 0, 0), steel, Enum.Material.Metal)
    end
end
if has("vali") then
    local c = foot(rig.Hero) * CFrame.new(-2, 0, -0.8)
    part(V(1.3, 1.8, 0.7), c * CFrame.new(0, 1.15, 0), rgb(40, 120, 110))
    part(V(1.34, 0.18, 0.74), c * CFrame.new(0, 1.15, 0), rgb(25, 70, 65))
    for _, x in ipairs({-0.35, 0.35}) do
        part(V(0.12, 0.5, 0.12), c * CFrame.new(x, 2.25, 0), metal, Enum.Material.Metal)
        part(V(0.25, 0.25, 0.25), c * CFrame.new(x, 0.13, 0), rgb(20, 20, 20))
    end
    part(V(0.85, 0.18, 0.18), c * CFrame.new(0, 2.5, 0), rgb(20, 20, 20))
end
if has("key") then
    local gold = rgb(255, 205, 60)
    local c = CFrame.new(474, 0.85, 7.2)
    local spot = part(V(0.05, 3.2, 3.2), c * CFrame.new(0, -0.1, 0) * CFrame.Angles(0, 0, math.rad(90)),
        rgb(255, 230, 150), Enum.Material.Neon)
    spot.Shape = Enum.PartType.Cylinder spot.Transparency = has("hook") and 1 or 0.7
    if has("keyhand") and age > 0.8 then
        c = rig.Hero["Right Forearm"].CFrame * CFrame.new(0, -0.7, 0)
    end
    for i = 0, 7 do
        local a = math.rad(i * 45)
        part(V(0.3, 0.12, 0.12), c * CFrame.new(math.cos(a) * 0.35, 0.1, math.sin(a) * 0.35)
            * CFrame.Angles(0, -a - math.pi / 2, 0), gold, Enum.Material.Neon)
    end
    part(V(0.18, 0.12, 0.9), c * CFrame.new(0, 0.1, 0.8), gold, Enum.Material.Neon)
    part(V(0.35, 0.12, 0.18), c * CFrame.new(0.2, 0.1, 1.15), gold, Enum.Material.Neon)
end
if has("hook") then
    local c = CFrame.new(474, 0.82, 7.65)
    for i = 0, 11 do
        local a = math.rad(i * 30)
        link(c * CFrame.new(math.cos(a) * 0.95, 0, math.sin(a) * 0.95) * CFrame.Angles(0, -a - math.pi / 2, 0), i)
    end
    for i = 1, 10 do
        link(c * CFrame.new(0.95 + i * 0.32, -0.02, -i * 0.14) * CFrame.Angles(0, math.rad(-24), 0), i)
    end
end
if has("chain") then
    local c = foot(rig.Hero) * CFrame.new(-0.5, 0.35, 0)
    for i = 0, 11 do
        local a = math.rad(i * 30)
        link(c * CFrame.new(math.cos(a) * 0.75, 0, math.sin(a) * 0.75) * CFrame.Angles(0, -a - math.pi / 2, 0), i)
    end
    for i = 1, 14 do
        link(c * CFrame.new(-0.75 - i * 0.34, -0.2, i * 0.12) * CFrame.Angles(0, math.rad(20), 0), i)
    end
end
if has("loose") then
    local c = foot(rig.Friend) * CFrame.new(0, 0.12, -1.6)
    for i = -6, 6 do
        link(c * CFrame.new(i * 0.34, 0, math.sin(i) * 0.3) * CFrame.Angles(0, math.cos(i) * 0.5, 0), i)
    end
end
return "ok"
"""
