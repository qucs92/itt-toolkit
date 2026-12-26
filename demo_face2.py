import time
from studio import Studio

DEMO = """
for _, n in ipairs({"ITT_Cast", "ITT_Town", "ITT_Rig"}) do
    local o = workspace:FindFirstChild(n) if o then o:Destroy() end
end
local L = game:GetService("Lighting")
local rgb, V, CF, U = Color3.fromRGB, Vector3.new, CFrame.new, UDim2.fromOffset
local rig = Instance.new("Folder") rig.Name = "ITT_Rig" rig.Parent = workspace
if L:FindFirstChild("ITT_CC") then L.ITT_CC.Enabled = false end
L.ClockTime = 14.5 L.Brightness = 3
local function fx(class, props)
    local e = Instance.new(class) e.Name = "ITT_D"
    for k, v in pairs(props) do e[k] = v end
    e.Parent = L
end
fx("ColorCorrectionEffect", {Saturation = 0.25, Contrast = 0.15, TintColor = rgb(255, 244, 232)})
fx("BloomEffect", {Intensity = 0.4, Size = 24, Threshold = 1.6})
fx("SunRaysEffect", {Intensity = 0.08})

local function part(size, cf, color, mat)
    local p = Instance.new("Part") p.Anchored = true p.Size = size p.CFrame = cf
    p.Color = color p.Material = mat or Enum.Material.SmoothPlastic p.Parent = rig
    return p
end
part(V(60, 0.4, 60), CF(0, 0.2, 10), rgb(80, 160, 60), Enum.Material.Grass)
part(V(30, 8, 1), CF(0, 4, 6), rgb(150, 95, 55), Enum.Material.WoodPlanks)

local dark, white, skin = rgb(35, 25, 25), rgb(255, 255, 255), rgb(245, 205, 160)

local function face(head, mood)
    local g = Instance.new("SurfaceGui") g.Face = Enum.NormalId.Front
    g.CanvasSize = Vector2.new(264, 347) g.LightInfluence = 1 g.Parent = head
    local holder = Instance.new("Frame") holder.BackgroundTransparency = 1
    holder.AnchorPoint = Vector2.new(0.5, 0.5) holder.Position = UDim2.fromScale(0.5, 0.5)
    holder.Size = U(300, 300) holder.Parent = g
    local function E(x, y, w, h, color, rot, round, z, parent)
        local f = Instance.new("Frame") f.AnchorPoint = Vector2.new(0.5, 0.5)
        f.Position = U(x, y) f.Size = U(w, h) f.BackgroundColor3 = color
        f.BorderSizePixel = 0 f.Rotation = rot or 0 f.ZIndex = z or 1 f.Parent = parent or holder
        local c = Instance.new("UICorner") c.CornerRadius = UDim.new(round or 0.5, 0) c.Parent = f
        return f
    end
    local function curve(cy, w, bend)
        for i = -6, 6 do
            local u = i / 6
            E(150 + u * w / 2, cy - bend * u * u, w / 7, 12, dark, math.deg(math.atan2(-4 * bend * u, w)))
        end
    end
    local eyeH = ({happy = 82, neutral = 68, scared = 100, sad = 66, angry = 56, creepy = 104})[mood]
    local pupil = ({happy = 38, neutral = 30, scared = 18, sad = 36, angry = 28, creepy = 14})[mood]
    for _, s in ipairs({-1, 1}) do
        local x = 150 + s * 62
        E(x, 120, 76, eyeH + 10, dark, 0, 0.5, 1)
        E(x, 120, 66, eyeH, white, 0, 0.5, 2)
        local py = mood == "sad" and 132 or 122
        E(x - s * 5, py, pupil, pupil, dark, 0, 0.5, 3)
        E(x - s * 5 + 6, py - 6, pupil / 3, pupil / 3, white, 0, 0.5, 4)
        local tilt = ({angry = -24, sad = 20, scared = 16, creepy = -10})[mood] or -4
        local by = 120 - eyeH / 2 - 22
        if mood == "angry" then by = by + 12 end
        E(x, by, 80, 15, dark, s * tilt, 0.5, 5)
    end
    if mood == "happy" or mood == "creepy" then
        local w = mood == "creepy" and 210 or 130
        local box = Instance.new("Frame") box.BackgroundTransparency = 1 box.ClipsDescendants = true
        box.Position = U(150 - w / 2, 205) box.Size = U(w, 65) box.Parent = holder
        E(w / 2, 0, w, 126, rgb(90, 25, 30), 0, 0.5, 1, box)
        E(w / 2, 6, w * 0.8, 24, white, 0, 0.2, 2, box)
    elseif mood == "scared" then
        E(150, 232, 54, 70, rgb(90, 25, 30))
    elseif mood == "neutral" then curve(228, 80, 2)
    elseif mood == "sad" then curve(222, 96, -26)
    else curve(228, 110, -18) end
end

local moods = {"happy", "neutral", "scared", "sad", "angry", "creepy"}
local shirts = {rgb(200, 45, 45), rgb(240, 185, 30), rgb(45, 125, 205), rgb(100, 100, 115), rgb(55, 140, 70), rgb(125, 60, 150)}
for i, mood in ipairs(moods) do
    local x = 4.75 - (i - 1) * 1.9
    part(V(1.6, 1.8, 0.8), CF(x, 1.6, 0), shirts[i], Enum.Material.Fabric)
    local head = CF(x, 3.15, 0)
    local front = part(V(0.95, 1.25, 1.25), head, skin)
    part(V(1.25, 1.25, 0.95), head, skin)
    for _, a in ipairs({-0.475, 0.475}) do
        for _, b in ipairs({-0.475, 0.475}) do
            local c = part(V(1.25, 0.3, 0.3), head * CF(a, 0, b) * CFrame.Angles(0, 0, math.rad(90)), skin)
            c.Shape = Enum.PartType.Cylinder
        end
    end
    part(V(1.34, 0.3, 1.3), head * CF(0, 0.68, 0.04), rgb(55, 36, 28))
    part(V(1.34, 0.95, 0.24), head * CF(0, 0.25, 0.6), rgb(55, 36, 28))
    face(front, mood)
end
workspace.CurrentCamera.FieldOfView = 70
return "ok"
"""

CLEAN = """
local L = game:GetService("Lighting")
for _, e in ipairs(L:GetChildren()) do if e.Name == "ITT_D" then e:Destroy() end end
return "ok"
"""

s = Studio()
try:
    old = s.luau('local L = game:GetService("Lighting") L:SetAttribute("Old", Vector2.new(L.ClockTime, L.Brightness)) return "ok"')
    s.luau(DEMO)
    s.capture([0, 3.2, -5.5], [0, 2.7, 0], "warmup.jpg")
    time.sleep(2)
    s.capture([0, 3.2, -5.5], [0, 2.7, 0], "faces.jpg")
    s.capture([5.5, 3.3, -3.5], [1.5, 2.9, 0], "side.jpg")
    s.luau(CLEAN)
    s.luau('local L = game:GetService("Lighting") local o = L:GetAttribute("Old") L.ClockTime = o.X L.Brightness = o.Y return "ok"')
finally:
    s.close()
print("XONG: faces.jpg")
