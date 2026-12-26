from studio import Studio

RIG = """
for _, n in ipairs({"ITT_Cast", "ITT_Town", "ITT_Rig"}) do
    local o = workspace:FindFirstChild(n) if o then o:Destroy() end
end
local cc = game:GetService("Lighting"):FindFirstChild("ITT_CC") if cc then cc.Enabled = false end
local rig = Instance.new("Folder") rig.Name = "ITT_Rig" rig.Parent = workspace
local rgb, V, CF = Color3.fromRGB, Vector3.new, CFrame.new
local rad = math.rad
local function A(x, z) return CFrame.Angles(rad(x), 0, rad(z or 0)) end
local skin, dark, white = rgb(245, 205, 160), rgb(30, 25, 25), rgb(250, 250, 250)

local function part(size, cf, color, shape)
    local p = Instance.new("Part")
    if shape then p.Shape = shape end
    p.Anchored = true p.CanCollide = false p.Size = size p.CFrame = cf
    p.Color = color p.Material = Enum.Material.SmoothPlastic p.Parent = rig
    return p
end

local function limb(joint, up, low, width, c1, c2)
    local upper = joint * A(up[1], up[2])
    part(V(width, 1, 1), upper * CF(0, -0.5, 0), c1)
    local elbow = upper * CF(0, -1, 0)
    local turn = math.abs(low[2]) > math.abs(low[1]) and 90 or 0
    part(V(width - 0.01, 0.99, 0.99), elbow * CFrame.Angles(0, rad(turn), 0), c1, Enum.PartType.Cylinder)
    part(V(width, 1, 1), elbow * A(low[1], low[2]) * CF(0, -0.5, 0), c2)
end

local function face(h, mood)
    local function f(w, hgt, x, y, z, color, deg, shape)
        return part(V(w, hgt, 0.06), h * CF(x, y, z or -0.61) * A(0, deg), color, shape)
    end
    local function curve(bend, y0)
        for i = -3, 3 do
            f(0.095, 0.06, i * 0.073, y0 + bend * (i / 3) ^ 2, nil, dark, math.deg(math.atan(bend * i / 9 / 0.073 * 2)))
        end
    end
    local wide = mood == "scared" or mood == "creepy"
    for _, s in ipairs({1, -1}) do
        if wide then
            f(0.26, 0.3, s * 0.23, 0.08, -0.6, white)
            f(0.08, 0.1, s * 0.23, 0.08, -0.64, dark)
        else
            f(0.13, 0.22, s * 0.22, 0.08, nil, dark)
        end
        if mood == "angry" then f(0.26, 0.07, s * 0.23, 0.29, -0.63, dark, 22 * s) end
        if mood == "sad" or mood == "scared" then f(0.24, 0.06, s * 0.23, 0.3, -0.63, dark, -20 * s) end
    end
    if mood == "happy" then curve(0.11, -0.31)
    elseif mood == "neutral" then f(0.4, 0.07, 0, -0.25, nil, dark)
    elseif mood == "sad" or mood == "angry" then curve(-0.1, -0.22)
    elseif mood == "scared" then
        part(V(0.06, 0.26, 0.26), h * CF(0, -0.28, -0.6) * CFrame.Angles(0, rad(90), 0), dark, Enum.PartType.Cylinder)
    else
        f(0.56, 0.2, 0, -0.27, -0.6, dark)
        f(0.5, 0.07, 0, -0.22, -0.63, white)
        for _, s in ipairs({1, -1}) do f(0.14, 0.06, s * 0.31, -0.17, -0.6, dark, 40 * s) end
    end
end

local function character(x, mood, shirt, pose)
    local thigh, knee = pose.thigh or {0, 0}, pose.knee or {0, 0}
    local reach = 0
    for i = 1, 2 do reach = math.max(reach, math.cos(rad(thigh[i])) + math.cos(rad(thigh[i] - knee[i]))) end
    local root = CF(x, reach - 2, 0)
    part(V(2, 2, 1), root * CF(0, 3, 0), shirt)
    for i, s in ipairs({1, -1}) do
        local arm = (pose.arm or {})[i] or {0, 6, 12, 0}
        limb(root * CF(s * 1.5, 3.5, 0), {arm[1], s * arm[2]}, {arm[3], s * arm[4]}, 1, shirt, skin)
        limb(root * CF(s * 0.5, 2, 0), {thigh[i], 0}, {-knee[i], 0}, 0.98, rgb(40, 60, 110), rgb(40, 60, 110))
    end
    local neck = root * CF(0, 4.1, 0) * A(0, pose.tilt or 0)
    local h = neck * CF(0, 0.52, 0)
    local head = part(V(2, 1, 1), h, skin)
    local m = Instance.new("SpecialMesh") m.MeshType = Enum.MeshType.Head m.Scale = V(1.25, 1.25, 1.25) m.Parent = head
    face(h, mood)
    local hair = rgb(55, 36, 28)
    part(V(1.3, 0.26, 1.26), h * CF(0, 0.65, 0.04), hair)
    part(V(1.3, 0.95, 0.24), h * CF(0, 0.22, 0.58), hair)
    for _, s in ipairs({1, -1}) do part(V(0.14, 0.6, 0.8), h * CF(s * 0.63, 0.29, 0.16), hair) end
    part(V(0.62, 0.22, 0.14), h * CF(-0.3, 0.53, -0.6) * A(0, 12), hair)
    part(V(0.62, 0.22, 0.14), h * CF(0.33, 0.53, -0.59) * A(0, -12), hair)
end

character(10, "happy", rgb(200, 50, 50), {arm = {{0, 100, 0, 70}}})
character(6, "neutral", rgb(240, 190, 40), {})
character(2, "scared", rgb(60, 130, 200), {arm = {{45, 12, 100, 0}, {45, 12, 100, 0}}, thigh = {30, 30}, knee = {55, 55}})
character(-2, "sad", rgb(110, 110, 120), {arm = {{8, 3, 8, 0}, {8, 3, 8, 0}}, tilt = 8})
character(-6, "angry", rgb(70, 140, 80), {arm = {{-10, 22, 85, 0}, {-10, 22, 85, 0}}})
character(-10, "creepy", rgb(130, 70, 150), {arm = {{-30, 6, 30, 0}, {35, 6, 45, 0}}, thigh = {30, -25}, knee = {10, 45}, tilt = 18})
workspace.CurrentCamera.FieldOfView = 70
return "ok"
"""

s = Studio()
try:
    s.luau(RIG)
    s.capture([0, 4.5, -10], [0, 3, 0], "warmup.jpg")
    s.capture([0, 4.5, -10], [0, 3, 0], "rig.jpg")
finally:
    s.close()
print("XONG: rig.jpg")
