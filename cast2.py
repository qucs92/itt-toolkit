BUILD = """
for _, n in ipairs({"ITT_Test", "ITT_Cast", "ITT_Rig"}) do
    local o = workspace:FindFirstChild(n) if o then o:Destroy() end
end
local cast = Instance.new("Folder") cast.Name = "ITT_Cast" cast.Parent = workspace
local rgb, V, CF = Color3.fromRGB, Vector3.new, CFrame.new
local IDS = {happy = 95813650673356, neutral = 91826113295440, scared = 88597526370097,
    sad = 95684674761691, angry = 87535041486334, creepy = 77069838370219}
local tex = {}
for mood, id in pairs(IDS) do
    local res = game:GetService("InsertService"):LoadAsset(id)
    tex[mood] = res:FindFirstChildWhichIsA("Decal", true).Texture
    res:Destroy()
end
local skin = rgb(245, 205, 160)

local HAIR_IDS = {Hero = 376548738, Friend = 63690008}
local hairLog = {}
local function part(m, name, size, color, shape)
    local p = Instance.new("Part")
    if shape then p.Shape = shape end
    p.Name = name p.Anchored = true p.CanCollide = false p.Size = size
    p.Color = color p.Material = Enum.Material.SmoothPlastic p.Parent = m
    return p
end

local function character(name, shirt, pants, hair)
    local m = Instance.new("Model") m.Name = name m.Parent = cast
    local function body(n, size, color, rel)
        part(m, n, size, color):SetAttribute("Rel", rel)
    end
    body("Torso", V(2, 2, 1), shirt, CF(0, 3, 0))
    for _, s in ipairs({1, -1}) do
        local side = s == 1 and "R" or "L"
        body("Leg" .. side, V(0.98, 2, 1), pants, CF(s * 0.5, 1, 0))
        part(m, "Arm" .. side .. "U", V(1, 1, 1), shirt)
        part(m, "Arm" .. side .. "J", V(0.99, 0.99, 0.99), shirt, Enum.PartType.Cylinder)
        part(m, "Arm" .. side .. "L", V(1, 1, 1), skin)
        m["Arm" .. side .. "J"].Transparency = 1
        for i = 1, 6 do part(m, "Arm" .. side .. "F" .. i, V(0.99, 0.35, 0.98), shirt) end
    end
    local function top(p, rel) p:SetAttribute("Neck", CF(0, 0.52, 0) * rel) end
    local head = part(m, "Head", V(2, 1, 1), skin)
    top(head, CF())
    local mesh = Instance.new("SpecialMesh")
    mesh.MeshType = Enum.MeshType.Head mesh.Scale = V(1.25, 1.25, 1.25) mesh.Parent = head
    local d = Instance.new("Decal") d.Name = "Face" d.Face = Enum.NormalId.Front d.Texture = tex.happy d.Parent = head
    for mood, t in pairs(tex) do head:SetAttribute(mood, t) end
    -- FIX35: toc Accessory, thu toc chinh truoc, loi thi dung Pal Hair
    for _, id in ipairs({HAIR_IDS[name], 63690008}) do
        local ok, res = pcall(function() return game:GetService("InsertService"):LoadAsset(id) end)
        local acc = ok and res:FindFirstChildWhichIsA("Accessory")
        local h = acc and acc:FindFirstChild("Handle")
        if h then
            local at = h:FindFirstChildWhichIsA("Attachment")
            h.Name = "Hair" h.Anchored = true h.CanCollide = false h.Parent = m
            top(h, CF(0, 0.6, 0) * (at and at.CFrame:Inverse() or CF()))
            res:Destroy()
            table.insert(hairLog, name .. "=" .. id)
            break
        end
        if ok then res:Destroy() end
        table.insert(hairLog, name .. " loi " .. id)
    end
end

character("Hero", rgb(215, 40, 40), rgb(35, 60, 130), rgb(95, 55, 30))
character("Friend", rgb(250, 190, 20), rgb(45, 45, 55), rgb(62, 50, 72))
local L = game:GetService("Lighting")
local e = L:FindFirstChild("ITT_Day") or Instance.new("ColorCorrectionEffect")
e.Name = "ITT_Day" e.Saturation = 0.22 e.Contrast = 0.12 e.TintColor = rgb(255, 246, 236) e.Parent = L
workspace.CurrentCamera.FieldOfView = 70
local list, done = {}, {}
for mood, t in pairs(tex) do
    local d = Instance.new("Decal") d.Name = mood d.Texture = t table.insert(list, d)
end
game:GetService("ContentProvider"):PreloadAsync(list, function(_, status) table.insert(done, status.Name) end)
for _, d in ipairs(list) do d:Destroy() end
game:GetService("ContentProvider"):PreloadAsync({cast})
return "nap mat: " .. table.concat(done, ",") .. " | toc: " .. table.concat(hairLog, ", ")
"""
