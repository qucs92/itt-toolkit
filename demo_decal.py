import time
from studio import Studio

CODE = """
for _, n in ipairs({"ITT_Cast", "ITT_Town", "ITT_Rig"}) do
    local o = workspace:FindFirstChild(n) if o then o:Destroy() end
end
local ID = 82829932208200
local tex, how
local ok, res = pcall(function() return game:GetService("InsertService"):LoadAsset(ID) end)
if ok then
    local d = res:FindFirstChildWhichIsA("Decal", true)
    if d then tex, how = d.Texture, "InsertService" end
    res:Destroy()
end
if not tex then
    local ok2, list = pcall(function() return game:GetObjects("rbxassetid://" .. ID) end)
    if ok2 and list[1] and list[1]:IsA("Decal") then tex, how = list[1].Texture, "GetObjects" end
end
if not tex then tex, how = "rbxthumb://type=Asset&id=" .. ID .. "&w=420&h=420", "thumbnail" end

local rig = Instance.new("Folder") rig.Name = "ITT_Rig" rig.Parent = workspace
local rgb, V, CF = Color3.fromRGB, Vector3.new, CFrame.new
local function part(size, cf, color)
    local p = Instance.new("Part") p.Anchored = true p.Size = size p.CFrame = cf
    p.Color = color p.Material = Enum.Material.SmoothPlastic p.Parent = rig
    return p
end
local skin, hair = rgb(245, 205, 160), rgb(55, 36, 28)
part(V(2, 2, 1), CF(0, 3, 0), rgb(200, 45, 45))
for _, s in ipairs({1, -1}) do
    part(V(0.98, 2, 1), CF(s * 0.5, 1, 0), rgb(40, 60, 110))
    part(V(1, 2, 1), CF(s * 1.5, 3, 0), skin)
end
local head = CF(0, 4.62, 0)
local h = part(V(2, 1, 1), head, skin)
local m = Instance.new("SpecialMesh") m.MeshType = Enum.MeshType.Head m.Scale = V(1.25, 1.25, 1.25) m.Parent = h
local face = Instance.new("Decal") face.Face = Enum.NormalId.Front face.Texture = tex face.Parent = h
part(V(1.3, 0.26, 1.26), head * CF(0, 0.65, 0.04), hair)
part(V(1.3, 0.95, 0.24), head * CF(0, 0.22, 0.58), hair)
for _, s in ipairs({1, -1}) do part(V(0.14, 0.6, 0.8), head * CF(s * 0.63, 0.29, 0.16), hair) end
workspace.CurrentCamera.FieldOfView = 70
return how .. " | " .. tex
"""

s = Studio()
try:
    print("Ket qua:", s.luau(CODE))
    s.capture([0, 4.6, -4], [0, 4.2, 0], "warmup.jpg")
    time.sleep(4)
    s.capture([0, 4.6, -4], [0, 4.2, 0], "head_front.jpg")
    s.capture([3, 4.8, -3], [0, 4.3, 0], "head_side.jpg")
finally:
    s.close()
print("XONG")
