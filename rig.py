# rig.py: nhan vat co khop (kich thuoc R6) va cac dang co ban
from faces import VECTOR_FACE_LUA

FACES = """{happy = 95813650673356, neutral = 91826113295440, scared = 88597526370097,
    sad = 95684674761691, angry = 87535041486334, creepy = 77069838370219}"""

BUILD = VECTOR_FACE_LUA + """
for _, n in ipairs({"ITT_Cast", "ITT_R6", "ITT_Rig"}) do
    local o = workspace:FindFirstChild(n) if o then o:Destroy() end
end
local rgb, V, CF = Color3.fromRGB, Vector3.new, CFrame.new
local folder = Instance.new("Folder") folder.Name = "ITT_Rig" folder.Parent = workspace
local Insert = game:GetService("InsertService")
local tex = {}
for mood, id in pairs(""" + FACES + """) do
    local res = Insert:LoadAsset(id)
    tex[mood] = res:FindFirstChildWhichIsA("Decal", true).Texture
    res:Destroy()
end
local R = CF(0, 0, 0, -1, 0, 0, 0, 0, 1, 0, 1, 0)
local skin = rgb(225, 185, 145)

local function build(name, x, shirt, pants, hairId)
    local m = Instance.new("Model") m.Name = name m.Parent = folder
    local function part(n, size, color, shape)
        local p = Instance.new("Part")
        if shape then p.Shape = shape end
        p.Name = n p.Size = size p.Color = color p.Material = Enum.Material.SmoothPlastic
        p.CanCollide = false p.Parent = m
        return p
    end
    local function joint(n, p0, p1, c0, c1)
        local j = Instance.new("Motor6D") j.Name = n j.C0 = c0 j.C1 = c1
        j.Part0 = p0 j.Part1 = p1 j.Parent = p0
    end
    local root = part("HumanoidRootPart", V(2, 2, 1), shirt)
    root.Transparency = 1 root.Anchored = true root.CFrame = CF(x, 3, 0)
    local torso = part("Torso", V(2, 2, 1), shirt)
    joint("RootJoint", root, torso, R, R)
    local head = part("Head", V(2, 1, 1), skin)
    local mesh = Instance.new("SpecialMesh") mesh.MeshType = Enum.MeshType.Head
    mesh.Scale = V(1.25, 1.25, 1.25) mesh.Parent = head
    joint("Neck", torso, head, R + V(0, 1, 0), R + V(0, -0.5, 0))
    local d = Instance.new("Decal") d.Name = "Face" d.Texture = tex.neutral d.Parent = head
    for mood, t in pairs(tex) do head:SetAttribute(mood, t) end
    buildVectorFace(m, skin)
    setVectorFace(m, "neutral")
    local res = Insert:LoadAsset(hairId)
    local hair = res:FindFirstChildWhichIsA("Accessory").Handle
    local at = hair:FindFirstChildWhichIsA("Attachment")
    hair.Name = "Hair" hair.Anchored = false hair.CanCollide = false hair.Parent = m
    joint("HairJoint", head, hair, CF(0, 0.6, 0), at and at.CFrame or CF())
    res:Destroy()
    for _, s in ipairs({1, -1}) do
        local side = s == 1 and "Right" or "Left"
        local Q = CF(0, 0, 0, 0, 0, s, 0, 1, 0, -s, 0, 0)
        local arm = part(side .. " Arm", V(1, 1, 1), shirt)
        joint(side .. " Shoulder", torso, arm, Q + V(s, 0.5, 0), Q + V(-s * 0.5, 0, 0))
        local fore = part(side .. " Forearm", V(0.97, 1, 0.97), skin)
        joint(side .. " Elbow", arm, fore, CF(0, -0.5, 0), CF(0, 0.5, 0))
        local round = part(side .. " ElbowRound", V(0.96, 0.97, 0.97), shirt, Enum.PartType.Cylinder)
        joint(side .. " ElbowRoundJoint", arm, round, CF(0, -0.5, 0), CF())
        local cuff = part(side .. " Cuff", V(0.98, 0.45, 0.98), shirt)
        joint(side .. " CuffJoint", fore, cuff, CF(0, 0.275, 0), CF())
        local leg = part(side .. " Leg", V(1, 1, 1), pants)
        joint(side .. " Hip", torso, leg, Q + V(s, -1, 0), Q + V(s * 0.5, 0.5, 0))
        local shin = part(side .. " Shin", V(0.98, 1, 0.98), pants)
        joint(side .. " Knee", leg, shin, CF(0, -0.5, 0), CF(0, 0.5, 0))
        local knee = part(side .. " KneeRound", V(0.96, 0.97, 0.97), pants, Enum.PartType.Cylinder)
        joint(side .. " KneeRoundJoint", leg, knee, CF(0, -0.5, 0), CF())
    end
end

build("Hero", 10, rgb(215, 40, 40), rgb(35, 60, 130), 376548738)
build("Friend", 5.5, rgb(250, 190, 20), rgb(45, 45, 55), 63690008)
build("Double", 200, rgb(215, 40, 40), rgb(35, 60, 130), 376548738)
game:GetService("ContentProvider"):PreloadAsync({folder})
return "rig ok"
"""

# Goc tinh bang do. Tay: (dua toi, dang ra, gap khuyu, xoay cang tay vao trong)
# Dang: (mat, tay phai, tay trai, nghieng nguoi, ha nguoi, dui, goi, (cui dau, quay dau))
REST = (0, 5, 8, 0)
POSES = {
    "idle":    ("neutral", REST, REST, 0, 0, 0, 0, (0, 0)),
    "point":   ("happy", (90, 8, 0, 0), REST, 0, 0, 0, 0, (0, 8)),
    "shrug":   ("neutral", (10, 22, 85, -45), (10, 22, 85, -45), 0, 0, 0, 0, (4, 0)),
    "startle": ("scared", (40, 40, 70, 0), (40, 40, 70, 0), 10, 0, 0, 0, (8, 0)),
    "sad":     ("sad", (6, 3, 6, 0), (6, 3, 6, 0), -10, 0, 0, 0, (-22, 0)),
    "pickup":  ("neutral", (70, 6, 15, 0), (55, 8, 25, 0), -40, -0.65, 50, 95, (20, 0)),
    "think":   ("neutral", (80, -10, 70, 60), REST, 0, 0, 0, 0, (-4, -8)),
    "cheer":   ("happy", (0, 125, 10, 0), (0, 125, 10, 0), 4, 0, 0, 0, (10, 0)),
}

POSE = VECTOR_FACE_LUA + """
local m = workspace.ITT_Rig["%s"]
local CF, rad = CFrame.new, math.rad
local function E(x, y, z) return CFrame.fromEulerAnglesYXZ(rad(x), rad(y), rad(z)) end
local R = CF(0, 0, 0, -1, 0, 0, 0, 0, 1, 0, 1, 0)
local torso = m.Torso
local lean, drop, thigh, knee = %f, %f, %f, %f
m.HumanoidRootPart.RootJoint.C0 = CF(0, drop - 1, 0) * E(lean, 0, 0) * CF(0, 1, 0) * R
torso.Neck.C0 = CF(0, 1, 0) * E(%f, %f, 0) * R
local arms = {Right = {%f, %f, %f, %f}, Left = {%f, %f, %f, %f}}
for _, s in ipairs({1, -1}) do
    local n = s == 1 and "Right" or "Left"
    local a = arms[n]
    local Q = CF(0, 0, 0, 0, 0, s, 0, 1, 0, -s, 0, 0)
    torso[n .. " Shoulder"].C0 = CF(s * 1.5, 0.5, 0) * E(a[1], 0, s * a[2]) * CF(-s * 0.5, 0, 0) * Q
    m[n .. " Arm"][n .. " Elbow"].C0 = CF(0, -0.5, 0) * E(a[3], s * a[4], 0)
    torso[n .. " Hip"].C0 = CF(s, -1, 0) * E(thigh - lean, 0, 0) * Q
    m[n .. " Leg"][n .. " Knee"].C0 = CF(0, -0.5, 0) * E(-knee, 0, 0)
end
local mood = "%s"
local attr = m.Head:GetAttribute(mood)
if attr then m.Head.Face.Texture = attr end
setVectorFace(m, mood)
return "ok"
"""

def pose(name, key):
    mood, right, left, lean, drop, thigh, knee, head = POSES[key]
    return POSE % (name, lean, drop, thigh, knee, *head, *right, *left, mood)

