# shot.py: dua frame(t) vao Studio, chup moi goc may 1 anh -> preview\shots.jpg
import shutil, subprocess, time
from pathlib import Path
from project import current, select_cli
if __name__ == "__main__":
    select_cli()
from studio import Studio
from rig import BUILD, POSE
from town import TOWN
from timeline import SHOTS, END, frame

SETUP = """
local L = game:GetService("Lighting")
if L:GetAttribute("DayClock") == nil then
    L:SetAttribute("DayClock", L.ClockTime) L:SetAttribute("DayBright", L.Brightness)
    L:SetAttribute("DayOut", L.OutdoorAmbient) L:SetAttribute("DayAmb", L.Ambient)
end
local function effect(name)
    local e = L:FindFirstChild(name) or Instance.new("ColorCorrectionEffect")
    e.Name = name e.Parent = L
    return e
end
local day, night = effect("ITT_Day"), effect("ITT_CC")
day.Saturation = 0.22 day.Contrast = 0.12 day.TintColor = Color3.fromRGB(255, 246, 236)
night.Saturation = -0.1 night.Contrast = 0.1 night.TintColor = Color3.fromRGB(185, 200, 245)
workspace.CurrentCamera.FieldOfView = 70
local old = workspace:FindFirstChild("ITT_Set") if old then old:Destroy() end
local set = Instance.new("Folder") set.Name = "ITT_Set" set.Parent = workspace
local win = Instance.new("Folder") win.Name = "Window" win.Parent = set
local cam = CFrame.lookAt(Vector3.new(%s), Vector3.new(%s))
local function bar(w, h, x, y)
    local p = Instance.new("Part") p.Anchored = true p.CanCollide = false
    p.Size = Vector3.new(w, h, 0.05) p.CFrame = cam * CFrame.new(x, y, -2)
    p:SetAttribute("WindowX", x) p:SetAttribute("WindowY", y)
    p.Color = Color3.fromRGB(70, 45, 30) p.Material = Enum.Material.Wood p.Parent = win
end
bar(0.16, 3, 0.69, 0) bar(0.16, 3, -0.69, 0)
bar(1.55, 0.16, 0, 1.3) bar(1.55, 0.3, 0, -1.2) bar(1.55, 0.05, 0, 0.7)
local lamp = Instance.new("Part") lamp.Name = "Lamp" lamp.Anchored = true lamp.CanCollide = false
lamp.Transparency = 1 lamp.Parent = set
local light = Instance.new("PointLight") light.Range = 9 light.Brightness = 0.35
light.Color = Color3.fromRGB(255, 220, 180) light.Parent = lamp
pcall(function() game:GetService("Selection"):Set({}) end)
return "setup ok"
"""

SCENE = """
local L = game:GetService("Lighting")
local mode, showWindow = "%s", %s
local night = mode == "night"
if night then
    L.ClockTime = 0 L.Brightness = 0.5 L.ExposureCompensation = -0.3
    L.OutdoorAmbient = Color3.fromRGB(70, 80, 125) L.Ambient = Color3.fromRGB(55, 62, 100)
else
    L.ClockTime = mode == "morning" and 8 or L:GetAttribute("DayClock")
    L.Brightness = L:GetAttribute("DayBright") L.ExposureCompensation = L:GetAttribute("DayExpo") or 0
    L.OutdoorAmbient = L:GetAttribute("DayOut") L.Ambient = L:GetAttribute("DayAmb")
end
L.ITT_CC.Enabled = night
L.ITT_Day.Enabled = not night
for _, p in ipairs(workspace.ITT_Town:GetDescendants()) do
    if p.Name == "Glass" then
        local lit = night and p:GetAttribute("Lit")
        p.Material = lit and Enum.Material.Neon or Enum.Material.Glass
        p.Color = lit and Color3.fromRGB(255, 190, 90) or Color3.fromRGB(90, 140, 180)
    elseif p.Name == "Bulb" then
        p.Material = night and Enum.Material.Neon or Enum.Material.Glass
        p.PointLight.Enabled = night
    end
end
local air = L:FindFirstChild("ITT_Air")
air.Color = night and Color3.fromRGB(60, 75, 135) or Color3.fromRGB(190, 215, 240)
air.Decay = night and Color3.fromRGB(30, 35, 75) or Color3.fromRGB(120, 150, 200)
for _, p in ipairs(workspace.ITT_Set.Window:GetChildren()) do p.Transparency = showWindow and 0 or 1 end
for name, d in pairs({Hero = {%.3f, %.3f, %.3f, %.3f, %.3f, %.3f}, Friend = {%.3f, %.3f, %.3f, %.3f, %.3f, %.3f}}) do
    local m = workspace.ITT_Rig[name]
    m.HumanoidRootPart.CFrame = CFrame.new(d[1], 3, d[2]) * CFrame.Angles(0, math.rad(d[3]), 0)
    m.Torso.Neck.C0 = CFrame.new(0, 1, 0) * CFrame.fromEulerAnglesYXZ(math.rad(d[4]), math.rad(d[5]), math.rad(d[6]))
        * CFrame.new(0, 0, 0, -1, 0, 0, 0, 0, 1, 0, 1, 0)
end
local lamp = workspace.ITT_Set.Lamp
lamp.Position = workspace.ITT_Rig.Friend.Head.Position + Vector3.new(2, 1.5, -4)
lamp.PointLight.Enabled = night
return "ok"
"""

WALK = """
local m = workspace.ITT_Rig["%s"]
local swing, kr, kl = %.3f, %.3f, %.3f
for _, s in ipairs({1, -1}) do
    local n = s == 1 and "Right" or "Left"
    local Q = CFrame.new(0, 0, 0, 0, 0, s, 0, 1, 0, -s, 0, 0)
    local function X(a) return CFrame.Angles(math.rad(a), 0, 0) end
    m.Torso[n .. " Hip"].C0 = CFrame.new(s, -1, 0) * X(s * swing) * Q
    m[n .. " Leg"][n .. " Knee"].C0 = CFrame.new(0, -0.5, 0) * X(-(s == 1 and kr or kl))
    m.Torso[n .. " Shoulder"].C0 = CFrame.new(s, 0.5, 0)
        * CFrame.fromEulerAnglesYXZ(math.rad(-0.7 * s * swing), 0, math.rad(s * 5)) * Q
    m[n .. " Arm"][n .. " Elbow"].C0 = CFrame.new(0, -0.5, 0) * X(15)
end
return "ok"
"""

def apply(s, f):
    for key, name in (("hero", "Hero"), ("friend", "Friend")):
        c = f[key]
        s.luau(POSE % (name, c["lean"], c["drop"], c["thigh"], c["knee"], *c["head"][:2],
                       *c["right"], *c["left"], c["face"]))
        if c.get("walk"):
            s.luau(WALK % (name, *c["walk"]))
    if "double" in f:
        c = f["double"]
        s.luau(POSE % ("Double", c["lean"], c["drop"], c["thigh"], c["knee"], *c["head"][:2],
                       *c["right"], *c["left"], c["face"]))
        if c.get("walk"):
            s.luau(WALK % ("Double", *c["walk"]))
        x, z, yaw = c["at"]
        s.luau("workspace.ITT_Rig.Double.HumanoidRootPart.CFrame = "
               "CFrame.new(%.3f, 3, %.3f) * CFrame.Angles(0, math.rad(%.3f), 0) return \"ok\"" % (x, z, yaw))
    s.luau(SCENE % (f["light"], "true" if f["window"] else "false",
                    *f["hero"]["at"], *f["hero"]["head"], *f["friend"]["at"], *f["friend"]["head"]))
    if f["window"]:
        pos, look = f["cam"]
        s.luau("local cam = CFrame.lookAt(Vector3.new(%.4f, %.4f, %.4f), "
               "Vector3.new(%.4f, %.4f, %.4f)) "
               "for _, p in ipairs(workspace.ITT_Set.Window:GetChildren()) do "
               "p.CFrame = cam * CFrame.new(p:GetAttribute(\"WindowX\"), p:GetAttribute(\"WindowY\"), -2) "
               "end return \"ok\"" % (*pos, *look))

def is_black(path):
    import re
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
        "-vf", "crop=trunc(ih*9/16):ih,signalstats,metadata=print", "-f", "null", "-"],
        capture_output=True, text=True, errors="replace", check=True)
    v = dict(re.findall(r"signalstats\.(YLOW|YHIGH)=([\d.]+)", r.stderr))
    return float(v["YHIGH"]) - float(v["YLOW"]) <= 6

def main():
    out = Path(__file__).resolve().parent / current().preview / "shots"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    win = next(s for s in SHOTS if s.get("window"))["cam"]
    s = Studio()
    try:
        print(s.luau(BUILD)[0]["text"])
        s.luau(TOWN)
        print(s.luau(SETUP % tuple(",".join(map(str, p)) for p in win))[0]["text"])
        apply(s, frame(0))
        for mood in ("happy", "neutral", "scared", "sad", "angry", "creepy"):
            s.luau('for _, m in ipairs(workspace.ITT_Rig:GetChildren()) do '
                   'm.Head.Face.Texture = m.Head:GetAttribute("%s") end return "ok"' % mood)
            s.capture([10, 4.8, -5], [10, 4.5, 0], str(out / "warm.jpg"))
            time.sleep(1.5)
        for n, shot in enumerate(SHOTS):
            end = SHOTS[n + 1]["t"] if n + 1 < len(SHOTS) else END
            f = frame((shot["t"] + end) / 2)
            apply(s, f)
            path = out / ("s%02d.jpg" % n)
            for _ in range(5):
                s.capture(*f["cam"], str(path))
                if not is_black(path):
                    break
                time.sleep(1)
            print("Chup %d/%d" % (n + 1, len(SHOTS)))
        apply(s, frame(0))
    finally:
        s.close()
    columns = 5 if len(SHOTS) <= 15 else 8
    rows = (len(SHOTS) + columns - 1) // columns
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", str(out / "s%02d.jpg"),
        "-vf", f"crop=trunc(ih*9/16):ih,scale=216:384,tile={columns}x{rows}", "-frames:v", "1",
        str(out.parent / "shots.jpg")], check=True)
    print("XONG")

if __name__ == "__main__":
    main()
