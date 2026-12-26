# shot.py: dua frame(t) vao Studio, chup moi goc may 1 anh -> preview\shots.jpg
import math, shutil, subprocess, time
from pathlib import Path
from project import current, select_cli
if __name__ == "__main__":
    select_cli()
from studio import Studio
from rig import BUILD, POSE
from locations import floor_y
from props import PROPS
from location_check import SETUP as PLACE_SETUP, APPLY_MODE
from timeline import SHOTS, END, frame

SETUP = """
assert(workspace:FindFirstChild("ITT_Models"), "Khong thay workspace.ITT_Models: mo town_t11.rbxl")
local L = game:GetService("Lighting")
for _, name in ipairs({"ITT_Day", "ITT_CC", "ITT_Air"}) do
    local e = L:FindFirstChild(name) if e then e:Destroy() end
end
local old = workspace:FindFirstChild("ITT_Set") if old then old:Destroy() end
local set = Instance.new("Folder") set.Name = "ITT_Set" set.Parent = workspace
local lamp = Instance.new("Part") lamp.Name = "Lamp" lamp.Anchored = true lamp.CanCollide = false
lamp.Transparency = 1 lamp.Parent = set
local light = Instance.new("PointLight") light.Range = 9 light.Brightness = 0.35
light.Color = Color3.fromRGB(255, 220, 180) light.Parent = lamp
return "setup ok"
"""

SCENE = """
local night = "%s" == "night"
for name, d in pairs({Hero = {%.3f, %.3f, %.3f, %.3f, %.3f, %.3f, %.3f}, Friend = {%.3f, %.3f, %.3f, %.3f, %.3f, %.3f, %.3f}}) do
    local m = workspace.ITT_Rig[name]
    m.HumanoidRootPart.CFrame = CFrame.new(d[1], d[7] + 3, d[2]) * CFrame.Angles(0, math.rad(d[3]), 0)
    m.Torso.Neck.C0 = CFrame.new(0, 1, 0) * CFrame.fromEulerAnglesYXZ(math.rad(d[4]), math.rad(d[5]), math.rad(d[6]))
        * CFrame.new(0, 0, 0, -1, 0, 0, 0, 0, 1, 0, 1, 0)
end
local lamp = workspace.ITT_Set.Lamp
lamp.Position = workspace.ITT_Rig.Friend.Head.Position + Vector3.new(2, 1.5, -4)
lamp.PointLight.Enabled = night
lamp.PointLight.Color = Color3.fromRGB(215, 222, 255)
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

# Chinh them sau APPLY_MODE: dem bot vang, xanh hon
NIGHT_TUNE = """
local L = game:GetService("Lighting")
L.OutdoorAmbient = Color3.fromRGB(55, 72, 125)
L.Ambient = Color3.fromRGB(40, 52, 95)
L.ExposureCompensation = -0.2
L.ITT_LocNight.TintColor = Color3.fromRGB(180, 195, 240)
for _, d in ipairs(workspace.ITT_Models:GetDescendants()) do
    if d.Name == "ITT_WarmLight" and d:IsA("PointLight") then
        d.Brightness = d.Brightness * 0.65
        d.Color = Color3.fromRGB(255, 205, 140)
    end
end
return "ok"
"""

WALKERS = """
for _, w in ipairs({{"Walker1", "Friend", Color3.fromRGB(60, 160, 90), Color3.fromRGB(60, 60, 70)},
        {"Walker2", "Hero", Color3.fromRGB(140, 90, 190), Color3.fromRGB(190, 170, 130)}}) do
    local name, src, shirt, pants = table.unpack(w)
    local o = workspace.ITT_Rig[src]
    local m = o:Clone() m.Name = name
    local top, bottom = o.Torso.Color, o["Left Leg"].Color
    for _, p in ipairs(m:GetDescendants()) do
        if p:IsA("BasePart") then
            if p.Color == top then p.Color = shirt elseif p.Color == bottom then p.Color = pants end
        end
    end
    m.HumanoidRootPart.CFrame = CFrame.new(200, 3, 200)
    m.Parent = workspace.ITT_Rig
end
return "walkers ok"
"""

def walkers(s, f):
    """Nguoi di duong: (x, z luc dau, toc do stud/giay theo +Z)."""
    for name, x, z0, v in (("Walker1", 463, -52, 1.8), ("Walker2", 469, -34, -1.0)):
        z = z0 + v * f["t"]
        if not f["walkers"]:
            x, z = 200, 200
        ph = 2 * math.pi * abs(v) * f["t"] / 3.8
        s.luau(WALK % (name, 28 * math.sin(ph), 45 * max(0, math.cos(ph)), 45 * max(0, -math.cos(ph))))
        s.luau("workspace.ITT_Rig.%s.HumanoidRootPart.CFrame = CFrame.new(%.3f, %.3f, %.3f) "
               "* CFrame.Angles(0, math.rad(%d), 0) return \"ok\""
               % (name, x, floor_y(x, z) + 3, z, 180 if v > 0 else 0))

def setup(s):
    """Dung nhan vat va anh sang tren dia diem co san."""
    print(s.luau(BUILD)[0]["text"])
    s.luau(PLACE_SETUP)
    print(s.luau(SETUP)[0]["text"])
    s.luau(WALKERS)

def apply(s, f):
    s.luau(APPLY_MODE % ("night" if f["light"] == "night" else "day"))
    if f["light"] == "night":
        s.luau(NIGHT_TUNE)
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
               "CFrame.new(%.3f, %.3f, %.3f) * CFrame.Angles(0, math.rad(%.3f), 0) return \"ok\""
               % (x, c["y"] + 3, z, yaw))
    s.luau(SCENE % (f["light"], *f["hero"]["at"], *f["hero"]["head"], f["hero"]["y"],
                    *f["friend"]["at"], *f["friend"]["head"], f["friend"]["y"]))
    s.luau(PROPS % (f["props"], f["age"]))
    walkers(s, f)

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
    s = Studio()
    try:
        setup(s)
        apply(s, frame(0))
        for mood in ("happy", "neutral", "scared", "sad", "angry", "creepy"):
            s.luau('for _, m in ipairs(workspace.ITT_Rig:GetChildren()) do '
                   'm.Head.Face.Texture = m.Head:GetAttribute("%s") end return "ok"' % mood)
            s.capture(*frame(0)["cam"], str(out / "warm.jpg"))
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
