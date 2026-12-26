import subprocess, time
from studio import Studio

BUILD = """
for _, n in ipairs({"ITT_Cast", "ITT_R6"}) do
    local o = workspace:FindFirstChild(n) if o then o:Destroy() end
end
local rgb, V, CF = Color3.fromRGB, Vector3.new, CFrame.new
local skin, red, blue = rgb(245, 205, 160), rgb(215, 40, 40), rgb(35, 60, 130)
local m = Instance.new("Model") m.Name = "ITT_R6" m.Parent = workspace
local function part(name, size, color, shape)
    local p = Instance.new("Part")
    if shape then p.Shape = shape end
    p.Name = name p.Size = size p.Color = color p.Material = Enum.Material.SmoothPlastic
    p.CanCollide = false p.Parent = m
    return p
end
local function joint(name, p0, p1, c0, c1)
    local j = Instance.new("Motor6D") j.Name = name j.C0 = c0 j.C1 = c1
    j.Part0 = p0 j.Part1 = p1 j.Parent = p0
end
local root = part("HumanoidRootPart", V(2, 2, 1), red)
root.Transparency = 1 root.Anchored = true root.CFrame = CF(10, 3, 0)
local torso = part("Torso", V(2, 2, 1), red)
local R = CF(0, 0, 0, -1, 0, 0, 0, 0, 1, 0, 1, 0)
joint("RootJoint", root, torso, R, R)
local head = part("Head", V(2, 1, 1), skin)
local mesh = Instance.new("SpecialMesh") mesh.MeshType = Enum.MeshType.Head mesh.Scale = V(1.25, 1.25, 1.25) mesh.Parent = head
joint("Neck", torso, head, R + V(0, 1, 0), R + V(0, -0.5, 0))
local res = game:GetService("InsertService"):LoadAsset(95813650673356)
local d = Instance.new("Decal") d.Texture = res:FindFirstChildWhichIsA("Decal", true).Texture d.Parent = head
res:Destroy()
local hres = game:GetService("InsertService"):LoadAsset(376548738)
local hair = hres:FindFirstChildWhichIsA("Accessory").Handle
local at = hair:FindFirstChildWhichIsA("Attachment")
hair.Name = "Hair" hair.Anchored = false hair.CanCollide = false hair.Parent = m
joint("HairJoint", head, hair, CF(0, 0.6, 0), at and at.CFrame or CF())
hres:Destroy()
for _, s in ipairs({1, -1}) do
    local side = s == 1 and "Right" or "Left"
    local Q = CF(0, 0, 0, 0, 0, s, 0, 1, 0, -s, 0, 0)
    local arm = part(side .. " Arm", V(1, 1, 1), red)
    joint(side .. " Shoulder", torso, arm, Q + V(s, 0.5, 0), Q + V(-s * 0.5, 0, 0))
    local fore = part(side .. " Forearm", V(0.98, 1, 0.98), skin)
    joint(side .. " Elbow", arm, fore, CF(0, -0.5, 0), CF(0, 0.5, 0))
    local ej = part(side .. " ElbowRound", V(0.96, 0.97, 0.97), red, Enum.PartType.Cylinder)
    joint(side .. " ElbowRoundJoint", arm, ej, CF(0, -0.5, 0), CF())
    local leg = part(side .. " Leg", V(1, 1, 1), blue)
    joint(side .. " Hip", torso, leg, Q + V(s, -1, 0), Q + V(s * 0.5, 0.5, 0))
    local shin = part(side .. " Shin", V(0.98, 1, 0.98), blue)
    joint(side .. " Knee", leg, shin, CF(0, -0.5, 0), CF(0, 0.5, 0))
    local kj = part(side .. " KneeRound", V(0.96, 0.97, 0.97), blue, Enum.PartType.Cylinder)
    joint(side .. " KneeRoundJoint", leg, kj, CF(0, -0.5, 0), CF())
end
local ac = Instance.new("AnimationController") ac.Parent = m
local an = Instance.new("Animator") an.Parent = ac
local a = Instance.new("Animation") a.AnimationId = "rbxassetid://128777973"
local tr = an:LoadAnimation(a)
tr:Play(0) tr:AdjustSpeed(0)
for i = 1, 50 do if tr.Length > 0 then break end task.wait(0.1) end
return "dai=" .. tr.Length
"""

# (phan tram animation vay, khuyu gap ngang, khuyu gap toi, goi gap)
POSES = [(.2, 30, 0, 0), (.4, 60, 0, 0), (.6, 30, 0, 0), (.8, 60, 0, 0),
         (None, 0, 0, 0), (None, 0, 40, 30), (None, 0, 75, 60), (None, 0, 110, 90)]

FRAME = """
local m = workspace.ITT_R6
local an = m.AnimationController.Animator
local tr = an:GetPlayingAnimationTracks()[1]
local frac, side, front, knee = %f, %f, %f, %f
if tr then
    tr:AdjustWeight(frac < 0 and 0.001 or 1, 0)
    tr.TimePosition = tr.Length * math.max(frac, 0)
    an:StepAnimations(0)
end
local rad = math.rad
for _, s in ipairs({1, -1}) do
    local n = s == 1 and "Right" or "Left"
    local lift = s == 1 and side or 0
    m[n .. " Arm"][n .. " Elbow"].C0 =
        CFrame.new(0, -0.5, 0) * CFrame.Angles(rad(front), 0, rad(lift))
    m[n .. " Arm"][n .. " ElbowRoundJoint"].C0 =
        CFrame.new(0, -0.5, 0) * CFrame.Angles(0, rad(lift ~= 0 and 90 or 0), 0)
    m[n .. " Leg"][n .. " Knee"].C0 = CFrame.new(0, -0.5, 0) * CFrame.Angles(rad(-knee), 0, 0)
end
return "ok"
"""

s = Studio()
try:
    print(s.luau(BUILD)[0]["text"])
    s.capture([10, 4.5, -10], [10, 3, 0], "g_warm.jpg")
    time.sleep(3)
    for i, (frac, side, front, knee) in enumerate(POSES):
        s.luau(FRAME % (-1 if frac is None else frac, side, front, knee))
        cam = [10, 4.5, -10] if frac is not None else [3, 4.5, -7]
        s.capture(cam, [10, 3, 0], "g_%d.jpg" % i)
finally:
    s.close()

subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", "g_%d.jpg",
    "-vf", "crop=trunc(ih*9/16):ih,scale=270:480,tile=4x2", "-frames:v", "1", "rig2.jpg"], check=True)
print("XONG")

