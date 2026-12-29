# faces.py: bieu cam vector (FacePlate + SurfaceGui) cho nhan vat R6.
# Tham khao va chuyen the ky thuat FacePlate + VectorFaceGui tu:
#   https://github.com/KONG210/roblox-story-shorts
#   (scripts/studio_r6_face_outline.luau, scripts/cutscene_director_template.luau)
#
# MIT License
# Copyright (c) 2026 KONG210
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# Khong lip sync (theo luat AGENTS.md).
# Ho tro 5 bieu cam chinh: happy (vui), scared (so), shocked (sung),
# angry (gian), sad (buon); cung neutral va creepy de tuong thich kich ban cu.

MOODS = ("happy", "scared", "shocked", "angry", "sad", "neutral", "creepy")

# Ham Luau dung de tao FacePlate + VectorFaceGui va doi bieu cam.
VECTOR_FACE_LUA = r"""
local function mkUI(parent, name, pos, size, color, rot, radiusScale, visible, zIndex)
    local f = Instance.new("Frame")
    f.Name = name
    f.AnchorPoint = Vector2.new(0.5, 0.5)
    f.Position = pos
    f.Size = size
    f.BackgroundColor3 = color
    f.BorderSizePixel = 0
    f.Rotation = rot or 0
    f.Visible = (visible == nil) and true or visible
    f.ZIndex = zIndex or 1
    f.Parent = parent
    if radiusScale then
        local c = Instance.new("UICorner")
        c.CornerRadius = UDim.new(radiusScale, 0)
        c.Parent = f
    end
    return f
end

local function mkStroke(parent, thickness, color)
    local st = Instance.new("UIStroke")
    st.Thickness = thickness
    st.Color = color or Color3.fromRGB(22, 18, 26)
    st.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
    st.Parent = parent
    return st
end

local function buildVectorFace(model, skinColor)
    local head = model:FindFirstChild("Head")
    if not head then return end
    local old = head:FindFirstChild("FacePlate")
    if old then old:Destroy() end
    local legacy = head:FindFirstChild("Face")
    if legacy and legacy:IsA("Decal") then
        legacy.Transparency = 1
    end

    local skin = skinColor or head.Color
    local ink = Color3.fromRGB(22, 20, 28)
    local white = Color3.fromRGB(250, 250, 252)
    local blush = Color3.fromRGB(235, 134, 120)
    local blue = Color3.fromRGB(98, 206, 255)
    local mouthDark = Color3.fromRGB(48, 24, 30)
    local tonguePink = Color3.fromRGB(228, 102, 118)

    local fp = Instance.new("Part")
    fp.Name = "FacePlate"
    fp.Size = Vector3.new(1.06, 0.94, 0.03)
    fp.Transparency = 1
    fp.Anchored = false
    fp.CanCollide = false
    fp.Massless = true
    fp.CFrame = head.CFrame * CFrame.new(0, -0.02, -0.635)
    fp.Parent = head
    local wc = Instance.new("WeldConstraint")
    wc.Part0, wc.Part1 = head, fp
    wc.Parent = fp

    local sg = Instance.new("SurfaceGui")
    sg.Name = "VectorFaceGui"
    sg.Face = Enum.NormalId.Front
    sg.SizingMode = Enum.SurfaceGuiSizingMode.FixedSize
    sg.CanvasSize = Vector2.new(256, 256)
    sg.LightInfluence = 0.55
    sg.Brightness = 1.0
    sg.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
    sg.Parent = fp

    -- Ma hong
    mkUI(sg, "CheekL", UDim2.fromScale(0.20, 0.61), UDim2.fromScale(0.18, 0.08), blush, 0, 0.5, true, 1)
    mkUI(sg, "CheekR", UDim2.fromScale(0.80, 0.61), UDim2.fromScale(0.18, 0.08), blush, 0, 0.5, true, 1)

    -- Long trang (bat khi so / sung / gian)
    local scL = mkUI(sg, "ScleraL", UDim2.fromScale(0.31, 0.46), UDim2.fromScale(0.22, 0.28), white, 0, 0.5, false, 2)
    mkStroke(scL, 6, ink)
    local scR = mkUI(sg, "ScleraR", UDim2.fromScale(0.69, 0.46), UDim2.fromScale(0.22, 0.28), white, 0, 0.5, false, 2)
    mkStroke(scR, 6, ink)

    -- Con nguoi / mat
    mkUI(sg, "EyeL", UDim2.fromScale(0.31, 0.46), UDim2.fromScale(0.13, 0.22), ink, 0, 0.5, true, 3)
    mkUI(sg, "EyeR", UDim2.fromScale(0.69, 0.46), UDim2.fromScale(0.13, 0.22), ink, 0, 0.5, true, 3)

    -- Cham sang trong mat
    mkUI(sg, "SparkL", UDim2.fromScale(0.33, 0.40), UDim2.fromScale(0.05, 0.06), white, 0, 0.5, true, 4)
    mkUI(sg, "SparkR", UDim2.fromScale(0.71, 0.40), UDim2.fromScale(0.05, 0.06), white, 0, 0.5, true, 4)

    -- Mi mat (che tao anh mat gian / buon / ron)
    mkUI(sg, "LidL", UDim2.fromScale(0.31, 0.34), UDim2.fromScale(0.24, 0.10), skin, 0, 0.1, false, 5)
    mkUI(sg, "LidR", UDim2.fromScale(0.69, 0.34), UDim2.fromScale(0.24, 0.10), skin, 0, 0.1, false, 5)

    -- Long may
    mkUI(sg, "BrowL", UDim2.fromScale(0.30, 0.27), UDim2.fromScale(0.24, 0.068), ink, 0, 0.5, true, 6)
    mkUI(sg, "BrowR", UDim2.fromScale(0.70, 0.27), UDim2.fromScale(0.24, 0.068), ink, 0, 0.5, true, 6)

    -- Nep nhan gian giua 2 long may
    mkUI(sg, "AngryLine1", UDim2.fromScale(0.46, 0.29), UDim2.fromScale(0.025, 0.08), ink, 18, 0.5, false, 6)
    mkUI(sg, "AngryLine2", UDim2.fromScale(0.54, 0.29), UDim2.fromScale(0.025, 0.08), ink, -18, 0.5, false, 6)

    -- Mieng 1: net ngang binh thuong
    mkUI(sg, "MouthBar", UDim2.fromScale(0.50, 0.74), UDim2.fromScale(0.22, 0.055), ink, 0, 0.5, true, 6)

    -- Mieng 2: cuoi cong chu U (cat nua duoi hinh tron)
    local smileClip = Instance.new("Frame")
    smileClip.Name = "SmileClip"
    smileClip.AnchorPoint = Vector2.new(0.5, 0.5)
    smileClip.Position = UDim2.fromScale(0.50, 0.73)
    smileClip.Size = UDim2.fromScale(0.40, 0.18)
    smileClip.BackgroundTransparency = 1
    smileClip.ClipsDescendants = true
    smileClip.Visible = false
    smileClip.ZIndex = 6
    smileClip.Parent = sg
    local smileIn = mkUI(smileClip, "Inner", UDim2.fromScale(0.50, 0.02), UDim2.fromScale(0.92, 1.85), mouthDark, 0, 0.5, true, 6)
    smileIn.ClipsDescendants = true
    mkStroke(smileIn, 7, ink)
    mkUI(smileIn, "Teeth", UDim2.fromScale(0.50, 0.57), UDim2.fromScale(0.95, 0.16), white, 0, 0.1, true, 7)
    mkUI(smileIn, "Tongue", UDim2.fromScale(0.50, 0.90), UDim2.fromScale(0.56, 0.34), tonguePink, 0, 0.5, true, 7)

    -- Mieng 3: xeu buon cong nguoc (cat nua tren vien tron)
    local frownClip = Instance.new("Frame")
    frownClip.Name = "FrownClip"
    frownClip.AnchorPoint = Vector2.new(0.5, 0.5)
    frownClip.Position = UDim2.fromScale(0.50, 0.77)
    frownClip.Size = UDim2.fromScale(0.32, 0.14)
    frownClip.BackgroundTransparency = 1
    frownClip.ClipsDescendants = true
    frownClip.Visible = false
    frownClip.ZIndex = 6
    frownClip.Parent = sg
    local frownArc = mkUI(frownClip, "Arc", UDim2.fromScale(0.50, 1.05), UDim2.fromScale(0.84, 1.55), Color3.new(1, 1, 1), 0, 0.5, true, 6)
    frownArc.BackgroundTransparency = 1
    mkStroke(frownArc, 10, ink)

    -- Mieng 4: mo chu O / so / nghien rang gian
    local mo = mkUI(sg, "MouthOpen", UDim2.fromScale(0.50, 0.75), UDim2.fromScale(0.20, 0.16), mouthDark, 0, 0.5, false, 6)
    mo.ClipsDescendants = true
    mkStroke(mo, 7, ink)
    mkUI(mo, "TeethTop", UDim2.fromScale(0.50, 0.18), UDim2.fromScale(0.95, 0.32), white, 0, 0.1, false, 7)
    mkUI(mo, "TeethBot", UDim2.fromScale(0.50, 0.84), UDim2.fromScale(0.95, 0.30), white, 0, 0.1, false, 7)
    mkUI(mo, "GrinMid", UDim2.fromScale(0.50, 0.50), UDim2.fromScale(0.96, 0.08), ink, 0, 0.0, false, 8)
    mkUI(mo, "GrinV1", UDim2.fromScale(0.30, 0.50), UDim2.fromScale(0.04, 1.0), ink, 0, 0.0, false, 8)
    mkUI(mo, "GrinV2", UDim2.fromScale(0.50, 0.50), UDim2.fromScale(0.04, 1.0), ink, 0, 0.0, false, 8)
    mkUI(mo, "GrinV3", UDim2.fromScale(0.70, 0.50), UDim2.fromScale(0.04, 1.0), ink, 0, 0.0, false, 8)

    -- Giot mo hoi va nuoc mat
    mkUI(sg, "SweatDrop", UDim2.fromScale(0.86, 0.24), UDim2.fromScale(0.085, 0.15), blue, 10, 0.5, false, 7)
    mkUI(sg, "TearL", UDim2.fromScale(0.28, 0.61), UDim2.fromScale(0.065, 0.13), blue, 0, 0.5, false, 7)
    mkUI(sg, "TearR", UDim2.fromScale(0.72, 0.61), UDim2.fromScale(0.065, 0.13), blue, 0, 0.5, false, 7)
end

local function setVectorFace(model, mood)
    local head = model and model:FindFirstChild("Head")
    local fp = head and head:FindFirstChild("FacePlate")
    local g = fp and fp:FindFirstChild("VectorFaceGui")
    if not g then return end

    local chL, chR = g.CheekL, g.CheekR
    local scL, scR = g.ScleraL, g.ScleraR
    local eL, eR = g.EyeL, g.EyeR
    local spL, spR = g.SparkL, g.SparkR
    local lidL, lidR = g.LidL, g.LidR
    local bL, bR = g.BrowL, g.BrowR
    local aL1, aL2 = g.AngryLine1, g.AngryLine2
    local mBar, smile, frown, mo = g.MouthBar, g.SmileClip, g.FrownClip, g.MouthOpen
    local sweat, tL, tR = g.SweatDrop, g.TearL, g.TearR
    local ink = Color3.fromRGB(22, 20, 28)

    -- Reset mac dinh
    chL.BackgroundTransparency, chR.BackgroundTransparency = 0.65, 0.65
    scL.Visible, scR.Visible = false, false
    eL.Visible, eR.Visible = true, true
    eL.BackgroundColor3, eR.BackgroundColor3 = ink, ink
    eL.Position, eR.Position = UDim2.fromScale(0.31, 0.46), UDim2.fromScale(0.69, 0.46)
    eL.Size, eR.Size = UDim2.fromScale(0.13, 0.22), UDim2.fromScale(0.13, 0.22)
    spL.Visible, spR.Visible = true, true
    spL.Position, spR.Position = UDim2.fromScale(0.33, 0.40), UDim2.fromScale(0.71, 0.40)
    spL.Size, spR.Size = UDim2.fromScale(0.05, 0.06), UDim2.fromScale(0.05, 0.06)
    lidL.Visible, lidR.Visible = false, false
    bL.Position, bR.Position = UDim2.fromScale(0.30, 0.27), UDim2.fromScale(0.70, 0.27)
    bL.Size, bR.Size = UDim2.fromScale(0.24, 0.068), UDim2.fromScale(0.24, 0.068)
    bL.Rotation, bR.Rotation = 0, 0
    aL1.Visible, aL2.Visible = false, false
    mBar.Visible, smile.Visible, frown.Visible, mo.Visible = false, false, false, false
    mo.TeethTop.Visible, mo.TeethBot.Visible = false, false
    mo.TeethTop.Size, mo.TeethBot.Size = UDim2.fromScale(0.95, 0.32), UDim2.fromScale(0.95, 0.30)
    mo.GrinMid.Visible, mo.GrinV1.Visible, mo.GrinV2.Visible, mo.GrinV3.Visible = false, false, false, false
    sweat.Visible, tL.Visible, tR.Visible = false, false, false

    if mood == "happy" then
        chL.BackgroundTransparency, chR.BackgroundTransparency = 0.28, 0.28
        eL.Size, eR.Size = UDim2.fromScale(0.14, 0.22), UDim2.fromScale(0.14, 0.22)
        spL.Size, spR.Size = UDim2.fromScale(0.062, 0.072), UDim2.fromScale(0.062, 0.072)
        bL.Position, bR.Position = UDim2.fromScale(0.30, 0.23), UDim2.fromScale(0.70, 0.23)
        bL.Rotation, bR.Rotation = -10, 10
        smile.Visible = true
        smile.Position, smile.Size = UDim2.fromScale(0.50, 0.74), UDim2.fromScale(0.42, 0.19)
        smile.Inner.Teeth.Visible = true
        smile.Inner.Tongue.Visible = true
    elseif mood == "scared" then
        chL.BackgroundTransparency, chR.BackgroundTransparency = 0.90, 0.90
        scL.Visible, scR.Visible = true, true
        scL.Size, scR.Size = UDim2.fromScale(0.22, 0.26), UDim2.fromScale(0.22, 0.26)
        eL.Size, eR.Size = UDim2.fromScale(0.10, 0.13), UDim2.fromScale(0.10, 0.13)
        eL.Position, eR.Position = UDim2.fromScale(0.31, 0.48), UDim2.fromScale(0.69, 0.48)
        spL.Position, spR.Position = UDim2.fromScale(0.32, 0.44), UDim2.fromScale(0.70, 0.44)
        spL.Size, spR.Size = UDim2.fromScale(0.036, 0.042), UDim2.fromScale(0.036, 0.042)
        bL.Position, bR.Position = UDim2.fromScale(0.29, 0.22), UDim2.fromScale(0.71, 0.22)
        bL.Rotation, bR.Rotation = -24, 24
        mo.Visible = true
        mo.Position, mo.Size = UDim2.fromScale(0.50, 0.76), UDim2.fromScale(0.34, 0.14)
        mo.UICorner.CornerRadius = UDim.new(0.38, 0)
        mo.TeethTop.Visible, mo.TeethBot.Visible = true, true
        mo.GrinV1.Visible, mo.GrinV2.Visible, mo.GrinV3.Visible = true, true, true
        sweat.Visible = true
    elseif mood == "shocked" then
        chL.BackgroundTransparency, chR.BackgroundTransparency = 0.95, 0.95
        scL.Visible, scR.Visible = true, true
        scL.Size, scR.Size = UDim2.fromScale(0.24, 0.30), UDim2.fromScale(0.24, 0.30)
        eL.Size, eR.Size = UDim2.fromScale(0.068, 0.082), UDim2.fromScale(0.068, 0.082)
        spL.Visible, spR.Visible = false, false
        bL.Position, bR.Position = UDim2.fromScale(0.29, 0.19), UDim2.fromScale(0.71, 0.19)
        bL.Rotation, bR.Rotation = -8, 8
        mo.Visible = true
        mo.Position, mo.Size = UDim2.fromScale(0.50, 0.77), UDim2.fromScale(0.16, 0.19)
        mo.UICorner.CornerRadius = UDim.new(0.5, 0)
        sweat.Visible = true
    elseif mood == "angry" then
        chL.BackgroundTransparency, chR.BackgroundTransparency = 0.85, 0.85
        eL.Size, eR.Size = UDim2.fromScale(0.14, 0.20), UDim2.fromScale(0.14, 0.20)
        eL.Position, eR.Position = UDim2.fromScale(0.32, 0.49), UDim2.fromScale(0.68, 0.49)
        spL.Position, spR.Position = UDim2.fromScale(0.34, 0.48), UDim2.fromScale(0.70, 0.48)
        spL.Size, spR.Size = UDim2.fromScale(0.036, 0.042), UDim2.fromScale(0.036, 0.042)
        lidL.Visible, lidR.Visible = true, true
        lidL.Position, lidR.Position = UDim2.fromScale(0.31, 0.35), UDim2.fromScale(0.69, 0.35)
        lidL.Size, lidR.Size = UDim2.fromScale(0.24, 0.10), UDim2.fromScale(0.24, 0.10)
        lidL.Rotation, lidR.Rotation = 22, -22
        bL.Position, bR.Position = UDim2.fromScale(0.30, 0.30), UDim2.fromScale(0.70, 0.30)
        bL.Size, bR.Size = UDim2.fromScale(0.26, 0.082), UDim2.fromScale(0.26, 0.082)
        bL.Rotation, bR.Rotation = 26, -26
        aL1.Visible, aL2.Visible = true, true
        mo.Visible = true
        mo.Position, mo.Size = UDim2.fromScale(0.50, 0.75), UDim2.fromScale(0.38, 0.14)
        mo.UICorner.CornerRadius = UDim.new(0.22, 0)
        mo.TeethTop.Visible, mo.TeethBot.Visible = true, true
        mo.TeethTop.Size, mo.TeethBot.Size = UDim2.fromScale(0.98, 0.44), UDim2.fromScale(0.98, 0.44)
        mo.GrinMid.Visible, mo.GrinV1.Visible, mo.GrinV2.Visible, mo.GrinV3.Visible = true, true, true, true
    elseif mood == "sad" then
        chL.BackgroundTransparency, chR.BackgroundTransparency = 0.78, 0.78
        eL.Size, eR.Size = UDim2.fromScale(0.13, 0.19), UDim2.fromScale(0.13, 0.19)
        eL.Position, eR.Position = UDim2.fromScale(0.31, 0.49), UDim2.fromScale(0.69, 0.49)
        spL.Position, spR.Position = UDim2.fromScale(0.33, 0.45), UDim2.fromScale(0.71, 0.45)
        spL.Size, spR.Size = UDim2.fromScale(0.052, 0.062), UDim2.fromScale(0.052, 0.062)
        lidL.Visible, lidR.Visible = true, true
        lidL.Position, lidR.Position = UDim2.fromScale(0.30, 0.35), UDim2.fromScale(0.70, 0.35)
        lidL.Size, lidR.Size = UDim2.fromScale(0.24, 0.10), UDim2.fromScale(0.24, 0.10)
        lidL.Rotation, lidR.Rotation = -16, 16
        bL.Position, bR.Position = UDim2.fromScale(0.29, 0.25), UDim2.fromScale(0.71, 0.25)
        bL.Rotation, bR.Rotation = -22, 22
        frown.Visible = true
        tL.Visible, tR.Visible = true, true
    elseif mood == "creepy" then
        chL.BackgroundTransparency, chR.BackgroundTransparency = 1.0, 1.0
        scL.Visible, scR.Visible = true, true
        scL.Size, scR.Size = UDim2.fromScale(0.21, 0.22), UDim2.fromScale(0.21, 0.22)
        eL.Size, eR.Size = UDim2.fromScale(0.055, 0.055), UDim2.fromScale(0.055, 0.055)
        spL.Visible, spR.Visible = false, false
        bL.Position, bR.Position = UDim2.fromScale(0.30, 0.28), UDim2.fromScale(0.70, 0.28)
        bL.Rotation, bR.Rotation = 16, -16
        smile.Visible = true
        smile.Position, smile.Size = UDim2.fromScale(0.50, 0.74), UDim2.fromScale(0.48, 0.16)
        smile.Inner.Teeth.Visible = true
        smile.Inner.Tongue.Visible = false
    else
        -- neutral
        mBar.Visible = true
        mBar.Position, mBar.Size = UDim2.fromScale(0.50, 0.74), UDim2.fromScale(0.22, 0.055)
        mBar.Rotation = 0
    end
    -- Ep SurfaceGui ve lai ngay trong che do Edit cua Studio
    g.Enabled = false
    g.Enabled = true
end
"""

# Code le de doi bieu cam tren 1 model co san trong Studio
SET_FACE = VECTOR_FACE_LUA + """
local m = workspace.ITT_Rig["%s"]
setVectorFace(m, "%s")
local attr = m.Head:GetAttribute("%s")
if attr then m.Head.Face.Texture = attr end
return "ok"
"""


def set_face(model_name, mood):
    return SET_FACE % (model_name, mood, mood)
