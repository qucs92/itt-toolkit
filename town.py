TOWN = """
local old = workspace:FindFirstChild("ITT_Town")
if old then old:Destroy() end
local town = Instance.new("Folder") town.Name = "ITT_Town" town.Parent = workspace
local rgb, V, CF, M = Color3.fromRGB, Vector3.new, CFrame.new, Enum.Material

local function part(size, cf, color, mat, class, name)
    local p = Instance.new(class or "Part")
    p.Anchored = true p.CanCollide = false p.Size = size p.CFrame = cf
    p.Color = color p.Material = mat or M.SmoothPlastic p.Name = name or "P" p.Parent = town
    return p
end
local function box(w, h, d, x, y, z, color, mat, name)
    return part(V(w, h, d), CF(x, y, z), color, mat, nil, name)
end
local function ball(s, x, y, z, color, mat)
    local p = box(s, s, s, x, y, z, color, mat)
    p.Shape = Enum.PartType.Ball
end

box(240, 0.1, 240, 9, 0, 60, rgb(90, 160, 65), M.Grass)
box(9, 0.2, 180, 9, 0, 60, rgb(75, 78, 88), M.Asphalt)
for z = -20, 120, 9 do box(0.3, 0.06, 4, 9, 0.11, z, rgb(245, 225, 120)) end
for _, x in ipairs({3.5, 14.5}) do box(2, 0.4, 180, x, 0, 60, rgb(190, 175, 160), M.Cobblestone) end

local walls = {rgb(235, 175, 125), rgb(125, 185, 220), rgb(245, 215, 120), rgb(220, 130, 120)}
local mats = {M.Brick, M.WoodPlanks, M.Concrete, M.Brick}
local wood, white = rgb(125, 75, 40), rgb(245, 240, 230)
local count = 0
local function window(w, h, d, x, y, z)
    local side = d < w
    box(side and w + 0.35 or w, h + 0.35, side and d or d + 0.35, x, y, z, white, M.Wood)
    local g = box(side and w or w + 0.08, h, side and d + 0.08 or d, x, y, z, rgb(90, 140, 180), M.Glass, "Glass")
    count = count + 1
    g:SetAttribute("Lit", count % 3 ~= 0)
    box(side and 0.12 or w + 0.12, h, side and d + 0.12 or 0.12, x, y, z, white, M.Wood)
end
local function house(x, z, side, k)
    box(10, 9, 10, x, 4.5, z, walls[k], mats[k])
    box(10.4, 1, 10.4, x, 0.5, z, rgb(130, 120, 115), M.Cobblestone)
    for _, s in ipairs({1, -1}) do
        part(V(11, 4, 5.5), CF(x + s * 2.75, 11, z) * CFrame.Angles(0, math.rad(-90 * s), 0),
            rgb(170, 70, 55), M.ClayRoofTiles, "WedgePart")
    end
    box(1.2, 3, 1.2, x - side * 2, 12, z + 2, rgb(150, 85, 70), M.Brick)
    local front = x - side * 5.05
    box(0.2, 4.6, 2.4, front, 2.3, z, wood, M.WoodPlanks)
    ball(0.35, front - side * 0.2, 2.3, z + 0.8, rgb(255, 200, 60), M.Metal)
    for _, dz in ipairs({-3.2, 3.2}) do window(0.2, 2.4, 2.2, front, 5, z + dz) end
    for _, y in ipairs({2.8, 6.6}) do window(2, 2, 0.2, x - side * 3.3, y, z - 5.05) end
end
for i = 0, 4 do
    local z = 16 + i * 15
    house(-2.5, z, -1, i % 4 + 1)
    house(20.5, z, 1, (i + 2) % 4 + 1)
end

box(26, 14, 8, 9, 7, 96, rgb(200, 190, 175), M.Brick)
box(27, 1, 9, 9, 14.5, 96, rgb(140, 70, 60), M.ClayRoofTiles)
for x = -1, 19, 5 do
    for _, y in ipairs({5, 10}) do window(2.4, 2.6, 0.2, x, y, 91.9) end
end

local function fence(x, z1, z2)
    for z = z1, z2, 0.9 do box(0.15, 1.5, 0.35, x, 0.75, z, white, M.Wood) end
    box(0.1, 0.2, z2 - z1, x, 1.1, (z1 + z2) / 2, white, M.Wood)
end
local petals = {rgb(255, 90, 110), rgb(255, 210, 50), rgb(190, 110, 255)}
for _, x in ipairs({2.2, 15.8}) do
    fence(x, -6, 10)
    for i = 0, 3 do fence(x, 21.5 + i * 15, 25.5 + i * 15) end
    for n = 0, 12 do
        local z = -5 + n * 1.2
        local bx = x < 9 and 1.6 or 16.4
        ball(0.7, bx, 0.3, z, rgb(60, 140, 55), M.LeafyGrass)
        ball(0.28, bx, 0.75, z, petals[n % 3 + 1])
    end
end

local leaves = {rgb(70, 150, 55), rgb(95, 170, 60), rgb(55, 125, 50)}
for _, x in ipairs({3, 15}) do
    for _, z in ipairs({8, 23.5, 38.5, 53.5, 68.5}) do
        box(0.6, 4.5, 0.6, x, 2.25, z, rgb(110, 75, 50), M.Wood)
        ball(2.7, x, 5.4, z, leaves[1], M.LeafyGrass)
        ball(1.9, x + 0.8, 6.1, z - 0.3, leaves[2], M.LeafyGrass)
        ball(1.7, x - 0.8, 5.9, z + 0.4, leaves[3], M.LeafyGrass)
        ball(1.6, x, 6.9, z, leaves[2], M.LeafyGrass)
    end
end

for _, x in ipairs({3.6, 14.4}) do
    for _, z in ipairs({1.5, 16, 31, 46, 61}) do
        box(0.25, 6, 0.25, x, 3, z, rgb(45, 45, 55), M.Metal)
        box(0.9, 0.2, 0.9, x, 6.75, z, rgb(45, 45, 55), M.Metal)
        local b = box(0.6, 0.6, 0.6, x, 6.35, z, rgb(255, 215, 140), M.Glass, "Bulb")
        local l = Instance.new("PointLight") l.Range = 11 l.Brightness = 0.6
        l.Color = rgb(255, 200, 120) l.Enabled = false l.Parent = b
    end
end

local L = game:GetService("Lighting")
local air = L:FindFirstChild("ITT_Air") or Instance.new("Atmosphere")
air.Name = "ITT_Air" air.Density = 0.28 air.Offset = 0.2 air.Haze = 1.2
air.Color = rgb(190, 215, 240) air.Decay = rgb(120, 150, 200) air.Parent = L
local sky = workspace.Terrain:FindFirstChildOfClass("Clouds") or Instance.new("Clouds")
sky.Cover = 0.55 sky.Density = 0.6 sky.Parent = workspace.Terrain
return "ok"
"""
